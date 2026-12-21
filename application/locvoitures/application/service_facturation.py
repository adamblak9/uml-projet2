"""Cas d'utilisation de la facturation : consultation des factures et encaissement des paiements."""
from __future__ import annotations

from datetime import datetime

from ..domain.entities import Facture, Paiement
from ..domain.enums import ModePaiement, StatutFacture
from ..domain.exceptions import AutorisationRefusee, ErreurMetier, PaiementRefuse
from ..domain.regles import arrondir, statut_facture_apres_paiement
from .ports import DepotFactures, IPasserellePaiement


class ServiceFacturation:
    def __init__(self, factures: DepotFactures, passerelle: IPasserellePaiement):
        self.factures = factures
        self.passerelle = passerelle

    # ------------------------------------------------------------------ lectures
    def lister_toutes(self) -> list[Facture]:
        return self.factures.lister_toutes()

    def lister_pour_client(self, client_id: int) -> list[Facture]:
        return self.factures.lister_par_client(client_id)

    def trouver(self, facture_id: int) -> Facture | None:
        return self.factures.trouver(facture_id)

    # ------------------------------------------------------------------ paiement
    def enregistrer_paiement(
        self, facture_id: int, montant, mode, reference: str | None = None,
        numero_carte: str | None = None, client_id: int | None = None,
    ) -> Paiement:
        facture = self.factures.trouver(facture_id)
        if facture is None:
            raise ErreurMetier("Facture introuvable.")
        if client_id is not None:
            # Un client ne règle que ses propres factures, et uniquement par carte en ligne.
            if facture.contrat is None or facture.contrat.client_id != client_id:
                raise AutorisationRefusee("Vous ne pouvez régler que vos propres factures.")
        try:
            mode_paiement = ModePaiement(str(mode))
        except ValueError:
            raise ErreurMetier("Mode de paiement invalide.")
        if client_id is not None and mode_paiement != ModePaiement.CARTE:
            raise AutorisationRefusee("Le paiement en ligne est accepté uniquement par carte bancaire.")

        solde = facture.solde_restant
        if facture.statut == StatutFacture.REGLEE or solde <= 0:
            raise ErreurMetier("Cette facture est déjà entièrement réglée.")
        montant_val = arrondir(montant)
        if montant_val <= 0:
            raise ErreurMetier("Le montant du paiement doit être strictement positif.")
        if montant_val > solde:
            raise ErreurMetier(f"Le montant saisi ({montant_val} DH) dépasse le solde restant ({solde} DH).")

        if mode_paiement == ModePaiement.CARTE:
            resultat = self.passerelle.autoriser(montant_val, numero_carte or "", facture.numero)
            if not resultat.accepte:
                # BNF09 : un paiement refusé n'est jamais enregistré.
                raise PaiementRefuse(
                    f"Paiement refusé par la passerelle bancaire : {resultat.motif or 'refus'} "
                    "Aucun paiement n'a été enregistré (BNF09)."
                )
            reference_finale = resultat.reference
        else:
            reference_finale = (reference or "").strip()[:80]
            if not reference_finale:
                prefixe = "ESP" if mode_paiement == ModePaiement.ESPECES else "VIR"
                reference_finale = f"{prefixe}-{datetime.now():%y%m%d%H%M%S}"

        paiement = Paiement(
            facture_id=facture.id, montant=montant_val, mode=mode_paiement,
            date_paiement=datetime.now(), reference_transaction=reference_finale,
        )
        paiement = self.factures.ajouter_paiement(paiement)
        facture.paiements.append(paiement)
        facture.statut = statut_facture_apres_paiement(facture.montant_total, facture.montant_paye)  # RG12
        self.factures.enregistrer(facture)
        return paiement

    def lister_impayees(self) -> list[Facture]:
        return [facture for facture in self.factures.lister_toutes() if facture.solde_restant > 0]
