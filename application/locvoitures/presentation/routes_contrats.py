"""Contrats : liste, établissement depuis une réservation confirmée, activation, retour."""
from __future__ import annotations

from datetime import date

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..domain.enums import NiveauCarburant, Role, StatutContrat, StatutReservation
from ..domain.exceptions import ErreurMetier
from .aides import connexion_requise, est_staff, executer, role_requis, services, utilisateur_courant
from ..application.validation import parser_date, parser_entier

contrats_bp = Blueprint("contrats", __name__, url_prefix="/contrats")


@contrats_bp.route("/")
@connexion_requise
def liste():
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    if staff:
        contrats = services().contrats.lister_tous()
    else:
        contrats = services().contrats.lister_pour_client(utilisateur.id)
    return render_template("contrats/liste.html", contrats=contrats, staff=staff)


@contrats_bp.route("/nouveau", methods=["GET", "POST"])
@role_requis(Role.EMPLOYE, Role.RESPONSABLE)
def nouveau():
    reservation_id = request.values.get("reservation_id", "")
    if not str(reservation_id).isdigit():
        flash("Réservation introuvable.", "error")
        return redirect(url_for("reservations.liste"))
    reservation_id = int(reservation_id)
    reservation = services().reservations.trouver(reservation_id)
    if reservation is None:
        flash("Réservation introuvable.", "error")
        return redirect(url_for("reservations.liste"))
    if reservation.statut != StatutReservation.CONFIRMEE:
        flash("Un contrat exige une réservation confirmée et sans contrat existant (RG07, RG14).", "error")
        return redirect(url_for("reservations.detail", reservation_id=reservation.id))
    if services().contrats.trouver_par_reservation(reservation.id) is not None:
        flash("Cette réservation a déjà donné lieu à un contrat (RG07).", "error")
        return redirect(url_for("reservations.detail", reservation_id=reservation.id))

    vehicule = services().parc.trouver_vehicule(reservation.vehicule_id)
    formulaire = {
        "kilometrage_initial": str(vehicule.kilometrage_actuel if vehicule else 0),
        "niveau_carburant_initial": NiveauCarburant.PLEIN.value,
        "montant_caution": "3000",
        "caution_versee": "1",
        "conditions_location": "",
    }
    if request.method == "POST":
        formulaire = {
            "kilometrage_initial": request.form.get("kilometrage_initial", ""),
            "niveau_carburant_initial": request.form.get("niveau_carburant_initial", ""),
            "montant_caution": request.form.get("montant_caution", ""),
            "caution_versee": "1" if request.form.get("caution_versee") else "0",
            "conditions_location": request.form.get("conditions_location", ""),
        }
        utilisateur = utilisateur_courant()
        ok, contrat = executer(
            lambda: services().contrats.etablir_contrat(
                reservation.id, utilisateur.id, formulaire["kilometrage_initial"],
                formulaire["niveau_carburant_initial"], formulaire["montant_caution"],
                formulaire["caution_versee"] == "1", formulaire["conditions_location"],
            ),
            "Contrat établi avec succès.",
        )
        if ok:
            return redirect(url_for("contrats.detail", contrat_id=contrat.id))
        reservation = services().reservations.trouver(reservation_id)
    return render_template(
        "contrats/nouveau.html", reservation=reservation, formulaire=formulaire,
        niveaux=list(NiveauCarburant),
    )


@contrats_bp.route("/<int:contrat_id>")
@connexion_requise
def detail(contrat_id: int):
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    contrat = services().contrats.trouver(contrat_id)
    if contrat is None:
        abort(404)
    if not staff and contrat.client_id != utilisateur.id:
        abort(403)
    return render_template("contrats/detail.html", contrat=contrat, staff=staff)


@contrats_bp.route("/<int:contrat_id>/activer", methods=["POST"])
@role_requis(Role.EMPLOYE, Role.RESPONSABLE)
def activer(contrat_id: int):
    utilisateur = utilisateur_courant()
    executer(
        lambda: services().contrats.verser_caution(contrat_id, utilisateur.id),
        "Caution versée : le contrat est actif et le véhicule est en location.",
    )
    return redirect(url_for("contrats.detail", contrat_id=contrat_id))


@contrats_bp.route("/<int:contrat_id>/retour", methods=["GET", "POST"])
@role_requis(Role.EMPLOYE, Role.RESPONSABLE)
def retour(contrat_id: int):
    contrat = services().contrats.trouver(contrat_id)
    if contrat is None:
        flash("Contrat introuvable.", "error")
        return redirect(url_for("contrats.liste"))
    if contrat.statut != StatutContrat.ACTIF:
        flash("Seul un contrat actif peut être clôturé par un retour.", "error")
        return redirect(url_for("contrats.detail", contrat_id=contrat_id))
    formulaire = {
        "date_effective": date.today().isoformat(),
        "kilometrage_final": str(max(contrat.kilometrage_initial, contrat.vehicule.kilometrage_actuel if contrat.vehicule else contrat.kilometrage_initial)),
        "niveau_carburant_final": contrat.niveau_carburant_initial.value,
        "dommages_constates": "0",
        "description_dommages": "",
        "frais_dommages": "0",
        "immobiliser": "0",
    }
    if request.method == "POST":
        formulaire = {
            "date_effective": request.form.get("date_effective", ""),
            "kilometrage_final": request.form.get("kilometrage_final", ""),
            "niveau_carburant_final": request.form.get("niveau_carburant_final", ""),
            "dommages_constates": "1" if request.form.get("dommages_constates") else "0",
            "description_dommages": request.form.get("description_dommages", ""),
            "frais_dommages": request.form.get("frais_dommages") or "0",
            "immobiliser": "1" if request.form.get("immobiliser") else "0",
        }
        utilisateur = utilisateur_courant()
        try:
            jour = parser_date(formulaire["date_effective"], "date effective de retour")
            parser_entier(formulaire["kilometrage_final"], "kilométrage final", 0)
            facture = services().contrats.enregistrer_retour(
                contrat_id, jour, formulaire["kilometrage_final"], formulaire["niveau_carburant_final"],
                formulaire["dommages_constates"] == "1", formulaire["description_dommages"],
                formulaire["frais_dommages"], formulaire["immobiliser"] == "1", utilisateur.id,
            )
        except ErreurMetier as exc:
            g.db.rollback()
            flash(exc.message, "error")
            contrat = services().contrats.trouver(contrat_id)
        else:
            flash(
                f"Retour enregistré : contrat clôturé et facture {facture.numero} émise "
                f"({facture.statut.label}).",
                "success",
            )
            return redirect(url_for("factures.detail", facture_id=facture.id))
    return render_template(
        "contrats/retour.html", contrat=contrat, formulaire=formulaire,
        niveaux=list(NiveauCarburant),
    )
