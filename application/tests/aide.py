"""Outils partagés par les tests : base SQLite en mémoire et jeu de données minimal."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from locvoitures.application.securite import hacher_mot_de_passe
from locvoitures.domain.entities import Employe
from locvoitures.infrastructure.assemblage import Services, construire_services
from locvoitures.infrastructure.db import creer_fabrique_sessions, creer_moteur, initialiser_base
from locvoitures.infrastructure.repositories import DepotUtilisateursSQLAlchemy

MOT_DE_PASSE = "demo1234"


class Contexte:
    """Base en mémoire + services applicatifs pour un test."""

    def __init__(self) -> None:
        self.moteur = creer_moteur("sqlite+pysqlite:///:memory:")
        initialiser_base(self.moteur)
        self.fabrique = creer_fabrique_sessions(self.moteur)
        self.session: Session = self.fabrique()
        self.services: Services = construire_services(self.session)
        self._preparer_parc()

    # ------------------------------------------------------------------ jeu de base
    def _preparer_parc(self) -> None:
        s = self.services
        self.eco = s.parc.creer_categorie("CAT-ECO", "Économique", "300", "Citadines économiques")
        self.cit = s.parc.creer_categorie("CAT-CIT", "Citadine", "350")
        self.gps = s.parc.enregistrer_option(None, "OPT-GPS", "GPS intégré", "30")
        self.siege = s.parc.enregistrer_option(None, "OPT-SIEGE", "Siège enfant", "20")
        self.yaris = s.parc.ajouter_vehicule("12345-A-6", "Toyota", "Yaris", 2022, 45000, self.eco.id)
        self.clio = s.parc.ajouter_vehicule("34567-C-6", "Renault", "Clio", 2023, 31500, self.cit.id)
        self.employe = DepotUtilisateursSQLAlchemy(self.session).creer_employe(
            Employe(nom="Idrissi", prenom="Salima", email="employe@test.ma"),
            hacher_mot_de_passe(MOT_DE_PASSE),
        )
        self.session.flush()

    # ------------------------------------------------------------------ fabriques
    def client(self, nom: str, prenom: str, email: str, permis_valide: bool = True, avec_permis: bool = True):
        client = self.services.auth.inscrire_client(nom, prenom, email, MOT_DE_PASSE, confirmation=MOT_DE_PASSE)
        if avec_permis:
            if permis_valide:
                self.services.auth.enregistrer_permis(client, f"P-{email[:6].upper()}", date(2020, 1, 1), date(2035, 1, 1))
            else:
                self.services.auth.enregistrer_permis(client, f"P-{email[:6].upper()}", date(2010, 1, 1), date(2020, 1, 1))
            client = self.services.auth.utilisateurs.trouver_par_email(email)
        self.session.flush()
        return client

    def reserver(self, client_id: int, vehicule_id: int, debut: date, fin: date, options=None):
        return self.services.reservations.creer_reservation(client_id, vehicule_id, debut, fin, options)

    def reserver_confirme(self, client_id: int, vehicule_id: int, debut: date, fin: date, options=None):
        reservation = self.reserver(client_id, vehicule_id, debut, fin, options)
        return self.services.reservations.confirmer_reservation(reservation.id, self.employe.id)

    def contrat_actif(self, client_id: int, vehicule_id: int, debut: date, fin: date, options=None, km=None, carburant="PLEIN", caution="3000"):
        reservation = self.reserver_confirme(client_id, vehicule_id, debut, fin, options)
        vehicule = self.services.parc.trouver_vehicule(vehicule_id)
        return self.services.contrats.etablir_contrat(
            reservation.id, self.employe.id,
            kilometrage_initial=km if km is not None else vehicule.kilometrage_actuel,
            niveau_carburant_initial=carburant, montant_caution=caution, caution_versee=True,
        )

    def fermer(self) -> None:
        self.session.close()
        self.moteur.dispose()


def decimal(valeur: Any) -> Decimal:
    return Decimal(str(valeur)).quantize(Decimal("0.01"))
