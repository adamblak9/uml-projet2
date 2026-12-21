"""Cas d'utilisation des réservations : disponibilités, création, confirmation, refus, annulation."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal

from ..domain.entities import Client, LigneOption, Reservation, Vehicule
from ..domain.enums import EtatVehicule, StatutReservation
from ..domain.exceptions import AutorisationRefusee, ErreurMetier, Indisponibilite
from ..domain.regles import (
    calculer_montant_previsionnel,
    maintenance_chevauche,
    nombre_jours,
    periodes_chevauchent,
    verifier_dates,
)
from .ports import DepotContrats, DepotParc, DepotReservations, DepotUtilisateurs
from .validation import parser_entier


class ServiceReservations:
    def __init__(
        self,
        reservations: DepotReservations,
        parc: DepotParc,
        contrats: DepotContrats,
        utilisateurs: DepotUtilisateurs,
    ):
        self.reservations = reservations
        self.parc = parc
        self.contrats = contrats
        self.utilisateurs = utilisateurs

    # ------------------------------------------------------------------ lectures
    def lister_toutes(self) -> list[Reservation]:
        return self.reservations.lister_toutes()

    def lister_pour_client(self, client_id: int) -> list[Reservation]:
        return self.reservations.lister_par_client(client_id)

    def trouver(self, reservation_id: int) -> Reservation | None:
        return self.reservations.trouver(reservation_id)

    # ------------------------------------------------------------------ disponibilité
    def _maintenance_chevauchante(self, vehicule_id: int, debut: date, fin: date):
        for maintenance in self.parc.lister_maintenances():
            if maintenance.vehicule_id != vehicule_id:
                continue
            fin_effective = maintenance.date_fin_reelle or maintenance.date_fin_prevue
            if maintenance_chevauche(maintenance.date_debut, fin_effective, debut, fin):
                return maintenance
        return None

    def _verifier_disponibilite(self, vehicule: Vehicule, debut: date, fin: date,
                                verifier_reservations: bool, exclure_reservation_id: int | None = None) -> None:
        if vehicule.etat == EtatVehicule.HORS_SERVICE:
            raise Indisponibilite(f"Le véhicule {vehicule.immatriculation} est hors service.")
        if self._maintenance_chevauchante(vehicule.id, debut, fin) is not None:
            raise Indisponibilite(
                f"Le véhicule {vehicule.immatriculation} est en maintenance sur cette période (RG06)."
            )
        if verifier_reservations:
            chevauchement = self.reservations.reservations_chevauchantes(
                vehicule.id, debut, fin, StatutReservation.CONFIRMEE, exclure_id=exclure_reservation_id
            )
            if chevauchement:
                raise Indisponibilite(
                    f"Le véhicule {vehicule.immatriculation} possède déjà une réservation confirmée "
                    f"({chevauchement[0].numero}) sur cette période (RG04)."
                )
            contrat = self.contrats.contrat_actif_par_vehicule(vehicule.id)
            if contrat is not None and periodes_chevauchent(contrat.date_debut, contrat.date_fin_prevue, debut, fin):
                raise Indisponibilite(
                    f"Le véhicule {vehicule.immatriculation} fait l'objet du contrat actif {contrat.numero} "
                    "sur cette période (RG15)."
                )

    def est_disponible(self, vehicule: Vehicule, debut: date, fin: date, exclure_reservation_id: int | None = None) -> bool:
        try:
            verifier_dates(debut, fin)
            self._verifier_disponibilite(vehicule, debut, fin, True, exclure_reservation_id)
            return True
        except ErreurMetier:
            return False

    def vehicules_disponibles(self, date_debut, date_fin, categorie_id: int | None = None) -> list[Vehicule]:
        verifier_dates(date_debut, date_fin)
        resultat = []
        for vehicule in self.parc.lister_vehicules():
            if categorie_id is not None and vehicule.categorie_id != categorie_id:
                continue
            if self.est_disponible(vehicule, date_debut, date_fin):
                resultat.append(vehicule)
        return resultat

    # ------------------------------------------------------------------ création
    def calculer_montant(self, vehicule: Vehicule, date_debut: date, date_fin: date, options: dict | None = None) -> tuple[Decimal, list[LigneOption]]:
        verifier_dates(date_debut, date_fin)
        jours = nombre_jours(date_debut, date_fin)
        lignes: list[LigneOption] = []
        for cle, quantite_brute in (options or {}).items():
            if quantite_brute in (None, "", 0, "0"):
                continue
            try:
                option_id = int(cle)
            except (TypeError, ValueError):
                raise ErreurMetier("Option de location invalide.")
            quantite = parser_entier(quantite_brute, "quantité d'option", 1, 20)
            option = self.parc.trouver_option(option_id)
            if option is None:
                raise ErreurMetier("Option de location introuvable.")
            lignes.append(LigneOption(
                option_id=option.id, quantite=quantite,
                tarif_journalier_applique=option.tarif_journalier, option=option,
            ))
        lignes.sort(key=lambda ligne: ligne.option_id)
        total = calculer_montant_previsionnel(
            vehicule.categorie.tarif_journalier, jours,
            [(ligne.tarif_journalier_applique, ligne.quantite) for ligne in lignes],
        )
        return total, lignes

    def creer_reservation(
        self, client_id: int, vehicule_id: int, date_debut: date, date_fin: date,
        options: dict | None = None,
    ) -> Reservation:
        client = self.utilisateurs.trouver_par_id(client_id)
        if not isinstance(client, Client):
            raise ErreurMetier("Le client sélectionné est introuvable.")
        vehicule = self.parc.trouver_vehicule(vehicule_id)
        if vehicule is None:
            raise ErreurMetier("Véhicule introuvable.")
        verifier_dates(date_debut, date_fin)
        # H2 : une demande en attente ne bloque pas le créneau ; on vérifie l'état et la maintenance.
        self._verifier_disponibilite(vehicule, date_debut, date_fin, verifier_reservations=False)
        montant, lignes = self.calculer_montant(vehicule, date_debut, date_fin, options)
        reservation = Reservation(
            client_id=client.id, vehicule_id=vehicule.id, date_debut=date_debut, date_fin=date_fin,
            statut=StatutReservation.EN_ATTENTE, montant_previsionnel=montant,
            date_creation=datetime.now(), lignes=lignes,
        )
        return self.reservations.ajouter(reservation)

    # ------------------------------------------------------------------ décisions
    def confirmer_reservation(self, reservation_id: int, employe_id: int | None = None) -> Reservation:
        reservation = self.reservations.trouver(reservation_id)
        if reservation is None:
            raise ErreurMetier("Réservation introuvable.")
        if reservation.statut != StatutReservation.EN_ATTENTE:
            raise ErreurMetier("Seule une réservation en attente peut être confirmée.")
        vehicule = self.parc.trouver_vehicule(reservation.vehicule_id)
        if vehicule is None:
            raise ErreurMetier("Véhicule introuvable.")
        self._verifier_disponibilite(vehicule, reservation.date_debut, reservation.date_fin,
                                     verifier_reservations=True, exclure_reservation_id=reservation.id)
        reservation.statut = StatutReservation.CONFIRMEE
        reservation.motif_refus = None
        self.reservations.enregistrer(reservation)
        if vehicule.etat == EtatVehicule.DISPONIBLE:
            self.parc.changer_etat_vehicule(vehicule.id, EtatVehicule.RESERVE)
        return reservation

    def refuser_reservation(self, reservation_id: int, motif: str = "", employe_id: int | None = None) -> Reservation:
        reservation = self.reservations.trouver(reservation_id)
        if reservation is None:
            raise ErreurMetier("Réservation introuvable.")
        if reservation.statut != StatutReservation.EN_ATTENTE:
            raise ErreurMetier("Seule une réservation en attente peut être refusée.")
        motif = (motif or "").strip()[:500] or "Demande refusée par l'agence."
        reservation.statut = StatutReservation.REFUSEE
        reservation.motif_refus = motif
        self.reservations.enregistrer(reservation)
        return reservation

    def annuler_reservation(self, reservation_id: int, client_id: int | None = None) -> Reservation:
        reservation = self.reservations.trouver(reservation_id)
        if reservation is None:
            raise ErreurMetier("Réservation introuvable.")
        if client_id is not None and reservation.client_id != client_id:
            raise AutorisationRefusee("Vous ne pouvez annuler que vos propres réservations.")
        if reservation.statut not in (StatutReservation.EN_ATTENTE, StatutReservation.CONFIRMEE):
            raise ErreurMetier("Seule une réservation en attente ou confirmée peut être annulée.")
        if self.contrats.trouver_par_reservation(reservation.id) is not None:
            raise ErreurMetier("Un contrat existe déjà pour cette réservation : elle ne peut plus être annulée (RG07, RG14).")
        reservation.statut = StatutReservation.ANNULEE
        self.reservations.enregistrer(reservation)
        vehicule = self.parc.trouver_vehicule(reservation.vehicule_id)
        if vehicule is not None and vehicule.etat == EtatVehicule.RESERVE:
            autres = self.reservations.reservations_chevauchantes(
                vehicule.id, date(1900, 1, 1), date(2100, 1, 1),
                StatutReservation.CONFIRMEE, exclure_id=reservation.id,
            )
            if not autres and self.contrats.contrat_actif_par_vehicule(vehicule.id) is None:
                self.parc.changer_etat_vehicule(vehicule.id, EtatVehicule.DISPONIBLE)
        return reservation
