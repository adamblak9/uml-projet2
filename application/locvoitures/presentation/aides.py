"""Aides de la couche présentation : accès aux services, session utilisateur, filtres, décorateurs."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for

from ..domain.enums import Role
from ..domain.exceptions import ErreurMetier
from ..infrastructure.assemblage import Services, construire_services

# --------------------------------------------------------------------------
#  Accès aux services et à l'utilisateur connecté
# --------------------------------------------------------------------------
def services() -> Services:
    if "services" not in g:
        g.services = construire_services(g.db)
    return g.services


def utilisateur_courant():
    if "utilisateur" not in g:
        identifiant = session.get("utilisateur_id")
        g.utilisateur = services().auth.trouver_par_id(identifiant) if identifiant else None
        if identifiant and g.utilisateur is None:
            session.clear()
    return g.utilisateur


def est_staff(utilisateur=None) -> bool:
    u = utilisateur if utilisateur is not None else utilisateur_courant()
    return u is not None and u.role in (Role.EMPLOYE, Role.RESPONSABLE)


def connexion_requise(vue):
    @wraps(vue)
    def enveloppe(*args, **kwargs):
        if utilisateur_courant() is None:
            flash("Connectez-vous pour accéder à cette page.", "info")
            return redirect(url_for("auth.connexion", suivant=request.full_path if request.method == "GET" else None))
        return vue(*args, **kwargs)
    return enveloppe


def role_requis(*roles: Role):
    def decorateur(vue):
        @wraps(vue)
        def enveloppe(*args, **kwargs):
            u = utilisateur_courant()
            if u is None:
                flash("Connectez-vous pour accéder à cette page.", "info")
                return redirect(url_for("auth.connexion", suivant=request.full_path if request.method == "GET" else None))
            if u.role not in roles:
                abort(403)
            return vue(*args, **kwargs)
        return enveloppe
    return decorateur


def executer(action, message_succes: str | None = None):
    """Exécute une action métier ; en cas d'ErreurMetier, annule et affiche un message."""
    try:
        resultat = action()
    except ErreurMetier as exc:
        g.db.rollback()
        flash(exc.message, "error")
        return False, None
    if message_succes:
        flash(message_succes, "success")
    return True, resultat


# --------------------------------------------------------------------------
#  Filtres Jinja
# --------------------------------------------------------------------------
def filtre_dh(valeur) -> str:
    if valeur is None or valeur == "":
        return "—"
    try:
        montant = Decimal(str(valeur)).quantize(Decimal("0.01"))
    except Exception:  # noqa: BLE001
        return str(valeur)
    texte = f"{montant:,.2f}".replace(",", "\u00a0").replace(".", ",")
    return f"{texte} DH"


def filtre_datefr(valeur) -> str:
    if valeur is None:
        return "—"
    if isinstance(valeur, datetime):
        valeur = valeur.date()
    if isinstance(valeur, date):
        return valeur.strftime("%d/%m/%Y")
    return str(valeur)


def filtre_datetimefr(valeur) -> str:
    if valeur is None:
        return "—"
    if isinstance(valeur, datetime):
        return valeur.strftime("%d/%m/%Y à %H:%M")
    if isinstance(valeur, date):
        return valeur.strftime("%d/%m/%Y")
    return str(valeur)


_CLASSES_BADGE = {
    "DISPONIBLE": "badge-ok", "CONFIRMEE": "badge-ok", "ACTIF": "badge-ok", "REGLEE": "badge-ok",
    "HONOREE": "badge-ok", "EN_ATTENTE": "badge-warn", "EN_PREPARATION": "badge-warn", "EMISE": "badge-warn",
    "CLOTURE": "badge-neutre",
    "RESERVE": "badge-warn", "REFUSEE": "badge-danger", "ANNULEE": "badge-danger", "ANNULE": "badge-danger",
    "HORS_SERVICE": "badge-danger", "EN_LOCATION": "badge-info", "EN_MAINTENANCE": "badge-info",
    "PARTIELLEMENT_REGLEE": "badge-info",
}


def filtre_badge(statut) -> str:
    return _CLASSES_BADGE.get(str(statut), "badge-info")


def filtre_modele_contrat(contrat) -> str:
    return "actif" if contrat is not None else ""


def filtre_initiales(utilisateur) -> str:
    if utilisateur is None:
        return "?"
    return f"{utilisateur.prenom[:1]}{utilisateur.nom[:1]}".upper()
