"""Facturation : liste des factures, détail et encaissement des paiements."""
from __future__ import annotations

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..domain.enums import ModePaiement, Role, StatutFacture
from ..domain.exceptions import ErreurMetier
from ..domain.regles import arrondir
from .aides import connexion_requise, est_staff, services, utilisateur_courant

factures_bp = Blueprint("factures", __name__, url_prefix="/factures")


@factures_bp.route("/")
@connexion_requise
def liste():
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    if staff:
        factures = services().facturation.lister_toutes()
    else:
        factures = services().facturation.lister_pour_client(utilisateur.id)
    return render_template("factures/liste.html", factures=factures, staff=staff)


@factures_bp.route("/<int:facture_id>")
@connexion_requise
def detail(facture_id: int):
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    facture = services().facturation.trouver(facture_id)
    if facture is None:
        abort(404)
    if not staff and (facture.contrat is None or facture.contrat.client_id != utilisateur.id):
        abort(403)
    modes = list(ModePaiement) if staff else [ModePaiement.CARTE]
    return render_template(
        "factures/detail.html", facture=facture, staff=staff, modes=modes,
        solde=facture.solde_restant,
    )


@factures_bp.route("/<int:facture_id>/payer", methods=["POST"])
@connexion_requise
def payer(facture_id: int):
    utilisateur = utilisateur_courant()
    staff = est_staff(utilisateur)
    montant_saisi = request.form.get("montant", "")
    mode = request.form.get("mode", "")
    reference = request.form.get("reference", "")
    numero_carte = request.form.get("numero_carte", "")
    try:
        montant = arrondir(montant_saisi)
        if montant <= 0:
            raise ErreurMetier("Le montant du paiement doit être strictement positif.")
        paiement = services().facturation.enregistrer_paiement(
            facture_id, montant, mode, reference=reference, numero_carte=numero_carte,
            client_id=None if staff else utilisateur.id,
        )
    except ErreurMetier as exc:
        g.db.rollback()
        flash(exc.message, "error")
    else:
        facture = services().facturation.trouver(facture_id)
        flash(
            f"Paiement {paiement.numero} enregistré : {paiement.montant} DH par {paiement.mode.label}. "
            + (f"Facture {facture.statut.label}." if facture else ""),
            "success",
        )
    return redirect(url_for("factures.detail", facture_id=facture_id) + "#paiement")
