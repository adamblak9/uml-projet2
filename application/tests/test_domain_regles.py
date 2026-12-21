"""Tests unitaires du domaine (règles RG01–RG15, H3–H6, H11) et de la passerelle simulée."""
from __future__ import annotations

import unittest
from datetime import date, datetime
from decimal import Decimal

from locvoitures.application.securite import hacher_mot_de_passe, verifier_mot_de_passe
from locvoitures.domain.entities import Facture, Paiement, Permis, Vehicule
from locvoitures.domain.enums import EtatVehicule, ModePaiement, NiveauCarburant, StatutFacture
from locvoitures.domain.exceptions import DateInvalide, ErreurMetier, PermisInvalide
from locvoitures.domain.regles import (
    arrondir,
    calculer_frais_carburant,
    calculer_frais_retard,
    calculer_montant_previsionnel,
    calculer_total_facture,
    jours_retard,
    maintenance_chevauche,
    nombre_jours,
    periodes_chevauchent,
    permis_valide,
    statut_facture_apres_paiement,
    verifier_dates,
    verifier_permis,
)
from locvoitures.infrastructure.paiement import AdaptateurPasserelleBancaire


class TestReglesCalcul(unittest.TestCase):
    def test_arrondir_accepte_chaines_et_decimales(self):
        self.assertEqual(arrondir("1500"), Decimal("1500.00"))
        self.assertEqual(arrondir("12,5"), Decimal("12.50"))
        self.assertEqual(arrondir(Decimal("0.005")), Decimal("0.01"))
        for invalide in ("", None, "abc"):
            with self.assertRaises(ErreurMetier):
                arrondir(invalide)

    def test_rg05_date_fin_strictement_apres_debut(self):
        verifier_dates(date(2027, 1, 10), date(2027, 1, 11))
        for fin in (date(2027, 1, 10), date(2027, 1, 9)):
            with self.assertRaises(DateInvalide):
                verifier_dates(date(2027, 1, 10), fin)

    def test_h3_chevauchement_de_periodes(self):
        self.assertTrue(periodes_chevauchent(date(2027, 1, 10), date(2027, 1, 15), date(2027, 1, 14), date(2027, 1, 18)))
        self.assertFalse(periodes_chevauchent(date(2027, 1, 10), date(2027, 1, 15), date(2027, 1, 15), date(2027, 1, 18)))
        self.assertFalse(periodes_chevauchent(date(2027, 1, 15), date(2027, 1, 18), date(2027, 1, 10), date(2027, 1, 15)))

    def test_rg06_maintenance_inclusive_sur_la_fin(self):
        # Maintenance du 10 au 12 inclus ; location [debut, fin[
        self.assertTrue(maintenance_chevauche(date(2027, 1, 10), date(2027, 1, 12), date(2027, 1, 12), date(2027, 1, 15)))
        self.assertFalse(maintenance_chevauche(date(2027, 1, 10), date(2027, 1, 12), date(2027, 1, 13), date(2027, 1, 15)))
        self.assertFalse(maintenance_chevauche(date(2027, 1, 10), date(2027, 1, 12), date(2027, 1, 8), date(2027, 1, 10)))

    def test_h4_h5_nombre_de_jours_et_montant_previsionnel(self):
        jours = nombre_jours(date(2027, 1, 10), date(2027, 1, 15))
        self.assertEqual(jours, 5)
        self.assertEqual(calculer_montant_previsionnel("300", jours), Decimal("1500.00"))
        # 5 jours × 300 + GPS 30 × 1 × 5 + siège 20 × 2 × 5
        self.assertEqual(
            calculer_montant_previsionnel(Decimal("300"), jours, [(Decimal("30"), 1), (Decimal("20"), 2)]),
            Decimal("1850.00"),
        )

    def test_rg13_h6_frais_de_retard(self):
        self.assertEqual(jours_retard(date(2027, 1, 15), date(2027, 1, 15)), 0)
        self.assertEqual(jours_retard(date(2027, 1, 17), date(2027, 1, 15)), 2)
        self.assertEqual(jours_retard(datetime(2027, 1, 18, 10, 0), date(2027, 1, 15)), 3)
        self.assertEqual(calculer_frais_retard(date(2027, 1, 17), date(2027, 1, 15), "350"), Decimal("700.00"))
        self.assertEqual(calculer_frais_retard(date(2027, 1, 14), date(2027, 1, 15), "350"), Decimal("0.00"))

    def test_h11_frais_de_carburant(self):
        self.assertEqual(
            calculer_frais_carburant(NiveauCarburant.PLEIN, NiveauCarburant.DEMI, Decimal("300")),
            Decimal("150.00"),
        )
        self.assertEqual(
            calculer_frais_carburant(NiveauCarburant.PLEIN, NiveauCarburant.VIDE, Decimal("350")),
            Decimal("350.00"),
        )
        self.assertEqual(
            calculer_frais_carburant(NiveauCarburant.DEMI, NiveauCarburant.PLEIN, Decimal("300")),
            Decimal("0.00"),
        )
        self.assertEqual(
            calculer_frais_carburant(NiveauCarburant.QUART, NiveauCarburant.VIDE, Decimal("300")),
            Decimal("75.00"),
        )

    def test_total_facture(self):
        self.assertEqual(
            calculer_total_facture("1500", "700", "0", "150"),
            Decimal("2350.00"),
        )

    def test_rg12_statut_facture_apres_paiement(self):
        self.assertEqual(statut_facture_apres_paiement("1500", "0"), StatutFacture.EMISE)
        self.assertEqual(statut_facture_apres_paiement("1500", "1000"), StatutFacture.PARTIELLEMENT_REGLEE)
        self.assertEqual(statut_facture_apres_paiement("1500", "1500"), StatutFacture.REGLEE)


