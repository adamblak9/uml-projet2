"""Configuration SQLAlchemy : moteur SQLite, sessions, création du schéma."""
from __future__ import annotations

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from .orm import Base


def creer_moteur(url: str) -> Engine:
    options: dict = {"future": True}
    if url.startswith("sqlite"):
        options["connect_args"] = {"check_same_thread": False}
        if ":memory:" in url:
            options["poolclass"] = StaticPool
    moteur = create_engine(url, **options)
    if url.startswith("sqlite"):
        @event.listens_for(moteur, "connect")
        def _activer_cles_etrangeres(dbapi_connexion, _enregistrement):  # pragma: no cover - hook SQLite
            curseur = dbapi_connexion.cursor()
            curseur.execute("PRAGMA foreign_keys=ON")
            curseur.close()
    return moteur


def creer_fabrique_sessions(moteur: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=moteur, autoflush=True, expire_on_commit=False, future=True)


def initialiser_base(moteur: Engine) -> None:
    Base.metadata.create_all(moteur)
