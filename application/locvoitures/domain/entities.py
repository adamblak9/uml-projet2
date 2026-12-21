"""Entités et objets-valeurs du domaine (Q4 / Q9) — Python pur, sans framework."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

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
from .regles import maintenance_chevauche, nombre_jours


# --------------------------------------------------------------------------
#  Utilisateurs
# --------------------------------------------------------------------------
@dataclass(kw_only=True)
class Permis:
    numero: str
    date_delivrance: date
    date_expiration: date
    categorie: str = "B"
    id: int | None = None
    client_id: int | None = None


@dataclass(kw_only=True)
class Utilisateur:
    nom: str
    prenom: str
    email: str
    telephone: str = ""
    adresse: str = ""
    date_naissance: date | None = None
    mot_de_passe_hash: str = ""
    actif: bool = True
    id: int | None = None

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}"


@dataclass(kw_only=True)
class Client(Utilisateur):
    date_inscription: date | None = None
    permis: Permis | None = None
    role: Role = field(default=Role.CLIENT, init=False)


@dataclass(kw_only=True)
class Employe(Utilisateur):
    matricule: str | None = None
    date_embauche: date | None = None
    role: Role = field(default=Role.EMPLOYE, init=False)


@dataclass(kw_only=True)
class Responsable(Employe):
    role: Role = field(default=Role.RESPONSABLE, init=False)


# --------------------------------------------------------------------------
#  Parc automobile
# --------------------------------------------------------------------------
@dataclass
class Categorie:
    code: str
    libelle: str
    tarif_journalier: Decimal
    description: str = ""
    id: int | None = None


@dataclass
class Vehicule:
    immatriculation: str
    marque: str
    modele: str
    annee: int
    kilometrage_actuel: int
    categorie_id: int
    etat: EtatVehicule = EtatVehicule.DISPONIBLE
    id: int | None = None
    categorie: Categorie | None = None

    @property
    def designation(self) -> str:
        return f"{self.marque} {self.modele} ({self.immatriculation})"


@dataclass
class OptionLocation:
    code: str
    libelle: str
    tarif_journalier: Decimal
    id: int | None = None


@dataclass
class Maintenance:
    vehicule_id: int
    type: TypeMaintenance
    date_debut: date
    date_fin_prevue: date
    description: str
    numero: str = ""
    date_fin_reelle: date | None = None
    cout: Decimal | None = None
    responsable_id: int | None = None
    id: int | None = None
    vehicule: Vehicule | None = None

    def chevauche(self, debut: date, fin: date) -> bool:
        fin_effective = self.date_fin_reelle or self.date_fin_prevue
        return maintenance_chevauche(self.date_debut, fin_effective, debut, fin)

    def en_cours(self, aujourd_hui: date | None = None) -> bool:
        jour = aujourd_hui or date.today()
        return self.date_fin_reelle is None and self.date_debut <= jour <= self.date_fin_prevue


# --------------------------------------------------------------------------
#  Réservation
# --------------------------------------------------------------------------
@dataclass
class LigneOption:
    option_id: int
    quantite: int
    tarif_journalier_applique: Decimal
    id: int | None = None
    reservation_id: int | None = None
    option: OptionLocation | None = None

    @property
    def libelle(self) -> str:
        return self.option.libelle if self.option else f"Option #{self.option_id}"


@dataclass
class Reservation:
    client_id: int
    vehicule_id: int
    date_debut: date
    date_fin: date
    statut: StatutReservation = StatutReservation.EN_ATTENTE
    montant_previsionnel: Decimal = Decimal("0.00")
    date_creation: datetime | None = None
    numero: str = ""
    motif_refus: str | None = None
    id: int | None = None
    lignes: list[LigneOption] = field(default_factory=list)
    client: Client | None = None
    vehicule: Vehicule | None = None

    @property
    def nombre_jours(self) -> int:
        return nombre_jours(self.date_debut, self.date_fin)


# --------------------------------------------------------------------------
#  Contrat / Retour
# --------------------------------------------------------------------------
@dataclass
class Retour:
    contrat_id: int
    date_effective: datetime
    kilometrage_final: int
    niveau_carburant_final: NiveauCarburant
    dommages_constates: bool = False
    description_dommages: str = ""
    id: int | None = None


@dataclass
class Contrat:
    reservation_id: int
    client_id: int
    vehicule_id: int
    employe_id: int | None
    date_etablissement: datetime
    date_debut: date
    date_fin_prevue: date
    kilometrage_initial: int
    niveau_carburant_initial: NiveauCarburant
    montant_caution: Decimal
    caution_versee: bool
    conditions_location: str
    statut: StatutContrat
    numero: str = ""
    id: int | None = None
    client: Client | None = None
    vehicule: Vehicule | None = None
    reservation: Reservation | None = None
    retour: Retour | None = None
    facture: "Facture | None" = None


# --------------------------------------------------------------------------
#  Facturation
# --------------------------------------------------------------------------
@dataclass
class Paiement:
    facture_id: int
    montant: Decimal
    mode: ModePaiement
    date_paiement: datetime | None = None
    reference_transaction: str | None = None
    numero: str = ""
    id: int | None = None


@dataclass
class Facture:
    contrat_id: int
    date_emission: date
    montant_location: Decimal
    frais_retard: Decimal
    frais_dommages: Decimal
    frais_carburant: Decimal
    montant_total: Decimal
    statut: StatutFacture = StatutFacture.EMISE
    numero: str = ""
    id: int | None = None
    contrat: Contrat | None = None
    paiements: list[Paiement] = field(default_factory=list)

    @property
    def montant_paye(self) -> Decimal:
        return sum((p.montant for p in self.paiements), Decimal("0.00"))

    @property
    def solde_restant(self) -> Decimal:
        solde = self.montant_total - self.montant_paye
        return solde if solde > 0 else Decimal("0.00")
