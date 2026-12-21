"""Énumérations du domaine (Q4 / Q7).

Les noms techniques sont en ASCII (stockage SQLite, formulaires HTML) et
exposent un libellé français via la propriété ``label``.
"""
from __future__ import annotations

from enum import StrEnum


class Role(StrEnum):
    CLIENT = "CLIENT"
    EMPLOYE = "EMPLOYE"
    RESPONSABLE = "RESPONSABLE"

    @property
    def label(self) -> str:
        return {"CLIENT": "Client", "EMPLOYE": "Employé", "RESPONSABLE": "Responsable"}[self.value]


class EtatVehicule(StrEnum):
    DISPONIBLE = "DISPONIBLE"
    RESERVE = "RESERVE"
    EN_LOCATION = "EN_LOCATION"
    EN_MAINTENANCE = "EN_MAINTENANCE"
    HORS_SERVICE = "HORS_SERVICE"

    @property
    def label(self) -> str:
        return {
            "DISPONIBLE": "Disponible",
            "RESERVE": "Réservé",
            "EN_LOCATION": "En location",
            "EN_MAINTENANCE": "En maintenance",
            "HORS_SERVICE": "Hors service",
        }[self.value]


class StatutReservation(StrEnum):
    EN_ATTENTE = "EN_ATTENTE"
    CONFIRMEE = "CONFIRMEE"
    REFUSEE = "REFUSEE"
    ANNULEE = "ANNULEE"
    HONOREE = "HONOREE"

    @property
    def label(self) -> str:
        return {
            "EN_ATTENTE": "En attente",
            "CONFIRMEE": "Confirmée",
            "REFUSEE": "Refusée",
            "ANNULEE": "Annulée",
            "HONOREE": "Honorée",
        }[self.value]


class StatutContrat(StrEnum):
    EN_PREPARATION = "EN_PREPARATION"
    ACTIF = "ACTIF"
    CLOTURE = "CLOTURE"
    ANNULE = "ANNULE"

    @property
    def label(self) -> str:
        return {
            "EN_PREPARATION": "En préparation",
            "ACTIF": "Actif",
            "CLOTURE": "Clôturé",
            "ANNULE": "Annulé",
        }[self.value]


class StatutFacture(StrEnum):
    EMISE = "EMISE"
    PARTIELLEMENT_REGLEE = "PARTIELLEMENT_REGLEE"
    REGLEE = "REGLEE"

    @property
    def label(self) -> str:
        return {
            "EMISE": "Émise",
            "PARTIELLEMENT_REGLEE": "Partiellement réglée",
            "REGLEE": "Réglée",
        }[self.value]


class ModePaiement(StrEnum):
    ESPECES = "ESPECES"
    CARTE = "CARTE"
    VIREMENT = "VIREMENT"

    @property
    def label(self) -> str:
        return {"ESPECES": "Espèces", "CARTE": "Carte bancaire", "VIREMENT": "Virement"}[self.value]


class NiveauCarburant(StrEnum):
    VIDE = "VIDE"
    QUART = "QUART"
    DEMI = "DEMI"
    TROIS_QUARTS = "TROIS_QUARTS"
    PLEIN = "PLEIN"

    @property
    def label(self) -> str:
        return {
            "VIDE": "Vide",
            "QUART": "Quart",
            "DEMI": "Demi",
            "TROIS_QUARTS": "Trois quarts",
            "PLEIN": "Plein",
        }[self.value]

    @property
    def quarts(self) -> int:
        return {"VIDE": 0, "QUART": 1, "DEMI": 2, "TROIS_QUARTS": 3, "PLEIN": 4}[self.value]


class TypeMaintenance(StrEnum):
    PREVENTIVE = "PREVENTIVE"
    CURATIVE = "CURATIVE"
    REPARATION = "REPARATION"

    @property
    def label(self) -> str:
        return {"PREVENTIVE": "Préventive", "CURATIVE": "Curative", "REPARATION": "Réparation"}[self.value]
