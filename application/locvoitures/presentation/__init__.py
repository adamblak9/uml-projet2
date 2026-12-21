"""Couche présentation : fabrique Flask, blueprints, templates Jinja2 et CSS."""
from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for
from sqlalchemy import func, select

from ..domain.exceptions import ErreurMetier
from ..infrastructure import orm
from ..infrastructure.assemblage import construire_services
from ..infrastructure.db import creer_fabrique_sessions, creer_moteur, initialiser_base
from ..infrastructure.seed import donnees_demo
from .aides import (
    est_staff,
    filtre_badge,
    filtre_datefr,
    filtre_datetimefr,
    filtre_dh,
    filtre_initiales,
    services,
    utilisateur_courant,
)
from .routes_auth import auth_bp
from .routes_contrats import contrats_bp
from .routes_factures import factures_bp
from .routes_parc import parc_bp
from .routes_principal import principal_bp
from .routes_reservations import reservations_bp


def creer_application(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    dossier_application = Path(__file__).resolve().parent.parent.parent
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("LOCVOITURES_SECRET", "dev-secret-locvoitures-a-changer"),
        BASE_DE_DONNEES=os.environ.get("LOCVOITURES_DB", str(dossier_application / "data" / "locvoitures.db")),
        DATABASE_URL=None,
        AUTO_SEED=True,
    )
    if config:
        app.config.update(config)

    if app.config.get("DATABASE_URL"):
        url = app.config["DATABASE_URL"]
    else:
        chemin = Path(app.config["BASE_DE_DONNEES"])
        if not chemin.is_absolute():
            chemin = (dossier_application / chemin).resolve()
        chemin.parent.mkdir(parents=True, exist_ok=True)
        url = "sqlite+pysqlite:///" + chemin.as_posix()

    moteur = creer_moteur(url)
    initialiser_base(moteur)
    fabrique = creer_fabrique_sessions(moteur)
    app.extensions["moteur"] = moteur
    app.extensions["fabrique_sessions"] = fabrique

    if app.config.get("AUTO_SEED"):
        with fabrique() as session:
            existants = session.scalar(select(func.count()).select_from(orm.UtilisateurORM)) or 0
            if existants == 0:
                donnees_demo(construire_services(session), session)

    # ------------------------------------------------------------------ cycle de vie d'une requête
    @app.before_request
    def ouvrir_session():
        g.db = fabrique()

    @app.teardown_appcontext
    def fermer_session(exception=None):
        session = g.pop("db", None)
        if session is None:
            return
        try:
            if exception is None:
                session.commit()
            else:
                session.rollback()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    # ------------------------------------------------------------------ filtres et variables de templates
    app.jinja_env.filters["dh"] = filtre_dh
    app.jinja_env.filters["datefr"] = filtre_datefr
    app.jinja_env.filters["datetimefr"] = filtre_datetimefr
    app.jinja_env.filters["badge"] = filtre_badge
    app.jinja_env.filters["initiales"] = filtre_initiales

    @app.context_processor
    def injecter_contexte():
        return {
            "utilisateur": utilisateur_courant(),
            "est_staff": est_staff,
            "annee_courante": date.today().year,
            "aujourd_hui": date.today(),
        }

    # ------------------------------------------------------------------ blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(principal_bp)
    app.register_blueprint(parc_bp)
    app.register_blueprint(reservations_bp)
    app.register_blueprint(contrats_bp)
    app.register_blueprint(factures_bp)

    # ------------------------------------------------------------------ erreurs
    @app.errorhandler(ErreurMetier)
    def gerer_erreur_metier(exc):
        g.db.rollback()
        return render_template("erreur.html", code=400, titre="Action impossible", message=exc.message), 400

    @app.errorhandler(403)
    def erreur_403(_exc):
        return render_template(
            "erreur.html", code=403, titre="Accès refusé",
            message="Vous n'avez pas les droits nécessaires pour accéder à cette page.",
        ), 403

    @app.errorhandler(404)
    def erreur_404(_exc):
        return render_template(
            "erreur.html", code=404, titre="Page introuvable",
            message="La page ou l'élément demandé n'existe pas.",
        ), 404

    @app.errorhandler(500)
    def erreur_500(_exc):
        if "db" in g:
            g.db.rollback()
        return render_template(
            "erreur.html", code=500, titre="Erreur interne",
            message="Une erreur inattendue s'est produite. L'action n'a pas été enregistrée.",
        ), 500

    return app
