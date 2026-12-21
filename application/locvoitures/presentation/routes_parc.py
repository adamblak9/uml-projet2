"""Espace responsable : catégories, véhicules, options et maintenances (BF04–BF06, BF17)."""
from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..domain.enums import EtatVehicule, Role
from .aides import executer, role_requis, services

parc_bp = Blueprint("parc", __name__, url_prefix="/parc")


# --------------------------------------------------------------------------
#  Catégories
# --------------------------------------------------------------------------
@parc_bp.route("/categories")
@role_requis(Role.RESPONSABLE)
def categories():
    return render_template("parc/categories.html", categories=services().parc.lister_categories())


@parc_bp.route("/categories/nouvelle", methods=["GET", "POST"])
@role_requis(Role.RESPONSABLE)
def categorie_nouvelle():
    formulaire = {"code": "", "libelle": "", "tarif_journalier": "", "description": ""}
    if request.method == "POST":
        formulaire = {champ: request.form.get(champ, "") for champ in formulaire}
        ok, _ = executer(
            lambda: services().parc.creer_categorie(
                formulaire["code"], formulaire["libelle"], formulaire["tarif_journalier"], formulaire["description"]
            ),
            "Catégorie créée.",
        )
        if ok:
            return redirect(url_for("parc.categories"))
    return render_template("parc/categorie_form.html", categorie=None, formulaire=formulaire)


@parc_bp.route("/categories/<int:categorie_id>/modifier", methods=["GET", "POST"])
@role_requis(Role.RESPONSABLE)
def categorie_modifier(categorie_id: int):
    categorie = services().parc.trouver_categorie(categorie_id)
    if categorie is None:
        flash("Catégorie introuvable.", "error")
        return redirect(url_for("parc.categories"))
    formulaire = {
        "code": categorie.code, "libelle": categorie.libelle,
        "tarif_journalier": str(categorie.tarif_journalier), "description": categorie.description,
    }
    if request.method == "POST":
        formulaire = {champ: request.form.get(champ, "") for champ in formulaire}
        ok, _ = executer(
            lambda: services().parc.modifier_categorie(
                categorie_id, formulaire["code"], formulaire["libelle"],
                formulaire["tarif_journalier"], formulaire["description"],
            ),
            "Catégorie mise à jour.",
        )
        if ok:
            return redirect(url_for("parc.categories"))
    return render_template("parc/categorie_form.html", categorie=categorie, formulaire=formulaire)


# --------------------------------------------------------------------------
#  Véhicules
# --------------------------------------------------------------------------
@parc_bp.route("/vehicules")
@role_requis(Role.RESPONSABLE)
def vehicules():
    etat_filtre = request.args.get("etat", "")
    categorie_filtre = request.args.get("categorie", "")
    tous = services().parc.lister_vehicules()
    filtres = [
        v for v in tous
        if (not etat_filtre or v.etat.value == etat_filtre)
        and (not categorie_filtre or str(v.categorie_id) == categorie_filtre)
    ]
    return render_template(
        "parc/vehicules.html", vehicules=filtres, total=len(tous), categories=services().parc.lister_categories(),
        etats=list(EtatVehicule), etat_filtre=etat_filtre, categorie_filtre=categorie_filtre,
    )


def _formulaire_vehicule_depuis_requete():
    return {champ: request.form.get(champ, "") for champ in
            ("immatriculation", "marque", "modele", "annee", "kilometrage_actuel", "categorie_id")}


@parc_bp.route("/vehicules/nouveau", methods=["GET", "POST"])
@role_requis(Role.RESPONSABLE)
def vehicule_nouveau():
    formulaire = {"immatriculation": "", "marque": "", "modele": "", "annee": "", "kilometrage_actuel": "", "categorie_id": ""}
    if request.method == "POST":
        formulaire = _formulaire_vehicule_depuis_requete()
        ok, _ = executer(
            lambda: services().parc.ajouter_vehicule(
                formulaire["immatriculation"], formulaire["marque"], formulaire["modele"],
                formulaire["annee"], formulaire["kilometrage_actuel"], formulaire["categorie_id"],
            ),
            "Véhicule ajouté au parc.",
        )
        if ok:
            return redirect(url_for("parc.vehicules"))
    return render_template("parc/vehicule_form.html", vehicule=None, formulaire=formulaire,
                           categories=services().parc.lister_categories())


