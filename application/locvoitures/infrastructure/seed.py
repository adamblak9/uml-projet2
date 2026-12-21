"""Jeu de données de démonstration (comptes, parc, locations en cours, impayés, maintenance)."""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..application.securite import hacher_mot_de_passe
from ..domain.entities import Employe, Responsable
from .assemblage import Services
from .repositories import DepotUtilisateursSQLAlchemy

MOT_DE_PASSE_DEMO = "demo1234"


def donnees_demo(services: Services, session: Session) -> None:
    """Crée un jeu de données réaliste. Les dates sont relatives à aujourd'hui."""
    auth, parc, resas, contrats, facturation = (
        services.auth, services.parc, services.reservations, services.contrats, services.facturation,
    )
    aujourd_hui = date.today()
    depot_users = DepotUtilisateursSQLAlchemy(session)
    mot_de_passe = hacher_mot_de_passe(MOT_DE_PASSE_DEMO)

    # ------------------------------------------------------------------ comptes du personnel
    responsable = depot_users.creer_employe(Responsable(
        nom="Bennis", prenom="Karim", email="responsable@demo.ma", telephone="05 22 00 00 01",
        adresse="Agence centrale, Casablanca", date_naissance=date(1982, 4, 12),
        matricule="EMP-001", date_embauche=date(2019, 9, 1),
    ), mot_de_passe)
    employe = depot_users.creer_employe(Employe(
        nom="Idrissi", prenom="Salima", email="employe@demo.ma", telephone="05 22 00 00 02",
        adresse="Agence centrale, Casablanca", date_naissance=date(1995, 11, 3),
        matricule="EMP-002", date_embauche=date(2022, 3, 15),
    ), mot_de_passe)

    # ------------------------------------------------------------------ catégories, options, véhicules
    eco = parc.creer_categorie("CAT-ECO", "Économique", "300", "Citadines et compactes économiques")
    cit = parc.creer_categorie("CAT-CIT", "Citadine", "350", "Petites citadines confortables")
    ber = parc.creer_categorie("CAT-BER", "Berline", "500", "Berlines familiales")
    suv = parc.creer_categorie("CAT-SUV", "SUV", "700", "Véhicules surélevés")
    uti = parc.creer_categorie("CAT-UTI", "Utilitaire", "450", "Fourgons et utilitaires")
    gps = parc.enregistrer_option(None, "OPT-GPS", "GPS intégré", "30")
    parc.enregistrer_option(None, "OPT-SIEGE", "Siège enfant", "20")
    parc.enregistrer_option(None, "OPT-ASSUR", "Assurance complémentaire", "50")

    yaris = parc.ajouter_vehicule("12345-A-6", "Toyota", "Yaris", 2022, 45000, eco.id)
    sandero = parc.ajouter_vehicule("23456-B-6", "Dacia", "Sandero", 2023, 28100, eco.id)
    clio = parc.ajouter_vehicule("34567-C-6", "Renault", "Clio", 2023, 31500, cit.id)
    p208 = parc.ajouter_vehicule("45678-D-6", "Peugeot", "208", 2024, 18750, cit.id)
    logan = parc.ajouter_vehicule("56789-E-6", "Dacia", "Logan", 2022, 52300, ber.id)
    tucson = parc.ajouter_vehicule("67890-F-6", "Hyundai", "Tucson", 2024, 15200, suv.id)
    transit = parc.ajouter_vehicule("78901-G-6", "Ford", "Transit", 2021, 78500, uti.id)
    parc.ajouter_vehicule("89012-H-6", "Volkswagen", "Golf", 2023, 36400, ber.id)

    # ------------------------------------------------------------------ clients
    ahmed = auth.inscrire_client(
        "El Amrani", "Ahmed", "client@demo.ma", MOT_DE_PASSE_DEMO, confirmation=MOT_DE_PASSE_DEMO,
        telephone="06 61 00 00 01", adresse="12 rue des Écoles, Casablanca", date_naissance="1990-05-12",
    )
    auth.enregistrer_permis(ahmed, "P-123456", date(2020, 1, 10), date(2030, 1, 10), "B")

    youssef = auth.inscrire_client(
        "Berrada", "Youssef", "client2@demo.ma", MOT_DE_PASSE_DEMO, confirmation=MOT_DE_PASSE_DEMO,
        telephone="06 61 00 00 02", adresse="45 avenue Hassan II, Rabat", date_naissance="1988-09-23",
    )
    auth.enregistrer_permis(youssef, "P-654321", date(2019, 6, 1), date(2029, 6, 1), "B")

    nadia = auth.inscrire_client(
        "Chraibi", "Nadia", "client3@demo.ma", MOT_DE_PASSE_DEMO, confirmation=MOT_DE_PASSE_DEMO,
        telephone="06 61 00 00 03", adresse="8 rue Ibn Sina, Marrakech", date_naissance="1994-02-20",
    )
    # Permis expiré : illustre le contrôle RG09 à l'établissement du contrat.
    auth.enregistrer_permis(nadia, "P-778899", date(2015, 3, 1), aujourd_hui - timedelta(days=3), "B")

    # ------------------------------------------------------------------ 1) location terminée et réglée (Ahmed / Yaris)
    resa1 = resas.creer_reservation(ahmed.id, yaris.id, aujourd_hui - timedelta(days=12), aujourd_hui - timedelta(days=7))
    resas.confirmer_reservation(resa1.id, employe.id)
    contrat1 = contrats.etablir_contrat(
        resa1.id, employe.id, kilometrage_initial=45000, niveau_carburant_initial="PLEIN",
        montant_caution="3000", caution_versee=True,
    )
    facture1 = contrats.enregistrer_retour(
        contrat1.id, date_effective=aujourd_hui - timedelta(days=7), kilometrage_final=45320,
        niveau_carburant_final="PLEIN", dommages_constates=False, frais_dommages=0, immobiliser=False,
    )
    facturation.enregistrer_paiement(facture1.id, "1000", "CARTE", numero_carte="4242 4242 4242 4242")
    facturation.enregistrer_paiement(facture1.id, "500", "ESPECES", reference="Remise en espèces")

    # ------------------------------------------------------------------ 2) location en cours (Ahmed / 208)
    resa2 = resas.creer_reservation(ahmed.id, p208.id, aujourd_hui - timedelta(days=1), aujourd_hui + timedelta(days=3))
    resas.confirmer_reservation(resa2.id, employe.id)
    contrats.etablir_contrat(
        resa2.id, employe.id, kilometrage_initial=18750, niveau_carburant_initial="DEMI",
        montant_caution="3000", caution_versee=True,
    )

    # ------------------------------------------------------------------ 3) location passée partiellement réglée (Youssef / Clio)
    resa3 = resas.creer_reservation(youssef.id, clio.id, aujourd_hui - timedelta(days=20), aujourd_hui - timedelta(days=16))
    resas.confirmer_reservation(resa3.id, employe.id)
    contrat3 = contrats.etablir_contrat(
        resa3.id, employe.id, kilometrage_initial=31500, niveau_carburant_initial="PLEIN",
        montant_caution="3000", caution_versee=True,
    )
    facture3 = contrats.enregistrer_retour(
        contrat3.id, date_effective=aujourd_hui - timedelta(days=16), kilometrage_final=31890,
        niveau_carburant_final="PLEIN", dommages_constates=False, frais_dommages=0, immobiliser=False,
    )
    facturation.enregistrer_paiement(facture3.id, "700", "ESPECES", reference="Acompte en espèces")

    # ------------------------------------------------------------------ 4) demande en attente (Youssef / Sandero + GPS)
    resas.creer_reservation(
        youssef.id, sandero.id, aujourd_hui + timedelta(days=5), aujourd_hui + timedelta(days=8),
        options={gps.id: 1},
    )

    # ------------------------------------------------------------------ 5) réservation confirmée, permis expiré (Nadia / Logan)
    resa5 = resas.creer_reservation(nadia.id, logan.id, aujourd_hui + timedelta(days=6), aujourd_hui + timedelta(days=9))
    resas.confirmer_reservation(resa5.id, employe.id)

    # ------------------------------------------------------------------ 6) maintenance en cours (Ford Transit)
    parc.programmer_maintenance(
        transit.id, "PREVENTIVE", aujourd_hui - timedelta(days=1), aujourd_hui + timedelta(days=2),
        "Révision périodique : vidange, freins, pneumatiques", cout="1200", responsable_id=responsable.id,
    )

    session.commit()
