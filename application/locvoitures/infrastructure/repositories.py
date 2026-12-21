"""Implémentations SQLAlchemy des repositories (couche infrastructure)."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..domain.entities import (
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
from ..domain.enums import (
    EtatVehicule,
    ModePaiement,
    NiveauCarburant,
    Role,
    StatutContrat,
    StatutFacture,
    StatutReservation,
    TypeMaintenance,
)
from ..domain.exceptions import ErreurMetier
from . import orm as m


# --------------------------------------------------------------------------
#  Traduction ORM -> domaine
# --------------------------------------------------------------------------
def _decimal(valeur) -> Decimal:
    if valeur is None:
        return Decimal("0.00")
    return Decimal(str(valeur)).quantize(Decimal("0.01"))


def _vers_permis(o: m.PermisORM) -> Permis:
    return Permis(
        id=o.id, client_id=o.client_id, numero=o.numero, date_delivrance=o.date_delivrance,
        date_expiration=o.date_expiration, categorie=o.categorie or "B",
    )


def _vers_utilisateur(o: m.UtilisateurORM) -> Utilisateur:
    role = Role(o.role)
    commun = dict(
        id=o.id, nom=o.nom, prenom=o.prenom, email=o.email, telephone=o.telephone or "",
        adresse=o.adresse or "", date_naissance=o.date_naissance,
        mot_de_passe_hash=o.mot_de_passe_hash, actif=o.actif,
    )
    if role == Role.CLIENT:
        return Client(
            **commun, date_inscription=o.date_inscription,
            permis=_vers_permis(o.permis) if o.permis is not None else None,
        )
    if role == Role.RESPONSABLE:
        return Responsable(**commun, matricule=o.matricule, date_embauche=o.date_embauche)
    return Employe(**commun, matricule=o.matricule, date_embauche=o.date_embauche)


def _vers_categorie(o: m.CategorieORM) -> Categorie:
    return Categorie(
        id=o.id, code=o.code, libelle=o.libelle, tarif_journalier=_decimal(o.tarif_journalier),
        description=o.description or "",
    )


def _vers_vehicule(o: m.VehiculeORM) -> Vehicule:
    return Vehicule(
        id=o.id, immatriculation=o.immatriculation, marque=o.marque, modele=o.modele,
        annee=o.annee, kilometrage_actuel=o.kilometrage_actuel, etat=EtatVehicule(o.etat),
        categorie_id=o.categorie_id, categorie=_vers_categorie(o.categorie) if o.categorie is not None else None,
    )


def _vers_option(o: m.OptionORM) -> OptionLocation:
    return OptionLocation(id=o.id, code=o.code, libelle=o.libelle, tarif_journalier=_decimal(o.tarif_journalier))


def _vers_maintenance(o: m.MaintenanceORM) -> Maintenance:
    return Maintenance(
        id=o.id, numero=o.numero, vehicule_id=o.vehicule_id, type=TypeMaintenance(o.type),
        date_debut=o.date_debut, date_fin_prevue=o.date_fin_prevue, date_fin_reelle=o.date_fin_reelle,
        description=o.description, cout=_decimal(o.cout) if o.cout is not None else None,
        responsable_id=o.responsable_id, vehicule=_vers_vehicule(o.vehicule) if o.vehicule is not None else None,
    )


def _vers_ligne(o: m.LigneOptionORM) -> LigneOption:
    return LigneOption(
        id=o.id, reservation_id=o.reservation_id, option_id=o.option_id, quantite=o.quantite,
        tarif_journalier_applique=_decimal(o.tarif_journalier_applique),
        option=_vers_option(o.option) if o.option is not None else None,
    )


def _vers_reservation(o: m.ReservationORM) -> Reservation:
    return Reservation(
        id=o.id, numero=o.numero, date_creation=o.date_creation, date_debut=o.date_debut,
        date_fin=o.date_fin, statut=StatutReservation(o.statut),
        montant_previsionnel=_decimal(o.montant_previsionnel), motif_refus=o.motif_refus,
        client_id=o.client_id, vehicule_id=o.vehicule_id,
        lignes=[_vers_ligne(ligne) for ligne in o.lignes],
        client=_vers_utilisateur(o.client) if o.client is not None else None,
        vehicule=_vers_vehicule(o.vehicule) if o.vehicule is not None else None,
    )


def _vers_retour(o: m.RetourORM) -> Retour:
    return Retour(
        id=o.id, contrat_id=o.contrat_id, date_effective=o.date_effective,
        kilometrage_final=o.kilometrage_final, niveau_carburant_final=NiveauCarburant(o.niveau_carburant_final),
        dommages_constates=o.dommages_constates, description_dommages=o.description_dommages or "",
    )


def _vers_paiement(o: m.PaiementORM) -> Paiement:
    return Paiement(
        id=o.id, numero=o.numero, facture_id=o.facture_id, date_paiement=o.date_paiement,
        montant=_decimal(o.montant), mode=ModePaiement(o.mode),
        reference_transaction=o.reference_transaction,
    )


def _vers_facture(o: m.FactureORM, *, avec_contrat: bool = True) -> Facture:
    contrat = None
    if avec_contrat and o.contrat is not None:
        contrat = _vers_contrat(o.contrat, avec_facture=False, avec_reservation=False, avec_retour=False)
    return Facture(
        id=o.id, numero=o.numero, contrat_id=o.contrat_id, date_emission=o.date_emission,
        montant_location=_decimal(o.montant_location), frais_retard=_decimal(o.frais_retard),
        frais_dommages=_decimal(o.frais_dommages), frais_carburant=_decimal(o.frais_carburant),
        montant_total=_decimal(o.montant_total), statut=StatutFacture(o.statut), contrat=contrat,
        paiements=[_vers_paiement(p) for p in o.paiements],
    )


def _vers_contrat(o: m.ContratORM, *, avec_facture: bool = True, avec_reservation: bool = True,
                  avec_retour: bool = True) -> Contrat:
    contrat = Contrat(
        id=o.id, numero=o.numero, reservation_id=o.reservation_id, client_id=o.client_id,
        vehicule_id=o.vehicule_id, employe_id=o.employe_id, date_etablissement=o.date_etablissement,
        date_debut=o.date_debut, date_fin_prevue=o.date_fin_prevue, kilometrage_initial=o.kilometrage_initial,
        niveau_carburant_initial=NiveauCarburant(o.niveau_carburant_initial),
        montant_caution=_decimal(o.montant_caution), caution_versee=o.caution_versee,
        conditions_location=o.conditions_location, statut=StatutContrat(o.statut),
        client=_vers_utilisateur(o.client) if o.client is not None else None,
        vehicule=_vers_vehicule(o.vehicule) if o.vehicule is not None else None,
    )
    if avec_reservation and o.reservation is not None:
        contrat.reservation = _vers_reservation(o.reservation)
    if avec_retour and o.retour is not None:
        contrat.retour = _vers_retour(o.retour)
    if avec_facture and o.facture is not None:
        contrat.facture = _vers_facture(o.facture, avec_contrat=False)
    return contrat


# --------------------------------------------------------------------------
#  Utilisateurs et permis
# --------------------------------------------------------------------------
class DepotUtilisateursSQLAlchemy:
    def __init__(self, session: Session):
        self.session = session

    def trouver_par_email(self, email: str) -> Utilisateur | None:
        o = self.session.scalar(
            select(m.UtilisateurORM).where(func.lower(m.UtilisateurORM.email) == (email or "").strip().lower())
        )
        return _vers_utilisateur(o) if o is not None else None

    def trouver_par_id(self, utilisateur_id: int) -> Utilisateur | None:
        o = self.session.get(m.UtilisateurORM, utilisateur_id)
        return _vers_utilisateur(o) if o is not None else None

    def lister_clients(self) -> list[Client]:
        lignes = self.session.scalars(
            select(m.UtilisateurORM).where(m.UtilisateurORM.role == Role.CLIENT.value)
            .order_by(m.UtilisateurORM.nom, m.UtilisateurORM.prenom)
        ).all()
        return [_vers_utilisateur(o) for o in lignes]  # type: ignore[misc]

    def lister_employes(self) -> list[Employe]:
        lignes = self.session.scalars(
            select(m.UtilisateurORM)
            .where(m.UtilisateurORM.role.in_([Role.EMPLOYE.value, Role.RESPONSABLE.value]))
            .order_by(m.UtilisateurORM.nom, m.UtilisateurORM.prenom)
        ).all()
        return [_vers_utilisateur(o) for o in lignes]  # type: ignore[misc]

    def creer_client(self, client: Client, mot_de_passe_hash: str) -> Client:
        o = m.UtilisateurORM(
            nom=client.nom, prenom=client.prenom, date_naissance=client.date_naissance, email=client.email,
            telephone=client.telephone, adresse=client.adresse, mot_de_passe_hash=mot_de_passe_hash,
            actif=True, role=Role.CLIENT.value, date_inscription=client.date_inscription or date.today(),
        )
        self.session.add(o)
        self.session.flush()
        return _vers_utilisateur(o)  # type: ignore[return-value]

    def creer_employe(self, employe: Employe, mot_de_passe_hash: str) -> Employe:
        o = m.UtilisateurORM(
            nom=employe.nom, prenom=employe.prenom, date_naissance=employe.date_naissance, email=employe.email,
            telephone=employe.telephone, adresse=employe.adresse, mot_de_passe_hash=mot_de_passe_hash,
            actif=True, role=employe.role.value, matricule=employe.matricule, date_embauche=employe.date_embauche,
        )
        self.session.add(o)
        self.session.flush()
        return _vers_utilisateur(o)  # type: ignore[return-value]

    def modifier_client(self, client: Client) -> Client:
        o = self.session.get(m.UtilisateurORM, client.id)
        if o is None:
            raise ErreurMetier("Client introuvable.")
        o.nom, o.prenom, o.telephone, o.adresse = client.nom, client.prenom, client.telephone, client.adresse
        o.date_naissance = client.date_naissance
        self.session.flush()
        return _vers_utilisateur(o)  # type: ignore[return-value]

    def enregistrer_permis(self, client_id: int, permis: Permis) -> Permis:
        client = self.session.get(m.UtilisateurORM, client_id)
        if client is None:
            raise ErreurMetier("Client introuvable.")
        existant = self.session.scalar(select(m.PermisORM).where(m.PermisORM.numero == permis.numero))
        if existant is not None and existant.client_id != client_id:
            raise ErreurMetier(f"Le numéro de permis « {permis.numero} » est déjà enregistré pour un autre client.")
        o = self.session.scalar(select(m.PermisORM).where(m.PermisORM.client_id == client_id))
        if o is None:
            o = m.PermisORM(client_id=client_id, numero=permis.numero)
            self.session.add(o)
        o.numero, o.date_delivrance, o.date_expiration = permis.numero, permis.date_delivrance, permis.date_expiration
        o.categorie = permis.categorie
        client.permis = o  # garde la relation cohérente dans la session courante
        self.session.flush()
        return _vers_permis(o)

    def compter_clients(self) -> int:
        return int(self.session.scalar(
            select(func.count()).select_from(m.UtilisateurORM).where(m.UtilisateurORM.role == Role.CLIENT.value)
        ) or 0)


# --------------------------------------------------------------------------
#  Parc : catégories, véhicules, options, maintenances
# --------------------------------------------------------------------------
class DepotParcSQLAlchemy:
    def __init__(self, session: Session):
        self.session = session

    # ---- catégories
    def lister_categories(self) -> list[Categorie]:
        lignes = self.session.scalars(select(m.CategorieORM).order_by(m.CategorieORM.tarif_journalier)).all()
        return [_vers_categorie(o) for o in lignes]

    def trouver_categorie(self, categorie_id: int) -> Categorie | None:
        o = self.session.get(m.CategorieORM, categorie_id)
        return _vers_categorie(o) if o is not None else None

    def trouver_categorie_par_code(self, code: str) -> Categorie | None:
        o = self.session.scalar(select(m.CategorieORM).where(m.CategorieORM.code == code))
        return _vers_categorie(o) if o is not None else None

    def enregistrer_categorie(self, categorie: Categorie) -> Categorie:
        if categorie.id is None:
            o = m.CategorieORM(code=categorie.code, libelle=categorie.libelle,
                               tarif_journalier=categorie.tarif_journalier, description=categorie.description)
            self.session.add(o)
        else:
            o = self.session.get(m.CategorieORM, categorie.id)
            if o is None:
                raise ErreurMetier("Catégorie introuvable.")
            o.code, o.libelle = categorie.code, categorie.libelle
            o.tarif_journalier, o.description = categorie.tarif_journalier, categorie.description
        self.session.flush()
        return _vers_categorie(o)

    # ---- véhicules
    def lister_vehicules(self) -> list[Vehicule]:
        lignes = self.session.scalars(
            select(m.VehiculeORM).order_by(m.VehiculeORM.categorie_id, m.VehiculeORM.immatriculation)
        ).all()
        return [_vers_vehicule(o) for o in lignes]

    def trouver_vehicule(self, vehicule_id: int) -> Vehicule | None:
        o = self.session.get(m.VehiculeORM, vehicule_id)
        return _vers_vehicule(o) if o is not None else None

    def trouver_vehicule_par_immatriculation(self, immatriculation: str) -> Vehicule | None:
        o = self.session.scalar(select(m.VehiculeORM).where(m.VehiculeORM.immatriculation == immatriculation))
        return _vers_vehicule(o) if o is not None else None

    def enregistrer_vehicule(self, vehicule: Vehicule) -> Vehicule:
        if vehicule.id is None:
            o = m.VehiculeORM(
                immatriculation=vehicule.immatriculation, marque=vehicule.marque, modele=vehicule.modele,
                annee=vehicule.annee, kilometrage_actuel=vehicule.kilometrage_actuel,
                etat=vehicule.etat.value, categorie_id=vehicule.categorie_id,
            )
            self.session.add(o)
        else:
            o = self.session.get(m.VehiculeORM, vehicule.id)
            if o is None:
                raise ErreurMetier("Véhicule introuvable.")
            o.immatriculation, o.marque, o.modele = vehicule.immatriculation, vehicule.marque, vehicule.modele
            o.annee, o.kilometrage_actuel = vehicule.annee, vehicule.kilometrage_actuel
            o.etat, o.categorie_id = vehicule.etat.value, vehicule.categorie_id
        self.session.flush()
        return self.trouver_vehicule(o.id)  # type: ignore[return-value]

    def changer_etat_vehicule(self, vehicule_id: int, etat: EtatVehicule) -> None:
        o = self.session.get(m.VehiculeORM, vehicule_id)
        if o is None:
            raise ErreurMetier("Véhicule introuvable.")
        o.etat = etat.value
        self.session.flush()

    def vehicule_utilise(self, vehicule_id: int) -> bool:
        for modele in (m.ReservationORM, m.ContratORM, m.MaintenanceORM):
            total = self.session.scalar(
                select(func.count()).select_from(modele).where(modele.vehicule_id == vehicule_id)
            )
            if total:
                return True
        return False

    def supprimer_vehicule(self, vehicule_id: int) -> None:
        o = self.session.get(m.VehiculeORM, vehicule_id)
        if o is not None:
            self.session.delete(o)
            self.session.flush()

    # ---- options
    def lister_options(self) -> list[OptionLocation]:
        lignes = self.session.scalars(select(m.OptionORM).order_by(m.OptionORM.libelle)).all()
        return [_vers_option(o) for o in lignes]

    def trouver_option(self, option_id: int) -> OptionLocation | None:
        o = self.session.get(m.OptionORM, option_id)
        return _vers_option(o) if o is not None else None

    def enregistrer_option(self, option: OptionLocation) -> OptionLocation:
        if option.id is None:
            o = m.OptionORM(code=option.code, libelle=option.libelle, tarif_journalier=option.tarif_journalier)
            self.session.add(o)
        else:
            o = self.session.get(m.OptionORM, option.id)
            if o is None:
                raise ErreurMetier("Option introuvable.")
            o.code, o.libelle, o.tarif_journalier = option.code, option.libelle, option.tarif_journalier
        self.session.flush()
        return _vers_option(o)

    # ---- maintenances
    def lister_maintenances(self) -> list[Maintenance]:
        lignes = self.session.scalars(
            select(m.MaintenanceORM).order_by(m.MaintenanceORM.date_debut.desc(), m.MaintenanceORM.id.desc())
        ).all()
        return [_vers_maintenance(o) for o in lignes]

    def trouver_maintenance(self, maintenance_id: int) -> Maintenance | None:
        o = self.session.get(m.MaintenanceORM, maintenance_id)
        return _vers_maintenance(o) if o is not None else None

    def ajouter_maintenance(self, maintenance: Maintenance) -> Maintenance:
        o = m.MaintenanceORM(
            numero="", vehicule_id=maintenance.vehicule_id, type=maintenance.type.value,
            date_debut=maintenance.date_debut, date_fin_prevue=maintenance.date_fin_prevue,
            date_fin_reelle=maintenance.date_fin_reelle, description=maintenance.description,
            cout=maintenance.cout, responsable_id=maintenance.responsable_id,
        )
        self.session.add(o)
        self.session.flush()
        o.numero = f"MNT-{maintenance.date_debut.year}-{o.id:04d}"
        self.session.flush()
        return self.trouver_maintenance(o.id)  # type: ignore[return-value]

    def enregistrer_maintenance(self, maintenance: Maintenance) -> Maintenance:
        o = self.session.get(m.MaintenanceORM, maintenance.id)
        if o is None:
            raise ErreurMetier("Maintenance introuvable.")
        o.date_fin_reelle, o.cout = maintenance.date_fin_reelle, maintenance.cout
        o.description = maintenance.description
        self.session.flush()
        return _vers_maintenance(o)


# --------------------------------------------------------------------------
#  Réservations
# --------------------------------------------------------------------------
class DepotReservationsSQLAlchemy:
    def __init__(self, session: Session):
        self.session = session

    def ajouter(self, reservation: Reservation) -> Reservation:
        creation = reservation.date_creation or datetime.now()
        o = m.ReservationORM(
            numero="", date_creation=creation, date_debut=reservation.date_debut, date_fin=reservation.date_fin,
            statut=reservation.statut.value, montant_previsionnel=reservation.montant_previsionnel,
            motif_refus=reservation.motif_refus, client_id=reservation.client_id,
            vehicule_id=reservation.vehicule_id,
        )
        self.session.add(o)
        self.session.flush()
        o.numero = f"RES-{creation.year}-{o.id:04d}"
        for ligne in reservation.lignes:
            self.session.add(m.LigneOptionORM(
                reservation_id=o.id, option_id=ligne.option_id, quantite=ligne.quantite,
                tarif_journalier_applique=ligne.tarif_journalier_applique,
            ))
        self.session.flush()
        return self.trouver(o.id)  # type: ignore[return-value]

    def trouver(self, reservation_id: int) -> Reservation | None:
        o = self.session.get(m.ReservationORM, reservation_id)
        return _vers_reservation(o) if o is not None else None

    def lister_toutes(self) -> list[Reservation]:
        lignes = self.session.scalars(
            select(m.ReservationORM).order_by(m.ReservationORM.date_creation.desc(), m.ReservationORM.id.desc())
        ).all()
        return [_vers_reservation(o) for o in lignes]

    def lister_par_client(self, client_id: int) -> list[Reservation]:
        lignes = self.session.scalars(
            select(m.ReservationORM).where(m.ReservationORM.client_id == client_id)
            .order_by(m.ReservationORM.date_creation.desc(), m.ReservationORM.id.desc())
        ).all()
        return [_vers_reservation(o) for o in lignes]

    def reservations_chevauchantes(
        self, vehicule_id: int, debut: date, fin: date,
        statut: StatutReservation, exclure_id: int | None = None,
    ) -> list[Reservation]:
        requete = select(m.ReservationORM).where(
            m.ReservationORM.vehicule_id == vehicule_id,
            m.ReservationORM.statut == statut.value,
            m.ReservationORM.date_debut < fin,
            m.ReservationORM.date_fin > debut,
        )
        if exclure_id is not None:
            requete = requete.where(m.ReservationORM.id != exclure_id)
        lignes = self.session.scalars(requete.order_by(m.ReservationORM.date_debut)).all()
        return [_vers_reservation(o) for o in lignes]

    def enregistrer(self, reservation: Reservation) -> Reservation:
        o = self.session.get(m.ReservationORM, reservation.id)
        if o is None:
            raise ErreurMetier("Réservation introuvable.")
        o.statut, o.motif_refus = reservation.statut.value, reservation.motif_refus
        self.session.flush()
        return self.trouver(o.id)  # type: ignore[return-value]


# --------------------------------------------------------------------------
#  Contrats et retours
# --------------------------------------------------------------------------
class DepotContratsSQLAlchemy:
    def __init__(self, session: Session):
        self.session = session

    def ajouter(self, contrat: Contrat) -> Contrat:
        o = m.ContratORM(
            numero="", date_etablissement=contrat.date_etablissement, date_debut=contrat.date_debut,
            date_fin_prevue=contrat.date_fin_prevue, kilometrage_initial=contrat.kilometrage_initial,
            niveau_carburant_initial=contrat.niveau_carburant_initial.value,
            montant_caution=contrat.montant_caution, caution_versee=bool(contrat.caution_versee),
            conditions_location=contrat.conditions_location, statut=contrat.statut.value,
            reservation_id=contrat.reservation_id, client_id=contrat.client_id,
            vehicule_id=contrat.vehicule_id, employe_id=contrat.employe_id,
        )
        self.session.add(o)
        self.session.flush()
        o.numero = f"CTR-{contrat.date_etablissement.year}-{o.id:04d}"
        self.session.flush()
        return self.trouver(o.id)  # type: ignore[return-value]

    def trouver(self, contrat_id: int) -> Contrat | None:
        o = self.session.get(m.ContratORM, contrat_id)
        return _vers_contrat(o) if o is not None else None

    def trouver_par_reservation(self, reservation_id: int) -> Contrat | None:
        o = self.session.scalar(select(m.ContratORM).where(m.ContratORM.reservation_id == reservation_id))
        return _vers_contrat(o) if o is not None else None

    def contrat_actif_par_vehicule(self, vehicule_id: int, exclure_id: int | None = None) -> Contrat | None:
        requete = select(m.ContratORM).where(
            m.ContratORM.vehicule_id == vehicule_id, m.ContratORM.statut == StatutContrat.ACTIF.value
        )
        if exclure_id is not None:
            requete = requete.where(m.ContratORM.id != exclure_id)
        o = self.session.scalars(requete.order_by(m.ContratORM.id)).first()
        return _vers_contrat(o) if o is not None else None

    def lister_tous(self) -> list[Contrat]:
        lignes = self.session.scalars(
            select(m.ContratORM).order_by(m.ContratORM.date_etablissement.desc(), m.ContratORM.id.desc())
        ).all()
        return [_vers_contrat(o) for o in lignes]

    def lister_par_client(self, client_id: int) -> list[Contrat]:
        lignes = self.session.scalars(
            select(m.ContratORM).where(m.ContratORM.client_id == client_id)
            .order_by(m.ContratORM.date_etablissement.desc(), m.ContratORM.id.desc())
        ).all()
        return [_vers_contrat(o) for o in lignes]

    def enregistrer(self, contrat: Contrat) -> Contrat:
        o = self.session.get(m.ContratORM, contrat.id)
        if o is None:
            raise ErreurMetier("Contrat introuvable.")
        o.statut = contrat.statut.value
        o.caution_versee = bool(contrat.caution_versee)
        o.conditions_location = contrat.conditions_location
        self.session.flush()
        return self.trouver(o.id)  # type: ignore[return-value]

    def ajouter_retour(self, retour: Retour) -> Retour:
        o = m.RetourORM(
            contrat_id=retour.contrat_id, date_effective=retour.date_effective,
            kilometrage_final=retour.kilometrage_final,
            niveau_carburant_final=retour.niveau_carburant_final.value,
            dommages_constates=bool(retour.dommages_constates),
            description_dommages=retour.description_dommages or "",
        )
        self.session.add(o)
        self.session.flush()
        return _vers_retour(o)


# --------------------------------------------------------------------------
#  Factures et paiements
# --------------------------------------------------------------------------
class DepotFacturesSQLAlchemy:
    def __init__(self, session: Session):
        self.session = session

    def ajouter(self, facture: Facture) -> Facture:
        o = m.FactureORM(
            numero="", date_emission=facture.date_emission, montant_location=facture.montant_location,
            frais_retard=facture.frais_retard, frais_dommages=facture.frais_dommages,
            frais_carburant=facture.frais_carburant, montant_total=facture.montant_total,
            statut=facture.statut.value, contrat_id=facture.contrat_id,
        )
        self.session.add(o)
        self.session.flush()
        o.numero = f"FAC-{facture.date_emission.year}-{o.id:04d}"
        self.session.flush()
        return self.trouver(o.id)  # type: ignore[return-value]

    def trouver(self, facture_id: int) -> Facture | None:
        o = self.session.get(m.FactureORM, facture_id)
        return _vers_facture(o) if o is not None else None

    def trouver_par_contrat(self, contrat_id: int) -> Facture | None:
        o = self.session.scalar(select(m.FactureORM).where(m.FactureORM.contrat_id == contrat_id))
        return _vers_facture(o) if o is not None else None

    def lister_toutes(self) -> list[Facture]:
        lignes = self.session.scalars(
            select(m.FactureORM).order_by(m.FactureORM.date_emission.desc(), m.FactureORM.id.desc())
        ).all()
        return [_vers_facture(o) for o in lignes]

    def lister_par_client(self, client_id: int) -> list[Facture]:
        lignes = self.session.scalars(
            select(m.FactureORM).join(m.ContratORM, m.FactureORM.contrat_id == m.ContratORM.id)
            .where(m.ContratORM.client_id == client_id)
            .order_by(m.FactureORM.date_emission.desc(), m.FactureORM.id.desc())
        ).all()
        return [_vers_facture(o) for o in lignes]

    def ajouter_paiement(self, paiement: Paiement) -> Paiement:
        date_paiement = paiement.date_paiement or datetime.now()
        o = m.PaiementORM(
            numero="", facture_id=paiement.facture_id, date_paiement=date_paiement,
            montant=paiement.montant, mode=paiement.mode.value,
            reference_transaction=paiement.reference_transaction,
        )
        self.session.add(o)
        self.session.flush()
        o.numero = f"PAY-{date_paiement.year}-{o.id:04d}"
        self.session.flush()
        return _vers_paiement(o)

    def enregistrer(self, facture: Facture) -> Facture:
        o = self.session.get(m.FactureORM, facture.id)
        if o is None:
            raise ErreurMetier("Facture introuvable.")
        o.statut = facture.statut.value
        self.session.flush()
        return self.trouver(o.id)  # type: ignore[return-value]
