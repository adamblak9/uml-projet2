"""Aides de validation des saisies (couche application)."""
from __future__ import annotations

import re
from datetime import date

from ..domain.exceptions import ErreurMetier

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_IMMAT = re.compile(r"^[A-Z0-9][A-Z0-9\- ]{2,19}$")


def texte_obligatoire(valeur, libelle: str, longueur_max: int = 255) -> str:
    texte = ("" if valeur is None else str(valeur)).strip()
    if not texte:
        raise ErreurMetier(f"Le champ « {libelle} » est obligatoire.")
    if len(texte) > longueur_max:
        raise ErreurMetier(f"Le champ « {libelle} » ne doit pas dépasser {longueur_max} caractères.")
    return texte


def email_valide(valeur: str) -> str:
    email = (valeur or "").strip().lower()
    if not _EMAIL.match(email) or len(email) > 160:
        raise ErreurMetier("L'adresse email n'est pas valide.")
    return email


def immatriculation_valide(valeur: str) -> str:
    immat = " ".join((valeur or "").strip().upper().split())
    if not _IMMAT.match(immat):
        raise ErreurMetier("L'immatriculation n'est pas valide (ex. 12345-A-6).")
    return immat


def parser_date(valeur, libelle: str, obligatoire: bool = True) -> date | None:
    if isinstance(valeur, date):
        return valeur
    texte = (valeur or "").strip() if isinstance(valeur, str) else ""
    if not texte:
        if obligatoire:
            raise ErreurMetier(f"La date « {libelle} » est obligatoire.")
        return None
    try:
        return date.fromisoformat(texte)
    except ValueError:
        raise ErreurMetier(f"La date « {libelle} » n'est pas valide (format attendu : AAAA-MM-JJ).")


def parser_entier(valeur, libelle: str, minimum: int | None = None, maximum: int | None = None) -> int:
    try:
        nombre = int(str(valeur).strip())
    except (TypeError, ValueError):
        raise ErreurMetier(f"Le champ « {libelle} » doit être un nombre entier.")
    if minimum is not None and nombre < minimum:
        raise ErreurMetier(f"Le champ « {libelle} » doit être supérieur ou égal à {minimum}.")
    if maximum is not None and nombre > maximum:
        raise ErreurMetier(f"Le champ « {libelle} » doit être inférieur ou égal à {maximum}.")
    return nombre
