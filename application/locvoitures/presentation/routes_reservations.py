"""Réservations : liste, disponibilités, création, détail, confirmation, refus, annulation."""
from __future__ import annotations

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..domain.enums import Role, StatutReservation
from ..domain.exceptions import ErreurMetier
from .aides import connexion_requise, est_staff, executer, role_requis, services, utilisateur_courant
from ..application.validation import parser_date

reservations_bp = Blueprint("reservations", __name__, url_prefix="/reservations")


@reservations_bp.route("/")
@connexion_requise
def liste():
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    if staff:
        reservations = services().reservations.lister_toutes()
    else:
        reservations = services().reservations.lister_pour_client(utilisateur.id)
    return render_template("reservations/liste.html", reservations=reservations, staff=staff)


@reservations_bp.route("/disponibilites")
@connexion_requise
def disponibilites():
    date_debut_txt = request.args.get("date_debut", "")
    date_fin_txt = request.args.get("date_fin", "")
    categorie_txt = request.args.get("categorie", "")
    resultats = None
    if date_debut_txt or date_fin_txt:
        try:
            debut = parser_date(date_debut_txt, "date de début")
            fin = parser_date(date_fin_txt, "date de fin")
            categorie_id = int(categorie_txt) if categorie_txt.isdigit() else None
            resultats = services().reservations.vehicules_disponibles(debut, fin, categorie_id)
            if not resultats:
                flash("Aucun véhicule n'est disponible sur cette période pour les critères choisis.", "info")
        except ErreurMetier as exc:
            flash(exc.message, "error")
    return render_template(
        "reservations/disponibilites.html", date_debut=date_debut_txt, date_fin=date_fin_txt,
        categorie=categorie_txt, categories=services().parc.lister_categories(), resultats=resultats,
    )


@reservations_bp.route("/nouvelle", methods=["GET", "POST"])
@connexion_requise
def nouvelle():
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    clients = services().auth.lister_clients() if staff else []
    vehicules = services().parc.lister_vehicules()
    options = services().parc.lister_options()
    valeurs = {
        "client_id": request.args.get("client_id", "") if staff else str(utilisateur.id),
        "vehicule_id": request.args.get("vehicule_id", ""),
        "date_debut": request.args.get("date_debut", ""),
        "date_fin": request.args.get("date_fin", ""),
        "options": {str(o.id): "" for o in options},
    }
    if request.method == "POST":
        valeurs["client_id"] = request.form.get("client_id", "") if staff else str(utilisateur.id)
        valeurs["vehicule_id"] = request.form.get("vehicule_id", "")
        valeurs["date_debut"] = request.form.get("date_debut", "")
        valeurs["date_fin"] = request.form.get("date_fin", "")
        valeurs["options"] = {str(o.id): request.form.get(f"option_{o.id}", "") for o in options}
        try:
            client_id = int(valeurs["client_id"])
        except (TypeError, ValueError):
            flash("Sélectionnez un client.", "error")
        else:
            try:
                vehicule_id = int(valeurs["vehicule_id"])
            except (TypeError, ValueError):
                flash("Sélectionnez un véhicule.", "error")
            else:
                try:
                    debut = parser_date(valeurs["date_debut"], "date de début")
                    fin = parser_date(valeurs["date_fin"], "date de fin")
                    reservation = services().reservations.creer_reservation(
                        client_id, vehicule_id, debut, fin, valeurs["options"]
                    )
                except ErreurMetier as exc:
                    g.db.rollback()
                    flash(exc.message, "error")
                else:
                    flash(
                        f"Réservation {reservation.numero} enregistrée : elle est en attente de confirmation par un employé.",
                        "success",
                    )
                    return redirect(url_for("reservations.detail", reservation_id=reservation.id))
    return render_template(
        "reservations/nouvelle.html", valeurs=valeurs, clients=clients, vehicules=vehicules,
        options=options, staff=staff,
    )


@reservations_bp.route("/<int:reservation_id>")
@connexion_requise
def detail(reservation_id: int):
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    reservation = services().reservations.trouver(reservation_id)
    if reservation is None:
        abort(404)
    if not staff and reservation.client_id != utilisateur.id:
        abort(403)
    contrat = services().contrats.trouver_par_reservation(reservation.id)
    can_cancel = (
        contrat is None
        and reservation.statut in (StatutReservation.EN_ATTENTE, StatutReservation.CONFIRMEE)
    )
    return render_template(
        "reservations/detail.html", reservation=reservation, contrat=contrat, staff=staff, can_cancel=can_cancel
    )


@reservations_bp.route("/<int:reservation_id>/confirmer", methods=["POST"])
@role_requis(Role.EMPLOYE, Role.RESPONSABLE)
def confirmer(reservation_id: int):
    utilisateur = utilisateur_courant()
    executer(
        lambda: services().reservations.confirmer_reservation(reservation_id, utilisateur.id),
        "Réservation confirmée : le véhicule est réservé sur ce créneau (RG04 vérifiée).",
    )
    return redirect(url_for("reservations.detail", reservation_id=reservation_id))


@reservations_bp.route("/<int:reservation_id>/refuser", methods=["POST"])
@role_requis(Role.EMPLOYE, Role.RESPONSABLE)
def refuser(reservation_id: int):
    utilisateur = utilisateur_courant()
    executer(
        lambda: services().reservations.refuser_reservation(
            reservation_id, request.form.get("motif", ""), utilisateur.id
        ),
        "Réservation refusée.",
    )
    return redirect(url_for("reservations.detail", reservation_id=reservation_id))


@reservations_bp.route("/<int:reservation_id>/annuler", methods=["POST"])
@connexion_requise
def annuler(reservation_id: int):
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    ok, _ = executer(
        lambda: services().reservations.annuler_reservation(
            reservation_id, client_id=None if staff else utilisateur.id
        ),
        "Réservation annulée.",
    )
    if staff or not ok:
        return redirect(url_for("reservations.detail", reservation_id=reservation_id))
    return redirect(url_for("reservations.liste"))
