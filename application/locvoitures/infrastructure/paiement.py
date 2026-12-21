"""Adaptateur de passerelle bancaire — simulateur local, aucun appel réseau."""
from __future__ import annotations

import re
import secrets
from datetime import datetime
from decimal import Decimal

from ..application.ports import ResultatPaiement


class AdaptateurPasserelleBancaire:
    """Implémente IPasserellePaiement (Q10 : passerelle bancaire derrière une interface).

    Règles de simulation :
      - le numéro doit contenir 13 à 19 chiffres et respecter la clé de Luhn ;
      - les cartes se terminant par « 0002 » sont refusées (test de refus) ;
      - sinon le paiement est autorisé et une référence de transaction est retournée.
    Cartes de test acceptées : 4242 4242 4242 4242, 5555 5555 5555 4444.
    Carte de test refusée : 4000 0000 0000 0002.
    """

    def autoriser(self, montant: Decimal, numero_carte: str, reference: str) -> ResultatPaiement:
        chiffres = re.sub(r"\D", "", numero_carte or "")
        if not (13 <= len(chiffres) <= 19) or not self._cle_luhn_valide(chiffres):
            return ResultatPaiement(False, motif="numéro de carte invalide.")
        if chiffres.endswith("0002"):
            return ResultatPaiement(False, motif="carte refusée par la banque (opposition ou plafond dépassé).")
        reference_transaction = f"TRX-{datetime.now():%y%m%d%H%M%S}-{secrets.token_hex(2).upper()}"
        return ResultatPaiement(True, reference=reference_transaction)

    @staticmethod
    def _cle_luhn_valide(chiffres: str) -> bool:
        somme = 0
        inverser = False
        for caractere in reversed(chiffres):
            chiffre = int(caractere)
            if inverser:
                chiffre *= 2
                if chiffre > 9:
                    chiffre -= 9
            somme += chiffre
            inverser = not inverser
        return somme % 10 == 0
