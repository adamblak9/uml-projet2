#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Point d'entrée de l'application LocVoitures.

Usage :
    python run.py                 # démarre le serveur sur http://127.0.0.1:5000
    python run.py --reset         # supprime la base SQLite puis la recrée avec les données de démo
    python run.py --port 8080     # autre port
"""
from __future__ import annotations

import argparse
from pathlib import Path

RACINE = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Application de gestion d'une agence de location de voitures.")
    parser.add_argument("--port", type=int, default=5000, help="Port HTTP (défaut : 5000).")
    parser.add_argument("--host", default="127.0.0.1", help="Adresse d'écoute (défaut : 127.0.0.1).")
    parser.add_argument("--reset", action="store_true", help="Réinitialise la base SQLite (données de démo).")
    parser.add_argument("--debug", action="store_true", help="Active le rechargement automatique de Flask.")
    args = parser.parse_args()

    base = RACINE / "data" / "locvoitures.db"
    if args.reset and base.exists():
        base.unlink()
        print("Base SQLite supprimée : elle sera recréée avec les données de démonstration.")

    from locvoitures.presentation import creer_application  # import tardif pour --reset

    application = creer_application()
    print("=" * 72)
    print("  LocVoitures — Gestion d'une agence de location de voitures")
    print(f"  Interface : http://{args.host}:{args.port}")
    print("  Comptes démo (mot de passe : demo1234) :")
    print("    responsable@demo.ma  (Responsable)   employe@demo.ma  (Employé)")
    print("    client@demo.ma  •  client2@demo.ma  •  client3@demo.ma  (Clients)")
    print("=" * 72)
    application.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