@parc_bp.route("/vehicules/<int:vehicule_id>/modifier", methods=["GET", "POST"])
@role_requis(Role.RESPONSABLE)
def vehicule_modifier(vehicule_id: int):
    vehicule = services().parc.trouver_vehicule(vehicule_id)
    if vehicule is None:
        flash("Véhicule introuvable.", "error")
        return redirect(url_for("parc.vehicules"))
    formulaire = {
        "immatriculation": vehicule.immatriculation, "marque": vehicule.marque, "modele": vehicule.modele,
        "annee": str(vehicule.annee), "kilometrage_actuel": str(vehicule.kilometrage_actuel),
        "categorie_id": str(vehicule.categorie_id),
    }
    if request.method == "POST":
        formulaire = _formulaire_vehicule_depuis_requete()
        ok, _ = executer(
            lambda: services().parc.modifier_vehicule(
                vehicule_id, formulaire["immatriculation"], formulaire["marque"], formulaire["modele"],
                formulaire["annee"], formulaire["kilometrage_actuel"], formulaire["categorie_id"],
            ),
            "Véhicule mis à jour.",
        )
        if ok:
            return redirect(url_for("parc.vehicules"))
    return render_template("parc/vehicule_form.html", vehicule=vehicule, formulaire=formulaire,
                           categories=services().parc.lister_categories())


@parc_bp.route("/vehicules/<int:vehicule_id>/retirer", methods=["POST"])
@role_requis(Role.RESPONSABLE)
def vehicule_retirer(vehicule_id: int):
    ok, message = executer(lambda: services().parc.retirer_vehicule(vehicule_id))
    if ok:
        flash(message, "success")
    return redirect(url_for("parc.vehicules"))


# --------------------------------------------------------------------------
#  Options de location
# --------------------------------------------------------------------------
@parc_bp.route("/options", methods=["GET", "POST"])
@role_requis(Role.RESPONSABLE)
def options():
    option_modifiee = None
    formulaire = {"option_id": "", "code": "", "libelle": "", "tarif_journalier": ""}
    if request.method == "POST":
        formulaire = {champ: request.form.get(champ, "") for champ in formulaire}
        identifiant = int(formulaire["option_id"]) if formulaire["option_id"].isdigit() else None
        ok, _ = executer(
            lambda: services().parc.enregistrer_option(
                identifiant, formulaire["code"], formulaire["libelle"], formulaire["tarif_journalier"]
            ),
            "Option enregistrée.",
        )
        if ok:
            return redirect(url_for("parc.options"))
    else:
        modif = request.args.get("modifier", "")
        if modif.isdigit():
            option_modifiee = next((o for o in services().parc.lister_options() if o.id == int(modif)), None)
            if option_modifiee is not None:
                formulaire = {
                    "option_id": str(option_modifiee.id), "code": option_modifiee.code,
                    "libelle": option_modifiee.libelle, "tarif_journalier": str(option_modifiee.tarif_journalier),
                }
    return render_template("parc/options.html", options=services().parc.lister_options(),
                           formulaire=formulaire, option_modifiee=option_modifiee)


# --------------------------------------------------------------------------
#  Maintenance
# --------------------------------------------------------------------------
@parc_bp.route("/maintenances", methods=["GET"])
@role_requis(Role.RESPONSABLE)
def maintenances():
    return render_template(
        "parc/maintenances.html", maintenances=services().parc.lister_maintenances(),
        vehicules=services().parc.lister_vehicules(),
    )


@parc_bp.route("/maintenances/nouvelle", methods=["POST"])
@role_requis(Role.RESPONSABLE)
def maintenance_nouvelle():
    utilisateur = g.utilisateur
    ok, _ = executer(
        lambda: services().parc.programmer_maintenance(
            request.form.get("vehicule_id", ""), request.form.get("type", ""),
            request.form.get("date_debut", ""), request.form.get("date_fin_prevue", ""),
            request.form.get("description", ""), request.form.get("cout") or None,
            responsable_id=utilisateur.id if utilisateur else None,
        ),
        "Maintenance programmée.",
    )
    if not ok:
        flash("La maintenance n'a pas été enregistrée : corrigez les champs signalés.", "info")
    return redirect(url_for("parc.maintenances"))


@parc_bp.route("/maintenances/<int:maintenance_id>/cloturer", methods=["POST"])
@role_requis(Role.RESPONSABLE)
def maintenance_cloturer(maintenance_id: int):
    executer(
        lambda: services().parc.cloturer_maintenance(
            maintenance_id, request.form.get("date_fin_reelle") or None, request.form.get("cout") or None
        ),
        "Maintenance clôturée : le véhicule redevient disponible.",
    )
    return redirect(url_for("parc.maintenances"))
