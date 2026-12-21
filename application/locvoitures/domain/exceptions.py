"""Exceptions métier — messages destinés à l'utilisateur (en français)."""
from __future__ import annotations


class ErreurMetier(Exception):
    """Erreur de règle de gestion ou de validation fonctionnelle."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class DateInvalide(ErreurMetier):
    pass


class Indisponibilite(ErreurMetier):
    pass


class PermisInvalide(ErreurMetier):
    pass


class PaiementRefuse(ErreurMetier):
    pass


class AuthentificationErreur(ErreurMetier):
    pass


class AutorisationRefusee(ErreurMetier):
    pass
