"""Cas d'utilisation du parc automobile (responsable) : catégories, véhicules, options, maintenance."""
from __future__ import annotations

from datetime import date, timedelta

from ..domain.entities import Categorie, Maintenance, OptionLocation, Vehicule
from ..domain.enums import EtatVehicule, StatutReservation, TypeMaintenance
from ..domain.exceptions import ErreurMetier, Indisponibilite
from ..domain.regles import arrondir
from .ports import DepotParc, DepotReservations
from .validation import immatriculation_valide, parser_date, parser_entier, texte_obligatoire


class ServiceParc:
    def __init__(self, parc: DepotParc, reservations: DepotReservations):
        self.parc = parc
        self.reservations = reservations

    # ------------------------------------------------------------------ catégories
    def lister_categories(self) -> list[Categorie]:
        return self.parc.lister_categories()

    def trouver_categorie(self, categorie_id: int) -> Categorie | None:
        return self.parc.trouver_categorie(categorie_id)

    def creer_categorie(self, code: str, libelle: str, tarif_journalier, description: str = "") -> Categorie:
        return self._enregistrer_categorie(None, code, libelle, tarif_journalier, description)

    def modifier_categorie(self, categorie_id: int, code: str, libelle: str, tarif_journalier, description: str = "") -> Categorie:
        return self._enregistrer_categorie(categorie_id, code, libelle, tarif_journalier, description)

    def _enregistrer_categorie(self, categorie_id, code, libelle, tarif_journalier, description) -> Categorie:
        code = texte_obligatoire(code, "code catégorie", 20).upper().replace(" ", "-")
        libelle = texte_obligatoire(libelle, "libellé", 80)
        tarif = arrondir(tarif_journalier)
        if tarif <= 0:
            raise ErreurMetier("Le tarif journalier doit être strictement positif.")
        existante = self.parc.trouver_categorie_par_code(code)
        if existante is not None and existante.id != categorie_id:
            raise ErreurMetier(f"Une catégorie possède déjà le code « {code} » (RG01 par analogie : code unique).")
        categorie = Categorie(
            id=categorie_id, code=code, libelle=libelle, tarif_journalier=tarif,
            description=(description or "").strip(),
        )
        return self.parc.enregistrer_categorie(categorie)

    # ------------------------------------------------------------------ véhicules
    def lister_vehicules(self) -> list[Vehicule]:
        return self.parc.lister_vehicules()

    def trouver_vehicule(self, vehicule_id: int) -> Vehicule | None:
        return self.parc.trouver_vehicule(vehicule_id)

    def ajouter_vehicule(self, immatriculation, marque, modele, annee, kilometrage_actuel, categorie_id) -> Vehicule:
        vehicule = self._construire_vehicule(None, immatriculation, marque, modele, annee, kilometrage_actuel, categorie_id)
        vehicule.etat = EtatVehicule.DISPONIBLE
        return self.parc.enregistrer_vehicule(vehicule)

    def modifier_vehicule(self, vehicule_id: int, immatriculation, marque, modele, annee, kilometrage_actuel, categorie_id) -> Vehicule:
        existant = self.parc.trouver_vehicule(vehicule_id)
        if existant is None:
            raise ErreurMetier("Véhicule introuvable.")
        vehicule = self._construire_vehicule(vehicule_id, immatriculation, marque, modele, annee, kilometrage_actuel, categorie_id)
        vehicule.etat = existant.etat
        return self.parc.enregistrer_vehicule(vehicule)

    def _construire_vehicule(self, vehicule_id, immatriculation, marque, modele, annee, kilometrage_actuel, categorie_id) -> Vehicule:
        immat = immatriculation_valide(immatriculation)
        marque = texte_obligatoire(marque, "marque", 60)
        modele = texte_obligatoire(modele, "modèle", 60)
        annee = parser_entier(annee, "année", 1980, date.today().year + 1)
        km = parser_entier(kilometrage_actuel, "kilométrage", 0)
        try:
            categorie_id = int(categorie_id)
        except (TypeError, ValueError):
            raise ErreurMetier("La catégorie est obligatoire.")
        if self.parc.trouver_categorie(categorie_id) is None:
            raise ErreurMetier("Catégorie introuvable.")
        existant = self.parc.trouver_vehicule_par_immatriculation(immat)
        if existant is not None and existant.id != vehicule_id:
            raise ErreurMetier(f"L'immatriculation « {immat} » est déjà utilisée : elle doit être unique (RG01).")
        return Vehicule(
            id=vehicule_id, immatriculation=immat, marque=marque, modele=modele, annee=annee,
            kilometrage_actuel=km, categorie_id=categorie_id,
        )

    def retirer_vehicule(self, vehicule_id: int) -> str:
        vehicule = self.parc.trouver_vehicule(vehicule_id)
        if vehicule is None:
            raise ErreurMetier("Véhicule introuvable.")
        if vehicule.etat == EtatVehicule.EN_LOCATION:
            raise ErreurMetier("Impossible de retirer un véhicule en location : clôturez d'abord le contrat actif.")
        if self.parc.vehicule_utilise(vehicule_id):
            if vehicule.etat != EtatVehicule.HORS_SERVICE:
                self.parc.changer_etat_vehicule(vehicule_id, EtatVehicule.HORS_SERVICE)
            return "Véhicule retiré du parc : état « Hors service » (historique conservé)."
        self.parc.supprimer_vehicule(vehicule_id)
        return "Véhicule supprimé du parc."

    # ------------------------------------------------------------------ options
    def lister_options(self) -> list[OptionLocation]:
        return self.parc.lister_options()

    def enregistrer_option(self, option_id, code, libelle, tarif_journalier) -> OptionLocation:
        code = texte_obligatoire(code, "code option", 20).upper().replace(" ", "-")
        libelle = texte_obligatoire(libelle, "libellé", 80)
        tarif = arrondir(tarif_journalier)
        if tarif <= 0:
            raise ErreurMetier("Le tarif journalier de l'option doit être strictement positif.")
        for existante in self.parc.lister_options():
            if existante.code == code and existante.id != option_id:
                raise ErreurMetier(f"Une option possède déjà le code « {code} ».")
        option = OptionLocation(id=option_id, code=code, libelle=libelle, tarif_journalier=tarif)
        return self.parc.enregistrer_option(option)

    # ------------------------------------------------------------------ maintenance
    def lister_maintenances(self) -> list[Maintenance]:
        return self.parc.lister_maintenances()

    def trouver_maintenance(self, maintenance_id: int) -> Maintenance | None:
        return self.parc.trouver_maintenance(maintenance_id)

    def programmer_maintenance(
        self, vehicule_id, type_maintenance, date_debut, date_fin_prevue,
        description: str, cout=None, responsable_id: int | None = None,
    ) -> Maintenance:
        vehicule = self.parc.trouver_vehicule(int(vehicule_id)) if str(vehicule_id).isdigit() else None
        if vehicule is None:
            raise ErreurMetier("Véhicule introuvable.")
        try:
            type_m = TypeMaintenance(str(type_maintenance))
        except ValueError:
            raise ErreurMetier("Type de maintenance invalide.")
        debut = parser_date(date_debut, "date de début de maintenance")
        fin_prevue = parser_date(date_fin_prevue, "date de fin prévue")
        if fin_prevue < debut:
            raise ErreurMetier("La date de fin prévue doit être supérieure ou égale à la date de début.")
        description = texte_obligatoire(description, "description", 500)
        cout_val = None
        if cout not in (None, ""):
            cout_val = arrondir(cout)
            if cout_val < 0:
                raise ErreurMetier("Le coût de maintenance ne peut pas être négatif.")
        if vehicule.etat == EtatVehicule.HORS_SERVICE:
            raise ErreurMetier("Impossible de programmer une maintenance sur un véhicule hors service.")
        if vehicule.etat == EtatVehicule.EN_LOCATION:
            raise Indisponibilite("Le véhicule est en location : programmez la maintenance après le retour (RG06).")
        for existante in self.parc.lister_maintenances():
            if existante.vehicule_id != vehicule.id:
                continue
            fin_existante = existante.date_fin_reelle or existante.date_fin_prevue
            if existante.date_debut <= fin_prevue and debut <= fin_existante:
                raise Indisponibilite("Une maintenance est déjà programmée sur cette période pour ce véhicule.")
        chevauchement = self.reservations.reservations_chevauchantes(
            vehicule.id, debut, fin_prevue + timedelta(days=1), StatutReservation.CONFIRMEE
        )
        if chevauchement:
            raise Indisponibilite(
                f"La maintenance chevauche la réservation confirmée {chevauchement[0].numero} : "
                "le véhicule ne peut pas être loué pendant la maintenance (RG06)."
            )
        maintenance = Maintenance(
            vehicule_id=vehicule.id, type=type_m, date_debut=debut, date_fin_prevue=fin_prevue,
            description=description, cout=cout_val, responsable_id=responsable_id,
        )
        maintenance = self.parc.ajouter_maintenance(maintenance)
        aujourd_hui = date.today()
        if debut <= aujourd_hui <= fin_prevue and vehicule.etat in (EtatVehicule.DISPONIBLE, EtatVehicule.RESERVE):
            self.parc.changer_etat_vehicule(vehicule.id, EtatVehicule.EN_MAINTENANCE)
        return maintenance

    def cloturer_maintenance(self, maintenance_id: int, date_fin_reelle=None, cout=None) -> Maintenance:
        maintenance = self.parc.trouver_maintenance(maintenance_id)
        if maintenance is None:
            raise ErreurMetier("Maintenance introuvable.")
        if maintenance.date_fin_reelle is not None:
            raise ErreurMetier("Cette maintenance est déjà clôturée.")
        fin_reelle = parser_date(date_fin_reelle, "date de fin réelle", obligatoire=False) or date.today()
        if fin_reelle < maintenance.date_debut:
            raise ErreurMetier("La date de fin réelle ne peut pas précéder la date de début.")
        cout_val = maintenance.cout
        if cout not in (None, ""):
            cout_val = arrondir(cout)
            if cout_val < 0:
                raise ErreurMetier("Le coût de maintenance ne peut pas être négatif.")
        maintenance.date_fin_reelle = fin_reelle
        maintenance.cout = cout_val
        maintenance = self.parc.enregistrer_maintenance(maintenance)
        vehicule = self.parc.trouver_vehicule(maintenance.vehicule_id)
        if vehicule is not None and vehicule.etat == EtatVehicule.EN_MAINTENANCE:
            autre_active = any(
                m.id != maintenance.id and m.vehicule_id == vehicule.id and m.en_cours()
                for m in self.parc.lister_maintenances()
            )
            if not autre_active:
                avenir = self.reservations.reservations_chevauchantes(
                    vehicule.id, date.today(), date(2100, 1, 1), StatutReservation.CONFIRMEE
                )
                etat = EtatVehicule.RESERVE if avenir else EtatVehicule.DISPONIBLE
                self.parc.changer_etat_vehicule(vehicule.id, etat)
        return maintenance
