"""Tests d'intégration des services applicatifs (base SQLite en mémoire, vraies repositories)."""
from __future__ import annotations

import unittest
from datetime import date, timedelta
from decimal import Decimal

from locvoitures.domain.enums import (
    EtatVehicule,
    ModePaiement,
    NiveauCarburant,
    StatutContrat,
    StatutFacture,
    StatutReservation,
)
from locvoitures.domain.exceptions import (
    AutorisationRefusee,
    ErreurMetier,
    Indisponibilite,
    PaiementRefuse,
    PermisInvalide,
)
from tests.aide import Contexte, decimal

D = date


class TestScenarioQ5(unittest.TestCase):
    """Scénario de référence du dossier : Ahmed, Yaris 12345-A-6, 10→15/01/2027, 1 500 DH."""

    def setUp(self):
        self.ctx = Contexte()
        self.s = self.ctx.services

    def tearDown(self):
        self.ctx.fermer()

    def test_cycle_complet_location_reglee(self):
        ahmed = self.ctx.client("El Amrani", "Ahmed", "ahmed@test.ma")
        self.assertTrue(ahmed.permis.numero)

        resa = self.ctx.reserver(ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        self.assertEqual(resa.statut, StatutReservation.EN_ATTENTE)
        self.assertEqual(resa.nombre_jours, 5)
        self.assertEqual(resa.montant_previsionnel, Decimal("1500.00"))
        self.assertTrue(resa.numero.startswith(f"RES-{date.today().year}-"))
        # H2 : une demande en attente ne bloque pas le créneau ni l'état du véhicule
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.DISPONIBLE)

        resa = self.s.reservations.confirmer_reservation(resa.id, self.ctx.employe.id)
        self.assertEqual(resa.statut, StatutReservation.CONFIRMEE)
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.RESERVE)

        contrat = self.s.contrats.etablir_contrat(
            resa.id, self.ctx.employe.id, kilometrage_initial=45000,
            niveau_carburant_initial="PLEIN", montant_caution="3000", caution_versee=True,
        )
        self.assertEqual(contrat.statut, StatutContrat.ACTIF)
        self.assertTrue(contrat.numero.startswith(f"CTR-{date.today().year}-"))
        self.assertEqual(self.s.reservations.trouver(resa.id).statut, StatutReservation.HONOREE)
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.EN_LOCATION)

        facture = self.s.contrats.enregistrer_retour(
            contrat.id, date_effective=D(2027, 1, 15), kilometrage_final=45320,
            niveau_carburant_final="PLEIN", dommages_constates=False, frais_dommages=0,
            immobiliser=False, employe_id=self.ctx.employe.id,
        )
        self.assertTrue(facture.numero.startswith(f"FAC-{date.today().year}-"))
        self.assertEqual(facture.montant_location, Decimal("1500.00"))
        self.assertEqual(facture.frais_retard, Decimal("0.00"))
        self.assertEqual(facture.frais_carburant, Decimal("0.00"))
        self.assertEqual(facture.frais_dommages, Decimal("0.00"))
        self.assertEqual(facture.montant_total, Decimal("1500.00"))
        self.assertEqual(facture.statut, StatutFacture.EMISE)
        self.assertEqual(self.s.contrats.trouver(contrat.id).statut, StatutContrat.CLOTURE)
        vehicule = self.s.parc.trouver_vehicule(self.ctx.yaris.id)
        self.assertEqual(vehicule.etat, EtatVehicule.DISPONIBLE)
        self.assertEqual(vehicule.kilometrage_actuel, 45320)

        p1 = self.s.facturation.enregistrer_paiement(facture.id, "1000", "CARTE", numero_carte="4242 4242 4242 4242")
        self.assertEqual(p1.montant, Decimal("1000.00"))
        self.assertEqual(p1.mode, ModePaiement.CARTE)
        self.assertTrue(p1.reference_transaction.startswith("TRX-"))
        self.assertTrue(p1.numero.startswith(f"PAY-{date.today().year}-"))
        facture = self.s.facturation.trouver(facture.id)
        self.assertEqual(facture.statut, StatutFacture.PARTIELLEMENT_REGLEE)
        self.assertEqual(facture.montant_paye, Decimal("1000.00"))
        self.assertEqual(facture.solde_restant, Decimal("500.00"))

        p2 = self.s.facturation.enregistrer_paiement(facture.id, "500", "ESPECES", reference="Reçu n° 12")
        facture = self.s.facturation.trouver(facture.id)
        self.assertEqual(p2.reference_transaction, "Reçu n° 12")
        self.assertEqual(facture.statut, StatutFacture.REGLEE)
        self.assertEqual(facture.solde_restant, Decimal("0.00"))
        self.assertEqual(len(facture.paiements), 2)
        self.assertEqual(len(self.s.facturation.lister_pour_client(ahmed.id)), 1)

    def test_paiement_par_carte_refusee_non_enregistre(self):
        ahmed = self.ctx.client("El Amrani", "Ahmed", "ahmed@test.ma")
        contrat = self.ctx.contrat_actif(ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        facture = self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 15), 45000, "PLEIN")

        with self.assertRaises(PaiementRefuse) as contexte:
            self.s.facturation.enregistrer_paiement(facture.id, "1500", "CARTE", numero_carte="4000 0000 0000 0002")
        self.assertIn("BNF09", str(contexte.exception))
        facture = self.s.facturation.trouver(facture.id)
        self.assertEqual(facture.paiements, [])
        self.assertEqual(facture.statut, StatutFacture.EMISE)
        self.assertEqual(facture.solde_restant, Decimal("1500.00"))

    def test_paiement_client_en_ligne_uniquement_par_carte_et_sur_ses_factures(self):
        ahmed = self.ctx.client("El Amrani", "Ahmed", "ahmed@test.ma")
        autre = self.ctx.client("Berrada", "Youssef", "youssef@test.ma")
        contrat = self.ctx.contrat_actif(ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        facture = self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 15), 45000, "PLEIN")

        with self.assertRaises(AutorisationRefusee):
            self.s.facturation.enregistrer_paiement(facture.id, "500", "ESPECES", client_id=ahmed.id)
        with self.assertRaises(AutorisationRefusee):
            self.s.facturation.enregistrer_paiement(facture.id, "500", "CARTE", numero_carte="4242424242424242", client_id=autre.id)
        self.assertEqual(self.s.facturation.trouver(facture.id).paiements, [])
        paiement = self.s.facturation.enregistrer_paiement(
            facture.id, "200", "CARTE", numero_carte="4242424242424242", client_id=ahmed.id
        )
        self.assertEqual(paiement.montant, Decimal("200.00"))
        self.assertEqual(self.s.facturation.trouver(facture.id).statut, StatutFacture.PARTIELLEMENT_REGLEE)

    def test_rg12_depassement_et_facture_deja_reglee(self):
        ahmed = self.ctx.client("El Amrani", "Ahmed", "ahmed@test.ma")
        contrat = self.ctx.contrat_actif(ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        facture = self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 15), 45000, "PLEIN")

        with self.assertRaises(ErreurMetier):
            self.s.facturation.enregistrer_paiement(facture.id, "1500.01", "ESPECES")
        with self.assertRaises(ErreurMetier):
            self.s.facturation.enregistrer_paiement(facture.id, "0", "ESPECES")
        with self.assertRaises(ErreurMetier):
            self.s.facturation.enregistrer_paiement(facture.id, "-10", "ESPECES")
        self.s.facturation.enregistrer_paiement(facture.id, "1500", "ESPECES")
        with self.assertRaises(ErreurMetier):
            self.s.facturation.enregistrer_paiement(facture.id, "1", "ESPECES")
        self.assertEqual(len(self.s.facturation.trouver(facture.id).paiements), 1)


