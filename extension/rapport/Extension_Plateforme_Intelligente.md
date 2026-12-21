<div class="cover">
  <div class="universite">Licence Génie Logiciel – ILSI</div>
  <div class="module">Année universitaire 2026-2027 &nbsp;•&nbsp; Module : Modélisation UML 2</div>
  <h1>Extension facultative – Plateforme intelligente</h1>
  <div class="sous-titre"><strong>Gestion d'une agence de location de voitures</strong><br>Partie 8 facultative – Prédiction de la demande, tarification dynamique, recommandation de véhicules et maintenance prédictive</div>
  <div class="meta">
    <div><strong>Étudiants :</strong> [Nom 1] – [Nom 2] – [Nom 3]</div>
    <div><strong>Groupe :</strong> [Groupe / binôme / trinôme]</div>
    <div><strong>Enseignant :</strong> [Nom de l'enseignant]</div>
    <div><strong>Outils :</strong> PlantUML 1.2026.10, Markdown, Python 3, Java 21</div>
    <div><strong>Date de remise :</strong> [JJ/MM/AAAA]</div>
    <div><strong>Statut :</strong> Dossier séparé – extension facultative (partie 8 de l'énoncé)</div>
  </div>
</div>

[TOC]

> **Dossier séparé.** Ce document constitue le dossier de l'**extension facultative** demandée à la partie 8 de l'énoncé. Le socle obligatoire (Q1 à Q10, dictionnaire de données, matrice de traçabilité, conclusion) fait l'objet du rapport principal `rapport/Rapport_UML_Location_Voitures.md` (versions HTML et PDF). Les diagrammes de l'extension sont regroupés dans `extension/diagrams/` (sources `extension/plantuml/`) et référencés **EXT01 à EXT08** ; le socle n'est pas modifié.

---

## 1. Objectif, périmètre et principe directeur

### 1.1 Objectif

L'énoncé demande de *« faire évoluer le système vers une plateforme intelligente intégrant la prédiction de la demande, la tarification dynamique, la recommandation de véhicules et la maintenance prédictive »*, d'identifier les nouveaux cas d'utilisation et d'adapter l'architecture **sans remettre en cause l'ensemble de la conception initiale**.

Ce dossier répond à cette demande de façon autonome : il introduit quatre capacités d'intelligence artificielle (IA) au-dessus du système de location existant, en conservant intactes les règles métier de la location (RG01 à RG15), les entités de Q4 et l'architecture en trois couches de Q10. Trois règles de gestion nouvelles (RG16 à RG18) et sept exigences non fonctionnelles (BNF10 à BNF16) encadrent les apports de l'IA.

### 1.2 Principe directeur : « cœur + services intelligents »

Le principe retenu est celui d'une **architecture « cœur + services intelligents »** :

- le **cœur** (réservations, contrats, retours, factures, paiements) reste la référence et ne dépend d'aucune technologie d'IA ;
- les **capacités IA** sont ajoutées comme des **services périphériques** derrière des interfaces (ports) : `IPrédictionDemande`, `ITarificationDynamique`, `IRecommandationVéhicules`, `IMaintenancePrédictive`, `IRegistreModèles` ;
- les contrôleurs existants ou nouveaux appellent ces ports via un **adaptateur** (`AdaptateurServiceIA`), qui gère les délais, le disjoncteur et le repli ;
- l'IA ne décide pas seule : elle produit des **propositions** (tarif, classement, score), toujours **bornées**, **explicables** et **tracées** avec le modèle et sa version ;
- en cas d'indisponibilité ou de dépassement de délai d'un service IA, le système applique le **principe de dégradation contrôlée** : tarif de base de la catégorie, aucune recommandation, maintenance selon le kilométrage. La réservation ou le paiement ne sont jamais bloqués.

### 1.3 Vue d'ensemble des ajouts

| Capacité IA | Cas d'utilisation | Classes et interfaces principales | Diagrammes |
|---|---|---|---|
| **Prédiction de la demande** | UC-IA1 Estimer la demande future | `PrévisionDemande`, `ModèleIA`, `IPrédictionDemande` | EXT01, EXT02, EXT06, EXT07 |
| **Tarification dynamique** | UC-IA2 Obtenir une proposition tarifaire ; UC-IA2b Appliquer un tarif dynamique | `PropositionTarifaire`, `ITarificationDynamique`, `CtrlTarificationIA` | EXT01, EXT02, EXT03, EXT06, EXT07 |
| **Recommandation de véhicules** | UC-IA3 Recommander un véhicule | `Recommandation`, `IRecommandationVéhicules`, `CtrlRecommandation` | EXT01, EXT02, EXT03, EXT06, EXT07 |
| **Maintenance prédictive** | UC-IA4 Planifier la maintenance prédictive ; UC-IA5 Estimer le risque de panne | `ScoreRisqueMaintenance`, `IMaintenancePrédictive`, `CtrlMaintenancePrédictive` | EXT01, EXT02, EXT04, EXT07 |
| **Industrialisation MLOps** | UC-IA6 Entraîner et évaluer un modèle ; UC-IA7 Surveiller les modèles et les données | `ExécutionEntraînement`, `IRegistreModèles`, `CtrlMLOps` | EXT01, EXT02, EXT05, EXT07, EXT08 |

### 1.4 Périmètre et non-régression

| Élément du socle | Statut dans l'extension |
|---|---|
| Règles RG01–RG15 | **Inchangées** ; elles restent la référence pour la location. |
| Modèle du domaine Q4 | **Conservé** ; ajout de deux attributs de traçabilité tarifaire sur `Réservation` et d'un paquetage `intelligence` (EXT02). |
| DSS Q3, activités Q6, états Q7, séquences Q8, classes Q9, architecture Q10 | **Conservés** ; l'extension les complète par des vues nouvelles (EXT03 à EXT08) sans modifier les diagrammes du socle (tableau de correspondance en section 6). |
| Diagrammes du socle | Toujours dans `diagrams/` et `plantuml/` ; ils restent valables tels quels. |
| Diagrammes de l'extension | Dans `extension/diagrams/` et `extension/plantuml/` ; ils portent les identifiants EXT01 à EXT08. |

---

## 2. Nouveaux acteurs et cas d'utilisation

### 2.1 Nouveaux acteurs

| Acteur | Type | Rôle |
|---|---|---|
| **Service IA** | Acteur secondaire (système externe / interne) | Fournit les prévisions, scores et recommandations via des API ; peut être un service interne à la plateforme. |
| **Data Scientist / Analyste** | Acteur principal (spécialisation d'Employé ou rôle dédié) | Entraîne, évalue, met en production et surveille les modèles ; analyse les données. |
| **Responsable** (existant) | Acteur principal | Utilise les prévisions, valide les tarifs dynamiques et planifie les maintenances prédictives. |
| **Client** (existant) | Acteur principal | Reçoit des recommandations et des tarifs personnalisés selon la période. |

### 2.2 Cas d'utilisation

| Réf. | Cas d'utilisation | Acteurs | Description | Relations |
|---|---|---|---|---|
| **UC-IA1** | Estimer la demande future | Responsable, Service IA | Prévoir le nombre de réservations par catégorie et par période (jour, semaine, mois) avec un intervalle de confiance. | `«include»` Consulter les données historiques ; `«extend»` Exporter la prévision. |
| **UC-IA2** | Obtenir une proposition tarifaire | Client, Service IA | Calculer un tarif journalier ajusté pour une catégorie et une période, dans des bornes contractuelles, à partir de la demande prévue, du taux d'occupation et de la saisonnalité. | `«include»` Estimer la demande future, Vérifier les bornes tarifaires ; `«extend»` Appliquer un tarif dynamique à la réservation. |
| **UC-IA3** | Recommander un véhicule | Client, Service IA | Proposer au client un classement de véhicules adaptés à ses besoins (catégorie, budget, options, historique), parmi les véhicules disponibles. | `«extend»` Réserver un véhicule, Consulter les disponibilités ; `«include»` Vérifier la disponibilité du véhicule. |
| **UC-IA4** | Planifier la maintenance prédictive | Responsable, Service IA | Estimer le risque de panne d'un véhicule à un horizon donné (kilométrage, âge, historique de pannes, type d'usage) et proposer une fenêtre de maintenance préventive. | `«include»` Estimer le risque de panne ; `«extend»` Programmer une maintenance. |
| **UC-IA5** | Estimer le risque de panne | Service IA | Sous-comportement de calcul d'un score de risque par véhicule. | Inclus par UC-IA4. |
| **UC-IA6** | Entraîner et évaluer un modèle | Data Scientist, Service IA | Réentraîner un modèle sur les données récentes, l'évaluer (MAE, RMSE, précision/rappel, AUC) et le promouvoir en production. | `«include»` S'authentifier, Consulter les données historiques ; `«extend»` Revenir à un modèle précédent. |
| **UC-IA7** | Surveiller les modèles et les données | Data Scientist, Service IA | Détecter la dérive des données et des performances, alerter et déclencher un réentraînement. | `«extend»` Entraîner et évaluer un modèle. |

### 2.3 Diagramme de cas d'utilisation de l'extension (EXT01)

![Extension IA – Cas d'utilisation de la plateforme intelligente](../diagrams/EXT01_cas_utilisation_IA.png)

**Lecture du diagramme.** Le périmètre de l'extension est représenté par le rectangle « Plateforme intelligente ». Les cas existants du socle (Q1) sont grisés et marqués `«existant»` : `S'authentifier`, `Réserver un véhicule`, `Programmer une maintenance` et `Vérifier la disponibilité du véhicule`. Les quatre capacités nouvelles s'articulent autour d'eux :

- `Client` déclenche `UC-IA2` (proposition tarifaire) et `UC-IA3` (recommandation) ; `UC-IA2` inclut `UC-IA1` et la vérification des bornes tarifaires, et `Appliquer un tarif dynamique à la réservation` étend `Réserver un véhicule` tout en incluant la validation par le responsable.
- `Responsable` déclenche `UC-IA1`, la validation `UCV` et `UC-IA4` (maintenance prédictive) ; `UC-IA4` inclut `UC-IA5` (calcul du score) et étend `Programmer une maintenance`.
- `Data Scientist` déclenche `UC-IA6` (entraînement/évaluation) et `UC-IA7` (surveillance), qui étend `UC-IA6` en cas de dérive.
- `Service IA` est un **acteur secondaire** : il participe à `UC-IA1`, `UC-IA5` et `UC-IA6` (calculs, données et modèles). Il est relié aux cas qu'il sert, jamais au client.

**Choix de modélisation.** Les parcours existants ne sont pas modifiés dans leur finalité : `Réserver un véhicule` reste le point d'entrée du parcours client, mais il peut être **étendu** par la recommandation et la tarification dynamique (`«extend»`, condition implicite : le client consulte une offre personnalisée). La recommandation et la tarification sont des **extensions** et non des inclusions, car le socle doit rester utilisable sans IA (dégradation contrôlée). À l'inverse, la vérification des bornes est un `«include»` de la proposition tarifaire : elle est toujours exécutée.

### 2.4 Règles de gestion supplémentaires

Les règles RG01 à RG15 du socle restent valables ; trois règles nouvelles encadrent l'IA.

| Règle | Énoncé |
|---|---|
| **RG16** | Un tarif dynamique reste compris entre un prix plancher et un prix plafond fixés par le responsable (par exemple ±20 % du tarif de base) et doit être validé avant application. |
| **RG17** | Une décision de maintenance prédictive ne remplace pas l'avis du responsable : le score de risque est une aide à la décision, la programmation reste une action humaine. |
| **RG18** | Toute proposition IA (tarif, recommandation, score) est historisée avec le modèle et la version qui l'ont produite, afin de garantir l'auditabilité et l'explicabilité. |

---

## 3. Évolution du modèle du domaine

### 3.1 Nouvelles classes

Le modèle de Q4 est conservé. Les ajouts sont regroupés dans un paquetage `intelligence` (domaine de support `IA`) :

| Nouvelle classe | Attributs principaux | Rôle |
|---|---|---|
| **ModèleIA** | `idModèle`, `nom`, `type` (`PRÉDICTION_DEMANDE`, `TARIFICATION`, `RECOMMANDATION`, `MAINTENANCE_PRÉDICTIVE`), `version`, `dateEntraînement`, `métriques`, `statut` (`BROUILLON`, `EN_ÉVALUATION`, `EN_PRODUCTION`, `ARCHIVÉ`) | Décrit un modèle entraîné et sa version ; une seule version est en production par type. |
| **PrévisionDemande** | `idPrévision`, `période`, `valeurPrédite`, `borneBasse`, `borneHaute`, `dateCalcul` (la catégorie est portée par l'association avec `Catégorie`) | Résultat d'une prédiction de demande pour une catégorie et une période. |
| **PropositionTarifaire** | `idProposition`, `période`, `tarifBase`, `coefficient`, `tarifProposé`, `justification`, `statut` (`CALCULÉE`, `VALIDÉE`, `REJETÉE`, `APPLIQUÉE`, `EXPIRÉE`), `dateCalcul` (catégorie portée par l'association) | Tarif ajusté proposé par le service IA, dans les bornes RG16, puis validé ou rejeté. |
| **Recommandation** | `idRecommandation`, `dateCalcul`, `score`, `rang`, `explication` | Classement de véhicules proposé à un client pour une demande donnée. |
| **ScoreRisqueMaintenance** | `idScore`, `dateCalcul`, `horizon`, `probabilitéPanne`, `niveauRisque` (`FAIBLE`, `MOYEN`, `ÉLEVÉ`), `facteursContributifs` | Score de risque par véhicule, avec les principaux facteurs explicatifs. |
| **ExécutionEntraînement** | `idExécution`, `date`, `jeuDeDonnées`, `durée`, `métriques`, `statut` | Traçabilité des réentraînements (MLOps). |

### 3.2 Diagramme de classes du domaine étendu (EXT02)

![Extension IA – Diagramme de classes du domaine étendu](../diagrams/EXT02_classes_domaine_IA.png)

**Lecture du diagramme.** Le paquetage bleu « Cœur location » est un extrait du modèle Q4 : seuls les concepts utiles à l'extension sont répétés (`Client`, `Catégorie`, `Véhicule`, `Réservation`, `Contrat`, `Maintenance`, la hiérarchie `Utilisateur`/`Employé`/`Responsable`). Le paquetage violet « Intelligence artificielle » contient les six nouvelles classes et leurs quatre énumérations. Les associations de l'extension se lisent de la gauche vers la droite :

- `ModèleIA` **produit** `PrévisionDemande`, `PropositionTarifaire`, `Recommandation` et `ScoreRisqueMaintenance` (1 — 0..\*), et **journalise** ses `ExécutionEntraînement` par composition (1 ◆— 0..\*).
- `Catégorie` **concerne** les prévisions et **porte** les propositions tarifaires (1 — 0..\*).
- `Client` **reçoit** les `Recommandation` (1 — 0..\*), qui **proposent** un `Véhicule` (1 — 0..\*).
- `Véhicule` est **évalué par** les `ScoreRisqueMaintenance` (1 — 0..\*).
- Une `Réservation` **applique** au plus une `PropositionTarifaire` (0..1 — 0..1) ; un `Responsable` **valide** les propositions (0..1 — 0..\*).
- Une `Maintenance` peut être **justifiée par** un `ScoreRisqueMaintenance` (0..1 — 0..1, facultatif) ; la maintenance préventive reste une `Maintenance` du socle, programmée par le responsable.

### 3.3 Associations et évolutions des classes existantes

- `ModèleIA 1 — 0..* PrévisionDemande`, `ModèleIA 1 — 0..* PropositionTarifaire`, `ModèleIA 1 — 0..* Recommandation`, `ModèleIA 1 — 0..* ScoreRisqueMaintenance` : chaque production IA référence le modèle et la version qui l'ont générée (RG18).
- `Catégorie 1 — 0..* PrévisionDemande` et `Catégorie 1 — 0..* PropositionTarifaire` : les prévisions et tarifs portent sur une catégorie.
- `Véhicule 1 — 0..* ScoreRisqueMaintenance` et `Véhicule 1 — 0..* Recommandation` : le score concerne un véhicule, la recommandation propose un véhicule.
- `Client 1 — 0..* Recommandation` : les recommandations sont personnalisées.
- `Réservation 0..1 — 0..1 PropositionTarifaire` : lorsqu'une proposition est appliquée, la réservation conserve le tarif appliqué et le coefficient.
- `Maintenance 0..1 — 0..1 ScoreRisqueMaintenance` : une maintenance programmée peut être justifiée par un score (facultatif).
- `Responsable 0..1 — 0..* PropositionTarifaire` : la validation d'une proposition est tracée par le responsable qui l'a validée.
- **Évolution de `Réservation`** : ajout de `tarifJournalierAppliqué` et `coefficientTarifaire [0..1]` (même logique que `LigneOption.tarifJournalierAppliqué`) pour figer le prix au moment de la réservation et ne jamais recalculer rétroactivement les factures.
- **Évolution de `Véhicule` / `Maintenance`** : la maintenance préventive utilise les attributs existants (`kilométrageActuel`, âge, historique des maintenances) ; aucun attribut obligatoire nouveau n'est nécessaire.

### 3.4 Contraintes OCL de l'extension

Les contraintes suivantes complètent celles du socle (Q4). Elles formalisent RG16 à RG18 et l'explicabilité (BNF10).

```ocl
context PropositionTarifaire
inv bornesTarifaires (RG16) :
  self.tarifProposé >= self.tarifBase * 0.80 and
  self.tarifProposé <= self.tarifBase * 1.20

context PropositionTarifaire
inv justificationObligatoire (BNF10) :
  self.justification.size() > 0

context ModèleIA
inv uneVersionEnProductionParType (RG18) :
  ModèleIA.allInstances()
    ->select(m | m.type = self.type and m.statut = StatutModèleIA::EN_PRODUCTION)
    ->size() <= 1

context ScoreRisqueMaintenance
inv facteursExplicatifs (RG17, BNF10) :
  self.facteursContributifs.size() > 0
  and self.probabilitéPanne >= 0 and self.probabilitéPanne <= 100
```

**Contrainte de cycle de vie (RG16).** Une `PropositionTarifaire` ne peut être référencée par une `Réservation` que si elle est au statut `VALIDÉE` (ou `APPLIQUÉE`) : la transition `CALCULÉE → VALIDÉE` est réalisée par le responsable après examen de la justification, et seul ce statut autorise l'application. Une proposition `REJETÉE` ou `EXPIRÉE` n'est jamais appliquée.

**Machine à états du modèle IA.** Une nouvelle machine à états (`ModèleIA`, EXT05) décrit le cycle de vie des modèles : `Brouillon → En évaluation → En production → Archivé`, avec retour `En production → En évaluation` en cas de dérive détectée (UC-IA7). Une seule version par type de modèle peut être `EN_PRODUCTION` à un instant donné (RG18, BNF14).

---

## 4. Comportement dynamique

### 4.1 DSS – Offre tarifaire, recommandation et réservation (EXT03)

![Extension IA – DSS : offre tarifaire, recommandation et réservation](../diagrams/EXT03_dss_tarification_resa.png)

**Lecture.** Le système reste une **boîte noire** ; seul l'acteur secondaire `:Service IA` est représenté à côté de `:Système`. Le scénario nominal se déroule en deux temps :

1. **Consulter l'offre** (`consulterOffre(catégorie, dateDébut, dateFin, idClient)`) : le système demande au service IA une proposition tarifaire ; si le service répond, le système vérifie les bornes (RG16), demande un classement de véhicules, puis retourne au client l'offre complète (tarif retenu et véhicules recommandés).
2. **Réserver** : le client demande une réservation en référençant la proposition (`idProposition`), le système retourne le montant prévisionnel avec le tarif appliqué et le coefficient, puis enregistre la demande après confirmation (`demandeEnregistrée`, statut « En attente »).

**Branches.** Le fragment `alt` distingue :
- `[service IA disponible]` : tarif proposé, vérification des bornes et recommandation ;
- `[service IA indisponible ou tarif hors bornes]` : repli sur le **tarif de base** de la catégorie, aucune recommandation (dégradation contrôlée).

**Justification.** La consultation de l'offre est séparée de la réservation pour que l'indisponibilité du service IA n'empêche jamais d'enregistrer une demande. La note du diagramme rappelle que la proposition est bornée, validée par le responsable avant application et historisée avec le modèle et sa version (RG16, RG18).

### 4.2 Activité – Maintenance prédictive (EXT04)

![Extension IA – Diagramme d'activité : maintenance prédictive](../diagrams/EXT04_activite_maintenance_predictive.png)

**Lecture.** L'activité comporte trois couloirs : `Service IA`, `Responsable` et `Système`.

1. **Service IA** : récupérer les données du véhicule (âge, kilométrage, historique des pannes, retours), calculer le score de risque (probabilité, niveau, facteurs contributifs), enregistrer le `ScoreRisqueMaintenance` avec le modèle et la version.
2. **Responsable** : consulter le tableau de bord, examiner les facteurs contributifs, puis décider si une maintenance préventive est pertinente.
   - Si **non** : classer sans suite ou reporter (décision humaine, RG17).
   - Si **oui** : choisir une fenêtre d'intervention.
3. **Système** (branche « oui ») : vérifier la disponibilité du véhicule et l'absence de réservation confirmée (RG06). Si le créneau est compatible, créer la maintenance préventive (`type = PRÉVENTIVE`, `dateDébut`, `dateFinPrévue`), l'associer au score de risque (RG18), notifier le responsable et journaliser. Sinon, proposer d'autres fenêtres compatibles ; le responsable choisit une autre fenêtre ou reporte.
4. **Système** : journaliser la décision finale (RG18).

**Justification.** Le couloir `Service IA` ne contient que des traitements de calcul ; toutes les décisions (pertinence, fenêtre, report) sont dans le couloir `Responsable`. C'est la traduction opérationnelle de RG17 : le score est une aide à la décision, jamais une décision automatique. La vérification RG06 est placée dans le couloir `Système` car elle réutilise les règles existantes du socle.

### 4.3 Machine à états – ModèleIA (EXT05)

![Extension IA – Machine à états : ModèleIA](../diagrams/EXT05_etats_modele_IA.png)

| État source | Événement [garde] / action | État cible |
|---|---|---|
| — | déclaration du modèle [métadonnées complètes] / enregistrer nom, type, version, jeu de données | **Brouillon** |
| **Brouillon** | lancement de l'entraînement / exécuter le pipeline, créer une `ExécutionEntraînement` | **En évaluation** |
| **En évaluation** | validation [métriques ≥ seuil et tests d'équité OK] / publier la version, notifier le Data Scientist | **En production** |
| **En évaluation** | abandon [métriques insuffisantes ou modèle obsolète] / archiver la version | **Archivé** |
| **En production** | dérive détectée [performance < seuil ou dérive des données] / déclencher le réentraînement (UC-IA7) | **En évaluation** |
| **En production** | remplacement [nouvelle version promue EN_PRODUCTION] / retirer l'ancienne version | **Archivé** |

**Invariants.** Une seule version `EN_PRODUCTION` par type de modèle (RG18) ; version, métriques et traces d'exécution conservées (BNF14) ; métriques surveillées en continu (BNF16). L'évaluation est hors ligne : MAE/RMSE pour la prédiction, précision/rappel/AUC pour la classification, tests d'équité (BNF11) et explicabilité (BNF10). Le retour `En production → En évaluation` matérialise la boucle MLOps de réentraînement pilotée par UC-IA7.

---

## 5. Conception et architecture

### 5.1 Séquence de conception – Tarification dynamique et réservation (EXT06)

![Extension IA – Séquence de conception : tarification dynamique et réservation (ECB)](../diagrams/EXT06_seq_conception_tarification_resa.png)

**Lecture.** Le scénario réutilise le patron BCE du socle (`:IHMRéservation` boundary, `:CtrlRéservation` control, `:Réservation` et `:RéservationRepository` entity) et introduit :

- `:CtrlTarificationIA` (control) : coordonne l'obtention du tarif et la vérification des bornes ;
- `:AdaptateurServiceIA` (adaptateur) : traduit les appels vers l'API REST du service IA (`POST /previsions + /tarifs`, `POST /recommandations`) ;
- `:ServiceIA` (externe) : fournit prévisions, tarif proposé et classement.

**Déroulement.** `CtrlRéservation` demande le tarif à `CtrlTarificationIA`. Si le service IA est disponible, l'adaptateur transmet la proposition, `CtrlTarificationIA` vérifie les bornes (RG16) et retourne le tarif retenu avec sa justification ; `CtrlRéservation` demande ensuite les recommandations. La réservation est créée avec `tarifJournalierAppliqué` et `coefficientTarifaire`, puis sauvegardée via `RéservationRepository`. Le fragment `alt` couvre le cas `[service IA indisponible]` : `CtrlTarificationIA` retourne le tarif de base sans recommandation.

**Justification.** Le contrôleur de réservation ne connaît que `CtrlTarificationIA` et l'adaptateur ; il ne dépend d'aucun service concret. L'adaptateur applique un délai maximal et un disjoncteur (BNF13) : en cas d'échec, la branche « IA indisponible » s'applique et la réservation n'est jamais bloquée. Les noms des ports (`ITarificationDynamique`, `IPrédictionDemande`, `IRecommandationVéhicules`, `IMaintenancePrédictive`, `IRegistreModèles`) sont ceux du diagramme de composants EXT07.

### 5.2 Composants de la plateforme intelligente (EXT07)

![Extension IA – Diagramme de composants de la plateforme intelligente](../diagrams/EXT07_composants_IA.png)

**Lecture.** Le paquetage bleu reprend le cœur existant de Q10 : `IHM Web`, `Contrôleurs applicatifs` (avec `CtrlRéservation`, `CtrlTarificationIA`, `CtrlRecommandation`, `CtrlMaintenancePrédictive`, `CtrlMLOps`), `Domaine métier`, `Accès aux données` et `SGBD relationnel`. Le paquetage violet regroupe le plan transversal IA : `Adaptateur Service IA` (timeout, disjoncteur, repli), les trois services d'inférence (`Service de prédiction & tarification`, `Service de recommandation`, `Service de maintenance prédictive`), `Feature Store / Entrepôt de données`, `Registre de modèles & pipeline MLOps` et `ETL / CDC`.

**Ports et inversion de dépendance.** Les contrôleurs dépendent des interfaces `ITarificationDynamique`, `IPrédictionDemande`, `IRecommandationVéhicules`, `IMaintenancePrédictive` et `IRegistreModèles`. L'adaptateur **implémente** les quatre ports métier ; il appelle les services IA en HTTPS/JSON. Les services lisent leurs variables dans le Feature Store et chargent le modèle `EN_PRODUCTION` depuis le registre de modèles. Le SGBD opérationnel alimente le Feature Store par ETL/CDC (flèche `DB ..> ETL`, puis `ETL --> FS`) : **les services IA ne lisent jamais directement la base opérationnelle**.

**Justification.** Le domaine et les contrôleurs ne dépendent que d'interfaces ; la plateforme IA est remplaçable et déployable indépendamment. Si un service ne répond pas dans le délai imparti, l'adaptateur applique le repli (tarif de base, aucune recommandation) : la dégradation est contrôlée (BNF13).

### 5.3 Déploiement de la plateforme intelligente (EXT08)

![Extension IA – Diagramme de déploiement de la plateforme intelligente](../diagrams/EXT08_deploiement_IA.png)

**Nœuds et communications.**

| Nœud | Artefact / rôle | Communication |
|---|---|---|
| **Poste client** (navigateur Web) | Application Web (SPA) : IHM Réservation / Offres | HTTPS/TLS, REST/JSON vers le serveur d'application |
| **Poste interne agence** (Employé / Responsable / Data Scientist) | Application Web (SPA) : IHM Contrat / Retour / Tableau de bord / MLOps | HTTPS/TLS, REST/JSON vers le serveur d'application |
| **Serveur d'application** | Application de gestion de location (API REST, contrôleurs, domaine, adaptateur IA) dans un environnement d'exécution (serveur Web / conteneur) | TCP/IP SQL vers le SGBD ; HTTPS/JSON vers la plateforme IA (timeout, disjoncteur) ; HTTPS vers la passerelle bancaire |
| **Serveur de base de données** | SGBD relationnel (PostgreSQL / MySQL) | Réplica en lecture seule vers l'entrepôt (ETL/CDC) |
| **Plateforme IA (conteneurs)** | Orchestrateur (Kubernetes / Docker) : services prédiction & tarification, recommandation, maintenance prédictive (API d'inférence) | Lecture du Feature Store et chargement du modèle `EN_PRODUCTION` depuis le registre |
| **Entrepôt de données / Feature Store** | Données analytiques consolidées | Reçoit le flux ETL/CDC ; lu par le pipeline d'entraînement en batch et par les services IA |
| **Serveur d'entraînement** (batch, CPU/GPU) | Pipeline MLOps (entraînement, évaluation, publication) | Lit le Feature Store ; publie versions et métriques dans le registre de modèles |
| **Registre de modèles** | Versions, métriques, statut | Consulté par la plateforme IA et le pipeline d'entraînement |
| **Passerelle bancaire** (cloud, système externe) | API de paiement | HTTPS depuis le serveur d'application (autorisation de paiement) |

**Points d'architecture.** La plateforme IA est **hors du chemin critique** : si un service ne répond pas dans le délai imparti, le serveur applicatif applique le repli (tarif de base, aucune recommandation). L'entraînement est réalisé hors ligne (batch) et n'affecte pas les transactions de location. Les flux ETL/CDC passent par un réplica en lecture seule : aucune charge analytique n'est imposée au SGBD opérationnel.

---

## 6. Adaptation des diagrammes existants

Le socle reste valable ; le tableau ci-dessous indique, pour chaque question Q1 à Q10, l'adaptation proposée et le diagramme de l'extension qui la concrétise.

| Diagramme | Adaptation proposée | Justification | Vue d'extension |
|---|---|---|---|
| **Q1 – Cas d'utilisation** | Ajout des acteurs `Service IA` (secondaire) et `Data Scientist` ; ajout des cas UC-IA1 à UC-IA7 ; `«extend»` de `Réserver un véhicule` par `Appliquer un tarif dynamique` et `Recommander un véhicule` ; `«extend»` de `Programmer une maintenance` par `Planifier la maintenance prédictive`. | Les parcours existants restent intacts ; l'IA enrichit sans imposer. | EXT01 |
| **Q3 – DSS** | Nouveaux DSS : « Proposition tarifaire », « Recommandation de véhicules », « Planification de maintenance prédictive », « Réentraînement d'un modèle ». Dans le DSS « Réservation réussie », un fragment `opt` appelle `obtenirPropositionTarifaire` avant `demanderRéservation` ; en cas d'échec, le tarif de base est utilisé. | Les événements système restent au même niveau d'abstraction. | EXT03 |
| **Q4 – Domaine** | Ajout du paquetage `intelligence` (classes du 3.1) et des attributs `tarifJournalierAppliqué` / `coefficientTarifaire` sur `Réservation` ; les classes et règles existantes restent inchangées. | Séparation des responsabilités ; aucune règle de la location n'est modifiée. | EXT02 |
| **Q6 – Activités** | Activité « Réservation » : étape `Consulter le service IA (tarif, recommandations)` avec branche `[service indisponible] → tarif de base`. Nouvelle activité « Maintenance prédictive » (couloirs Service IA, Responsable, Système) : collecte des données → calcul des scores → revue humaine → programmation des maintenances. | Dégradation contrôlée et validation humaine (RG17). | EXT04 |
| **Q7 – États** | Ajout de la machine à états `ModèleIA` ; extension de la machine `Réservation` avec une garde `[tarif dans les bornes RG16]` à la création ; machines `Véhicule`, `Contrat`, `Facture` inchangées. | L'extension reste localisée. | EXT05 |
| **Q8 – Séquences de conception** | Nouvelles séquences : `CtrlTarificationIA` → `IPrédictionDemande` → `ServiceIA` ; `CtrlRecommandation` → `IRecommandation` → `ServiceIA` ; `CtrlMaintenancePrédictive` → `IMaintenancePrédictive` → `ServiceIA` → `Maintenance` ; `CtrlMLOps` → `RegistreModèles`. Dans Q8.1, `CtrlRéservation` appelle `ITarificationDynamique.obtenirTarif(...)` avant de créer la `Réservation`, avec un fragment `alt` `[IA indisponible]` utilisant le tarif de base. | Les contrôleurs existants dépendent d'interfaces, pas de l'IA. | EXT06 |
| **Q9 – Classes de conception** | Nouvelles interfaces : `IPrédictionDemande`, `ITarificationDynamique`, `IRecommandationVéhicules`, `IMaintenancePrédictive`, `IRegistreModèles`. Nouveaux contrôleurs : `CtrlTarificationIA`, `CtrlRecommandation`, `CtrlMaintenancePrédictive`, `CtrlMLOps`. Adaptateurs : `AdaptateurServiceIA` (appels HTTP). `CtrlRéservation` ajoute une dépendance `«use»` vers `ITarificationDynamique` et `IRecommandationVéhicules` (optionnelle). | Inversion de dépendance : le cœur ne dépend pas d'une implémentation d'IA. | EXT06, EXT07 |
| **Q10 – Architecture** | Nouveau paquetage `Services IA` et nouveau composant `Plateforme IA` (voir section 7). | Ajout de composants et de nœuds, sans modifier les couches existantes. | EXT07, EXT08 |

---

## 7. Architecture cible : composants, nœuds et flux

L'architecture en trois couches est conservée et complétée par un **plan transversal « Intelligence artificielle »** et par une **plateforme de données analytiques**.

### 7.1 Nouveaux composants

| Composant | Responsabilité | Interfaces fournies / requises |
|---|---|---|
| **Service de prédiction & tarification** | Exécute les modèles de prévision de la demande et calcule les propositions tarifaires bornées. | Fournit `IPrédictionDemande` et `ITarificationDynamique` (via API REST) ; requiert les données historiques du Feature Store. |
| **Service de recommandation** | Classe les véhicules disponibles pour un client et une demande ; filtre selon la disponibilité. | Fournit `IRecommandationVéhicules` ; requiert `IVéhiculeRepository` (ou un cache des disponibilités) et le Feature Store. |
| **Service de maintenance prédictive** | Calcule les scores de risque par véhicule et propose des fenêtres de maintenance. | Fournit `IMaintenancePrédictive` ; requiert les historiques de maintenance, kilométrages et retours. |
| **Feature Store / Entrepôt de données** | Consolide les données historiques (réservations, contrats, retours, maintenances, paiements) sous forme de variables prêtes pour l'entraînement et l'inférence. | Alimenté par un flux ETL/CDC depuis le SGBD opérationnel ; expose des API de lecture. |
| **Registre de modèles & pipeline MLOps** | Versionne les modèles, exécute les entraînements, évalue, promeut ou archive les versions, surveille la dérive. | Fournit `IRegistreModèles` ; requis par le Data Scientist et les services IA. |
| **Adaptateur Service IA** (côté application) | Traduit les appels des contrôleurs vers les API des services IA, gère les délais, les reprises et le repli. | Implémente les interfaces `I*IA` définies dans le domaine ; appelle les services IA en HTTPS. |

### 7.2 Nouveaux nœuds

| Nœud | Artefact / rôle | Communication |
|---|---|---|
| **Plateforme IA (conteneurs)** | Services de prédiction/tarification, recommandation, maintenance prédictive, API d'inférence. | HTTPS/JSON depuis le serveur applicatif ; accès au Feature Store ; délai maximal et disjoncteur (circuit breaker). |
| **Entrepôt de données / Feature Store** | Données analytiques consolidées, variables calculées. | Flux ETL/CDC depuis le SGBD opérationnel (lecture seule ou réplica) ; lecture par la plateforme IA. |
| **Serveur d'entraînement (batch, CPU/GPU)** | Pipeline MLOps, entraînement planifié (par exemple hebdomadaire), évaluation, publication au registre. | Lit l'entrepôt de données ; écrit dans le registre de modèles ; n'est jamais sur le chemin critique des requêtes client. |
| **Registre de modèles** | Métadonnées des versions, métriques, statut de production. | Consulté par la plateforme IA et le pipeline ; interface d'administration pour le Data Scientist. |

### 7.3 Flux principaux et justification

1. Les données opérationnelles sont copiées vers l'entrepôt par ETL/CDC sans impacter les transactions.
2. Le pipeline entraîne et évalue les modèles, puis promeut une version dans le registre.
3. À la demande, `CtrlRéservation` appelle `ITarificationDynamique` et `IRecommandationVéhicules` via `AdaptateurServiceIA` ; les services IA lisent les variables du Feature Store et les disponibilités, puis retournent tarif ou classement.
4. En cas de délai dépassé ou d'erreur, l'adaptateur lève une exception métier traitée par le fragment `alt` : le tarif de base et l'absence de recommandation s'appliquent.
5. La nuit ou en batch, le service de maintenance prédictive alimente le tableau de bord du responsable avec les scores de risque.

**Justification architecturale.** Cette organisation respecte les principes de la conception initiale : le domaine reste indépendant des technologies ; les contrôleurs dépendent d'interfaces (`I*IA`) et non des services concrets ; la plateforme IA est remplaçable et scalable indépendamment ; le chemin critique de la réservation ne dépend pas de la disponibilité d'un modèle. Les nouveaux composants sont ajoutés en périphérie, sans modifier les couches Présentation, Application, Domaine et Accès aux données dans leurs responsabilités.

---

## 8. Exigences non fonctionnelles supplémentaires

| Réf. | Catégorie | Exigence | Réponse |
|---|---|---|---|
| **BNF10** | Explicabilité | Toute proposition IA doit pouvoir être expliquée (facteurs ayant influencé le tarif, le classement ou le score). | Champs `justification`, `explication`, `facteursContributifs` ; méthodes d'explicabilité (importance des variables, SHAP). |
| **BNF11** | Équité / non-discrimination | Les recommandations et tarifs ne doivent pas reposer sur des critères discriminatoires (origine, genre, etc.). | Variables d'entrée limitées aux données de location ; tests d'équité ; validation humaine (RG16, RG17). |
| **BNF12** | Performance | Latence maîtrisée pour les appels synchrones (tarif, recommandation) ; traitements lourds en batch. | Cache des prévisions, API d'inférence dédiée, entraînement hors ligne, délai maximal avec repli. |
| **BNF13** | Résilience | L'indisponibilité de l'IA ne doit jamais bloquer une réservation ou un paiement. | Dégradation contrôlée : tarif de base, pas de recommandation ; disjoncteur et timeouts. |
| **BNF14** | Gouvernance / auditabilité | Chaque modèle est versionné, chaque prédiction est tracée avec sa version et ses données d'entrée. | `ModèleIA`, `ExécutionEntraînement`, `Registre de modèles`, RG18. |
| **BNF15** | Protection des données | Minimisation et pseudonymisation des données utilisées pour l'entraînement ; durée de conservation définie ; pas de décision entièrement automatisée produisant des effets juridiques. | Variables agrégées ou pseudonymisées ; validation humaine pour les tarifs et maintenances ; journal d'accès. |
| **BNF16** | Supervision / maintien en performance | Détection de la dérive des données et des modèles, réentraînement planifié. | UC-IA7, métriques de suivi, réentraînement périodique, machine à états `ModèleIA`. |

---

## 9. Feuille de route de mise en œuvre

| Étape | Contenu | Risque / valeur |
|---|---|---|
| **0. Cadrage des données** | Identifier les sources (réservations, contrats, retours, maintenances, paiements), définir le schéma de l'entrepôt, la qualité et la gouvernance des données. | Prérequis à toute capacité IA ; valeur : base fiable et auditable. |
| **1. Maintenance prédictive et prédiction de la demande** | Modèles supervisés en batch (régression / classification), évaluation hors ligne, restitution dans le tableau de bord avec validation humaine. | Risque faible (hors chemin critique), valeur opérationnelle immédiate (immobilisations évitées, meilleure planification). |
| **2. Recommandation de véhicules** | Filtrage par disponibilité puis classement (règles métier + modèle), appel synchrone avec repli. | Risque modéré, valeur commerciale (meilleur taux d'occupation, panier moyen). |
| **3. Tarification dynamique** | Prévision de la demande à granularité fine, calcul du coefficient dans les bornes RG16, validation par le responsable, historisation des tarifs appliqués. | Risque plus élevé (prix, équité, réputation) : déploiement progressif, suivi A/B, possibilité de retour au tarif fixe. |
| **4. Industrialisation MLOps** | Registre de modèles, pipelines automatisés, supervision de la dérive, réentraînement, alertes. | Garantit la durabilité et l'auditabilité (BNF14, BNF16). |

---

## 10. Conclusion de l'extension

L'ajout de l'intelligence artificielle ne bouleverse pas la conception : il réutilise les entités, les repositories et les contrôleurs existants, ajoute un paquetage `intelligence` et des interfaces dédiées, puis déploie une plateforme IA et un entrepôt de données en périphérie. Les règles de gestion de la location restent la référence ; l'IA fournit des **propositions** (tarif, classement, score) toujours tracées, explicables, bornées et validées par un humain lorsque leurs effets sont significatifs.

Les huit diagrammes de ce dossier (EXT01 à EXT08) couvrent les besoins, le domaine, le comportement dynamique, la conception et le déploiement de l'extension. Ils sont volontairement séparés du socle (Q1 à Q10, dossier principal) pour que celui-ci reste lisible et évaluable indépendamment, tout en montrant comment l'architecture initiale accueille l'IA sans rupture.

---

## 11. Références et annexe de reproductibilité

### 11.1 Références

- Énoncé du mini-projet : *« Gestion d'une agence de location de voitures »*, Licence Génie Logiciel – ILSI, module Modélisation UML 2, année 2026-2027 (`ticket sales force.pdf`), partie 8 « Extension facultative ».
- Rapport principal du socle : `rapport/Rapport_UML_Location_Voitures.md` (HTML/PDF), sections 1 à 8 et 10.
- OMG, *Unified Modeling Language (UML) Specification*, version 2.5.1, 2017 ; *Object Constraint Language (OCL) Specification*, version 2.4, 2014.
- PlantUML, documentation officielle : <https://plantuml.com> (version 1.2026.10 utilisée pour ce projet).
- C. Larman, *Applying UML and Patterns*, 3ᵉ édition, Prentice Hall, 2004 (patron BCE, DSS, responsabilités GRASP).
- M. Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017 (flux de données, entrepôt, découplage) ; M. Treveil et al., *Introducing MLOps*, O'Reilly, 2020 (versionnage de modèles, surveillance de la dérive).

### 11.2 Annexe – Reproductibilité

Les sources PlantUML de l'extension sont dans `extension/plantuml/` ; elles incluent le style commun du socle (`!include ../../plantuml/style.iuml`). Les images sont générées dans `extension/diagrams/` (PNG + SVG). Le rapport d'extension est construit à partir du présent fichier Markdown par le même script que le rapport principal.

| Commande (depuis la racine du projet) | Effet |
|---|---|
| `powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Extension` | Régénère les 8 diagrammes de l'extension (PNG + SVG) dans `extension/diagrams/`. |
| `python scripts/build_report.py --extension --pdf` | Régénère `extension/rapport/Extension_Plateforme_Intelligente.html` et, si Edge/Chrome est disponible, le PDF associé. |
| `python scripts/build_report.py --all --pdf` | Régénère à la fois le rapport principal et le dossier d'extension. |

Raccourcis Windows : `scripts\generate-extension.bat` et `scripts\build_extension.bat`. Le `README.md` à la racine du projet décrit l'ensemble des prérequis et des commandes.

*Fin du dossier d'extension.*