class TestReglesPermis(unittest.TestCase):
    def test_rg09_permis_valide_obligatoire(self):
        valide = Permis(numero="P-1", date_delivrance=date(2020, 1, 1), date_expiration=date(2030, 1, 1))
        self.assertTrue(permis_valide(valide, date(2029, 12, 31)))
        self.assertFalse(permis_valide(valide, date(2030, 1, 1)))
        self.assertFalse(permis_valide(None, date(2027, 1, 1)))
        verifier_permis(valide, date(2027, 1, 1))
        with self.assertRaises(PermisInvalide):
            verifier_permis(None, date(2027, 1, 1))
        with self.assertRaises(PermisInvalide):
            verifier_permis(valide, date(2030, 1, 1))


class TestEntitesEtSecurite(unittest.TestCase):
    def test_entites(self):
        v = Vehicule(immatriculation="12345-A-6", marque="Toyota", modele="Yaris", annee=2022, kilometrage_actuel=45000, categorie_id=1)
        self.assertEqual(v.etat, EtatVehicule.DISPONIBLE)
        self.assertEqual(v.designation, "Toyota Yaris (12345-A-6)")
        self.assertEqual([n.quarts for n in NiveauCarburant], [0, 1, 2, 3, 4])

        facture = Facture(
            contrat_id=1, date_emission=date(2027, 1, 15), montant_location=Decimal("1500.00"),
            frais_retard=Decimal("0.00"), frais_dommages=Decimal("0.00"), frais_carburant=Decimal("0.00"),
            montant_total=Decimal("1500.00"),
        )
        self.assertEqual(facture.montant_paye, Decimal("0.00"))
        self.assertEqual(facture.solde_restant, Decimal("1500.00"))
        facture.paiements.append(Paiement(facture_id=1, montant=Decimal("1000.00"), mode=ModePaiement.CARTE))
        self.assertEqual(facture.montant_paye, Decimal("1000.00"))
        self.assertEqual(facture.solde_restant, Decimal("500.00"))
        facture.paiements.append(Paiement(facture_id=1, montant=Decimal("500.00"), mode=ModePaiement.ESPECES))
        self.assertEqual(facture.solde_restant, Decimal("0.00"))

    def test_hachage_mot_de_passe(self):
        empreinte = hacher_mot_de_passe("demo1234")
        self.assertNotIn("demo1234", empreinte)
        self.assertTrue(verifier_mot_de_passe("demo1234", empreinte))
        self.assertFalse(verifier_mot_de_passe("mauvais", empreinte))
        self.assertFalse(verifier_mot_de_passe("demo1234", "format-invalide"))


class TestPasserelleSimulee(unittest.TestCase):
    def setUp(self):
        self.passerelle = AdaptateurPasserelleBancaire()

    def test_carte_valide_acceptee(self):
        for numero in ("4242 4242 4242 4242", "5555 5555 5555 4444"):
            resultat = self.passerelle.autoriser(Decimal("1000.00"), numero, "FAC-2027-0001")
            self.assertTrue(resultat.accepte, numero)
            self.assertTrue(resultat.reference and resultat.reference.startswith("TRX-"))

    def test_carte_de_test_refusee(self):
        resultat = self.passerelle.autoriser(Decimal("1000.00"), "4000 0000 0000 0002", "FAC-2027-0001")
        self.assertFalse(resultat.accepte)
        self.assertFalse(resultat.reference)
        self.assertIn("refusée", resultat.motif)

    def test_numero_invalide_refuse(self):
        for numero in ("", "1234", "4242 4242 4242 4241"):
            resultat = self.passerelle.autoriser(Decimal("100.00"), numero, "FAC-2027-0001")
            self.assertFalse(resultat.accepte)


if __name__ == "__main__":
    unittest.main()
