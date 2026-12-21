"""Composition root : assemble les services applicatifs et leurs implémentations."""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from ..application.ports import IPasserellePaiement
from ..application.service_authentification import ServiceAuthentification
from ..application.service_contrats import ServiceContrats
from ..application.service_facturation import ServiceFacturation
from ..application.service_parc import ServiceParc
from ..application.service_reservations import ServiceReservations
from ..application.service_statistiques import ServiceStatistiques
from .paiement import AdaptateurPasserelleBancaire
from .repositories import (
    DepotContratsSQLAlchemy,
    DepotFacturesSQLAlchemy,
    DepotParcSQLAlchemy,
    DepotReservationsSQLAlchemy,
    DepotUtilisateursSQLAlchemy,
)


@dataclass
class Services:
    auth: ServiceAuthentification
    parc: ServiceParc
    reservations: ServiceReservations
    contrats: ServiceContrats
    facturation: ServiceFacturation
    statistiques: ServiceStatistiques


def construire_services(session: Session, passerelle: IPasserellePaiement | None = None) -> Services:
    utilisateurs = DepotUtilisateursSQLAlchemy(session)
    parc = DepotParcSQLAlchemy(session)
    reservations = DepotReservationsSQLAlchemy(session)
    contrats = DepotContratsSQLAlchemy(session)
    factures = DepotFacturesSQLAlchemy(session)
    return Services(
        auth=ServiceAuthentification(utilisateurs),
        parc=ServiceParc(parc, reservations),
        reservations=ServiceReservations(reservations, parc, contrats, utilisateurs),
        contrats=ServiceContrats(contrats, reservations, parc, factures),
        facturation=ServiceFacturation(factures, passerelle or AdaptateurPasserelleBancaire()),
        statistiques=ServiceStatistiques(utilisateurs, parc, reservations, contrats, factures),
    )
