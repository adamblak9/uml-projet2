"""Tests du jeu de données de démonstration et de la fabrique Flask."""
from __future__ import annotations

import unittest
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select

from locvoitures.domain.enums import EtatVehicule, StatutFacture, StatutReservation
from locvoitures.infrastructure import orm
from locvoitures.infrastructure.assemblage import construire_services
from locvoitures.infrastructure.seed import MOT_DE_PASSE_DEMO
from locvoitures.presentation import creer_application


class TestDonneesDemo(unittest.TestCase):
    def setUp(self):
        self.app = creer_application({
            "TESTING": True, "DATABASE_URL": "sqlite+pysqlite:///:memory:", "AUTO_SEED": True,
        })
        self.fabrique = self.app.extensions["fabrique_sessions"]

    def tearDown(self):
        self.app.extensions["moteur"].dispose()

    def test_comptes_et_mots_de_passe(self):
        with self.fabrique() as session:
            services = construire_services(session)
            for email, role in (
                ("client@demo.ma", "Client"), ("client2@demo.ma", "Client"), ("client3@demo.ma", "Client"),
                ("employe@demo.ma", "Employé"), ("responsable@demo.ma", "Responsable"),
            ):
                utilisateur = services.auth.connecter(email, MOT_DE_PASSE_DEMO)
                self.assertEqual(utilisateur.role.label, role, email)
            with self.assertRaises(Exception):
                services.auth.connecter("client@demo.ma", "mauvais")

    def test_parc_reservations_contrats_factures(self):
        with self.fabrique() as session:
            s = construire_services(session)
            vehicules = {v.immatriculation: v for v in s.parc.lister_vehicules()}
            self.assertEqual(len(vehicules), 8)
            self.assertEqual(vehicules["45678-D-6"].etat, EtatVehicule.EN_LOCATION)
            self.assertEqual(vehicules["56789-E-6"].etat, EtatVehicule.RESERVE)
            self.assertEqual(vehicules["78901-G-6"].etat, EtatVehicule.EN_MAINTENANCE)
            self.assertEqual(
                sorted(i for i, v in vehicules.items() if v.etat == EtatVehicule.DISPONIBLE),
                ["12345-A-6", "23456-B-6", "34567-C-6", "89012-H-6", "67890-F-6"],
            )

            reservations = s.reservations.lister_toutes()
            self.assertEqual(len(reservations), 5)
            self.assertEqual(sum(r.statut == StatutReservation.EN_ATTENTE for r in reservations), 1)
            self.assertEqual(sum(r.statut == StatutReservation.CONFIRMEE for r in reservations), 1)
            self.assertEqual(sum(r.statut == StatutReservation.HONOREE for r in reservations), 3)
            attente = next(r for r in reservations if r.statut == StatutReservation.EN_ATTENTE)
            self.assertEqual(attente.client.email, "client2@demo.ma")
            self.assertEqual(attente.vehicule.immatriculation, "23456-B-6")
            self.assertEqual([l.option.code for l in attente.lignes], ["OPT-GPS"])
            self.assertEqual(attente.montant_previsionnel, Decimal("990.00"))  # 3 j × (300 + 30)

            contrats = s.contrats.lister_tous()
            self.assertEqual(len(contrats), 3)
            self.assertEqual(sum(c.statut.value == "ACTIF" for c in contrats), 1)

            factures = s.facturation.lister_toutes()
            self.assertEqual(len(factures), 2)
            reglee = next(f for f in factures if f.statut == StatutFacture.REGLEE)
            self.assertEqual(reglee.montant_total, Decimal("1500.00"))
            self.assertEqual([(p.montant, p.mode.value) for p in reglee.paiements],
                             [(Decimal("1000.00"), "CARTE"), (Decimal("500.00"), "ESPECES")])
            impayee = next(f for f in factures if f.statut == StatutFacture.PARTIELLEMENT_REGLEE)
            self.assertEqual(impayee.montant_total, Decimal("1400.00"))
            self.assertEqual(impayee.solde_restant, Decimal("700.00"))

            stats = s.statistiques.indicateurs()
            self.assertEqual(stats["nb_clients"], 3)
            self.assertEqual(stats["nb_vehicules"], 8)
            self.assertEqual(stats["contrats_actifs"], 1)
            self.assertEqual(stats["ca_encaisse"], Decimal("2200.00"))
            self.assertEqual(stats["impayes"], Decimal("700.00"))
            self.assertEqual(stats["taux_utilisation"], 12)
            self.assertEqual(len(stats["factures_impayees"]), 1)

    def test_permis_nadia_expire_et_ahmed_valide(self):
        with self.fabrique() as session:
            s = construire_services(session)
            ahmed = s.auth.connecter("client@demo.ma", MOT_DE_PASSE_DEMO)
            nadia = s.auth.connecter("client3@demo.ma", MOT_DE_PASSE_DEMO)
            self.assertGreater(ahmed.permis.date_expiration, date.today())
            self.assertLessEqual(nadia.permis.date_expiration, date.today())

    def test_aucun_doublon_au_redemarrage(self):
        # La fabrique ne réinsère pas les données si la base contient déjà des utilisateurs.
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as dossier:
            chemin = str(Path(dossier) / "locvoitures.db")
            config = {"TESTING": True, "BASE_DE_DONNEES": chemin, "AUTO_SEED": True}
            premier = creer_application(config)
            premier.extensions["moteur"].dispose()
            second = creer_application(config)
            with second.extensions["fabrique_sessions"]() as session:
                self.assertEqual(session.scalar(select(func.count()).select_from(orm.UtilisateurORM)), 5)
                self.assertEqual(session.scalar(select(func.count()).select_from(orm.VehiculeORM)), 8)
            second.extensions["moteur"].dispose()


if __name__ == "__main__":
    unittest.main()
