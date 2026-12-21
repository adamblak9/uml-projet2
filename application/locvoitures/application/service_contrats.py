"""Cas d'utilisation des contrats : établissement, versement de caution, retour et facturation."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from ..domain.entities import Contrat, Facture, Maintenance, Retour
from ..domain.enums import (
    EtatVehicule,
    NiveauCarburant,
    StatutContrat,
    StatutFacture,
    StatutReservation,
    TypeMaintenance,
)
from ..domain.exceptions import ErreurMetier, Indisponibilite
from ..domain.regles import (
    arrondir,
    calculer_frais_carburant,
    calculer_frais_retard,
    calculer_total_facture,
    verifier_permis,
)
from .ports import DepotContrats, DepotFactures, DepotParc, DepotReservations
from .validation import parser_entier, texte_obligatoire

CONDITIONS_PAR_DEFAUT = (
    "Le locataire s'engage à restituer le véhicule à la date prévue, dans l'état constaté au départ, "
    "avec le même niveau de carburant. La caution est restituée après vérification du véhicule."
)


class ServiceContrats:
    def __init__(self, contrats: DepotContrats, reservations: DepotReservations,
                 parc: DepotParc, factures: DepotFactures):
        self.contrats = contrats
        self.reservations = reservations
        self.parc = parc
        self.factures = factures

    # ------------------------------------------------------------------ lectures
    def lister_tous(self) -> list[Contrat]:
        return self.contrats.lister_tous()

    def lister_pour_client(self, client_id: int) -> list[Contrat]:
        return self.contrats.lister_par_client(client_id)

    def trouver(self, contrat_id: int) -> Contrat | None:
        return self.contrats.trouver(contrat_id)

    def trouver_par_reservation(self, reservation_id: int) -> Contrat | None:
        return self.contrats.trouver_par_reservation(reservation_id)

    # ------------------------------------------------------------------ établissement
    def etablir_contrat(
        self, reservation_id: int, employe_id: int | None, kilometrage_initial,
        niveau_carburant_initial, montant_caution, caution_versee: bool,
        conditions_location: str = "",
    ) -> Contrat:
        reservation = self.reservations.trouver(reservation_id)
        if reservation is None:
            raise ErreurMetier("Réservation introuvable.")
        if reservation.statut == StatutReservation.ANNULEE:
            raise ErreurMetier("Impossible d'établir un contrat pour une réservation annulée (RG14).")
        if reservation.statut != StatutReservation.CONFIRMEE:
            raise ErreurMetier("Un contrat découle toujours d'une réservation confirmée (RG07).")
        if self.contrats.trouver_par_reservation(reservation.id) is not None:
            raise ErreurMetier("Cette réservation a déjà donné lieu à un contrat : au plus un contrat par réservation (RG07).")

        client = reservation.client
        if client is None:
            raise ErreurMetier("Client introuvable pour cette réservation.")
        verifier_permis(client.permis, date.today())  # RG09

        vehicule = self.parc.trouver_vehicule(reservation.vehicule_id)
        if vehicule is None:
            raise ErreurMetier("Véhicule introuvable pour cette réservation.")
        if vehicule.etat in (EtatVehicule.HORS_SERVICE, EtatVehicule.EN_MAINTENANCE):
            raise Indisponibilite(
                f"Le véhicule {vehicule.immatriculation} est indisponible ({vehicule.etat.label}) : "
                "un véhicule en maintenance ne peut pas être loué (RG06)."
            )
        contrat_actif = self.contrats.contrat_actif_par_vehicule(vehicule.id)
        if contrat_actif is not None:
            raise Indisponibilite(
                f"Le véhicule {vehicule.immatriculation} a déjà un contrat actif ({contrat_actif.numero}) : "
                "pas deux contrats actifs simultanément (RG15)."
            )

        km_initial = parser_entier(kilometrage_initial, "kilométrage initial", 0)
        if km_initial < vehicule.kilometrage_actuel:
            raise ErreurMetier(
                f"Le kilométrage initial ({km_initial} km) ne peut pas être inférieur au kilométrage actuel du véhicule "
                f"({vehicule.kilometrage_actuel} km)."
            )
        try:
            carburant = NiveauCarburant(str(niveau_carburant_initial))
        except ValueError:
            raise ErreurMetier("Niveau de carburant initial invalide.")
        caution = arrondir(montant_caution if montant_caution not in (None, "") else "0")
        if caution < 0:
            raise ErreurMetier("Le montant de la caution ne peut pas être négatif.")
        conditions = (conditions_location or "").strip() or CONDITIONS_PAR_DEFAUT

        maintenant = datetime.now()
        statut = StatutContrat.ACTIF if caution_versee else StatutContrat.EN_PREPARATION
        contrat = Contrat(
            reservation_id=reservation.id, client_id=reservation.client_id, vehicule_id=vehicule.id,
            employe_id=employe_id, date_etablissement=maintenant, date_debut=reservation.date_debut,
            date_fin_prevue=reservation.date_fin, kilometrage_initial=km_initial,
            niveau_carburant_initial=carburant, montant_caution=caution, caution_versee=bool(caution_versee),
            conditions_location=conditions, statut=statut,
        )
        contrat = self.contrats.ajouter(contrat)
        if statut == StatutContrat.ACTIF:
            self._demarrer_location(contrat, reservation.id, vehicule.id)
        return self.contrats.trouver(contrat.id)

    def _demarrer_location(self, contrat: Contrat, reservation_id: int, vehicule_id: int) -> None:
        reservation = self.reservations.trouver(reservation_id)
        if reservation is not None:
            reservation.statut = StatutReservation.HONOREE
            self.reservations.enregistrer(reservation)
        self.parc.changer_etat_vehicule(vehicule_id, EtatVehicule.EN_LOCATION)

    def verser_caution(self, contrat_id: int, employe_id: int | None = None) -> Contrat:
        contrat = self.contrats.trouver(contrat_id)
        if contrat is None:
            raise ErreurMetier("Contrat introuvable.")
        if contrat.statut == StatutContrat.ACTIF:
            raise ErreurMetier("La caution a déjà été versée : le contrat est actif.")
        if contrat.statut != StatutContrat.EN_PREPARATION:
            raise ErreurMetier("Ce contrat ne peut plus être activé.")
        if contrat.client is None:
            raise ErreurMetier("Client introuvable pour ce contrat.")
        verifier_permis(contrat.client.permis, date.today())
        vehicule = self.parc.trouver_vehicule(contrat.vehicule_id)
        if vehicule is None:
            raise ErreurMetier("Véhicule introuvable.")
        if vehicule.etat in (EtatVehicule.HORS_SERVICE, EtatVehicule.EN_MAINTENANCE):
            raise Indisponibilite(f"Le véhicule {vehicule.immatriculation} est indisponible ({vehicule.etat.label}, RG06).")
        autre = self.contrats.contrat_actif_par_vehicule(vehicule.id, exclure_id=contrat.id)
        if autre is not None:
            raise Indisponibilite(f"Un autre contrat actif existe pour ce véhicule ({autre.numero}, RG15).")
        contrat.caution_versee = True
        contrat.statut = StatutContrat.ACTIF
        self.contrats.enregistrer(contrat)
        self._demarrer_location(contrat, contrat.reservation_id, vehicule.id)
        return self.contrats.trouver(contrat.id)

    # ------------------------------------------------------------------ retour
    def enregistrer_retour(
        self, contrat_id: int, date_effective, kilometrage_final, niveau_carburant_final,
        dommages_constates: bool = False, description_dommages: str = "",
        frais_dommages=0, immobiliser: bool = False, employe_id: int | None = None,
    ) -> Facture:
        contrat = self.contrats.trouver(contrat_id)
        if contrat is None:
            raise ErreurMetier("Contrat introuvable.")
        if contrat.statut != StatutContrat.ACTIF:
            raise ErreurMetier("Seul un contrat actif peut être clôturé par un retour.")
        if date_effective is None:
            raise ErreurMetier("La date effective de retour est obligatoire.")
        jour_retour = date_effective.date() if isinstance(date_effective, datetime) else date_effective
        if jour_retour < contrat.date_debut:
            raise ErreurMetier("La date effective de retour ne peut pas précéder le début du contrat.")
        km_final = parser_entier(kilometrage_final, "kilométrage final", 0)
        if km_final < contrat.kilometrage_initial:
            raise ErreurMetier(
                f"Le kilométrage final ({km_final} km) doit être supérieur ou égal au kilométrage initial "
                f"({contrat.kilometrage_initial} km) (RG10)."
            )
        try:
            carburant_final = NiveauCarburant(str(niveau_carburant_final))
        except ValueError:
            raise ErreurMetier("Niveau de carburant final invalide.")
        dommages = bool(dommages_constates)
        description = (description_dommages or "").strip()[:500]
        frais_dom = arrondir(frais_dommages if frais_dommages not in (None, "") else "0")
        if frais_dom < 0:
            raise ErreurMetier("Les frais de dommages ne peuvent pas être négatifs.")
        if dommages:
            if not description:
                raise ErreurMetier("Décrivez les dommages constatés.")
            if frais_dom <= 0:
                raise ErreurMetier("Indiquez le montant des frais de dommages (ou décochez « dommages constatés »).")
        else:
            description, frais_dom = "", arrondir("0")

        vehicule = self.parc.trouver_vehicule(contrat.vehicule_id)
        if vehicule is None or vehicule.categorie is None:
            raise ErreurMetier("Véhicule ou catégorie introuvable.")
        tarif = vehicule.categorie.tarif_journalier
        reservation = self.reservations.trouver(contrat.reservation_id)
        montant_location = reservation.montant_previsionnel if reservation is not None else arrondir("0")

        frais_retard = calculer_frais_retard(jour_retour, contrat.date_fin_prevue, tarif)  # RG13 / H6
        frais_carburant = calculer_frais_carburant(contrat.niveau_carburant_initial, carburant_final, tarif)  # H11
        montant_total = calculer_total_facture(montant_location, frais_retard, frais_dom, frais_carburant)

        date_effective_dt = datetime.combine(jour_retour, datetime.now().time().replace(microsecond=0))
        retour = Retour(
            contrat_id=contrat.id, date_effective=date_effective_dt, kilometrage_final=km_final,
            niveau_carburant_final=carburant_final, dommages_constates=dommages,
            description_dommages=description,
        )
        self.contrats.ajouter_retour(retour)
        facture = Facture(
            contrat_id=contrat.id, date_emission=date.today(), montant_location=arrondir(montant_location),
            frais_retard=frais_retard, frais_dommages=frais_dom, frais_carburant=frais_carburant,
            montant_total=montant_total, statut=StatutFacture.EMISE,
        )
        facture = self.factures.ajouter(facture)

        contrat.statut = StatutContrat.CLOTURE
        contrat.retour = retour
        self.contrats.enregistrer(contrat)

        vehicule.kilometrage_actuel = km_final
        if immobiliser:
            vehicule.etat = EtatVehicule.EN_MAINTENANCE
        else:
            vehicule.etat = EtatVehicule.DISPONIBLE
        self.parc.enregistrer_vehicule(vehicule)
        if immobiliser:
            aujourd_hui = date.today()
            self.parc.ajouter_maintenance(Maintenance(
                vehicule_id=vehicule.id, type=TypeMaintenance.CURATIVE, date_debut=aujourd_hui,
                date_fin_prevue=aujourd_hui + timedelta(days=3),
                description=f"Immobilisation suite au retour du contrat {contrat.numero}"
                            + (f" : {description}" if description else ""),
            ))
        return facture
