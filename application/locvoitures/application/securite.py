"""Hachage des mots de passe (PBKDF2-HMAC-SHA256, bibliothèque standard)."""
from __future__ import annotations

import hashlib
import hmac
import secrets

ITERATIONS = 120_000


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    sel = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"), bytes.fromhex(sel), ITERATIONS)
    return f"pbkdf2_sha256${sel}${digest.hex()}"


def verifier_mot_de_passe(mot_de_passe: str, hache: str) -> bool:
    try:
        algorithme, sel, digest_attendu = hache.split("$", 2)
    except (AttributeError, ValueError):
        return False
    if algorithme != "pbkdf2_sha256":
        return False
    digest = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"), bytes.fromhex(sel), ITERATIONS)
    return hmac.compare_digest(digest.hex(), digest_attendu)
