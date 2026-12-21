"""Règles de calcul et de validation du domaine (RG01–RG15, H3–H6, H11)."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from .enums import NiveauCarburant, StatutFacture
from .exceptions import DateInvalide, ErreurMetier, PermisInvalide

CENTIMES = Decimal("0.00")


def arrondir(valeur) -> Decimal:
    """Convertit un montant en Decimal arrondi à 2 décimales."""
    try:
        if isinstance(valeur, Decimal):
            d = valeur
        elif valeur is None or (isinstance(valeur, str) and not valeur.strip()):
            raise InvalidOperation
        else:
            d = Decimal(str(valeur).replace(",", ".").strip())
    except (InvalidOperation, ValueError):
        raise ErreurMetier("Montant invalide.")
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def verifier_dates(date_debut: date, date_fin: date) -> None:
    """RG05 : la date de fin est strictement postérieure à la date de début."""
    if date_debut is None or date_fin is None:
        raise DateInvalide("Les deux dates sont obligatoires.")
    if date_fin <= date_debut:
        raise DateInvalide("La date de fin doit être strictement postérieure à la date de début (RG05).")


def periodes_chevauchent(debut1: date, fin1: date, debut2: date, fin2: date) -> bool:
    """H3 : périodes [debut, fin[ — chevauchement si d1 < f2 et d2 < f1."""
    return debut1 < fin2 and debut2 < fin1


def maintenance_chevauche(debut_m: date, fin_m: date, debut: date, fin: date) -> bool:
    """Une maintenance occupe [debut_m, fin_m] inclusif ; la location occupe [debut, fin[."""
    return debut <= fin_m and debut_m < fin


def nombre_jours(date_debut: date, date_fin: date) -> int:
    """H4 : durée facturée = dateFin − dateDébut (nombre de nuits)."""
    return (date_fin - date_debut).days


def calculer_montant_previsionnel(tarif_journalier, jours: int, lignes=()) -> Decimal:
    """H5 : tarif × jours + Σ(tarif option × quantité × jours)."""
    total = arrondir(tarif_journalier) * jours
    for tarif_option, quantite in lignes:
        total += arrondir(tarif_option) * quantite * jours
    return arrondir(total)


def permis_valide(permis, date_reference: date) -> bool:
    return permis is not None and permis.date_expiration > date_reference


def verifier_permis(permis, date_reference: date) -> None:
    """RG09 : un permis valide est obligatoire pour établir un contrat."""
    if permis is None:
        raise PermisInvalide(
            "Aucun permis de conduire n'est enregistré pour ce client : le permis est obligatoire pour établir un contrat (RG09)."
        )
    if permis.date_expiration <= date_reference:
        raise PermisInvalide(
            f"Le permis de conduire a expiré le {permis.date_expiration.strftime('%d/%m/%Y')} : "
            "un permis valide est obligatoire pour établir un contrat (RG09)."
        )


def jours_retard(date_effective, date_fin_prevue: date) -> int:
    """H6 : jours de retard = date effective − date de fin prévue (0 si à l'heure)."""
    jour = date_effective.date() if isinstance(date_effective, datetime) else date_effective
    return max(0, (jour - date_fin_prevue).days)


def calculer_frais_retard(date_effective, date_fin_prevue: date, tarif_journalier) -> Decimal:
    """RG13 / H6 : tarif journalier de la catégorie × nombre de jours de retard."""
    return arrondir(arrondir(tarif_journalier) * jours_retard(date_effective, date_fin_prevue))


def calculer_frais_carburant(niveau_initial: NiveauCarburant, niveau_final: NiveauCarburant, tarif_journalier) -> Decimal:
    """H11 : carburant manquant = quarts manquants × ¼ du tarif journalier."""
    manquants = max(0, niveau_initial.quarts - niveau_final.quarts)
    return arrondir(arrondir(tarif_journalier) * Decimal(manquants) / Decimal(4))


def calculer_total_facture(montant_location, frais_retard=0, frais_dommages=0, frais_carburant=0) -> Decimal:
    return arrondir(arrondir(montant_location) + arrondir(frais_retard) + arrondir(frais_dommages) + arrondir(frais_carburant))


def statut_facture_apres_paiement(montant_total, montant_paye) -> StatutFacture:
    """RG12 : EMISE → PARTIELLEMENT_REGLEE → REGLEE."""
    total, paye = arrondir(montant_total), arrondir(montant_paye)
    if paye >= total and total > 0:
        return StatutFacture.REGLEE
    if paye > 0:
        return StatutFacture.PARTIELLEMENT_REGLEE
    return StatutFacture.EMISE
