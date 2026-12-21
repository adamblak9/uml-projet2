"""Modèle de persistance SQLAlchemy (couche infrastructure).

Les classes ORM sont volontairement séparées des entités du domaine : les
repositories assurent la traduction entre les deux mondes.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class UtilisateurORM(Base):
    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(80))
    prenom: Mapped[str] = mapped_column(String(80))
    date_naissance: Mapped[date | None] = mapped_column(Date, nullable=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    telephone: Mapped[str] = mapped_column(String(30), default="")
    adresse: Mapped[str] = mapped_column(String(255), default="")
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))
    actif: Mapped[bool] = mapped_column(default=True)
    role: Mapped[str] = mapped_column(String(20))
    date_inscription: Mapped[date | None] = mapped_column(Date, nullable=True)
    matricule: Mapped[str | None] = mapped_column(String(30), nullable=True)
    date_embauche: Mapped[date | None] = mapped_column(Date, nullable=True)

    permis: Mapped["PermisORM | None"] = relationship(
        back_populates="client", uselist=False, cascade="all, delete-orphan", lazy="selectin"
    )


class PermisORM(Base):
    __tablename__ = "permis"

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"), unique=True)
    numero: Mapped[str] = mapped_column(String(50), unique=True)
    date_delivrance: Mapped[date] = mapped_column(Date)
    date_expiration: Mapped[date] = mapped_column(Date)
    categorie: Mapped[str] = mapped_column(String(10), default="B")

    client: Mapped[UtilisateurORM] = relationship(back_populates="permis")


class CategorieORM(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    libelle: Mapped[str] = mapped_column(String(80))
    tarif_journalier: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    description: Mapped[str] = mapped_column(String(255), default="")


class VehiculeORM(Base):
    __tablename__ = "vehicules"

    id: Mapped[int] = mapped_column(primary_key=True)
    immatriculation: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    marque: Mapped[str] = mapped_column(String(60))
    modele: Mapped[str] = mapped_column(String(60))
    annee: Mapped[int]
    kilometrage_actuel: Mapped[int]
    etat: Mapped[str] = mapped_column(String(20))
    categorie_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))

    categorie: Mapped[CategorieORM] = relationship(lazy="selectin")


class OptionORM(Base):
    __tablename__ = "options_location"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    libelle: Mapped[str] = mapped_column(String(80))
    tarif_journalier: Mapped[Decimal] = mapped_column(Numeric(12, 2))


class MaintenanceORM(Base):
    __tablename__ = "maintenances"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(30), unique=True)
    vehicule_id: Mapped[int] = mapped_column(ForeignKey("vehicules.id"))
    type: Mapped[str] = mapped_column(String(20))
    date_debut: Mapped[date] = mapped_column(Date)
    date_fin_prevue: Mapped[date] = mapped_column(Date)
    date_fin_reelle: Mapped[date | None] = mapped_column(Date, nullable=True)
    description: Mapped[str] = mapped_column(Text)
    cout: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    responsable_id: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id"), nullable=True)

    vehicule: Mapped[VehiculeORM] = relationship(lazy="selectin")


class ReservationORM(Base):
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(30), unique=True)
    date_creation: Mapped[datetime] = mapped_column(DateTime)
    date_debut: Mapped[date] = mapped_column(Date)
    date_fin: Mapped[date] = mapped_column(Date)
    statut: Mapped[str] = mapped_column(String(20))
    montant_previsionnel: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    motif_refus: Mapped[str | None] = mapped_column(String(500), nullable=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"))
    vehicule_id: Mapped[int] = mapped_column(ForeignKey("vehicules.id"))

    client: Mapped[UtilisateurORM] = relationship(lazy="selectin")
    vehicule: Mapped[VehiculeORM] = relationship(lazy="selectin")
    lignes: Mapped[list["LigneOptionORM"]] = relationship(
        back_populates="reservation", cascade="all, delete-orphan", lazy="selectin"
    )


class LigneOptionORM(Base):
    __tablename__ = "lignes_option"

    id: Mapped[int] = mapped_column(primary_key=True)
    reservation_id: Mapped[int] = mapped_column(ForeignKey("reservations.id"))
    option_id: Mapped[int] = mapped_column(ForeignKey("options_location.id"))
    quantite: Mapped[int]
    tarif_journalier_applique: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    reservation: Mapped[ReservationORM] = relationship(back_populates="lignes")
    option: Mapped[OptionORM] = relationship(lazy="selectin")


class ContratORM(Base):
    __tablename__ = "contrats"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(30), unique=True)
    date_etablissement: Mapped[datetime] = mapped_column(DateTime)
    date_debut: Mapped[date] = mapped_column(Date)
    date_fin_prevue: Mapped[date] = mapped_column(Date)
    kilometrage_initial: Mapped[int]
    niveau_carburant_initial: Mapped[str] = mapped_column(String(20))
    montant_caution: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    caution_versee: Mapped[bool] = mapped_column(default=False)
    conditions_location: Mapped[str] = mapped_column(Text)
    statut: Mapped[str] = mapped_column(String(20))
    reservation_id: Mapped[int] = mapped_column(ForeignKey("reservations.id"), unique=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"))
    vehicule_id: Mapped[int] = mapped_column(ForeignKey("vehicules.id"))
    employe_id: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id"), nullable=True)

    client: Mapped[UtilisateurORM] = relationship(foreign_keys=[client_id], lazy="selectin")
    vehicule: Mapped[VehiculeORM] = relationship(lazy="selectin")
    reservation: Mapped[ReservationORM] = relationship(lazy="selectin")
    retour: Mapped["RetourORM | None"] = relationship(
        back_populates="contrat", uselist=False, cascade="all, delete-orphan", lazy="selectin"
    )
    facture: Mapped["FactureORM | None"] = relationship(
        back_populates="contrat", uselist=False, lazy="selectin"
    )


class RetourORM(Base):
    __tablename__ = "retours"

    id: Mapped[int] = mapped_column(primary_key=True)
    contrat_id: Mapped[int] = mapped_column(ForeignKey("contrats.id"), unique=True)
    date_effective: Mapped[datetime] = mapped_column(DateTime)
    kilometrage_final: Mapped[int]
    niveau_carburant_final: Mapped[str] = mapped_column(String(20))
    dommages_constates: Mapped[bool] = mapped_column(default=False)
    description_dommages: Mapped[str] = mapped_column(String(500), default="")

    contrat: Mapped[ContratORM] = relationship(back_populates="retour")


class FactureORM(Base):
    __tablename__ = "factures"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(30), unique=True)
    date_emission: Mapped[date] = mapped_column(Date)
    montant_location: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    frais_retard: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    frais_dommages: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    frais_carburant: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    montant_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    statut: Mapped[str] = mapped_column(String(30))
    contrat_id: Mapped[int] = mapped_column(ForeignKey("contrats.id"), unique=True)

    contrat: Mapped[ContratORM] = relationship(back_populates="facture", lazy="selectin")
    paiements: Mapped[list["PaiementORM"]] = relationship(
        back_populates="facture", cascade="all, delete-orphan", lazy="selectin", order_by="PaiementORM.id"
    )


class PaiementORM(Base):
    __tablename__ = "paiements"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(30), unique=True)
    facture_id: Mapped[int] = mapped_column(ForeignKey("factures.id"))
    date_paiement: Mapped[datetime] = mapped_column(DateTime)
    montant: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    mode: Mapped[str] = mapped_column(String(20))
    reference_transaction: Mapped[str | None] = mapped_column(String(80), nullable=True)

    facture: Mapped[FactureORM] = relationship(back_populates="paiements")
