"""Couche domaine : entités, énumérations, exceptions et règles métier pures."""
from .enums import (
    EtatVehicule,
    ModePaiement,
    NiveauCarburant,
    Role,
    StatutContrat,
    StatutFacture,
    StatutReservation,
    TypeMaintenance,
)
from .exceptions import (
    AuthentificationErreur,
    AutorisationRefusee,
    DateInvalide,
    ErreurMetier,
    Indisponibilite,
    PaiementRefuse,
    PermisInvalide,
)
from .entities import (
    Categorie,
    Client,
    Contrat,
    Employe,
    Facture,
    LigneOption,
    Maintenance,
    OptionLocation,
    Paiement,
    Permis,
    Reservation,
    Responsable,
    Retour,
    Utilisateur,
    Vehicule,
)

__all__ = [
    "Role", "EtatVehicule", "StatutReservation", "StatutContrat", "StatutFacture",
    "ModePaiement", "NiveauCarburant", "TypeMaintenance",
    "ErreurMetier", "DateInvalide", "Indisponibilite", "PermisInvalide", "PaiementRefuse",
    "AuthentificationErreur", "AutorisationRefusee",
    "Categorie", "Client", "Contrat", "Employe", "Facture", "LigneOption", "Maintenance",
    "OptionLocation", "Paiement", "Permis", "Reservation", "Responsable", "Retour",
    "Utilisateur", "Vehicule",
]
