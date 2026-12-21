"""Accueil, tableaux de bord par rôle et profil (informations personnelles + permis)."""
from __future__ import annotations

from decimal import Decimal

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..domain.entities import Client
from ..domain.enums import Role, StatutContrat, StatutReservation
from ..domain.exceptions import ErreurMetier
from .aides import connexion_requise, executer, services, utilisateur_courant

principal_bp = Blueprint("principal", __name__)


@principal_bp.route("/")
def index():
    utilisateur = utilisateur_courant()
    if utilisateur is None:
        return redirect(url_for("auth.connexion"))
    if utilisateur.role == Role.CLIENT:
        return redirect(url_for("principal.espace_client"))
    if utilisateur.role == Role.EMPLOYE:
        return redirect(url_for("principal.tableau_employe"))
    return redirect(url_for("principal.tableau_responsable"))


@principal_bp.route("/espace")
@connexion_requise
def espace_client():
    utilisateur = utilisateur_courant()
    if utilisateur.role != Role.CLIENT:
        return redirect(url_for("principal.index"))
    reservations = services().reservations.lister_pour_client(utilisateur.id)
    contrats = services().contrats.lister_pour_client(utilisateur.id)
    factures = services().facturation.lister_pour_client(utilisateur.id)
    return render_template(
        "client/espace.html", reservations=reservations[:5], contrats=contrats[:5], factures=factures[:5],
        nb_reservations=len(reservations), nb_contrats=len(contrats),
        solde_du=sum((f.solde_restant for f in factures), start=Decimal("0.00")),
    )


@principal_bp.route("/tableau-employe")
@connexion_requise
def tableau_employe():
    utilisateur = utilisateur_courant()
    if utilisateur.role != Role.EMPLOYE:
        return redirect(url_for("principal.index"))
    reservations = services().reservations.lister_toutes()
    contrats = services().contrats.lister_tous()
    return render_template(
        "employe/tableau.html",
        a_confirmer=[r for r in reservations if r.statut == StatutReservation.EN_ATTENTE],
        confirmees=[
            r for r in reservations
            if r.statut == StatutReservation.CONFIRMEE
            and services().contrats.trouver_par_reservation(r.id) is None
        ],
        contrats_actifs=[c for c in contrats if c.statut == StatutContrat.ACTIF],
        contrats_en_preparation=[c for c in contrats if c.statut == StatutContrat.EN_PREPARATION],
        impayees=services().facturation.lister_impayees(),
    )


@principal_bp.route("/tableau-responsable")
@connexion_requise
def tableau_responsable():
    utilisateur = utilisateur_courant()
    if utilisateur.role != Role.RESPONSABLE:
        return redirect(url_for("principal.index"))
    return render_template("responsable/tableau.html", stats=services().statistiques.indicateurs())


@principal_bp.route("/profil", methods=["GET", "POST"])
@connexion_requise
def profil():
    utilisateur = utilisateur_courant()
    if request.method == "POST":
        if not isinstance(utilisateur, Client):
            abort(403)
        action = request.form.get("action", "profil")
        if action == "permis":
            ok, _ = executer(
                lambda: services().auth.enregistrer_permis(
                    utilisateur, request.form.get("numero", ""), request.form.get("date_delivrance", ""),
                    request.form.get("date_expiration", ""), request.form.get("categorie", "B"),
                ),
                "Permis de conduire enregistré.",
            )
        else:
            ok, _ = executer(
                lambda: services().auth.modifier_profil(
                    utilisateur, request.form.get("nom", ""), request.form.get("prenom", ""),
                    request.form.get("telephone", ""), request.form.get("adresse", ""),
                    request.form.get("date_naissance") or None,
                ),
                "Informations personnelles mises à jour.",
            )
        if ok:
            g.utilisateur = services().auth.trouver_par_id(utilisateur.id)
            return redirect(url_for("principal.profil"))
        g.utilisateur = services().auth.trouver_par_id(utilisateur.id)
        utilisateur = g.utilisateur
    return render_template("profil.html", utilisateur=utilisateur)
