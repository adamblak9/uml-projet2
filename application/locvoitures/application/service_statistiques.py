"""Tableau de bord du responsable : indicateurs agrégés sur le parc et l'activité."""
from __future__ import annotations

from decimal import Decimal

from ..domain.enums import EtatVehicule, StatutContrat, StatutReservation
from .ports import DepotContrats, DepotFactures, DepotParc, DepotReservations, DepotUtilisateurs


class ServiceStatistiques:
    def __init__(self, utilisateurs: DepotUtilisateurs, parc: DepotParc,
                 reservations: DepotReservations, contrats: DepotContrats, factures: DepotFactures):
        self.utilisateurs = utilisateurs
        self.parc = parc
        self.reservations = reservations
        self.contrats = contrats
        self.factures = factures

    def indicateurs(self) -> dict:
        vehicules = self.parc.lister_vehicules()
        categories = self.parc.lister_categories()
        clients = self.utilisateurs.lister_clients()
        reservations = self.reservations.lister_toutes()
        contrats = self.contrats.lister_tous()
        factures = self.factures.lister_toutes()

        par_etat = {etat: 0 for etat in EtatVehicule}
        for vehicule in vehicules:
            par_etat[EtatVehicule(vehicule.etat)] += 1
        total_vehicules = len(vehicules) or 1

        par_statut = {statut: 0 for statut in StatutReservation}
        for reservation in reservations:
            par_statut[StatutReservation(reservation.statut)] += 1
        total_reservations = len(reservations) or 1

        ca_encaisse = sum((p.montant for f in factures for p in f.paiements), Decimal("0.00"))
        impayes = sum((f.solde_restant for f in factures), Decimal("0.00"))
        contrats_actifs = [c for c in contrats if c.statut == StatutContrat.ACTIF]
        en_service = len(vehicules) - par_etat[EtatVehicule.HORS_SERVICE]
        taux_utilisation = round(100 * par_etat[EtatVehicule.EN_LOCATION] / en_service) if en_service else 0

        return {
            "nb_clients": len(clients),
            "nb_vehicules": len(vehicules),
            "nb_categories": len(categories),
            "nb_reservations": len(reservations),
            "nb_contrats": len(contrats),
            "contrats_actifs": len(contrats_actifs),
            "ca_encaisse": ca_encaisse,
            "impayes": impayes,
            "taux_utilisation": taux_utilisation,
            "vehicules_par_etat": par_etat,
            "repartition_etats": [
                (etat, par_etat[etat], round(100 * par_etat[etat] / total_vehicules)) for etat in EtatVehicule
            ],
            "repartition_reservations": [
                (statut, par_statut[statut], round(100 * par_statut[statut] / total_reservations))
                for statut in StatutReservation
            ],
            "dernieres_reservations": reservations[:6],
            "derniers_contrats": contrats[:6],
            "factures_impayees": [f for f in factures if f.solde_restant > 0],
        }