class TestParcEtReservations(unittest.TestCase):
    def setUp(self):
        self.ctx = Contexte()
        self.s = self.ctx.services
        self.ahmed = self.ctx.client("El Amrani", "Ahmed", "ahmed@test.ma")

    def tearDown(self):
        self.ctx.fermer()

    def test_rg01_immatriculation_unique(self):
        with self.assertRaises(ErreurMetier) as contexte:
            self.s.parc.ajouter_vehicule(" 12345-a-6 ", "Toyota", "Yaris", 2023, 1000, self.ctx.eco.id)
        self.assertIn("RG01", str(contexte.exception))
        self.assertEqual(len(self.s.parc.lister_vehicules()), 2)
        # la modification d'un autre véhicule avec une immatriculation existante est aussi refusée
        with self.assertRaises(ErreurMetier):
            self.s.parc.modifier_vehicule(self.ctx.clio.id, "12345-A-6", "Renault", "Clio", 2023, 31500, self.ctx.cit.id)
        # modifier le véhicule en conservant sa propre immatriculation est autorisé
        v = self.s.parc.modifier_vehicule(self.ctx.yaris.id, "12345-A-6", "Toyota", "Yaris", 2023, 46000, self.ctx.eco.id)
        self.assertEqual(v.annee, 2023)
        self.assertEqual(v.kilometrage_actuel, 46000)

    def test_retrait_vehicule_sans_historique_puis_avec_historique(self):
        neuf = self.s.parc.ajouter_vehicule("99999-Z-6", "Kia", "Picanto", 2024, 100, self.ctx.eco.id)
        message = self.s.parc.retirer_vehicule(neuf.id)
        self.assertIn("supprimé", message)
        self.assertIsNone(self.s.parc.trouver_vehicule(neuf.id))

        # véhicule avec historique (une réservation) : retrait logique, l'historique est conservé
        self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        message = self.s.parc.retirer_vehicule(self.ctx.yaris.id)
        self.assertIn("Hors service", message)
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.HORS_SERVICE)
        # un véhicule hors service ne peut plus être réservé
        with self.assertRaises(Indisponibilite):
            self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))

    def test_rg04_chevauchement_seulement_sur_les_confirmees(self):
        debut, fin = D(2027, 1, 10), D(2027, 1, 15)
        r1 = self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, debut, fin)
        # H2 : deux demandes en attente peuvent coexister sur le même créneau
        r2 = self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 12), D(2027, 1, 14))
        self.assertEqual(r2.statut, StatutReservation.EN_ATTENTE)
        self.assertEqual(self.s.reservations.vehicules_disponibles(debut, fin), [v for v in self.ctx.services.parc.lister_vehicules() if v.etat == EtatVehicule.DISPONIBLE])

        self.s.reservations.confirmer_reservation(r1.id, self.ctx.employe.id)
        # r2 chevauche r1 confirmée : la confirmation est refusée et r2 reste en attente
        with self.assertRaises(Indisponibilite) as contexte:
            self.s.reservations.confirmer_reservation(r2.id, self.ctx.employe.id)
        self.assertIn("RG04", str(contexte.exception))
        self.assertEqual(self.s.reservations.trouver(r2.id).statut, StatutReservation.EN_ATTENTE)

        # le véhicule n'est plus listé comme disponible sur le créneau (le second véhicule reste disponible)
        self.assertEqual(
            [v.immatriculation for v in self.s.reservations.vehicules_disponibles(debut, fin)],
            [self.ctx.clio.immatriculation],
        )
        self.assertFalse(self.s.reservations.est_disponible(self.s.parc.trouver_vehicule(self.ctx.yaris.id), debut, fin))

        # r3 est adjacente (back-to-back) : autorisée
        r3 = self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 15), D(2027, 1, 18))
        r3 = self.s.reservations.confirmer_reservation(r3.id, self.ctx.employe.id)
        self.assertEqual(r3.statut, StatutReservation.CONFIRMEE)

        # r4 est disjointe : autorisée
        r4 = self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 20), D(2027, 1, 22))
        self.assertEqual(self.s.reservations.confirmer_reservation(r4.id, self.ctx.employe.id).statut, StatutReservation.CONFIRMEE)

        # le refus d'une demande en attente conserve le motif
        r5 = self.ctx.reserver(self.ahmed.id, self.ctx.clio.id, debut, fin)
        r5 = self.s.reservations.refuser_reservation(r5.id, "Véhicule immobilisé", self.ctx.employe.id)
        self.assertEqual(r5.statut, StatutReservation.REFUSEE)
        self.assertEqual(r5.motif_refus, "Véhicule immobilisé")
        with self.assertRaises(ErreurMetier):
            self.s.reservations.confirmer_reservation(r5.id, self.ctx.employe.id)

    def test_rg05_dates_invalides(self):
        with self.assertRaises(ErreurMetier):
            self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 15), D(2027, 1, 15))
        with self.assertRaises(ErreurMetier):
            self.s.reservations.vehicules_disponibles(D(2027, 1, 15), D(2027, 1, 10))

    def test_h5_options_et_disponibilites_par_categorie(self):
        resa = self.ctx.reserver(
            self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15),
            options={str(self.ctx.gps.id): "1", str(self.ctx.siege.id): "2"},
        )
        # 5 × 300 + 5 × 30 × 1 + 5 × 20 × 2 = 1500 + 150 + 200 = 1850
        self.assertEqual(resa.montant_previsionnel, Decimal("1850.00"))
        self.assertEqual(len(resa.lignes), 2)
        self.assertEqual({l.option.code for l in resa.lignes}, {"OPT-GPS", "OPT-SIEGE"})
        self.assertEqual(self.s.reservations.vehicules_disponibles(D(2027, 1, 10), D(2027, 1, 15), self.ctx.cit.id), [self.s.parc.trouver_vehicule(self.ctx.clio.id)])

    def test_rg06_maintenance_bloque_location_et_inversement(self):
        # Maintenance du 10 au 12 inclus : une location commençant le 12 est refusée, une le 13 est acceptée.
        maintenance = self.s.parc.programmer_maintenance(
            self.ctx.yaris.id, "PREVENTIVE", D(2027, 1, 10), D(2027, 1, 12), "Vidange",
        )
        self.assertTrue(maintenance.numero.startswith("MNT-2027-"))
        with self.assertRaises(Indisponibilite) as contexte:
            self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 12), D(2027, 1, 15))
        self.assertIn("RG06", str(contexte.exception))
        yaris = self.s.parc.trouver_vehicule(self.ctx.yaris.id)
        self.assertFalse(self.s.reservations.est_disponible(yaris, D(2027, 1, 12), D(2027, 1, 15)))
        self.assertTrue(self.s.reservations.est_disponible(yaris, D(2027, 1, 13), D(2027, 1, 15)))
        self.assertNotIn(
            yaris.immatriculation,
            [v.immatriculation for v in self.s.reservations.vehicules_disponibles(D(2027, 1, 12), D(2027, 1, 15))],
        )

        # Une maintenance ne peut pas chevaucher une réservation confirmée (RG06).
        self.ctx.reserver_confirme(self.ahmed.id, self.ctx.clio.id, D(2027, 1, 11), D(2027, 1, 14))
        with self.assertRaises(Indisponibilite):
            self.s.parc.programmer_maintenance(self.ctx.clio.id, "CURATIVE", D(2027, 1, 10), D(2027, 1, 12), "Freins")
        # ... ni une autre maintenance.
        with self.assertRaises(Indisponibilite):
            self.s.parc.programmer_maintenance(self.ctx.yaris.id, "REPARATION", D(2027, 1, 12), D(2027, 1, 14), "Pneus")

    def test_maintenance_en_cours_et_cloture(self):
        aujourd_hui = date.today()
        self.s.parc.programmer_maintenance(
            self.ctx.yaris.id, "PREVENTIVE", aujourd_hui, aujourd_hui + timedelta(days=2), "Révision",
        )
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.EN_MAINTENANCE)
        maintenance = self.s.parc.lister_maintenances()[0]
        self.s.parc.cloturer_maintenance(maintenance.id, aujourd_hui, "900")
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.DISPONIBLE)
        self.assertEqual(self.s.parc.trouver_maintenance(maintenance.id).cout, Decimal("900.00"))
        with self.assertRaises(ErreurMetier):
            self.s.parc.cloturer_maintenance(maintenance.id)

    def test_annulation_client_et_rg14(self):
        autre = self.ctx.client("Berrada", "Youssef", "youssef@test.ma")
        resa = self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        with self.assertRaises(AutorisationRefusee):
            self.s.reservations.annuler_reservation(resa.id, client_id=autre.id)
        self.s.reservations.confirmer_reservation(resa.id, self.ctx.employe.id)
        # la réservation confirmée peut être annulée par son client et libère le véhicule
        self.s.reservations.annuler_reservation(resa.id, client_id=self.ahmed.id)
        self.assertEqual(self.s.reservations.trouver(resa.id).statut, StatutReservation.ANNULEE)
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.DISPONIBLE)
        # RG14 : une réservation annulée ne peut plus être confirmée ni donner lieu à un contrat
        with self.assertRaises(ErreurMetier):
            self.s.reservations.confirmer_reservation(resa.id, self.ctx.employe.id)
        with self.assertRaises(ErreurMetier) as contexte:
            self.s.contrats.etablir_contrat(resa.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
        self.assertIn("RG14", str(contexte.exception))
        self.assertIsNone(self.s.contrats.trouver_par_reservation(resa.id))


class TestContratsEtRetours(unittest.TestCase):
    def setUp(self):
        self.ctx = Contexte()
        self.s = self.ctx.services
        self.ahmed = self.ctx.client("El Amrani", "Ahmed", "ahmed@test.ma")

    def tearDown(self):
        self.ctx.fermer()

    def test_rg07_un_contrat_par_reservation_confirmee(self):
        # réservation en attente : pas de contrat possible
        en_attente = self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        with self.assertRaises(ErreurMetier):
            self.s.contrats.etablir_contrat(en_attente.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
        self.s.reservations.confirmer_reservation(en_attente.id, self.ctx.employe.id)
        contrat = self.s.contrats.etablir_contrat(en_attente.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
        # un second contrat pour la même réservation est refusé
        with self.assertRaises(ErreurMetier) as contexte:
            self.s.contrats.etablir_contrat(en_attente.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
        self.assertIn("RG07", str(contexte.exception))
        self.assertEqual(len(self.s.contrats.lister_tous()), 1)
        # RG14 : une réservation ayant donné lieu à un contrat ne peut plus être annulée
        with self.assertRaises(ErreurMetier):
            self.s.reservations.annuler_reservation(en_attente.id)

    def test_rg09_permis_absent_ou_expire(self):
        sans_permis = self.ctx.client("Sans", "Permis", "sans@test.ma", avec_permis=False)
        expire = self.ctx.client("Permis", "Expire", "expire@test.ma", permis_valide=False)
        for client, extrait, vehicule in (
            (sans_permis, "Aucun permis", self.ctx.yaris),
            (expire, "expiré", self.ctx.clio),
        ):
            resa = self.ctx.reserver_confirme(client.id, vehicule.id, D(2027, 1, 10), D(2027, 1, 15))
            with self.assertRaises(PermisInvalide) as contexte:
                self.s.contrats.etablir_contrat(resa.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
            self.assertIn(extrait, str(contexte.exception))
            self.assertIn("RG09", str(contexte.exception))
            self.assertIsNone(self.s.contrats.trouver_par_reservation(resa.id))
            self.assertEqual(self.s.reservations.trouver(resa.id).statut, StatutReservation.CONFIRMEE)

    def test_caution_non_versee_contrat_en_preparation_puis_activation(self):
        resa = self.ctx.reserver_confirme(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        contrat = self.s.contrats.etablir_contrat(
            resa.id, self.ctx.employe.id, 45000, "DEMI", "3000", caution_versee=False,
        )
        self.assertEqual(contrat.statut, StatutContrat.EN_PREPARATION)
        self.assertFalse(contrat.caution_versee)
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.RESERVE)
        # un contrat en préparation n'occupe pas le véhicule : pas de retour possible
        with self.assertRaises(ErreurMetier):
            self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 15), 45000, "DEMI")
        contrat = self.s.contrats.verser_caution(contrat.id, self.ctx.employe.id)
        self.assertEqual(contrat.statut, StatutContrat.ACTIF)
        self.assertTrue(contrat.caution_versee)
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.EN_LOCATION)
        self.assertEqual(self.s.reservations.trouver(resa.id).statut, StatutReservation.HONOREE)
        with self.assertRaises(ErreurMetier):
            self.s.contrats.verser_caution(contrat.id, self.ctx.employe.id)

    def test_rg15_un_seul_contrat_actif_par_vehicule(self):
        # deux réservations confirmées non chevauchantes sur le même véhicule
        r1 = self.ctx.reserver_confirme(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15))
        r2 = self.ctx.reserver_confirme(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 20), D(2027, 1, 25))
        contrat1 = self.s.contrats.etablir_contrat(r1.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
        # le véhicule est en location : un second contrat actif est refusé pour le même véhicule
        with self.assertRaises(Indisponibilite) as contexte:
            self.s.contrats.etablir_contrat(r2.id, self.ctx.employe.id, 45000, "PLEIN", "3000", True)
        self.assertIn("RG15", str(contexte.exception))
        self.assertIsNone(self.s.contrats.trouver_par_reservation(r2.id))
        # véhicule verrouillé : ni retrait, ni maintenance, ni nouvelle réservation confirmée chevauchante
        with self.assertRaises(ErreurMetier):
            self.s.parc.retirer_vehicule(self.ctx.yaris.id)
        with self.assertRaises(Indisponibilite):
            self.s.parc.programmer_maintenance(self.ctx.yaris.id, "PREVENTIVE", D(2027, 1, 11), D(2027, 1, 12), "Révision")
        self.ctx.reserver(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 12), D(2027, 1, 14))
        with self.assertRaises(Indisponibilite):
            self.ctx.reserver_confirme(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 12), D(2027, 1, 14))
        # après clôture du contrat, le véhicule peut être retiré
        self.s.contrats.enregistrer_retour(contrat1.id, D(2027, 1, 15), 45000, "PLEIN")
        self.assertIn("Hors service", self.s.parc.retirer_vehicule(self.ctx.yaris.id))

    def test_rg10_rg13_h11_dommages_et_immobilisation(self):
        resa = self.ctx.reserver_confirme(
            self.ahmed.id, self.ctx.clio.id, D(2027, 1, 10), D(2027, 1, 15), options={str(self.ctx.gps.id): "1"},
        )
        self.assertEqual(resa.montant_previsionnel, Decimal("1900.00"))  # 5 × 350 + 5 × 30
        contrat = self.s.contrats.etablir_contrat(
            resa.id, self.ctx.employe.id, 31500, "PLEIN", "3000", True,
        )
        # RG10 : kilométrage final inférieur au kilométrage initial refusé
        with self.assertRaises(ErreurMetier) as contexte:
            self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 15), 31499, "PLEIN")
        self.assertIn("RG10", str(contexte.exception))
        self.assertEqual(self.s.contrats.trouver(contrat.id).statut, StatutContrat.ACTIF)
        # date de retour antérieure au début refusée
        with self.assertRaises(ErreurMetier):
            self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 9), 31600, "PLEIN")
        # dommages sans description ou sans frais refusés
        with self.assertRaises(ErreurMetier):
            self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 17), 31600, "DEMI", dommages_constates=True)

        facture = self.s.contrats.enregistrer_retour(
            contrat.id, date_effective=D(2027, 1, 17), kilometrage_final=31900,
            niveau_carburant_final="DEMI", dommages_constates=True,
            description_dommages="Rayure portière droite", frais_dommages="400", immobiliser=True,
        )
        # 1900 location + 2 jours de retard × 350 = 700 + 400 dommages + 2 quarts manquants × 350/4 = 175
        self.assertEqual(facture.montant_location, Decimal("1900.00"))
        self.assertEqual(facture.frais_retard, Decimal("700.00"))
        self.assertEqual(facture.frais_dommages, Decimal("400.00"))
        self.assertEqual(facture.frais_carburant, Decimal("175.00"))
        self.assertEqual(facture.montant_total, Decimal("3175.00"))
        self.assertEqual(facture.statut, StatutFacture.EMISE)
        contrat = self.s.contrats.trouver(contrat.id)
        self.assertEqual(contrat.statut, StatutContrat.CLOTURE)
        self.assertEqual(contrat.retour.kilometrage_final, 31900)
        self.assertEqual(contrat.retour.niveau_carburant_final, NiveauCarburant.DEMI)
        self.assertEqual(contrat.facture.numero, facture.numero)
        # véhicule immobilisé : En maintenance + maintenance curative automatique
        vehicule = self.s.parc.trouver_vehicule(self.ctx.clio.id)
        self.assertEqual(vehicule.etat, EtatVehicule.EN_MAINTENANCE)
        self.assertEqual(vehicule.kilometrage_actuel, 31900)
        maintenances = [m for m in self.s.parc.lister_maintenances() if m.vehicule_id == vehicule.id]
        self.assertEqual(len(maintenances), 1)
        self.assertEqual(maintenances[0].type.label, "Curative")
        self.assertIn("Rayure portière droite", maintenances[0].description)

    def test_retour_sans_immobilisation_libere_le_vehicule(self):
        contrat = self.ctx.contrat_actif(self.ahmed.id, self.ctx.yaris.id, D(2027, 1, 10), D(2027, 1, 15), carburant="QUART")
        facture = self.s.contrats.enregistrer_retour(contrat.id, D(2027, 1, 14), 45100, "VIDE")
        # retour anticipé : pas de frais de retard ; 1 quart manquant × 300/4 = 75
        self.assertEqual(facture.frais_retard, Decimal("0.00"))
        self.assertEqual(facture.frais_carburant, Decimal("75.00"))
        self.assertEqual(facture.montant_total, Decimal("1575.00"))
        self.assertEqual(self.s.parc.trouver_vehicule(self.ctx.yaris.id).etat, EtatVehicule.DISPONIBLE)
        self.assertEqual(self.s.parc.lister_maintenances(), [])


if __name__ == "__main__":
    unittest.main()
