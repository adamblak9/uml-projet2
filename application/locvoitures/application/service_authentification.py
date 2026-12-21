"""Cas d'utilisation liés aux comptes : connexion, inscription client, profil, permis."""
from __future__ import annotations

from datetime import date

from ..domain.entities import Client, Permis
from ..domain.exceptions import AuthentificationErreur, ErreurMetier
from .ports import DepotUtilisateurs
from .securite import hacher_mot_de_passe, verifier_mot_de_passe
from .validation import email_valide, parser_date, texte_obligatoire


class ServiceAuthentification:
    def __init__(self, utilisateurs: DepotUtilisateurs):
        self.utilisateurs = utilisateurs

    # ------------------------------------------------------------------
    def trouver_par_id(self, utilisateur_id: int):
        return self.utilisateurs.trouver_par_id(utilisateur_id)

    def connecter(self, email: str, mot_de_passe: str) -> Client | object:
        utilisateur = self.utilisateurs.trouver_par_email((email or "").strip().lower())
        if utilisateur is None or not utilisateur.actif or not verifier_mot_de_passe(mot_de_passe or "", utilisateur.mot_de_passe_hash):
            raise AuthentificationErreur("Email ou mot de passe incorrect.")
        return utilisateur

    def inscrire_client(
        self, nom: str, prenom: str, email: str, mot_de_passe: str,
        confirmation: str | None = None, telephone: str = "", adresse: str = "",
        date_naissance: date | str | None = None,
    ) -> Client:
        nom = texte_obligatoire(nom, "Nom", 80)
        prenom = texte_obligatoire(prenom, "Prénom", 80)
        email = email_valide(email)
        if self.utilisateurs.trouver_par_email(email) is not None:
            raise ErreurMetier("Un compte existe déjà avec cette adresse email.")
        if len(mot_de_passe or "") < 8:
            raise ErreurMetier("Le mot de passe doit contenir au moins 8 caractères.")
        if confirmation is not None and mot_de_passe != confirmation:
            raise ErreurMetier("La confirmation du mot de passe ne correspond pas.")
        naissance = parser_date(date_naissance, "date de naissance", obligatoire=False)
        client = Client(
            nom=nom, prenom=prenom, email=email, telephone=(telephone or "").strip()[:30],
            adresse=(adresse or "").strip()[:255], date_naissance=naissance,
            date_inscription=date.today(),
        )
        return self.utilisateurs.creer_client(client, hacher_mot_de_passe(mot_de_passe))

    def modifier_profil(
        self, client: Client, nom: str, prenom: str, telephone: str = "",
        adresse: str = "", date_naissance: date | str | None = None,
    ) -> Client:
        client.nom = texte_obligatoire(nom, "Nom", 80)
        client.prenom = texte_obligatoire(prenom, "Prénom", 80)
        client.telephone = (telephone or "").strip()[:30]
        client.adresse = (adresse or "").strip()[:255]
        client.date_naissance = parser_date(date_naissance, "date de naissance", obligatoire=False)
        return self.utilisateurs.modifier_client(client)

    def enregistrer_permis(
        self, client: Client, numero: str, date_delivrance: date | str,
        date_expiration: date | str, categorie: str = "B",
    ) -> Permis:
        numero = texte_obligatoire(numero, "numéro de permis", 50).upper()
        delivrance = parser_date(date_delivrance, "date de délivrance")
        expiration = parser_date(date_expiration, "date d'expiration")
        if expiration <= delivrance:
            raise ErreurMetier("La date d'expiration du permis doit être postérieure à sa date de délivrance.")
        categorie = (categorie or "B").strip().upper()[:10] or "B"
        permis = Permis(numero=numero, date_delivrance=delivrance, date_expiration=expiration, categorie=categorie)
        return self.utilisateurs.enregistrer_permis(client.id, permis)

    def lister_clients(self) -> list[Client]:
        return self.utilisateurs.lister_clients()
