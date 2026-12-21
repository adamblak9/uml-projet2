"""Authentification : connexion, déconnexion, inscription d'un client."""
from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..domain.exceptions import ErreurMetier
from .aides import services, utilisateur_courant

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

_CHAMPS_INSCRIPTION = ("nom", "prenom", "email", "telephone", "adresse", "date_naissance")


@auth_bp.route("/connexion", methods=["GET", "POST"])
def connexion():
    if utilisateur_courant() is not None:
        return redirect(url_for("principal.index"))
    email = ""
    suivant = request.values.get("suivant", "")
    if request.method == "POST":
        email = request.form.get("email", "")
        mot_de_passe = request.form.get("mot_de_passe", "")
        try:
            utilisateur = services().auth.connecter(email, mot_de_passe)
        except ErreurMetier as exc:
            flash(exc.message, "error")
        else:
            session.clear()
            session["utilisateur_id"] = utilisateur.id
            flash(f"Bienvenue, {utilisateur.prenom} {utilisateur.nom} ({utilisateur.role.label}).", "success")
            if suivant.startswith("/") and not suivant.startswith("//"):
                return redirect(suivant)
            return redirect(url_for("principal.index"))
    return render_template("auth/connexion.html", email=email, suivant=suivant)


@auth_bp.route("/inscription", methods=["GET", "POST"])
def inscription():
    if utilisateur_courant() is not None:
        return redirect(url_for("principal.index"))
    formulaire = {champ: "" for champ in _CHAMPS_INSCRIPTION}
    if request.method == "POST":
        formulaire = {champ: request.form.get(champ, "") for champ in _CHAMPS_INSCRIPTION}
        mot_de_passe = request.form.get("mot_de_passe", "")
        confirmation = request.form.get("confirmation", "")
        try:
            client = services().auth.inscrire_client(
                formulaire["nom"], formulaire["prenom"], formulaire["email"], mot_de_passe, confirmation,
                telephone=formulaire["telephone"], adresse=formulaire["adresse"],
                date_naissance=formulaire["date_naissance"] or None,
            )
        except ErreurMetier as exc:
            flash(exc.message, "error")
        else:
            session.clear()
            session["utilisateur_id"] = client.id
            flash(
                "Votre compte client a été créé. Enregistrez votre permis de conduire pour pouvoir établir un contrat.",
                "success",
            )
            return redirect(url_for("principal.profil"))
    return render_template("auth/inscription.html", formulaire=formulaire)


@auth_bp.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.clear()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("auth.connexion"))
