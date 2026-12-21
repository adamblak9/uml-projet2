<div class="cover">
  <div class="universite">Licence Génie Logiciel – ILSI</div>
  <div class="module">Année universitaire 2026-2027 &nbsp;•&nbsp; Module : Modélisation UML 2</div>
  <h1>Mini-projet UML 2</h1>
  <div class="sous-titre"><strong>Gestion d'une agence de location de voitures</strong><br>Dossier de modélisation UML – Analyse, domaine, dynamique et conception</div>
  <div class="meta">
    <div><strong>Étudiants :</strong> [Nom 1] – [Nom 2] – [Nom 3]</div>
    <div><strong>Groupe :</strong> [Groupe / binôme / trinôme]</div>
    <div><strong>Enseignant :</strong> [Nom de l'enseignant]</div>
    <div><strong>Outils :</strong> PlantUML 1.2026.10 (diagrammes « as code »), Markdown, Java 21</div>
    <div><strong>Date de remise :</strong> [JJ/MM/AAAA]</div>
  </div>
</div>

[TOC]

---

## 1. Présentation du contexte et des objectifs

### 1.1 Contexte général

Une agence de location de voitures souhaite informatiser la gestion de son activité : son parc automobile, ses clients, ses réservations, ses contrats et ses paiements. L'agence dispose de plusieurs catégories de véhicules (économiques, citadines, berlines, SUV et utilitaires), chacune associée à un tarif journalier. Les clients consultent les disponibilités et suivent leurs locations ; les employés valident les réservations, établissent les contrats et assurent la remise et la réception des véhicules ; le responsable supervise l'activité (parc, maintenances, tableau de bord).

Le présent dossier répond au cahier des charges du mini-projet UML 2 : partir d'un besoin exprimé en langage naturel et produire une modélisation UML cohérente, en distinguant l'analyse fonctionnelle, le modèle du domaine, la modélisation dynamique et la conception orientée objet.

### 1.2 Objectifs

- Identifier les acteurs et les cas d'utilisation du système, puis les décrire textuellement.
- Construire les diagrammes de séquence système (DSS) des scénarios clés.
- Élaborer le diagramme de classes du domaine, indépendant de toute technologie, et vérifier sa cohérence sur un exemple concret (diagramme d'objets).
- Modéliser le comportement dynamique : activités (réservation, restitution) et machines à états (véhicule, réservation, contrat, facture).
- Concevoir le système : diagrammes de séquence de conception (patron BCE), diagramme de classes de conception (opérations, interfaces, dépendances) et architecture logicielle en trois couches (paquetages, composants, déploiement).
- Justifier les choix de modélisation et fournir le dictionnaire de données ainsi que la matrice de traçabilité.

> **Consigne pédagogique respectée :** le développement logiciel n'est pas obligatoire. Le projet livre donc un dossier de modélisation complet, dont tous les diagrammes sont produits avec **PlantUML** (outil autorisé par la fiche pédagogique, avec EA, StarUML et Visual Paradigm). Le code source de chaque diagramme (`.puml`) est fourni et reproductible.

### 1.3 Périmètre, hypothèses et conventions

Le cahier des charges étant rédigé en langage naturel, les hypothèses suivantes ont été retenues pour lever les ambiguïtés. Elles sont appliquées de façon cohérente dans tous les diagrammes.

| Réf. | Hypothèse / convention | Justification |
|---|---|---|
| H1 | Un contrat découle toujours d'une réservation confirmée. Le client et le véhicule du contrat sont ceux de la réservation. | Cahier des charges D : l'employé vérifie « son identité, son permis et sa réservation » ; RG07 et RG14. |
| H2 | Seules les réservations au statut **CONFIRMÉE** bloquent un créneau (RG04). Une réservation en attente, refusée ou annulée ne bloque pas le véhicule. | RG04 vise explicitement les réservations confirmées ; une demande en attente n'est pas encore un engagement. |
| H3 | Les dates de location sont des jours entiers ; une période est l'intervalle `[dateDébut, dateFin[`. Deux périodes se chevauchent si `début1 < fin2` et `début2 < fin1`. | Permet d'enchaîner deux locations le même jour (retour le matin, départ l'après-midi) sans chevauchement. |
| H4 | La durée facturée en jours est `dateFin − dateDébut` (nombre de nuits). Exemple Q5 : du 10 au 15 janvier = 5 jours. | Conforme à l'énoncé Q5 : « 10 au 15 janvier 2027 (5 jours) », « 300 DH par jour », « Facture 1 500 DH ». |
| H5 | Le montant prévisionnel vaut `tarifJournalier × nombre de jours + Σ(tarifJournalierOption × quantité × nombre de jours)`. | Le tarif appartient à la catégorie ; les options ont leur propre tarif journalier. |
| H6 | Les frais de retard valent `tarif journalier de la catégorie × nombre de jours de retard` (une majoration contractuelle pourrait s'y ajouter, elle est ici ignorée). | RG13 : « un retard entraîne des frais supplémentaires ». Hypothèse de calcul simple et vérifiable. |
| H7 | La caution est une garantie enregistrée sur le contrat (`montantCaution`, `cautionVersée`). Ce n'est pas un paiement de facture ; elle n'entre donc pas dans le solde de la facture. | Cahier des charges D et F : la caution est versée à la signature ; la facture est réglée par des paiements distincts (RG11, RG12). |
| H8 | Le niveau de carburant est représenté par une énumération (`VIDE`, `QUART`, `DEMI`, `TROIS_QUARTS`, `PLEIN`). | Modélisation métier simple, indépendante d'une jauge numérique. |
| H9 | La facture est créée à la clôture du contrat (retour du véhicule), avec un statut initial `ÉMISE`. | RG11 : « un contrat clôturé donne lieu à une facture ». |
| H10 | Un client peut avoir une réservation en attente sans permis enregistré, mais le permis valide est contrôlé à l'établissement du contrat (et le permis peut être enregistré avant). | RG09 : « un permis valide est obligatoire pour établir un contrat ». |

### 1.4 Démarche et organisation du dossier

Le dossier suit les trois phases demandées :

| Phase | Contenu | Questions | Semaine (fiche pédagogique) |
|---|---|---|---|
| Phase 1 – Modélisation fonctionnelle et du domaine | Cas d'utilisation, descriptions textuelles, DSS, classes du domaine, diagramme d'objets | Q1 à Q5 | Semaine 1 et début de semaine 2 |
| Phase 2 – Modélisation dynamique | Diagrammes d'activité (réservation, restitution), machines à états (véhicule, réservation, contrat, facture) | Q6, Q7 | Semaine 2 |
| Phase 3 – Conception orientée objet | Séquences de conception (BCE), classes de conception, architecture (paquetages, composants, déploiement) | Q8 à Q10 | Semaine 3 |
| Livrables transverses | Dictionnaire de données, matrice de traçabilité, conclusion (l'extension facultative fait l'objet d'un dossier séparé, section 9) | — | Semaine 3 |

---

## 2. Analyse des besoins

### 2.1 Besoins fonctionnels

Les besoins fonctionnels sont numérotés (BFxx) pour faciliter la traçabilité avec les modèles.

| Réf. | Domaine | Besoin fonctionnel | Acteurs concernés |
|---|---|---|---|
| BF01 | A. Clients | Inscription d'un client, authentification, modification des informations personnelles. | Client |
| BF02 | A. Clients | Enregistrement du permis de conduire du client. | Client |
| BF03 | A. Clients | Consultation de l'historique des locations du client. | Client |
| BF04 | B. Parc automobile | Ajout, modification et retrait d'un véhicule du parc (immatriculation, marque, modèle, kilométrage, catégorie, état). | Responsable |
| BF05 | B. Parc automobile | Gestion des catégories de véhicules et de leur tarif journalier. | Responsable |
| BF06 | B. Parc automobile | Programmation et suivi de la maintenance des véhicules. | Responsable |
| BF07 | C. Réservations | Consultation des disponibilités des véhicules sur une période. | Client |
| BF08 | C. Réservations | Saisie d'une demande de réservation (dates, catégorie, véhicule, options GPS / siège enfant / assurance complémentaire), vérification de la disponibilité, calcul du montant prévisionnel et confirmation par le client. | Client, Système |
| BF09 | C. Réservations | Acceptation ou refus d'une demande de réservation par un employé. | Employé |
| BF10 | C. Réservations | Annulation d'une réservation par le client avant l'établissement du contrat. | Client |
| BF11 | D. Contrats | Établissement du contrat : vérification de l'identité, du permis et de la réservation ; saisie du kilométrage initial, du carburant initial, de la caution et des conditions. | Employé |
| BF12 | D. Contrats | Signature du contrat, versement de la caution et remise du véhicule au client. | Client, Employé |
| BF13 | E. Retour | Enregistrement du retour : kilométrage final, carburant final, dommages éventuels, date effective de restitution. | Employé |
| BF14 | E. Retour | Calcul des frais de retard, de dommages et de carburant manquant, puis génération de la facture définitive. | Système |
| BF15 | E. Retour | Mise à jour de l'état du véhicule : maintenance si nécessaire, sinon disponible sous réserve des réservations existantes. | Système, Responsable |
| BF16 | F. Paiements | Encaissement des paiements en espèces, par carte ou par virement ; règlement d'une facture en plusieurs paiements ; conservation des transactions et calcul du solde restant. | Client, Employé, Passerelle bancaire |
| BF17 | G. Tableau de bord | Consultation des véhicules disponibles, locations en cours, réservations, taux d'utilisation du parc, chiffre d'affaires mensuel, véhicules en maintenance et factures non réglées. | Responsable |

### 2.2 Besoins non fonctionnels

| Réf. | Catégorie | Exigence non fonctionnelle | Traduction dans la conception |
|---|---|---|---|
| BNF01 | Sécurité | Authentification obligatoire pour les opérations sensibles ; mots de passe stockés hachés ; contrôle des rôles (client, employé, responsable). | `Utilisateur.motDePasseHaché`, `Utilisateur.vérifierMotDePasse()`, `CtrlAuthentification`, généralisation des acteurs. |
| BNF02 | Intégrité des données | Aucune réservation confirmée ne doit se chevaucher ; une immatriculation est unique ; un seul contrat actif par véhicule ; un paiement est rattaché à une seule facture. | Contraintes RG01, RG04, RG15, compositions, transactions, repositories. |
| BNF03 | Fiabilité / atomicité | Les opérations critiques (contrat, retour, paiement) sont atomiques : en cas d'erreur, aucun état intermédiaire n'est conservé. | Contrôleurs transactionnels, séquences de conception (création + sauvegarde), architecture en couches. |
| BNF04 | Traçabilité / auditabilité | Toutes les transactions de paiement sont conservées ; l'historique des locations est consultable. | Entité `Paiement` (composition de `Facture`), `Client.consulterHistorique()`. |
| BNF05 | Performance | Consultation des disponibilités et du tableau de bord en temps interactif. | Index sur immatriculation, dates, statuts ; requêtes dédiées des repositories ; cache possible pour le tableau de bord. |
| BNF06 | Maintenabilité / évolutivité | Le domaine métier ne dépend ni de l'interface, ni du SGBD, ni du framework. | Architecture 3 couches, inversion de dépendance (interfaces `IRepository`, `ICalculateurFrais`, `IPasserellePaiement`), patron BCE. |
| BNF07 | Ergonomie | Interface lisible, guidée par les cas d'utilisation, avec messages explicites (refus, solde restant). | Classes `IHM*` (boundary), messages de retour des DSS. |
| BNF08 | Portabilité | Application accessible depuis un navigateur Web, sans installation côté client. | Diagramme de déploiement : postes clients et postes internes équipés d'un navigateur, serveur applicatif, SGBD. |
| BNF09 | Disponibilité / intégrité des paiements | Un paiement par carte refusé ou en échec ne doit pas être enregistré ; pas de double débit. | `IPasserellePaiement.autoriserPaiement()` appelé avant l'enregistrement, référence de transaction unique. |

### 2.3 Règles de gestion

| Règle | Énoncé | Traduction dans les modèles |
|---|---|---|
| RG01 | Chaque véhicule possède une immatriculation unique. | `Véhicule.immatriculation {id}` ; contrainte OCL `isUnique` ; repository `trouverParImmatriculation`. |
| RG02 | Un véhicule appartient à une seule catégorie. | Association `Catégorie 1 — 0..* Véhicule` ; multiplicités 1 côté catégorie. |
| RG03 | Un client peut effectuer plusieurs réservations. | Association `Client 1 — 0..* Réservation` ; `IRéservationRepository.trouverParClient`. |
| RG04 | Deux réservations confirmées du même véhicule ne peuvent pas se chevaucher. | Garde dans `Véhicule.estDisponible()` et `IRéservationRepository.trouverConfirméesChevauchantes()` ; contrainte OCL ; garde de la machine à états Réservation. |
| RG05 | La date de fin est postérieure à la date de début. | Contrainte OCL sur `Réservation` ; contrôle dans l'activité de réservation et le DSS (`dateDébut < dateFin`). |
| RG06 | Un véhicule en maintenance ne peut pas être loué pendant cette maintenance. | `Véhicule.estEnMaintenance()` ; `Maintenance.chevauche()` ; état `EN_MAINTENANCE` de la machine à états Véhicule ; contrainte OCL. |
| RG07 | Une réservation donne lieu à au plus un contrat. | Association `Réservation 1 — 0..1 Contrat` ; garde de transition `Confirmée → Honorée`. |
| RG08 | Un contrat concerne exactement un client et un véhicule. | Associations `Contrat * — 1 Client` et `Contrat * — 1 Véhicule` ; contrainte de cohérence avec la réservation. |
| RG09 | Un permis valide est obligatoire pour établir un contrat. | `PermisConduire.estValide(date)` ; `CtrlContrat.vérifierPermis()` ; garde `[permis valide]` dans le DSS, la séquence de conception et la machine à états Contrat. |
| RG10 | Le kilométrage final est supérieur ou égal au kilométrage initial. | Contrainte OCL sur `Retour` ; `Contrat.validerKilométrage()` ; boucle de correction dans l'activité de restitution. |
| RG11 | Un contrat clôturé donne lieu à une facture. | Association `Contrat 1 — 0..1 Facture` ; contrainte OCL ; création de la facture dans `CtrlRetour`. |
| RG12 | Une facture peut être réglée en plusieurs paiements. | Composition `Facture 1 ◆— 0..* Paiement` ; machine à états Facture (`ÉMISE → PARTIELLEMENT_RÉGLÉE → RÉGLÉE`) ; boucle du DSS et de la séquence de paiement. |
| RG13 | Un retard entraîne des frais supplémentaires. | `Retour.calculerJoursRetard()` ; `ICalculateurFrais.calculerFraisRetard()` ; `Facture.fraisRetard` ; contrainte OCL. |
| RG14 | Une réservation annulée ne donne pas lieu à un contrat. | Machine à états Réservation (état final `Annulée`) ; contrainte OCL de cohérence du contrat ; garde de `établirContrat`. |
| RG15 | Un véhicule ne peut pas avoir deux contrats actifs simultanément. | Contrainte OCL ; `IContratRepository.trouverActifParVéhicule()` ; état `EN_LOCATION` exclusif du véhicule ; contrôle dans `CtrlContrat`. |

---

## 3. Phase 1 – Modélisation fonctionnelle et du domaine

### Q1. Diagramme de cas d'utilisation

#### Q1.1 Identification des acteurs

| Acteur | Type | Rôle et responsabilités |
|---|---|---|
| **Utilisateur** | Acteur abstrait (généralisé) | Factorise les caractéristiques communes à tous les utilisateurs du système (authentification, profil). Il n'est jamais instancié directement. |
| **Client** | Acteur principal | S'inscrit, s'authentifie, gère son profil et son permis, consulte les disponibilités et son historique, réserve, annule, signe le contrat et règle ses factures. |
| **Employé** | Acteur principal | Traite les demandes de réservation (accepte ou refuse), établit les contrats, remet et réceptionne les véhicules, enregistre les paiements, consulte les locations en cours. |
| **Responsable** | Acteur principal (spécialisation d'Employé) | Supervise l'activité : gère les véhicules, les catégories et tarifs, programme les maintenances, consulte le tableau de bord. Il hérite des cas d'utilisation de l'employé. |
| **Passerelle de paiement** | Acteur secondaire (système externe) | Autorise les paiements par carte et retourne une référence de transaction. Il ne prend pas l'initiative des cas d'utilisation. |

**Justification de la généralisation des acteurs.** `Client` et `Employé` partagent le besoin de s'authentifier et de gérer un profil : ils spécialisent l'acteur abstrait `Utilisateur`. `Responsable` est un employé particulier qui cumule les tâches de supervision (parc, maintenance, tableau de bord) : il spécialise `Employé`. Cette hiérarchie évite de dupliquer les associations et se retrouve, de façon cohérente, dans le diagramme de classes (`Utilisateur ← Client, Employé ← Responsable`).

#### Q1.2 Diagramme global

![Q1 – Diagramme global des cas d'utilisation](../diagrams/Q01a_cas_utilisation_global.png)

**Lecture et justification des relations.**

| Relation | Cas concernés | Justification |
|---|---|---|
| Généralisation d'acteurs | `Client`, `Employé` → `Utilisateur` ; `Responsable` → `Employé` | Mutualisation de l'authentification et du profil ; le responsable possède toutes les capacités de l'employé, plus la supervision. |
| `«include»` | `Réserver un véhicule` → `S'authentifier` | Toute réservation exige un client identifié (BF01, BNF01). |
| `«include»` | `Annuler une réservation`, `Gérer son profil`, `Consulter l'historique des locations`, `Régler une facture` → `S'authentifier` | Ces opérations portent sur les données personnelles ou financières d'un client identifié (BNF01). |
| `«include»` | `Établir un contrat de location` → `S'authentifier`, `Vérifier identité, permis et réservation` | L'employé doit être authentifié et le contrat ne peut être établi sans vérification préalable (RG09). |
| `«extend»` | `Remettre le véhicule` → `Établir un contrat de location` (condition : contrat signé et caution versée) | La remise est un comportement optionnel qui prolonge l'établissement du contrat uniquement lorsque la signature et la caution sont obtenues (cahier des charges D). |
| `«extend»` | `Payer par carte` → `Régler une facture` (condition : mode de paiement = carte) | Seul le paiement par carte nécessite l'intervention de l'acteur secondaire `Passerelle de paiement` ; les espèces et le virement sont traités directement. |
| Généralisation de cas | `Accepter une réservation`, `Refuser une réservation` → `Traiter une demande de réservation` | Les deux issues partagent le même prérequis (examen d'une demande en attente) et les mêmes postconditions (notification du client) ; elles se spécialisent en deux comportements distincts. |
| Généralisation de cas | `Ajouter un véhicule`, `Modifier un véhicule`, `Retirer un véhicule` → `Gérer les véhicules` | Factorisation des opérations de gestion du parc (BF04) ; le cas parent porte le sens général, les cas enfants les variantes concrètes. |
| Cas particuliers | `Annuler une réservation` (contrainte : avant l'établissement du contrat), `Consulter les locations en cours`, `Gérer les catégories et tarifs`, `Programmer une maintenance`, `Consulter le tableau de bord` | Cas directement rattachés à leur acteur ; ils couvrent respectivement BF10, BF13/BF17, BF05, BF06 et BF17. |

#### Q1.3 Diagramme détaillé du sous-système « Réservation »

![Q1 – Diagramme détaillé du sous-système Réservation](../diagrams/Q01b_cas_utilisation_reservation.png)

**Justification du détail.**

- `Réserver un véhicule` **inclut** `S'authentifier` (identification du client), `Vérifier la disponibilité du véhicule` (RG04 : pas de chevauchement avec une réservation confirmée ; RG06 : véhicule hors maintenance) et `Calculer le montant prévisionnel` (BF08, H5).
- `Consulter les disponibilités` **inclut** également `Vérifier la disponibilité du véhicule` : la vérification est un sous-comportement réutilisé par deux cas d'utilisation.
- `Ajouter des options` **étend** `Réserver un véhicule` au point d'extension « Choix des options », avec la condition `[le client souhaite des options]`. Les options (GPS, siège enfant, assurance complémentaire) sont facultatives : un `extend` est plus approprié qu'un `include`.
- `Traiter une demande de réservation` est spécialisé par `Accepter la réservation` et `Refuser la réservation` (généralisation). L'employé ne peut pas « traiter » une demande sans choisir l'une des deux issues.
- `Traiter une demande de réservation` **inclut** `Notifier le client` : que la demande soit acceptée ou refusée, le client est informé (les deux cas enfants héritent de cet `include`).
- `Accepter la réservation` **inclut** `Vérifier la disponibilité du véhicule` : la disponibilité est recontrôlée au moment de l'acceptation pour garantir RG04 (une autre réservation a pu être confirmée entre-temps).
- `Annuler une réservation` est accessible au client **avant l'établissement du contrat** (RG14) ; ce cas inclut `S'authentifier`.

---

### Q2. Description textuelle des cas d'utilisation

Les quatre cas d'utilisation demandés sont décrits ci-dessous selon le gabarit : nom, objectif, acteurs, préconditions, déclencheur, scénario nominal, scénarios alternatifs, exceptions, postconditions et règles de gestion.

#### Q2.1 Cas « Réserver un véhicule » (UC-RES)

| Rubrique | Description |
|---|---|
| **Nom** | Réserver un véhicule (UC-RES) |
| **Objectif** | Permettre à un client de réserver un véhicule disponible sur une période donnée, avec des options éventuelles, et faire valider la demande par un employé. |
| **Acteurs** | Client (principal), Employé (principal pour la validation), Système (support). |
| **Préconditions** | Le client est inscrit et authentifié. Les dates souhaitées sont renseignées. Le permis de conduire peut être enregistré (il sera contrôlé à l'établissement du contrat). |
| **Déclencheur** | Le client souhaite louer un véhicule pour une période donnée. |
| **Postconditions (succès)** | La réservation existe au statut `CONFIRMÉE` ; le véhicule est passé à l'état `RÉSERVÉ` (s'il n'est pas déjà en location) ; le montant prévisionnel est enregistré ; le client et l'employé sont notifiés. |
| **Postconditions (échec)** | Aucune réservation active n'est créée ; la demande est au statut `REFUSÉE` ou `ANNULÉE`, ou n'est pas enregistrée ; l'état du véhicule est inchangé. |
| **Règles de gestion** | RG03, RG04, RG05, RG06, RG07 (préparation), RG14. |

**Scénario nominal.**

| Étape | Acteur | Action / réponse |
|---|---|---|
| 1 | Client | Choisit une catégorie et saisit les dates de début et de fin (`dateDébut < dateFin`). |
| 2 | Système | Vérifie la validité des dates (RG05) et affiche les véhicules de la catégorie disponibles sur la période : véhicules hors maintenance (RG06) et sans chevauchement avec une réservation confirmée ou un contrat actif (RG04). |
| 3 | Client | Sélectionne un véhicule et ajoute éventuellement des options (GPS, siège enfant, assurance complémentaire), avec quantité. |
| 4 | Système | Vérifie la disponibilité du véhicule sélectionné et calcule le montant prévisionnel : `tarifJournalier × nbJours + Σ(tarifOption × quantité × nbJours)` (H5). |
| 5 | Système | Affiche le détail du montant prévisionnel et demande la confirmation du client. |
| 6 | Client | Confirme sa demande. |
| 7 | Système | Enregistre la réservation au statut `EN_ATTENTE`, avec ses lignes d'options, et notifie l'employé. |
| 8 | Employé | Consulte la demande, vérifie que le véhicule est toujours disponible (RG04) et accepte la réservation. |
| 9 | Système | Passe la réservation au statut `CONFIRMÉE`, le véhicule à l'état `RÉSERVÉ` et notifie le client. Fin du cas. |

**Scénarios alternatifs.**

| Réf. | Nom | Déroulement |
|---|---|---|
| A1 | Ajout ou retrait d'une option | Aux étapes 3 ou 5, le client ajoute ou retire une option (`extend` Ajouter des options) : le système recalcule et réaffiche le montant prévisionnel avant confirmation. |
| A2 | Véhicule indisponible | À l'étape 4, le véhicule est en maintenance ou chevauche une réservation confirmée (RG04, RG06) : le système refuse la demande, en indique le motif et propose des véhicules alternatifs de la même catégorie. Si le client choisit une alternative, retour à l'étape 4 ; sinon le cas se termine sans réservation. |
| A3 | Le client ne confirme pas | À l'étape 5, le client renonce : la demande n'est pas enregistrée, aucun objet réservation n'est créé, le véhicule reste inchangé. |
| A4 | Refus de l'employé | À l'étape 8, l'employé refuse la demande en saisissant un motif : la réservation passe à `REFUSÉE`, le motif est enregistré, le client est notifié, l'état du véhicule est inchangé. |
| A5 | Annulation par le client | Le client peut annuler une réservation `EN_ATTENTE` ou `CONFIRMÉE` avant l'établissement du contrat (RG14) : la réservation passe à `ANNULÉE` ; si elle était confirmée, le véhicule est libéré (état `DISPONIBLE` ou `RÉSERVÉ` si une autre réservation confirmée existe). |
| A6 | Employé non disponible | La demande reste au statut `EN_ATTENTE` ; elle est traitée ultérieurement (file d'attente des demandes). |

**Exceptions.**

| Réf. | Exception | Traitement |
|---|---|---|
| E1 | Dates invalides (`dateFin ≤ dateDébut`, RG05) | Le système refuse la saisie et affiche un message ; aucune réservation n'est créée. |
| E2 | Client non authentifié ou session expirée | Redirection vers l'authentification ; la demande n'est pas enregistrée. |
| E3 | Véhicule retiré du parc ou passé en maintenance entre la consultation et la confirmation | Le système refuse la demande (motif : véhicule indisponible) et propose des alternatives. |
| E4 | Erreur technique (enregistrement, notification) | La transaction est annulée : aucune réservation partielle n'est conservée ; un message d'erreur est affiché. |
| E5 | Acceptation d'une réservation déjà annulée ou refusée | L'employé en est informé ; l'opération est refusée (transition d'état interdite). |

#### Q2.2 Cas « Établir un contrat » (UC-CON)

| Rubrique | Description |
|---|---|
| **Nom** | Établir un contrat de location (UC-CON) |
| **Objectif** | Transformer une réservation confirmée en contrat de location signé, après vérification de l'identité, du permis et de la réservation, encaissement de la caution, puis remise du véhicule au client. |
| **Acteurs** | Employé (principal), Client (signature et remise du véhicule), Système (support). |
| **Préconditions** | La réservation est au statut `CONFIRMÉE`. Le client se présente à l'agence avec une pièce d'identité et son permis de conduire. Le véhicule est réservé et non loué. |
| **Déclencheur** | Le client se présente à l'agence à la date prévue pour prendre possession du véhicule. |
| **Postconditions (succès)** | Le contrat existe au statut `ACTIF`, signé, avec caution versée ; la réservation est `HONORÉE` ; le véhicule est à l'état `EN_LOCATION` ; le kilométrage initial et le niveau de carburant initial sont enregistrés. |
| **Postconditions (échec)** | Aucun contrat actif n'est créé ; le contrat éventuellement préparé est `ANNULÉ` ; la réservation et le véhicule restent dans leur état antérieur. |
| **Règles de gestion** | RG07, RG08, RG09, RG14, RG15 (et RG02 pour le tarif). |

**Scénario nominal.**

| Étape | Acteur | Action / réponse |
|---|---|---|
| 1 | Employé | Recherche la réservation du client (référence ou identité). |
| 2 | Système | Affiche les détails de la réservation confirmée : client, véhicule, dates, options, montant. |
| 3 | Employé | Vérifie l'identité du client (pièce d'identité) et contrôle son permis de conduire. |
| 4 | Système | Vérifie la validité du permis à la date d'établissement (RG09) et que la réservation est bien `CONFIRMÉE`. |
| 5 | Employé | Relève l'état du véhicule (kilométrage initial, niveau de carburant initial), fixe le montant de la caution et les conditions de location. |
| 6 | Système | Crée le contrat au statut `EN_PRÉPARATION` avec un numéro unique et l'affiche. |
| 7 | Client | Lit et signe le contrat ; l'employé enregistre la signature. |
| 8 | Employé | Encaisse la caution selon le mode choisi (espèces, carte, virement) et l'enregistre. |
| 9 | Système | Passe le contrat à `ACTIF`, la réservation à `HONORÉE`, le véhicule à `EN_LOCATION`, puis confirme la remise du véhicule. Fin du cas. |

**Scénarios alternatifs.**

| Réf. | Nom | Déroulement |
|---|---|---|
| A1 | Réservation introuvable ou non confirmée | Le système refuse l'établissement (RG07, RG14) : le client est orienté vers le cas « Réserver un véhicule ». |
| A2 | Permis absent, expiré ou non valide | Le système refuse l'établissement (RG09) ; l'employé informe le client. Aucun contrat n'est créé ; la réservation peut être annulée (RG14) ou rester en attente jusqu'à présentation d'un permis valide. |
| A3 | Option ajoutée avant signature | L'employé peut ajouter une ligne d'option au contrat en préparation (même mécanisme que pour la réservation) ; le montant est recalculé avant signature. |
| A4 | Refus de signer ou de verser la caution | Le client renonce : le contrat passe à `ANNULÉ` ; le véhicule n'est pas remis ; la réservation peut être annulée par le client. |
| A5 | Véhicule immobilisé (panne, accident) | Le contrat ne peut être établi ; l'employé propose un autre véhicule disponible, ce qui donne lieu à une nouvelle réservation. |
| A6 | Paiement de la caution par carte | Le système sollicite l'autorisation de la passerelle de paiement avant d'enregistrer la caution (cf. Q8). |

**Exceptions.**

| Réf. | Exception | Traitement |
|---|---|---|
| E1 | Permis invalide ou expiré (RG09) | Refus d'établissement, message à l'employé, aucun contrat. |
| E2 | Réservation déjà `HONORÉE`, `ANNULÉE` ou `REFUSÉE` | Refus ; aucun contrat supplémentaire (RG07, RG14). |
| E3 | Contrat déjà `ACTIF` pour ce véhicule (RG15) | Refus ; le véhicule ne peut pas être loué deux fois simultanément. |
| E4 | Erreur lors de l'enregistrement de la signature ou de la caution | La transaction est annulée ; le contrat reste `EN_PRÉPARATION` ou passe à `ANNULÉ` ; le véhicule n'est pas remis. |

#### Q2.3 Cas « Restituer un véhicule » (UC-RET)

| Rubrique | Description |
|---|---|
| **Nom** | Restituer un véhicule (UC-RET) |
| **Objectif** | Enregistrer le retour du véhicule, calculer les frais éventuels (retard, dommages, carburant manquant), générer la facture définitive, clôturer le contrat et mettre à jour l'état du véhicule. |
| **Acteurs** | Employé (principal), Client (restituant), Système (support). |
| **Préconditions** | Un contrat `ACTIF` existe pour ce client et ce véhicule ; le véhicule est à l'état `EN_LOCATION`. |
| **Déclencheur** | Le client ramène le véhicule à l'agence à la date de fin prévue ou après. |
| **Postconditions (succès)** | Le retour est enregistré (date effective, kilométrage final, carburant final, dommages) ; le contrat est `CLÔTURÉ` ; une facture définitive au statut `ÉMISE` est générée avec `soldeRestant = montantTotal` ; le kilométrage du véhicule est mis à jour ; le véhicule est `EN_MAINTENANCE`, `RÉSERVÉ` ou `DISPONIBLE` selon le cas. |
| **Postconditions (échec)** | Le contrat reste `ACTIF` ; aucune facture n'est générée ; le véhicule reste `EN_LOCATION`. |
| **Règles de gestion** | RG04, RG06, RG10, RG11, RG12 (facture payable en plusieurs paiements), RG13. |

**Scénario nominal.**

| Étape | Acteur | Action / réponse |
|---|---|---|
| 1 | Employé | Identifie le client et retrouve le contrat actif correspondant. |
| 2 | Employé | Contrôle l'état du véhicule et saisit : date effective de restitution, kilométrage final, niveau de carburant final, dommages éventuels (description). |
| 3 | Système | Vérifie que `kilométrageFinal ≥ kilométrageInitial` (RG10). |
| 4 | Système | Calcule les frais : retard si `dateEffective > dateFinPrévue` (RG13, H6), carburant manquant si `carburantFinal < carburantInitial`, dommages éventuels. |
| 5 | Système | Calcule `montantTotal = montantLocation + fraisRetard + fraisDommages + fraisCarburant`, génère la facture définitive (statut `ÉMISE`, `soldeRestant = montantTotal`) et la rattache au contrat (RG11). |
| 6 | Système | Enregistre le retour, clôture le contrat (statut `CLÔTURÉ`) et met à jour le kilométrage actuel du véhicule. |
| 7 | Système | Si des dommages nécessitent une réparation : crée une maintenance et passe le véhicule à `EN_MAINTENANCE` (RG06). Sinon : passe le véhicule à `RÉSERVÉ` si une réservation confirmée à venir existe, sinon à `DISPONIBLE` (RG04). |
| 8 | Employé | Remet la facture définitive au client, qui en prend connaissance (le règlement relève du cas « Régler une facture »). Fin du cas. |

**Scénarios alternatifs.**

| Réf. | Nom | Déroulement |
|---|---|---|
| A1 | Retour sans frais | Retour dans les délais, aucun dommage, carburant identique : `fraisRetard = fraisDommages = fraisCarburant = 0`, la facture vaut uniquement le montant de la location. |
| A2 | Retour avec retard | `dateEffective > dateFinPrévue` : `fraisRetard = tarifJournalier × nbJoursRetard` (RG13) et la facture est majorée d'autant. |
| A3 | Carburant manquant | `carburantFinal < carburantInitial` : des frais de carburant sont ajoutés à la facture. |
| A4 | Dommages constatés | Une description est enregistrée et des frais de dommages sont calculés. Si une réparation est nécessaire, le véhicule part en maintenance au lieu de redevenir disponible. |
| A5 | Réservation confirmée à venir | Le véhicule redevient `RÉSERVÉ` (et non `DISPONIBLE`) pour respecter la réservation existante (RG04, cahier des charges E). |
| A6 | Kilométrage final inférieur au kilométrage initial | À l'étape 3, le système refuse la valeur : l'employé corrige la saisie (boucle de l'activité de restitution, RG10). |

**Exceptions.**

| Réf. | Exception | Traitement |
|---|---|---|
| E1 | Aucun contrat actif pour ce client ou ce véhicule | Refus : le retour ne peut pas être enregistré. |
| E2 | Kilométrage final invalide (RG10) | Refus de validation, message, saisie à corriger ; le contrat reste actif. |
| E3 | Date effective antérieure à la date de début du contrat | Refus de la date, saisie à corriger. |
| E4 | Erreur technique lors de la génération de la facture | La clôture est annulée (transaction) ; le contrat reste actif, le véhicule reste en location. |

#### Q2.4 Cas « Régler une facture » (UC-PAY)

| Rubrique | Description |
|---|---|
| **Nom** | Régler une facture (UC-PAY) |
| **Objectif** | Enregistrer un ou plusieurs paiements sur une facture (espèces, carte, virement), conserver les transactions, calculer le solde restant et mettre à jour le statut de la facture. |
| **Acteurs** | Employé (principal, saisie), Client (payeur), Système, Passerelle de paiement (secondaire, si carte). |
| **Préconditions** | Une facture existe (contrat clôturé, RG11) et n'est pas soldée (`soldeRestant > 0`). |
| **Déclencheur** | Le client souhaite régler tout ou partie de sa facture. |
| **Postconditions (succès)** | Le ou les paiements sont enregistrés et rattachés à la facture ; `soldeRestant` est recalculé ; le statut de la facture est `PARTIELLEMENT_RÉGLÉE` ou `RÉGLÉE` ; le client reçoit un avis de solde ou un reçu. |
| **Postconditions (échec)** | Aucun paiement n'est enregistré pour la tentative refusée ; le solde et le statut de la facture restent inchangés. |
| **Règles de gestion** | RG11, RG12 (et RG13 pour les frais intégrés à la facture). |

**Scénario nominal (paiement partiel puis solde).**

| Étape | Acteur | Action / réponse |
|---|---|---|
| 1 | Employé | Consulte la facture : montant total et solde restant. |
| 2 | Client | Choisit un mode de paiement (espèces, carte ou virement) et un montant inférieur ou égal au solde restant. |
| 3 | Système | Si le mode est « carte », demande l'autorisation à la passerelle de paiement et récupère une référence de transaction ; sinon, enregistre la référence du reçu ou du virement. |
| 4 | Système | Enregistre le paiement (numéro, date, montant, mode, référence) et le rattache à la facture (RG12). |
| 5 | Système | Recalcule `soldeRestant = soldeRestant − montant` et met à jour le statut : `ÉMISE` → `PARTIELLEMENT_RÉGLÉE` si le solde reste positif, → `RÉGLÉE` si le solde est nul. |
| 6 | Système | Conserve la transaction et adresse au client un avis de solde restant (ou un reçu si la facture est soldée). |
| 7 | Client / Employé | Les étapes 2 à 6 sont répétées (boucle) tant que le client souhaite effectuer des paiements et que le solde est positif. |
| 8 | Système | Si `soldeRestant = 0`, la facture est `RÉGLÉE` et le reçu est émis. Fin du cas. |

*Exemple du sujet (Q5) : facture de 1 500 DH, paiement de 1 000 DH par carte (solde restant 500 DH, statut `PARTIELLEMENT_RÉGLÉE`), puis paiement de 500 DH en espèces (solde 0, statut `RÉGLÉE`).*

**Scénarios alternatifs.**

| Réf. | Nom | Déroulement |
|---|---|---|
| A1 | Paiement partiel | Le montant est strictement inférieur au solde : la facture passe à `PARTIELLEMENT_RÉGLÉE`, le solde restant est affiché ; le client pourra régler ultérieurement. |
| A2 | Paiement intégral en une fois | Le montant est égal au solde : la facture passe directement de `ÉMISE` à `RÉGLÉE`. |
| A3 | Paiement par carte refusé | La passerelle refuse l'autorisation : aucun paiement n'est enregistré, la facture reste inchangée ; le client peut choisir un autre mode de paiement. |
| A4 | Paiement en espèces ou par virement | Aucun appel à la passerelle : la référence est le numéro de reçu ou la référence du virement. |
| A5 | Paiement supérieur au solde | Refusé : le montant saisi doit être inférieur ou égal au solde restant ; l'employé corrige la saisie. |

**Exceptions.**

| Réf. | Exception | Traitement |
|---|---|---|
| E1 | Montant nul ou négatif | Refus, message, ressaisie. |
| E2 | Facture introuvable ou déjà `RÉGLÉE` | Refus : aucun paiement ne peut être ajouté. |
| E3 | Passerelle de paiement indisponible ou délai dépassé | Le paiement n'est pas enregistré (ou reste en attente) ; aucun double débit ; message à l'employé. |
| E4 | Erreur technique lors de l'enregistrement | Transaction annulée : le paiement n'est pas conservé, le solde reste inchangé. |

### Q3. Diagrammes de séquence système (DSS)

**Principe.** Un DSS représente les interactions entre les acteurs et le système **considéré comme une boîte noire** : seuls les acteurs et la ligne de vie `:Système` apparaissent. Les messages sont des **événements système** (requêtes des acteurs) et leurs réponses ; aucun contrôleur, objet métier, repository ou composant interne n'est représenté (leur conception fait l'objet de Q8). Les fragments combinés `alt`, `opt` et `loop` sont utilisés lorsque le scénario comporte des choix, des comportements optionnels ou des répétitions.

#### Q3.1 DSS « Réservation réussie »

![Q3 – DSS Réservation réussie](../diagrams/Q03a_dss_reservation_reussie.png)

- Le client consulte d'abord les disponibilités, puis formule sa demande (`demanderRéservation`). Le système retourne le **montant prévisionnel** ; le fragment `opt` couvre l'ajout d'une option complémentaire (le montant est recalculé).
- Après `confirmerDemande()`, le système enregistre la demande au statut **En attente** et retourne la référence de la réservation.
- L'employé accepte ensuite la demande (`accepterRéservation`) : le système confirme la réservation (statut **Confirmée**) et notifie le client.
- Le DSS respecte RG04, RG05 et RG06 : la disponibilité (absence de chevauchement, véhicule hors maintenance) est vérifiée avant l'enregistrement.

#### Q3.2 DSS « Véhicule indisponible »

![Q3 – DSS Véhicule indisponible](../diagrams/Q03b_dss_vehicule_indisponible.png)

- Le fragment `alt` distingue les deux causes possibles d'indisponibilité : créneau déjà couvert par une réservation confirmée ou un contrat actif (RG04), ou véhicule en maintenance sur la période (RG06). Dans les deux cas, la demande est refusée avec un motif et **aucune réservation n'est créée**.
- Le fragment `opt` représente le choix du client de demander une alternative : le système retourne les véhicules disponibles de la même catégorie et le client peut formuler une nouvelle demande sur un véhicule alternatif (le flux se poursuit alors comme dans le DSS « Réservation réussie »).

#### Q3.3 DSS « Établissement du contrat »

![Q3 – DSS Établissement du contrat](../diagrams/Q03c_dss_etablissement_contrat.png)

- L'employé retrouve d'abord la réservation confirmée, puis le système vérifie le permis (`vérifierPermis`).
- Le fragment `alt` sépare le cas nominal (réservation confirmée et permis valide) du cas de refus (permis absent ou expiré, ou réservation non confirmée) : dans le cas nominal, le contrat est établi (`établirContrat`) puis signé par le client (`signerContrat`).
- La caution est enregistrée (`enregistrerCaution`), puis le véhicule est remis au client. Le véhicule ne peut être remis qu'après signature et versement de la caution (cahier des charges D) ; RG07, RG08, RG09, RG14 et RG15 sont ainsi respectées.

#### Q3.4 DSS « Retour avec retard »

![Q3 – DSS Retour avec retard](../diagrams/Q03d_dss_retour_retard.png)

- L'employé retrouve le contrat actif, puis saisit le retour (date effective, kilométrage final, carburant final, dommages).
- Le système retourne les frais calculés : les frais de retard sont systématiquement évalués (nuls si le retour est dans les délais, positifs sinon — RG13) ; les fragments `opt` couvrent les dommages éventuels et le carburant manquant.
- Le système produit la **facture définitive** (RG11) et notifie le client. Le fragment `alt` final traduit la mise à jour de l'état du véhicule : passage en maintenance s'il faut réparer, sinon retour à l'état Disponible ou Réservé selon les réservations existantes.

#### Q3.5 DSS « Paiement partiel »

![Q3 – DSS Paiement partiel](../diagrams/Q03e_dss_paiement_partiel.png)

- L'employé consulte la facture (montant total, solde restant).
- Le fragment `loop` répète l'enregistrement des paiements jusqu'à ce que le solde soit nul ou que le client arrête de payer ; chaque paiement retourne le nouveau solde restant.
- Le fragment `alt` final distingue la facture **partiellement réglée** (solde positif, le client reçoit un avis de solde) de la facture **réglée** (reçu émis). L'exemple du sujet (1 000 DH puis 500 DH pour 1 500 DH) illustre ce scénario.

---

### Q4. Diagramme de classes du domaine

Le diagramme de classes du domaine décrit les **concepts métier** du domaine de la location de voitures, avec leurs attributs, leurs associations et multiplicités, et les énumérations. Il est volontairement **indépendant des technologies** : aucun type technique (pas de `VARCHAR`, de clé étrangère, d'annotation ORM), aucun patron d'implémentation (pas de repository, de contrôleur ni de DTO). Les types utilisés (`Identifiant`, `Texte`, `Date`, `Montant`, `Email`, etc.) sont des types métier.

#### Q4.1 Diagramme

![Q4 – Diagramme de classes du domaine](../diagrams/Q04_classes_domaine.png)

#### Q4.2 Concepts métier identifiés

| Concept | Responsabilité dans le domaine | Attributs principaux | Règles |
|---|---|---|---|
| **Utilisateur** (abstrait) | Porte l'identité et les coordonnées communes aux clients et au personnel. | idUtilisateur, nom, prénom, dateNaissance, email, téléphone, adresse | BNF01 |
| **Client** | Personne qui réserve et loue des véhicules. | dateInscription, permis (0..1) | RG03, RG09 |
| **Employé** | Membre du personnel qui valide les réservations et établit les contrats. | matricule, dateEmbauche | RG08 |
| **Responsable** | Employé qui gère le parc, les catégories, la maintenance et le tableau de bord. | (hérite de Employé) | BF04–BF06, BF17 |
| **PermisConduire** | Permis enregistré par le client ; sa validité conditionne l'établissement du contrat. | numéroPermis, dateDélivrance, dateExpiration, catégoriePermis | RG09 |
| **Catégorie** | Catégorie de véhicules (Économique, Citadine, Berline, SUV, Utilitaire) et son tarif journalier. | codeCatégorie, libellé, tarifJournalier, description | RG02, H5 |
| **Véhicule** | Véhicule du parc, identifié par son immatriculation, avec son état courant. | immatriculation, marque, modèle, année, kilométrageActuel, état | RG01, RG02, RG06, RG15 |
| **Maintenance** | Période d'immobilisation d'un véhicule pour entretien ou réparation. | numéroMaintenance, type, dateDébut, dateFinPrévue, dateFinRéelle, description, coût | RG06 |
| **OptionLocation** | Option proposée à la location (GPS, siège enfant, assurance complémentaire) avec son tarif journalier. | codeOption, libellé, tarifJournalier | BF08, H5 |
| **LigneOption** | Option effectivement choisie sur une réservation, avec quantité et tarif appliqué. | quantité, tarifJournalierAppliqué | H5 |
| **Réservation** | Demande de location d'un véhicule sur une période, avec options et statut. | numéroRéservation, dateCréation, dateDébut, dateFin, statut, montantPrévisionnel, motifRefus | RG03–RG07, RG14 |
| **Contrat** | Engagement signé entre le client et l'agence pour un véhicule et une période. | numéroContrat, dates, kilométrageInitial, niveauCarburantInitial, montantCaution, cautionVersée, conditionsLocation, statut | RG07–RG09, RG11, RG14, RG15 |
| **Retour** | Constat de restitution du véhicule clôturant le contrat. | dateEffective, kilométrageFinal, niveauCarburantFinal, dommagesConstatés, descriptionDommages | RG10, RG13 |
| **Facture** | Montant définitif dû par le client à la clôture du contrat. | numéroFacture, dateÉmission, montantLocation, fraisRetard, fraisDommages, fraisCarburant, montantTotal, statut, soldeRestant (dérivé) | RG11–RG13 |
| **Paiement** | Transaction de règlement (partielle ou totale) d'une facture. | numéroPaiement, datePaiement, montant, modePaiement, référenceTransaction | RG12 |

#### Q4.3 Justification des choix de modélisation

**Héritage `Utilisateur ← Client, Employé ← Responsable`.**

- `Client` et `Employé` partagent des attributs d'identité et de contact (nom, prénom, date de naissance, email, téléphone, adresse) : les factoriser dans une classe abstraite `Utilisateur` évite la duplication et correspond à la généralisation des acteurs du diagramme de cas d'utilisation.
- `Responsable` est un `Employé` particulier : il possède les mêmes attributs (`matricule`, `dateEmbauche`) et hérite de ses associations (il peut établir un contrat), tout en portant l'association `programme` vers `Maintenance`. La spécialisation est donc justifiée.
- Nous n'avons **pas** créé d'héritage pour les véhicules (pas de sous-classes `Économique`, `Berline`, `SUV`…). Les catégories sont des **données** (entité `Catégorie`) et non des types figés : le responsable peut gérer les catégories et leurs tarifs sans modifier le code. Cela respecte le principe « composition plutôt qu'héritage » et RG02.

**Compositions (relation « part-of » forte, cycle de vie lié).**

| Composition | Multiplicités | Justification |
|---|---|---|
| `Réservation ◆— LigneOption` | 1 → 0..* | Une ligne d'option n'existe que pour une réservation donnée ; elle est créée et supprimée avec elle et n'est jamais partagée entre deux réservations. |
| `Contrat ◆— Retour` | 1 → 0..1 | Le retour est le constat de clôture d'un contrat : il n'a pas d'existence propre en dehors du contrat qu'il clôture. |
| `Facture ◆— Paiement` | 1 → 0..* | Un paiement est rattaché à une seule facture ; il est conservé avec elle et n'a pas de sens sans elle. |
| `Véhicule ◆— Maintenance` | 1 → 0..* | Une fiche de maintenance concerne un seul véhicule et disparaît avec lui ; elle ne peut pas être partagée. |

**Agrégations.** Aucune agrégation (relation « part-of » faible) n'a été retenue. L'association `Catégorie 1 — 0..* Véhicule` est une **relation de classification** : la catégorie regroupe des véhicules pour définir un tarif, mais un véhicule n'est pas « composé » de sa catégorie et peut être reclassé. La traiter comme une agrégation donnerait une fausse idée de possession ; une association simple avec multiplicité `1` côté catégorie traduit exactement RG02.

**Choix structurants et justifications.**

| Choix | Modélisation retenue | Justification |
|---|---|---|
| Options de location | `OptionLocation` (catalogue) + `LigneOption` (composition de `Réservation`) | Le catalogue des options est réutilisable ; la ligne conserve la **quantité** et le **tarif appliqué au moment de la réservation** (traçabilité en cas de changement de tarif). |
| Catégorie d'une réservation | Non stockée sur `Réservation` ; dérivée du véhicule (`réservation.véhicule.catégorie`) | Éviter la redondance et garantir la cohérence : un véhicule appartient à une seule catégorie (RG02). |
| Caution | Attributs du `Contrat` (`montantCaution`, `cautionVersée`) | La caution est une garantie liée au contrat (H7) et non un paiement de facture ; elle ne doit pas être confondue avec les paiements de `Facture`. |
| Retour | Entité `Retour` composée dans `Contrat` | Regroupe les informations relevées à la restitution (km final, carburant final, dommages, date effective) et porte le calcul du retard (RG10, RG13). |
| Facture | `Contrat 1 — 0..1 Facture` | RG11 : un contrat clôturé donne lieu à exactement une facture ; le client et le véhicule de la facture sont dérivés du contrat (pas de redondance). |
| État du véhicule | Attribut énuméré `état` (`ÉtatVéhicule`) | Les cinq états demandés (disponible, réservé, en location, en maintenance, hors service) sont des valeurs d'énumération, pilotées par les événements (voir Q7). |
| Réservations et occupation | Aucune association « occupation » séparée | L'occupation d'un véhicule se déduit des réservations confirmées, des contrats actifs et des maintenances ; le modèle reste minimal et sans données redondantes. |

#### Q4.4 Contraintes métier formalisées (OCL)

Les contraintes ci-dessous formalisent les règles de gestion qui ne peuvent pas être exprimées par les seules multiplicités. Les invariants sont notés entre accolades dans le diagramme pour les plus importants.

| Règle | Contrainte OCL (indicative) |
|---|---|
| RG01 | `context Véhicule inv: Véhicule.allInstances()->isUnique(immatriculation)` |
| RG02 | Garanti par la multiplicité `1` de l'association `Catégorie 1 — 0..* Véhicule`. |
| RG03 | Garanti par la multiplicité `0..*` de l'association `Client 1 — 0..* Réservation`. |
| RG04 | `context Réservation inv: Réservation.allInstances()->forAll(r \| r <> self and r.véhicule = self.véhicule and r.statut = StatutRéservation::CONFIRMÉE and self.statut = StatutRéservation::CONFIRMÉE implies r.dateFin <= self.dateDébut or self.dateFin <= r.dateDébut)` |
| RG05 | `context Réservation inv: dateFin > dateDébut` (idem pour `Contrat : dateFinPrévue > dateDébut`). |
| RG06 | `context Réservation inv: self.statut = StatutRéservation::CONFIRMÉE implies self.véhicule.maintenances->forAll(m \| self.dateFin <= m.dateDébut or self.dateDébut >= m.dateFinEffective)` avec `dateFinEffective = dateFinRéelle si renseignée, sinon dateFinPrévue`. |
| RG07 | Garanti par `Réservation 1 — 0..1 Contrat` ; `context Réservation inv: self.contrat->size() <= 1`. |
| RG08 | Garanti par `Contrat * — 1 Client` et `Contrat * — 1 Véhicule` ; de plus : `context Contrat inv: self.client = self.réservation.client and self.véhicule = self.réservation.véhicule`. |
| RG09 | `context Contrat inv: self.client.permis->notEmpty() and self.client.permis.estValide(self.dateÉtablissement)` |
| RG10 | `context Retour inv: kilométrageFinal >= contrat.kilométrageInitial` |
| RG11 | `context Contrat inv: self.statut = StatutContrat::CLÔTURÉ implies self.facture->size() = 1` |
| RG12 | Garanti par `Facture 1 ◆— 0..* Paiement` ; `context Facture inv: soldeRestant = montantTotal - paiements.montant->sum()` |
| RG13 | `context Retour inv: dateEffective > contrat.dateFinPrévue implies contrat.facture.fraisRetard > 0` |
| RG14 | `context Contrat inv: self.réservation.statut <> StatutRéservation::ANNULÉE and self.réservation.statut <> StatutRéservation::REFUSÉE` |
| RG15 | `context Contrat inv: Contrat.allInstances()->forAll(c \| c <> self and c.véhicule = self.véhicule and c.statut = StatutContrat::ACTIF implies self.statut <> StatutContrat::ACTIF)` |
| Montants | `context Facture inv: montantTotal = montantLocation + fraisRetard + fraisDommages + fraisCarburant` et cohérence statut/solde : `ÉMISE` si `soldeRestant = montantTotal`, `PARTIELLEMENT_RÉGLÉE` si `0 < soldeRestant < montantTotal`, `RÉGLÉE` si `soldeRestant = 0`. |

---

### Q5. Diagramme d'objets

#### Q5.1 Situation modélisée

Le sujet décrit la location suivante : **client Ahmed El Amrani** ; **véhicule Toyota Yaris – 12345-A-6** ; **catégorie Économique / 300 DH par jour** ; **période du 10 au 15 janvier 2027 (5 jours)** ; **facture de 1 500 DH** ; **paiements de 1 000 DH puis 500 DH**.

Pour représenter une situation complète et conforme au diagramme de classes, nous montrons les objets au **moment de l'après-location** (véhicule restitué et facture soldée). Les objets `resa`, `contrat`, `retour`, `karim`, `facture`, `paiement1` et `paiement2` complètent les objets directement cités par l'énoncé, car le diagramme de classes impose ces liens (une facture découle d'un contrat clôturé, lui-même issu d'une réservation, etc.). Les attributs temporels et les montants ont été renseignés de façon cohérente avec les hypothèses H3 à H9.

#### Q5.2 Diagramme d'objets

![Q5 – Diagramme d'objets](../diagrams/Q05_diagramme_objets.png)

#### Q5.3 Vérification de la conformité au diagramme de classes

| Élément de la situation | Objet(s) du diagramme | Vérification de conformité |
|---|---|---|
| Client Ahmed El Amrani | `ahmed : Client` (idUtilisateur `CL-001`, nom `El Amrani`, prénom `Ahmed`) | Instance de `Client`, qui hérite des attributs de `Utilisateur` (nom, prénom, email, téléphone…) : conforme à l'héritage. |
| Permis de conduire (implicite pour louer) | `permisAhmed : PermisConduire` | Association `Client 1 — 0..1 PermisConduire` respectée ; le permis est valide à la date du contrat (12/03/2029 > 10/01/2027) : RG09 vérifiée. |
| Toyota Yaris – 12345-A-6 | `yaris : Véhicule` (immatriculation `12345-A-6`, marque Toyota, modèle Yaris, état `DISPONIBLE`) | Immatriculation unique (RG01) ; un seul lien `classe` vers `eco` (RG02). |
| Catégorie / tarif : Économique / 300 DH par jour | `eco : Catégorie` (libellé `Économique`, tarifJournalier `300 DH`) | Association `Catégorie 1 — 0..* Véhicule` : `eco` est reliée à `yaris`. |
| Période du 10 au 15 janvier 2027 | `resa : Réservation` (dateDébut 10/01/2027, dateFin 15/01/2027, statut `HONORÉE`) et `contrat : Contrat` | `dateDébut < dateFin` (RG05) ; un seul contrat pour la réservation (RG07) ; `contrat` relié à exactement un client et un véhicule (RG08). |
| 5 jours à 300 DH | `facture.montantLocation = 1 500 DH`, `montantTotal = 1 500 DH` | 5 × 300 = 1 500 ; `montantTotal = montantLocation + fraisRetard + fraisDommages + fraisCarburant = 1 500 + 0 + 0 + 0`. |
| Retour du véhicule (implicite) | `retour : Retour` (dateEffective 15/01/2027, kilométrageFinal 27 350, carburant `PLEIN`, dommages `faux`) | `kilométrageFinal (27 350) ≥ kilométrageInitial (27 000)` : RG10. Retour dans les délais et sans dommage : frais nuls. `Contrat ◆— Retour` : une seule instance de `Retour` pour le contrat, statut du contrat `CLÔTURÉ`. |
| Facture 1 500 DH | `facture : Facture` (numéro `FAC-2027-0042`, montantTotal `1 500 DH`) | `Contrat 1 — 0..1 Facture` : une seule facture pour le contrat clôturé (RG11). |
| Paiements 1 000 DH puis 500 DH | `paiement1 : Paiement` (1 000 DH, CARTE) et `paiement2 : Paiement` (500 DH, ESPÈCES) | Composition `Facture ◆— 0..* Paiement` : chaque paiement est relié à `facture` uniquement (RG12) ; `soldeRestant = 1 500 − (1 000 + 500) = 0`, statut `RÉGLÉE`. |

**Contrôle des multiplicités et des contraintes.**

- `ahmed` est relié à `resa` (`effectue`), `contrat` (`conclut`) et `permisAhmed` (`possède`) ; il n'y a qu'un `permisAhmed` pour ce client (0..1).
- `yaris` est relié à `eco` (`classe`), `resa` (`est réservé par`) et `contrat` (`est loué dans`).
- `resa` est reliée à `ahmed`, `yaris` et `contrat` (0..1 contrat).
- `contrat` est relié à `ahmed`, `yaris`, `resa`, `karim` (l'employé qui l'a établi), `retour` et `facture`.
- `facture` est reliée à `contrat` et aux deux paiements.
- Aucun objet `LigneOption` n'apparaît, ce qui est cohérent avec l'énoncé : aucune option n'a été souscrite (0..* lignes d'options).

**Conclusion de la vérification.** La situation est **conforme** au diagramme de classes du domaine : chaque objet est une instance d'une classe du diagramme, chaque lien correspond à une association ou une composition avec des multiplicités valides, et toutes les règles de gestion applicables (RG01, RG02, RG05, RG07, RG08, RG09, RG10, RG11, RG12, RG14, RG15) sont satisfaites.

---

## 4. Phase 2 – Modélisation dynamique

### Q6. Diagrammes d'activité

Les deux processus demandés (réservation et restitution) sont modélisés avec des **partitions (couloirs)**, afin de distinguer clairement les responsabilités du **Client**, de l'**Employé** et du **Système**. Les nœuds de décision portent des gardes entre crochets ; les actions décrivent le travail réalisé dans chaque couloir.

#### Q6.1 Processus de réservation

![Q6 – Diagramme d'activité : processus de réservation](../diagrams/Q06a_activite_reservation.png)

**Description et justification.**

| Élément du diagramme | Rôle | Règles / besoins couverts |
|---|---|---|
| Couloir **Client** | Choix de la catégorie, des dates, du véhicule et des options ; confirmation ou abandon ; réception des notifications. | BF07, BF08 |
| Couloir **Système** | Vérification de la disponibilité (boucle `repeat`), proposition d'alternatives, calcul du montant prévisionnel, enregistrement de la réservation, notifications, mise à jour du statut et de l'état du véhicule. | RG03, RG04, RG05, RG06 |
| Couloir **Employé** | Examen de la demande et décision d'acceptation ou de refus. | BF09 |
| Boucle de disponibilité | Tant que le véhicule est indisponible et que le client choisit une alternative, le système revérifie le nouveau véhicule. | RG04, RG06 |
| Décision « Véhicule disponible sur la période ? » | Si non : proposition de véhicules alternatifs ; si oui : sortie de la boucle. | RG04, RG06, RG05 |
| Décision « Un véhicule disponible a été retenu ? » | Si non (le client a renoncé) : enregistrement de l'abandon et notification de refus, puis fin. | — |
| Décision « Confirmer la demande ? » | Si non : annulation de la demande, notification, fin ; si oui : enregistrement au statut `EN_ATTENTE`. | BF08 |
| Décision « Accepter la réservation ? » | Si non : statut `REFUSÉE` avec motif et notification ; si oui : statut `CONFIRMÉE`, véhicule `RÉSERVÉ`, notification de confirmation. | BF09, RG04 |

Le processus se termine par trois issues exclusives (abandon, refus, confirmation), chacune matérialisée par un nœud final distinct. Les états des objets manipulés (réservation, véhicule) sont détaillés dans les machines à états (Q7).

#### Q6.2 Processus de restitution

![Q6 – Diagramme d'activité : processus de restitution](../diagrams/Q06b_activite_restitution.png)

**Description et justification.**

| Élément du diagramme | Rôle | Règles / besoins couverts |
|---|---|---|
| Couloir **Client** | Ramène le véhicule, prend connaissance de la facture (le règlement est traité par le cas « Régler une facture »). | BF13, BF16 |
| Couloir **Employé** | Identification du client et du contrat actif, relevé de la date effective, du kilométrage final, du carburant final et des dommages, remise de la facture. | BF13 |
| Couloir **Système** | Contrôle du kilométrage (boucle de correction), calcul des frais, génération de la facture, clôture du contrat, mise à jour du véhicule. | RG06, RG10, RG11, RG13 |
| Boucle de saisie du kilométrage | Tant que `kilométrageFinal < kilométrageInitial`, l'employé corrige la saisie ; le système revérifie. | RG10 |
| Calcul des frais | Frais de retard si `dateEffective > dateFinPrévue` (RG13) ; frais de carburant si le niveau final est inférieur au niveau initial ; frais de dommages éventuels. | BF14, H6 |
| Facture définitive et clôture | `montantTotal` calculé, facture créée au statut `ÉMISE`, contrat clôturé (`CLÔTURÉ`), retour enregistré, kilométrage du véhicule mis à jour. | RG11, H9 |
| Décision « Dommages nécessitant une réparation ? » | Si oui : création d'une maintenance et passage du véhicule à `EN_MAINTENANCE` ; si non : véhicule `RÉSERVÉ` s'il existe une réservation confirmée à venir, sinon `DISPONIBLE`. | RG06, RG04 |

**Cohérence avec les autres modèles.** Les actions du système reprennent les événements des DSS (Q3) et les opérations des classes du domaine (Q4/Q9) : `estEnMaintenance`, `calculerJoursRetard`, `clôturer`, `générerFacture`. Les décisions correspondent aux états des machines à états (Q7) : le véhicule passe de `EN_LOCATION` à `EN_MAINTENANCE`, `RÉSERVÉ` ou `DISPONIBLE` ; le contrat passe de `ACTIF` à `CLÔTURÉ` ; la facture naît à l'état `ÉMISE`.

---

### Q7. Diagrammes d'états-transitions

Quatre machines à états sont construites : **Véhicule**, **Réservation**, **Contrat** et **Facture**. Chaque transition est étiquetée selon la syntaxe `événement [garde] / action`. Les états finaux sont représentés par le symbole de fin UML.

#### Q7.1 Machine à états du Véhicule

![Q7 – Machine à états : Véhicule](../diagrams/Q07a_etats_vehicule.png)

| État | Signification | Transitions sortantes (événement [garde] / action → cible) |
|---|---|---|
| **Disponible** | Véhicule en état de marche, non réservé, non loué. | `réservation confirmée [véhicule disponible sur la période] / affecter la réservation` → **Réservé** ; `maintenance programmée [véhicule disponible] / créer la maintenance` → **En maintenance** ; `retrait du parc [décision du responsable]` → **Hors service**. |
| **Réservé** | Une réservation confirmée bloque un créneau à venir. | `annulation de la réservation [aucune autre réservation confirmée] / libérer le véhicule` → **Disponible** ; `remise du véhicule [contrat signé et caution versée] / démarrer le contrat` → **En location**. |
| **En location** | Le véhicule est remis au client dans le cadre d'un contrat actif (exclusivité RG15). | `restitution sans maintenance [aucune réservation confirmée à venir] / clôturer le contrat` → **Disponible** ; `restitution sans maintenance [réservation confirmée à venir] / clôturer le contrat` → **Réservé** ; `restitution avec dommages [réparation nécessaire] / créer la maintenance` → **En maintenance**. |
| **En maintenance** | Immobilisation pour entretien ou réparation ; aucune location possible (RG06). | `fin de maintenance [aucune réservation confirmée à venir] / remettre en service` → **Disponible** ; `fin de maintenance [réservation confirmée à venir] / remettre en service` → **Réservé** ; `retrait du parc [véhicule irréparable]` → **Hors service**. |
| **Hors service** | Véhicule retiré du parc (réformé ou en attente de décision). | `remise en service [décision du responsable]` → **Disponible**. |

**Justification.** Les cinq états sont exactement ceux du cahier des charges (B). Les gardes traduisent RG04 (une réservation confirmée à venir impose l'état `RÉSERVÉ` à la fin d'une location ou d'une maintenance) et RG06 (aucune location pendant une maintenance). L'état `EN_LOCATION` est exclusif : un véhicule ne peut pas être dans deux contrats actifs (RG15). Un véhicule réservé qui devrait partir en maintenance est d'abord libéré par l'annulation de la réservation (transition `Réservé → Disponible`), ce qui préserve la cohérence avec RG14.

#### Q7.2 Machine à états de la Réservation

![Q7 – Machine à états : Réservation](../diagrams/Q07b_etats_reservation.png)

| État | Transition (événement [garde] / action → cible) |
|---|---|
| **En attente** (état initial) | Création : `création de la demande [dates valides et véhicule disponible] / numéroter, calculer le montant prévisionnel`. Puis : `acceptation par l'employé [véhicule toujours disponible] / notifier le client, réserver le véhicule` → **Confirmée** ; `refus par l'employé [motif renseigné] / notifier le client` → **Refusée** ; `annulation par le client [avant contrat] / notifier l'employé` → **Annulée**. |
| **Confirmée** | `annulation par le client [avant établissement du contrat] / libérer le véhicule, notifier l'employé` → **Annulée** ; `établissement du contrat [permis valide] / associer le contrat` → **Honorée**. |
| **Refusée** (final) | Aucune transition sortante. |
| **Annulée** (final) | Aucune transition sortante ; ne donne jamais lieu à un contrat (RG14). |
| **Honorée** (final) | La réservation a été transformée en contrat (RG07 : au plus un contrat). |

**Justification.** Seule la réservation `CONFIRMÉE` bloque le créneau (RG04, H2) ; la garde de l'acceptation vérifie à nouveau la disponibilité. L'annulation est possible tant que le contrat n'est pas établi (cahier des charges C, RG14). L'état `Honorée` est final car une réservation ne donne lieu qu'à un seul contrat (RG07).

#### Q7.3 Machine à états du Contrat

![Q7 – Machine à états : Contrat](../diagrams/Q07c_etats_contrat.png)

| État | Transition (événement [garde] / action → cible) |
|---|---|
| **En préparation** (état initial) | Création : `création du contrat [réservation confirmée] / renseigner client, véhicule, dates, kilométrage initial, carburant, caution et conditions`. Puis : `signature et caution versée [permis valide (RG09) et réservation confirmée] / enregistrer la signature et la caution, remettre le véhicule, passer le véhicule EN_LOCATION` → **Actif** ; `désistement du client [avant signature] / libérer la réservation` → **Annulé**. |
| **Actif** | `restitution du véhicule [kilométrageFinal ≥ kilométrageInitial (RG10)] / enregistrer le retour, clôturer le contrat, générer la facture` → **Clôturé**. |
| **Clôturé** (final) | Aucune transition sortante ; donne lieu à exactement une facture (RG11). |
| **Annulé** (final) | Aucune transition sortante ; aucun contrat actif, aucun véhicule remis. |

**Justification.** Le contrat n'est **actif** qu'après la signature et le versement de la caution (cahier des charges D, RG09). Les gardes de la transition vers `Actif` imposent un permis valide et une réservation confirmée (RG07, RG09, RG14) ; le véhicule passe alors à `EN_LOCATION`, ce qui garantit RG15 (un seul contrat actif par véhicule). La clôture exige un kilométrage final valide (RG10) et déclenche la facture (RG11).

#### Q7.4 Machine à états de la Facture

![Q7 – Machine à états : Facture](../diagrams/Q07d_etats_facture.png)

| État | Transition (événement [garde] / action → cible) |
|---|---|
| **Émise (non réglée)** (état initial) | Création : `génération de la facture [contrat clôturé] / calculer montantTotal, soldeRestant = montantTotal`. Puis : `paiement enregistré [0 < montant < soldeRestant] / soldeRestant = soldeRestant − montant` → **Partiellement réglée** ; `paiement enregistré [montant ≥ soldeRestant] / soldeRestant = 0` → **Réglée**. |
| **Partiellement réglée** | Auto-transition : `paiement enregistré [montant < soldeRestant] / soldeRestant = soldeRestant − montant` ; `paiement enregistré [montant ≥ soldeRestant] / soldeRestant = 0` → **Réglée**. |
| **Réglée** (final) | Aucune transition sortante : la facture est soldée (`soldeRestant = 0`). |

**Justification.** La facture naît à l'état `ÉMISE` lors de la clôture du contrat (RG11). Chaque paiement réduit le solde restant (RG12) ; une facture peut donc être réglée en plusieurs fois (états `PARTIELLEMENT_RÉGLÉE` puis `RÉGLÉE`). L'auto-transition sur `Partiellement réglée` traduit un paiement partiel supplémentaire sans changement d'état. L'exemple du sujet (1 500 DH → 1 000 DH → 500 DH) suit exactement ce cycle.

---

## 5. Phase 3 – Conception orientée objet

### Q8. Diagrammes de séquence de conception

**Principe et correspondance avec les DSS.** Chaque DSS de Q3 est transformé en diagramme de séquence de conception en introduisant les responsabilités du patron **BCE (Boundary – Control – Entity)** :

| Stéréotype | Rôle | Classes utilisées |
|---|---|---|
| **Boundary** (interface) | Reçoit les événements des acteurs, affiche les résultats, ne contient aucune règle métier. | `IHMRéservation`, `IHMContrat`, `IHMRetour`, `IHMPaiement` (et `PasserelleBancaire` comme frontière externe). |
| **Control** (coordination) | Orchestre le cas d'utilisation : enchaîne les vérifications, appelle les entités et les repositories, gère la transaction. | `CtrlRéservation`, `CtrlContrat`, `CtrlRetour`, `CtrlPaiement`. |
| **Entity** (objets métier) | Porte les données et le comportement métier (règles de gestion, calculs, changements d'état). | `Véhicule`, `Réservation`, `LigneOption`, `Contrat`, `Retour`, `Facture`, `Paiement`, `Client` + repositories (`VéhiculeRepository`, `RéservationRepository`, `ContratRepository`, `FactureRepository`, `PaiementRepository`). |
| **Services / interfaces** | Calculs externalisés ou accès à un système externe derrière une interface. | `CalculateurFrais` (`ICalculateurFrais`), `PasserelleBancaire` (`IPasserellePaiement`). |

Les messages des DSS deviennent des appels de méthodes : un message `demanderRéservation(...)` du DSS devient, côté conception, un enchaînement `IHMRéservation → CtrlRéservation → Véhicule/Réservation/Repositories`. Les réponses des entités sont explicitées (retours en pointillés).

#### Q8.1 Réservation réussie (conception)

![Q8 – Séquence de conception : réservation réussie](../diagrams/Q08a_seq_conception_reservation.png)

- `IHMRéservation` transmet la consultation des disponibilités à `CtrlRéservation`, qui interroge `VéhiculeRepository.trouverDisponibles(...)`.
- Lors de la demande, le contrôleur charge le véhicule (`trouverParImmatriculation`), lui demande `estDisponible(début, fin)` (RG04, RG06), crée l'entité `Réservation` et, pour chaque option, une `LigneOption` (composition, tarif journalier appliqué).
- Le montant prévisionnel est calculé par l'entité `Réservation.calculerMontantPrévisionnel()` ; le fragment `opt` montre l'ajout d'une option qui crée une nouvelle ligne et recalcule le montant.
- À la confirmation, la réservation est sauvegardée par `RéservationRepository` au statut `EN_ATTENTE`. Lorsque l'employé accepte, le contrôleur recharge la réservation, revérifie `Véhicule.estDisponible(...)`, appelle `Réservation.confirmer()`, `Véhicule.changerÉtat(RÉSERVÉ)` puis sauvegarde : la réservation est `CONFIRMÉE` et le client est notifié.

#### Q8.2 Véhicule indisponible (conception)

![Q8 – Séquence de conception : véhicule indisponible](../diagrams/Q08b_seq_conception_indisponible.png)

- Le contrôleur vérifie la maintenance via `Véhicule.estEnMaintenance(début, fin)` (RG06) et le chevauchement via `RéservationRepository.trouverConfirméesChevauchantes(...)` (RG04).
- Le fragment `alt` distingue le cas d'indisponibilité (retour d'un refus motivé, aucune entité `Réservation` créée) du cas disponible.
- Dans le fragment `opt`, `CtrlRéservation.proposerAlternatives(...)` interroge `VéhiculeRepository.trouverDisponibles(...)` puis le client peut choisir un véhicule alternatif ; le contrôleur crée alors la réservation sur ce nouveau véhicule et calcule le montant. Cette conception reprend exactement les messages du DSS Q3.2.

#### Q8.3 Établissement du contrat (conception)

![Q8 – Séquence de conception : établissement du contrat](../diagrams/Q08c_seq_conception_contrat.png)

- Le contrôleur charge la réservation (`RéservationRepository.trouverParNuméro`), puis vérifie le permis en déléguant au client (`Client.permisEstValide(dateÉtablissement)`, qui s'appuie sur `PermisConduire.estValide(date)` — RG09).
- Dans le fragment `alt` nominal, `CtrlContrat.établirContrat(...)` vérifie `Réservation.estConfirmée()`, crée l'entité `Contrat` (statut `EN_PRÉPARATION`) et la sauvegarde via `ContratRepository`.
- La signature est enregistrée sur le contrat (`Contrat.enregistrerSignature(signature)`). L'encaissement de la caution appelle `Contrat.marquerCautionVersée(modePaiement)`, puis `Véhicule.changerÉtat(EN_LOCATION)` et `Réservation.honorer()` ( états `ACTIF`, `EN_LOCATION`, `HONORÉE` — RG07, RG08, RG15).
- La branche `else` couvre le permis invalide ou la réservation non confirmée : aucun contrat n'est créé (RG09, RG14).

#### Q8.4 Retour avec retard (conception)

![Q8 – Séquence de conception : retour avec retard](../diagrams/Q08d_seq_conception_retour.png)

- `CtrlRetour` charge le contrat actif (`ContratRepository.trouverParNuméro`), puis valide le kilométrage via `Contrat.validerKilométrage(kmFinal)` (RG10).
- Dans le fragment `alt` nominal, le contrôleur crée l'entité `Retour` (composition dans `Contrat`), clôture le contrat (`Contrat.clôturer(retour)`) et délègue les calculs à l'interface `ICalculateurFrais` (implémentée par `CalculateurFrais`) : `calculerMontantLocation`, `calculerFraisRetard` (RG13), `calculerFraisDommages` (fragment `opt` dommages) et `calculerFraisCarburant` (fragment `opt` carburant manquant).
- L'entité `Facture` est créée (statut `ÉMISE`), sauvegardée via `FactureRepository`, et le contrat est sauvegardé. Le second fragment `alt` met à jour le véhicule : `EN_MAINTENANCE` (et création d'une maintenance) s'il faut réparer, sinon `DISPONIBLE` ou `RÉSERVÉ`. L'IHM affiche la facture à l'employé et notifie le client.
- La branche `else` traite le kilométrage invalide (message d'erreur, aucune clôture).

#### Q8.5 Paiement partiel (conception)

![Q8 – Séquence de conception : paiement partiel](../diagrams/Q08e_seq_conception_paiement.png)

- `CtrlPaiement` charge la facture (`FactureRepository.trouverParNuméro`), puis la boucle `loop` répète l'enregistrement des paiements.
- Si le mode est `CARTE` (fragment `opt`), le contrôleur appelle l'interface `IPasserellePaiement` (implémentée par `AdaptateurPasserelleBancaire`,frontière externe `PasserelleBancaire`) : `autoriserPaiement(montant, numCarte)` retourne une référence de transaction.
- Dans le fragment `alt` « paiement autorisé », le contrôleur crée l'entité `Paiement` (composition de `Facture`), l'ajoute à la facture (`Facture.ajouterPaiement`), qui met à jour son statut (`PARTIELLEMENT_RÉGLÉE` ou `RÉGLÉE`) et son solde restant, puis sauvegarde paiement et facture. Le sous-fragment `alt` interne informe le client : avis de solde restant si `soldeRestant > 0`, reçu si `soldeRestant = 0`.
- La branche `else` couvre le paiement refusé par la passerelle : aucun paiement n'est enregistré, un message d'erreur est remonté.

---

### Q9. Diagramme de classes de conception

Le diagramme de classes de conception enrichit le modèle du domaine avec les **opérations**, les **types**, les **visibilités** (`+` public, `#` protégé, `-` privé), les **interfaces** et les **dépendances** nécessaires. Pour rester lisible, il est présenté en trois vues complémentaires qui forment un même modèle de conception :

1. **Vue domaine enrichi** : entités métier avec attributs, opérations et associations (héritage et compositions conservés depuis Q4).
2. **Vue services et interfaces** : services métier, interfaces (ports) et repositories.
3. **Vue présentation / application** : classes `boundary`, classes `control` et dépendances vers les interfaces.

#### Q9.1 Vue 1/3 – Domaine enrichi

![Q9 – Classes de conception : domaine enrichi](../diagrams/Q09a_classes_conception_domaine.png)

**Apports par rapport au modèle du domaine (Q4).**

| Élément | Enrichissement | Justification |
|---|---|---|
| `Utilisateur` | Attribut protégé `motDePasseHaché` ; opérations `modifierProfil(...)`, `vérifierMotDePasse(...)`. | BNF01 : authentification et gestion du profil sans stocker de mot de passe en clair. |
| `Client` | `consulterHistorique()`, `enregistrerPermis(permis)`. | BF02, BF03. |
| `Employé` | `traiterDemande(réservation, accepter, motif)`. | BF09 : accepter ou refuser une demande. |
| `Responsable` | `programmerMaintenance(véhicule, type, début, finPrévue)`. | BF06. |
| `PermisConduire` | `estValide(date)`. | RG09 : permis valide à la date d'établissement du contrat. |
| `Véhicule` | `estDisponible(début, fin)`, `estEnMaintenance(début, fin)`, `changerÉtat(état)`, `mettreÀJourKilométrage(km)`. | RG04, RG06, RG10, RG15 ; machine à états du véhicule (Q7.1). |
| `Maintenance` | `chevauche(début, fin)`, `estTerminée()`. | RG06. |
| `LigneOption` | `calculerMontant()`. | H5 : quantité × tarif appliqué. |
| `Réservation` | `calculerMontantPrévisionnel()`, `estConfirmée()`, `chevauche(autre)`, `confirmer()`, `refuser(motif)`, `annuler()`, `honorer()`. | Règles RG04, RG05, RG07, RG14 ; transitions de la machine à états Réservation (Q7.2). |
| `Contrat` | Attribut `signature [0..1]` ; `estActif()`, `calculerDurée()`, `validerKilométrage(kmFinal)`, `enregistrerSignature(signature)`, `marquerCautionVersée(mode)`, `clôturer(retour)`. | RG08, RG09, RG10, RG15 ; transitions de la machine à états Contrat (Q7.3). |
| `Retour` | `calculerJoursRetard(dateFinPrévue)`. | RG13. |
| `Facture` | `ajouterPaiement(paiement)`, `calculerMontantTotal()`, `calculerSoldeRestant()`, `mettreÀJourStatut()`, `estRéglée()`. | RG11, RG12 ; machine à états Facture (Q7.4). |

**Visibilités.** Les attributs sont privés (`-`) ou protégés (`#`) dans le cas de l'héritage (`Utilisateur`), ce qui garantit l'encapsulation : seul le comportement du domaine modifie l'état interne. Les opérations métier sont publiques (`+`). Les types (`Identifiant`, `Texte`, `Date`, `DateHeure`, `Montant`, `Entier`, `Booléen`, `Signature`, `Email`, `Téléphone`, `Adresse`, `Immatriculation`, `Année`, `RéférenceTransaction`, ainsi que les énumérations de Q4) restent des types métier indépendants de la persistance.

#### Q9.2 Vue 2/3 – Services métier, interfaces et repositories

![Q9 – Classes de conception : services, interfaces et repositories](../diagrams/Q09c_classes_conception_interfaces.png)

- **`ICalculateurFrais` / `CalculateurFrais`** : centralise les calculs de facturation (montant de location, frais de retard — RG13, frais de carburant manquant, frais de dommages). L'interface permet de faire varier la stratégie de calcul sans modifier `CtrlRetour` (principe d'inversion de dépendance).
- **`IPasserellePaiement` / `AdaptateurPasserelleBancaire`** : isole le système bancaire externe derrière un port ; l'adaptateur traduit les appels vers l'API de la passerelle (patron Adapter / Ports & Adapters).
- **Repositories** : `IRéservationRepository` (dont `trouverConfirméesChevauchantes(...)` pour RG04), `IVéhiculeRepository` (`trouverDisponibles(...)` pour RG04/RG06), `IContratRepository` (`trouverActifParVéhicule(...)` pour RG15), `IFactureRepository` (`trouverNonRéglées()` pour le tableau de bord), `IPaiementRepository`. Les contrôleurs ne dépendent que de ces interfaces ; leurs implémentations concrètes appartiennent à la couche « Accès aux données » (Q10).
- Les entités référencées dans les signatures (`Contrat`, `Réservation`, `Véhicule`, `Facture`, `Paiement`) sont celles de la vue 1/3.

#### Q9.3 Vue 3/3 – Présentation, application et dépendances

![Q9 – Classes de conception : présentation, application et interfaces](../diagrams/Q09b_classes_conception_application.png)

**Classes de contrôle et responsabilités.**

| Contrôleur | Cas d'utilisation orchestrés | Opérations principales | Dépendances (interfaces) |
|---|---|---|---|
| `CtrlAuthentification` | S'inscrire, s'authentifier, gérer son profil, enregistrer son permis | `inscrireClient`, `authentifier`, `enregistrerPermis` | Entités `Client`, `Utilisateur`, `PermisConduire` |
| `CtrlRéservation` | Consulter les disponibilités, réserver, annuler, accepter/refuser | `consulterDisponibilités`, `demanderRéservation`, `ajouterOption`, `confirmerDemande`, `accepterRéservation`, `refuserRéservation`, `annulerRéservation` | `IRéservationRepository`, `IVéhiculeRepository` |
| `CtrlContrat` | Établir un contrat, vérifier le permis, signer, encaisser la caution, remettre le véhicule | `rechercherRéservation`, `vérifierPermis`, `établirContrat`, `enregistrerSignature`, `encaisserCaution`, `remettreVéhicule` | `IContratRepository`, `IRéservationRepository`, `IVéhiculeRepository` |
| `CtrlRetour` | Restituer un véhicule | `rechercherContratActif`, `enregistrerRetour`, `créerMaintenance` | `IContratRepository`, `IFactureRepository`, `ICalculateurFrais` |
| `CtrlPaiement` | Régler une facture | `consulterFacture`, `enregistrerPaiement` | `IFactureRepository`, `IPaiementRepository`, `IPasserellePaiement` |
| `CtrlParc` | Gérer les véhicules, programmer une maintenance | `ajouterVéhicule`, `modifierVéhicule`, `retirerVéhicule`, `programmerMaintenance` | `IVéhiculeRepository` |
| `CtrlTableauDeBord` | Consulter le tableau de bord | `véhiculesDisponibles`, `locationsEnCours`, `tauxUtilisationParc`, `chiffreAffairesMensuel`, `véhiculesEnMaintenance`, `facturesNonRéglées` | `IFactureRepository`, `IContratRepository` (et repositories du parc) |

**Classes `boundary` et dépendances.** Chaque interface homme-machine (`IHMRéservation`, `IHMContrat`, `IHMRetour`, `IHMPaiement`) ne dialogue qu'avec son contrôleur (`<<use>>`) : elle ne contient ni règle de gestion ni accès aux données. Les flèches en pointillés vers les interfaces montrent l'inversion de dépendance : les contrôleurs dépendent d'abstractions (`IRepository`, `ICalculateurFrais`, `IPasserellePaiement`), pas d'implémentations techniques. Les opérations privées (`-`) comme `vérifierDisponibilité`, `calculerMontantPrévisionnel` ou `créerMaintenance` sont des méthodes internes de coordination.

**Traçabilité DSS → conception (extrait).**

| Événement système (DSS, Q3) | Message de conception (Q8) | Opération de contrôle (Q9) | Entités / services sollicités |
|---|---|---|---|
| `demanderRéservation(...)` | `IHMRéservation → CtrlRéservation.demanderRéservation(...)` | `CtrlRéservation.demanderRéservation` | `Véhicule.estDisponible`, `Réservation.créer`, `LigneOption.créer`, `Réservation.calculerMontantPrévisionnel` |
| `confirmerDemande()` | `CtrlRéservation.confirmerDemande(réservation)` | `CtrlRéservation.confirmerDemande` | `Réservation.changerStatut(EN_ATTENTE)`, `IRéservationRepository.sauvegarder` |
| `accepterRéservation(réf)` | `CtrlRéservation.accepterRéservation(numRéservation)` | `CtrlRéservation.accepterRéservation` | `Réservation.confirmer`, `Véhicule.changerÉtat(RÉSERVÉ)` |
| `établirContrat(...)` | `CtrlContrat.établirContrat(...)` | `CtrlContrat.établirContrat` | `Réservation.estConfirmée`, `Contrat.créer`, `IContratRepository.sauvegarder` |
| `signerContrat(num)` | `CtrlContrat.enregistrerSignature(...)` | `CtrlContrat.enregistrerSignature` | `Contrat.enregistrerSignature` |
| `enregistrerCaution(...)` | `CtrlContrat.encaisserCaution(...)` | `CtrlContrat.encaisserCaution` | `Contrat.marquerCautionVersée`, `Véhicule.changerÉtat`, `Réservation.honorer` |
| `enregistrerRetour(...)` | `CtrlRetour.enregistrerRetour(...)` | `CtrlRetour.enregistrerRetour` | `Contrat.validerKilométrage`, `Retour.créer`, `Contrat.clôturer`, `CalculateurFrais.*`, `Facture.créer` |
| `enregistrerPaiement(...)` | `CtrlPaiement.enregistrerPaiement(...)` | `CtrlPaiement.enregistrerPaiement` | `Paiement.créer`, `Facture.ajouterPaiement`, `Facture.mettreÀJourStatut`, `IPasserellePaiement.autoriserPaiement` |

---

### Q10. Architecture logicielle

L'architecture proposée est une **architecture en trois couches** (présentation, métier, accès aux données), complétée par l'inversion de dépendance (le domaine définit les interfaces, l'infrastructure les implémente) et par un adaptateur pour la passerelle de paiement externe.

#### Q10.1 Diagramme de paquetages

![Q10 – Diagramme de paquetages](../diagrams/Q10a_paquetages.png)

| Couche / paquetage | Contenu | Responsabilités |
|---|---|---|
| **Présentation** | `IHM Réservation`, `IHM Contrat`, `IHM Retour`, `IHM Paiement`, `IHM Tableau de bord` | Afficher les écrans, collecter les saisies, appeler les contrôleurs ; aucune règle métier. |
| **Application** | `CtrlAuthentification`, `CtrlRéservation`, `CtrlContrat`, `CtrlRetour`, `CtrlPaiement`, `CtrlParc`, `CtrlTableauDeBord` | Coordonner les cas d'utilisation, gérer les transactions, déléguer au domaine. |
| **Domaine** | Entités métier (`Client`, `Véhicule`, `Réservation`, `Contrat`, `Facture`, …), services métier (`CalculateurFrais`), interfaces/ports (`IRepository`, `ICalculateurFrais`, `IPasserellePaiement`). | Porter les règles de gestion et les contrats d'interfaces ; ne dépend d'aucune couche technique. |
| **Accès aux données (Infrastructure)** | Implémentations des repositories, `AdaptateurPasserelleBancaire`, ORM / SGBD. | Persister et charger les entités, appeler la passerelle bancaire externe ; implémente les interfaces du domaine. |
| **Systèmes externes** | Passerelle bancaire. | Autoriser les paiements par carte. |

**Règle de dépendance.** `Présentation → Application → Domaine ← Infrastructure`. Le paquetage `Domaine` ne dépend d'aucun autre paquetage : il est indépendant de l'UI, du framework et du SGBD. L'infrastructure dépend du domaine (elle implémente ses interfaces), et non l'inverse : c'est l'inversion de dépendance qui rend le domaine testable et remplaçable.

#### Q10.2 Diagramme de composants

![Q10 – Diagramme de composants](../diagrams/Q10b_composants.png)

| Composant | Rôle | Interfaces fournies / requises |
|---|---|---|
| **IHM Web (Présentation)** | Regroupe les IHM Réservation, Contrat, Retour, Paiement et Tableau de bord. | Requiert `IRéservation`, `IContrat`, `IRetour`, `IPaiement` (interfaces de service fournies par les contrôleurs). |
| **Contrôleurs applicatifs** | Regroupe `CtrlRéservation`, `CtrlContrat`, `CtrlRetour`, `CtrlPaiement`, `CtrlParc / Auth / Tableau de bord`. | Fournit `IRéservation`, `IContrat`, `IRetour`, `IPaiement` ; requiert `IRepository<T>`, `IPasserellePaiement` et le domaine métier. |
| **Domaine métier** | Entités et services métier (`CalculateurFrais`). | Définit les interfaces `IRepository<T>` et les règles métier ; utilisé par les contrôleurs. |
| **Accès aux données (Repositories)** | Implémente les repositories (`IRéservationRepository`, `IVéhiculeRepository`, `IContratRepository`, `IFactureRepository`, `IPaiementRepository`). | Implémente `IRepository<T>` ; utilise le SGBD (SQL/JDBC). |
| **Adaptateur passerelle bancaire** | Adapte l'API de la passerelle au port `IPasserellePaiement`. | Implémente `IPasserellePaiement` ; appelle la passerelle bancaire en HTTPS. |
| **Passerelle bancaire** (externe) | Autorise les paiements par carte. | API HTTPS. |
| **SGBD relationnel** | Stocke les données persistantes. | Accédé par le composant Accès aux données. |

#### Q10.3 Diagramme de déploiement

![Q10 – Diagramme de déploiement](../diagrams/Q10c_deploiement.png)

| Nœud / environnement | Artefact déployé | Communication |
|---|---|---|
| **Poste client** (navigateur Web) | Application Web (SPA) : IHM Réservation / Paiement. | HTTPS/TLS, REST/JSON vers le serveur d'application. |
| **Poste interne agence** (Employé / Responsable) | Application Web (SPA) : IHM Contrat / Retour / Tableau de bord. | HTTPS/TLS, REST/JSON vers le serveur d'application. |
| **Serveur d'application** → environnement d'exécution | Application de gestion de location (API REST + logique métier : contrôleurs, domaine). | Reçoit les requêtes HTTPS ; dialogue avec le SGBD en TCP/IP (SQL) et avec la passerelle en HTTPS. |
| **Serveur de base de données** | SGBD relationnel (PostgreSQL / MySQL). | TCP/IP, port 5432 (PostgreSQL) ou 3306 (MySQL). |
| **Passerelle bancaire** (système externe) | API de paiement. | HTTPS (autorisation de paiement). |

**Justification.** Le déploiement respecte la séparation des couches : la présentation est exécutée dans le navigateur des clients et des postes internes ; l'application et le domaine sont hébergés sur un serveur applicatif ; les données sont centralisées dans un SGBD relationnel. La passerelle bancaire est un système externe toujours atteint via l'adaptateur, jamais directement par le domaine. Cette architecture est indépendante du langage ou du framework retenu (Java/Spring, .NET, Node.js, PHP, etc.).

---

## 6. Dictionnaire de données

### 6.1 Principes et conventions

Le dictionnaire de données décrit chaque classe du modèle du domaine (Q4) et ses enrichissements de conception (Q9), chaque attribut avec son type, sa cardinalité (obligatoire ou optionnelle) et les contraintes qui le concernent. Il constitue la référence pour la traduction du modèle vers une base de données relationnelle.

- **Types métier.** `Identifiant` (chaîne unique), `Texte`, `Email`, `Téléphone`, `Adresse`, `Immatriculation`, `Date`, `DateHeure`, `Entier`, `Année`, `Montant` (nombre décimal positif, en DH), `Booléen`, `Signature`, `RéférenceTransaction`, `String`, `Pourcentage`, `List<T>`. Ces types restent indépendants du SGBD ; leur correspondance physique (par exemple `VARCHAR`, `DATE`, `TIMESTAMP`, `NUMERIC(10,2)`, `BOOLEAN`) est laissée à la couche d'accès aux données.
- **Cardinalité.** Les attributs sont obligatoires (`1`) sauf mention `[0..1]` (facultatifs).
- **Identifiants métier.** `idUtilisateur`, `matricule`, `numéroPermis`, `codeCatégorie`, `immatriculation`, `numéroMaintenance`, `codeOption`, `numéroRéservation`, `numéroContrat`, `numéroFacture`, `numéroPaiement` sont des identifiants uniques. L'immatriculation est l'identifiant métier du véhicule (RG01).
- **Attributs dérivés.** `Facture.soldeRestant` et `Réservation.catégorie` ne sont pas stockés : ils sont calculés (respectivement `montantTotal − Σ paiements` et `véhicule.catégorie`), ce qui évite toute redondance.
- **Cohérence avec Q9.** Les attributs protégés (`#`) ou privés (`-`) de Q9 correspondent aux attributs du dictionnaire ; les opérations (méthodes) ne figurent pas dans le dictionnaire de données, mais dans Q9.

### 6.2 Classes et attributs

| Classe | Attribut | Type | Card. | Description / contraintes | Origine |
|---|---|---|---|---|---|
| **Utilisateur** (abstrait) | `idUtilisateur` | Identifiant | 1 | Identifiant unique de l'utilisateur. | Q4 |
| | `nom` | Texte | 1 | Nom de famille. | Q4 |
| | `prénom` | Texte | 1 | Prénom. | Q4 |
| | `dateNaissance` | Date | 1 | Date de naissance (client majeur, etc.). | Q4 |
| | `email` | Email | 1 | Adresse e-mail, identifiant de connexion (unique). | Q4 |
| | `téléphone` | Téléphone | 1 | Numéro de téléphone. | Q4 |
| | `adresse` | Adresse | 1 | Adresse postale. | Q4 |
| | `motDePasseHaché` | String | 1 | Empreinte du mot de passe (jamais en clair). | Q9 (BNF01) |
| **Client** | `dateInscription` | Date | 1 | Date d'inscription du client. | Q4 |
| | `permis` | PermisConduire | 0..1 | Permis enregistré (association `possède`). | Q4 (RG09) |
| **Employé** | `matricule` | Identifiant | 1 | Matricule interne de l'employé. | Q4 |
| | `dateEmbauche` | Date | 1 | Date d'embauche. | Q4 |
| **Responsable** | — | — | — | Hérite de `Employé` ; aucune donnée propre. | Q4 |
| **PermisConduire** | `numéroPermis` | Identifiant | 1 | Numéro unique du permis. | Q4 |
| | `dateDélivrance` | Date | 1 | Date de délivrance. | Q4 |
| | `dateExpiration` | Date | 1 | Date de fin de validité ; `estValide(date)` exige `date ≤ dateExpiration`. | Q4 (RG09) |
| | `catégoriePermis` | Texte | 1 | Catégories de véhicules autorisées (ex. B). | Q4 |
| **Catégorie** | `codeCatégorie` | Identifiant | 1 | Code unique (ex. `CAT-ECO`). | Q4 |
| | `libellé` | Texte | 1 | Économique, Citadine, Berline, SUV, Utilitaire. | Q4 |
| | `tarifJournalier` | Montant | 1 | Tarif de location par jour (ex. 300 DH), `≥ 0`. | Q4 (H5) |
| | `description` | Texte | 1 | Description commerciale de la catégorie. | Q4 |
| **Véhicule** | `immatriculation` | Immatriculation | 1 | Identifiant unique (ex. `12345-A-6`). | Q4 (RG01) |
| | `marque` | Texte | 1 | Marque (ex. Toyota). | Q4 |
| | `modèle` | Texte | 1 | Modèle (ex. Yaris). | Q4 |
| | `année` | Année | 1 | Année de mise en circulation. | Q4 |
| | `kilométrageActuel` | Entier | 1 | Kilométrage courant, mis à jour au retour ; `≥ kilométrageInitial` du dernier contrat. | Q4 (RG10) |
| | `état` | ÉtatVéhicule | 1 | État courant (voir 6.3). | Q4 (Q7.1) |
| **Maintenance** | `numéroMaintenance` | Identifiant | 1 | Identifiant unique de l'intervention. | Q4 |
| | `type` | TypeMaintenance | 1 | Préventive, curative ou réparation. | Q4 |
| | `dateDébut` | Date | 1 | Début de l'immobilisation. | Q4 |
| | `dateFinPrévue` | Date | 1 | Fin prévue ; `dateFinPrévue ≥ dateDébut`. | Q4 |
| | `dateFinRéelle` | Date | 0..1 | Renseignée à la clôture de la maintenance. | Q4 |
| | `description` | Texte | 1 | Nature des travaux. | Q4 |
| | `coût` | Montant | 0..1 | Coût réel une fois la maintenance terminée. | Q4 |
| **OptionLocation** | `codeOption` | Identifiant | 1 | Code unique (GPS, siège enfant, assurance…). | Q4 |
| | `libellé` | Texte | 1 | Libellé de l'option. | Q4 |
| | `tarifJournalier` | Montant | 1 | Tarif de l'option par jour et par unité. | Q4 (H5) |
| **LigneOption** | `quantité` | Entier | 1 | Nombre d'unités de l'option, `≥ 1`. | Q4 |
| | `tarifJournalierAppliqué` | Montant | 1 | Tarif figé au moment de la réservation (traçabilité). | Q4 |
| **Réservation** | `numéroRéservation` | Identifiant | 1 | Référence unique (ex. `RES-2027-0042`). | Q4 |
| | `dateCréation` | DateHeure | 1 | Horodatage de la création. | Q4 |
| | `dateDébut` | Date | 1 | Début de la location ; `dateDébut < dateFin` (RG05). | Q4 |
| | `dateFin` | Date | 1 | Fin de la location ; `> dateDébut`. | Q4 (RG05) |
| | `statut` | StatutRéservation | 1 | Statut courant (voir 6.3). | Q4 (Q7.2) |
| | `montantPrévisionnel` | Montant | 1 | Montant estimé (location + options), recalculé à chaque changement d'option. | Q4 (H5) |
| | `motifRefus` | Texte | 0..1 | Obligatoire si `statut = REFUSÉE`. | Q4 |
| | `catégorie` (dérivé) | Catégorie | — | `véhicule.catégorie` ; non stocké. | Q4 |
| **Contrat** | `numéroContrat` | Identifiant | 1 | Référence unique (ex. `CTR-2027-0042`). | Q4 |
| | `dateÉtablissement` | DateHeure | 1 | Horodatage d'établissement. | Q4 |
| | `dateDébut` | Date | 1 | Début de la location ; `dateDébut < dateFinPrévue`. | Q4 |
| | `dateFinPrévue` | Date | 1 | Fin contractuelle. | Q4 |
| | `kilométrageInitial` | Entier | 1 | Relevé à la remise du véhicule. | Q4 (RG10) |
| | `niveauCarburantInitial` | NiveauCarburant | 1 | Niveau de carburant à la remise. | Q4 |
| | `montantCaution` | Montant | 1 | Montant de la caution, `≥ 0`. | Q4 (H7) |
| | `cautionVersée` | Booléen | 1 | Vrai si la caution a été encaissée. | Q4 (H7) |
| | `conditionsLocation` | Texte | 1 | Conditions générales acceptées et signées. | Q4 |
| | `signature` | Signature | 0..1 | Signature du client, renseignée à la signature. | Q9 |
| | `statut` | StatutContrat | 1 | Statut courant (voir 6.3). | Q4 (Q7.3) |
| **Retour** | `dateEffective` | DateHeure | 1 | Date et heure de restitution ; `≥ contrat.dateDébut`. | Q4 |
| | `kilométrageFinal` | Entier | 1 | Relevé à la restitution ; `≥ contrat.kilométrageInitial` (RG10). | Q4 (RG10) |
| | `niveauCarburantFinal` | NiveauCarburant | 1 | Niveau de carburant au retour. | Q4 |
| | `dommagesConstatés` | Booléen | 1 | Vrai si au moins un dommage est constaté. | Q4 |
| | `descriptionDommages` | Texte | 0..1 | Obligatoire si `dommagesConstatés = vrai`. | Q4 |
| **Facture** | `numéroFacture` | Identifiant | 1 | Référence unique (ex. `FAC-2027-0042`). | Q4 |
| | `dateÉmission` | Date | 1 | Date d'émission (clôture du contrat). | Q4 (H9) |
| | `montantLocation` | Montant | 1 | `tarifJournalier × nombre de jours` (H4, H5). | Q4 |
| | `fraisRetard` | Montant | 1 | `tarifJournalier × nbJoursRetard` si retard, sinon 0 (RG13, H6). | Q4 (RG13) |
| | `fraisDommages` | Montant | 1 | Frais de remise en état éventuels, `≥ 0`. | Q4 |
| | `fraisCarburant` | Montant | 1 | Frais de carburant manquant éventuels, `≥ 0`. | Q4 |
| | `montantTotal` | Montant | 1 | `montantLocation + fraisRetard + fraisDommages + fraisCarburant`. | Q4 |
| | `statut` | StatutFacture | 1 | Statut courant (voir 6.3). | Q4 (Q7.4) |
| | `soldeRestant` (dérivé) | Montant | — | `montantTotal − Σ paiements.montant` ; non stocké. | Q4 (RG12) |
| **Paiement** | `numéroPaiement` | Identifiant | 1 | Référence unique (ex. `PAY-001`). | Q4 |
| | `datePaiement` | DateHeure | 1 | Horodatage de l'encaissement. | Q4 |
| | `montant` | Montant | 1 | Montant réglé, `> 0` et `≤ soldeRestant` au moment du paiement. | Q4 (RG12) |
| | `modePaiement` | ModePaiement | 1 | Espèces, carte ou virement (voir 6.3). | Q4 |
| | `référenceTransaction` | Texte | 0..1 | Référence de la passerelle (carte), du reçu ou du virement ; obligatoire pour une carte. | Q4 (Q8.5) |

### 6.3 Énumérations

| Énumération | Valeurs | Utilisée par | Description |
|---|---|---|---|
| **ÉtatVéhicule** | `DISPONIBLE`, `RÉSERVÉ`, `EN_LOCATION`, `EN_MAINTENANCE`, `HORS_SERVICE` | `Véhicule.état` | Cycle de vie du véhicule (Q7.1 ; cahier des charges B). |
| **StatutRéservation** | `EN_ATTENTE`, `CONFIRMÉE`, `REFUSÉE`, `ANNULÉE`, `HONORÉE` | `Réservation.statut` | Cycle de vie de la réservation (Q7.2). Seule `CONFIRMÉE` bloque le créneau (RG04, H2). |
| **StatutContrat** | `EN_PRÉPARATION`, `ACTIF`, `CLÔTURÉ`, `ANNULÉ` | `Contrat.statut` | Cycle de vie du contrat (Q7.3). |
| **StatutFacture** | `ÉMISE`, `PARTIELLEMENT_RÉGLÉE`, `RÉGLÉE` | `Facture.statut` | Cycle de vie de la facture (Q7.4, RG12). |
| **ModePaiement** | `ESPÈCES`, `CARTE`, `VIREMENT` | `Paiement.modePaiement` | Modes de règlement acceptés (cahier des charges F). |
| **NiveauCarburant** | `VIDE`, `QUART`, `DEMI`, `TROIS_QUARTS`, `PLEIN` | `Contrat.niveauCarburantInitial`, `Retour.niveauCarburantFinal` | Niveau de carburant (H8) ; un niveau final inférieur au niveau initial génère des frais. |
| **TypeMaintenance** | `PRÉVENTIVE`, `CURATIVE`, `RÉPARATION` | `Maintenance.type` | Nature de l'immobilisation ; `RÉPARATION` est utilisé après des dommages constatés au retour. |

### 6.4 Associations, compositions et contraintes de multiplicité

| Association | Classes et multiplicités | Type UML | Rôle / contrainte |
|---|---|---|---|
| `possède` | `Client 1 — 0..1 PermisConduire` | Association | Un client possède au plus un permis ; un permis appartient à un seul client. |
| `classe` | `Catégorie 1 — 0..* Véhicule` | Association | Chaque véhicule appartient à exactement une catégorie (RG02) ; une catégorie regroupe zéro ou plusieurs véhicules. |
| `fait l'objet de` | `Véhicule 1 ◆— 0..* Maintenance` | Composition | Une maintenance ne concerne qu'un véhicule et disparaît avec lui. |
| `programme` | `Responsable 1 — 0..* Maintenance` | Association | Le responsable (employé) programme les maintenances. |
| `effectue` | `Client 1 — 0..* Réservation` | Association | Un client peut effectuer plusieurs réservations (RG03). |
| `est réservé par` | `Véhicule 1 — 0..* Réservation` | Association | Une réservation porte sur un seul véhicule ; la catégorie en est dérivée. |
| `comporte` | `Réservation 1 ◆— 0..* LigneOption` | Composition | Les lignes d'option sont créées et supprimées avec la réservation. |
| `référence` | `LigneOption 0..* — 1 OptionLocation` | Association | Chaque ligne référence une option du catalogue. |
| `donne lieu à` | `Réservation 1 — 0..1 Contrat` | Association | Une réservation donne lieu à au plus un contrat (RG07). |
| `conclut` | `Client 1 — 0..* Contrat` | Association | Un contrat concerne exactement un client (RG08). |
| `est loué dans` | `Véhicule 1 — 0..* Contrat` | Association | Un contrat concerne exactement un véhicule (RG08, RG15). |
| `établit` | `Employé 1 — 0..* Contrat` | Association | Un employé (ou un responsable, par héritage) établit zéro ou plusieurs contrats. |
| `est clôturé par` | `Contrat 1 ◆— 0..1 Retour` | Composition | Le retour n'existe que rattaché au contrat qu'il clôture (RG10, RG11). |
| `donne lieu à` | `Contrat 1 — 0..1 Facture` | Association | Un contrat clôturé donne lieu à exactement une facture (RG11). |
| `est réglée par` | `Facture 1 ◆— 0..* Paiement` | Composition | Un paiement est rattaché à une seule facture ; il est conservé avec elle (RG12). |

**Traduction relationnelle indicative (pour mémoire).** Les héritages `Utilisateur ← Client, Employé ← Responsable` peuvent être traduits par des tables par sous-classe ou par une table unique avec discriminant ; les compositions se traduisent par une clé étrangère `NOT NULL` côté « partie » (`LigneOption`, `Maintenance`, `Retour`, `Paiement`) ; les associations `1 — 0..*` par une clé étrangère côté « plusieurs » ; `Réservation 1 — 0..1 Contrat` par une clé étrangère unique `numéroRéservation` dans `Contrat`. Les contraintes RG04, RG05, RG10, RG12 et RG15 sont garanties par des contraintes d'intégrité (`CHECK`, `UNIQUE`) et par la logique applicative transactionnelle.

---

## 7. Matrice de traçabilité

### 7.1 Besoins fonctionnels → modèles

La matrice ci-dessous relie chaque besoin fonctionnel (section 2.1) aux éléments des modèles qui le réalisent. Les numéros de questions renvoient aux diagrammes du dossier.

| Besoin | Cas d'utilisation (Q1 / Q2) | DSS et activités (Q3 / Q6) | États (Q7) | Conception (Q8 / Q9) | Architecture (Q10) |
|---|---|---|---|---|---|
| **BF01** Inscription, authentification, profil | Q1 : `S'inscrire`, `S'authentifier`, `Gérer son profil` | — | — | Q9 : `CtrlAuthentification`, `Utilisateur` (`motDePasseHaché`, `vérifierMotDePasse`), `Client.modifierProfil` | Q10 : composants IHM / Contrôleurs, paquetage Application |
| **BF02** Enregistrement du permis | Q1 : `Enregistrer son permis de conduire` | — | — | Q9 : `Client.enregistrerPermis`, `PermisConduire`, `CtrlAuthentification.enregistrerPermis` | Q10 : IHM + Application + Domaine |
| **BF03** Historique des locations | Q1 : `Consulter l'historique des locations` | — | — | Q9 : `Client.consulterHistorique()` ; Q4 : `Client 1 — 0..* Contrat` | Q10 : IHM / Application |
| **BF04** Gestion des véhicules | Q1 : `Gérer les véhicules` (`Ajouter`, `Modifier`, `Retirer` un véhicule) | — | Q7.1 : `Hors service` ↔ `Disponible` (`retrait du parc`, `remise en service`) | Q9 : `CtrlParc`, `Véhicule.changerÉtat`, `IVéhiculeRepository` | Q10 : paquetage Application, composant Accès aux données |
| **BF05** Catégories et tarifs | Q1 : `Gérer les catégories et tarifs` | — | — | Q4 : `Catégorie` ; Q9 : `CtrlParc` | Q10 : IHM Tableau de bord / Application |
| **BF06** Maintenance | Q1 : `Programmer une maintenance` | Q6.2 : décision « dommages → maintenance » | Q7.1 : `En maintenance` | Q9 : `Responsable.programmerMaintenance`, `Maintenance`, `CtrlParc`, `CtrlRetour.créerMaintenance` | Q10 : Domaine + Infrastructure |
| **BF07** Consultation des disponibilités | Q1 / Q1b : `Consulter les disponibilités` (inclut `Vérifier la disponibilité du véhicule`) | Q3.1 : `consulterDisponibilités` ; Q6.1 : actions de recherche | Q7.1 : `Disponible`, `Réservé`, `En maintenance` | Q8.1 : `IHMRéservation → CtrlRéservation → IVéhiculeRepository.trouverDisponibles` | Q10 : IHM Présentation → Application → Domaine |
| **BF08** Demande de réservation, options, montant, confirmation | Q1b : `Réserver un véhicule` (inclut `S'authentifier`, `Vérifier la disponibilité`, `Calculer le montant prévisionnel` ; étendu par `Ajouter des options`) ; Q2.1 | Q3.1 (DSS réservation réussie) ; Q6.1 (activité réservation) | Q7.2 : `En attente` | Q8.1 : `CtrlRéservation.demanderRéservation`, `ajouterOption`, `Réservation.calculerMontantPrévisionnel` | Q10 : IHM Réservation → CtrlRéservation → Domaine |
| **BF09** Acceptation / refus d'une demande | Q1 / Q1b : `Traiter une demande de réservation`, `Accepter la réservation`, `Refuser la réservation` (inclut `Notifier le client`) | Q3.1 (`accepterRéservation`) ; Q3.2 (refus pour indisponibilité) ; Q6.1 (couloir Employé) | Q7.2 : `En attente → Confirmée` ou `Refusée` | Q8.1 / Q8.2 : `CtrlRéservation.accepterRéservation`, `refuserRéservation`, `Réservation.confirmer/refuser` | Q10 : IHM Contrat / Réservation |
| **BF10** Annulation d'une réservation | Q1b : `Annuler une réservation` (avant contrat) ; Q2.1 A5 | Q6.1 : abandon / annulation | Q7.2 : `En attente`/`Confirmée → Annulée` | Q9 : `CtrlRéservation.annulerRéservation`, `Réservation.annuler()`, `Véhicule.changerÉtat` | Q10 : IHM Réservation → Application |
| **BF11** Établissement du contrat | Q1 : `Établir un contrat de location` (inclut `S'authentifier`, `Vérifier identité, permis et réservation`) ; Q2.2 | Q3.3 (DSS établissement du contrat) | Q7.3 : `En préparation` | Q8.3 : `CtrlContrat.rechercherRéservation`, `vérifierPermis`, `établirContrat`, `Contrat` | Q10 : IHM Contrat → Application → Domaine |
| **BF12** Signature, caution, remise du véhicule | Q1 : `Signer le contrat de location`, `Remettre le véhicule` (étend `Établir un contrat`) ; Q2.2 | Q3.3 : `signerContrat`, `enregistrerCaution`, `remettreVéhicule` | Q7.3 : `En préparation → Actif` ; Q7.1 : `Réservé → En location` | Q8.3 : `CtrlContrat.enregistrerSignature`, `encaisserCaution`, `remettreVéhicule`, `Contrat.marquerCautionVersée` | Q10 : IHM Contrat → Application |
| **BF13** Enregistrement du retour | Q1 : `Restituer un véhicule` ; Q2.3 | Q3.4 (DSS retour avec retard) ; Q6.2 (activité restitution) | Q7.3 : `Actif → Clôturé` | Q8.4 : `CtrlRetour.enregistrerRetour`, `Retour`, `Contrat.clôturer`, `Contrat.validerKilométrage` | Q10 : IHM Retour → Application → Domaine |
| **BF14** Calcul des frais et facture définitive | Q1 : `Restituer un véhicule` ; Q2.3 | Q3.4 (`fraisRetard`, `fraisDommages`, `fraisCarburant`, `facture`) ; Q6.2 (couloir Système) | Q7.4 : naissance à `Émise` | Q8.4 : `ICalculateurFrais` / `CalculateurFrais`, `Facture`, `IFactureRepository` | Q10 : service métier dans le Domaine |
| **BF15** Mise à jour de l'état du véhicule | Q1 : `Restituer un véhicule` ; Q1 : `Remettre le véhicule` | Q6.2 : décision « dommages nécessitant une réparation ? » ; Q3.4 : `alt` final | Q7.1 : `En location → En maintenance` / `Réservé` / `Disponible` | Q8.4 : `CtrlRetour.créerMaintenance`, `Véhicule.changerÉtat`, `Véhicule.mettreÀJourKilométrage` | Q10 : Domaine + Repositories |
| **BF16** Paiements et solde restant | Q1 : `Régler une facture`, `Enregistrer un paiement`, `Payer par carte` (étend `Régler une facture`) ; Q2.4 | Q3.5 (DSS paiement partiel, `loop` + `alt`) ; Q6.2 : remise de la facture | Q7.4 : `Émise → Partiellement réglée → Réglée` (auto-transition) | Q8.5 : `CtrlPaiement.enregistrerPaiement`, `Paiement`, `Facture.ajouterPaiement`, `IPasserellePaiement` | Q10 : Adaptateur passerelle bancaire, système externe |
| **BF17** Tableau de bord | Q1 : `Consulter le tableau de bord` | — | — | Q9 : `CtrlTableauDeBord` (`véhiculesDisponibles`, `locationsEnCours`, `tauxUtilisationParc`, `chiffreAffairesMensuel`, `véhiculesEnMaintenance`, `facturesNonRéglées`) ; `IFactureRepository.trouverNonRéglées`, `IContratRepository` | Q10 : IHM Tableau de bord → Application → Repositories |

### 7.2 Règles de gestion → modèles

| Règle | Modèle statique (Q4 / Q5 / Q9) | Modèle dynamique (Q3 / Q6 / Q7 / Q8) | Mécanisme de conception (Q9 / Q10) |
|---|---|---|---|
| **RG01** Immatriculation unique | Q4 : `Véhicule.immatriculation {id}` ; OCL `isUnique` ; Q5 : `12345-A-6` | — | Q9 : `IVéhiculeRepository.trouverParImmatriculation` ; Q10 : contrainte `UNIQUE` du SGBD |
| **RG02** Une seule catégorie par véhicule | Q4 : `Catégorie 1 — 0..* Véhicule` ; Q5 : `yaris → eco` | — | Q9 : `Véhicule` référence `Catégorie` ; Q10 : clé étrangère |
| **RG03** Plusieurs réservations par client | Q4 : `Client 1 — 0..* Réservation` | Q6.1 : boucle de réservation possible | Q9 : `IRéservationRepository.trouverParClient` |
| **RG04** Pas de chevauchement de réservations confirmées | Q4 : OCL ; Q9 : `Véhicule.estDisponible`, `Réservation.chevauche` | Q3.1 / Q3.2 (`alt` indisponible) ; Q6.1 (boucle de disponibilité) ; Q7.2 (garde d'acceptation) ; Q8.1 / Q8.2 | Q9 : `IRéservationRepository.trouverConfirméesChevauchantes`, `IVéhiculeRepository.trouverDisponibles` ; Q7.1 : état `Réservé` |
| **RG05** `dateFin > dateDébut` | Q4 : OCL `Réservation`, `Contrat` | Q3.1 (garde) ; Q6.1 (décision dates valides) ; Q7.2 (création) | Q9 : `Réservation.chevauche` ; contrôle dans `CtrlRéservation` |
| **RG06** Pas de location pendant une maintenance | Q4 : OCL ; Q9 : `Véhicule.estEnMaintenance`, `Maintenance.chevauche` | Q3.2 (alt maintenance) ; Q6.2 (passage en maintenance) ; Q7.1 (`En maintenance`) ; Q8.2 | Q9 : `Véhicule.estDisponible`, `IContratRepository` ; Q10 : Domaine |
| **RG07** Au plus un contrat par réservation | Q4 : `Réservation 1 — 0..1 Contrat` ; OCL ; Q5 : un seul `contrat` | Q3.3 ; Q7.2 (`Honorée`) ; Q7.3 (création sur réservation confirmée) ; Q8.3 | Q9 : `Réservation.estConfirmée`, `Réservation.honorer` ; Q10 : clé étrangère unique |
| **RG08** Un contrat = un client + un véhicule | Q4 : `Contrat * — 1 Client`, `Contrat * — 1 Véhicule` ; OCL de cohérence ; Q5 : `ahmed`, `yaris` | Q3.3 ; Q7.3 ; Q8.3 | Q9 : `CtrlContrat.établirContrat` |
| **RG09** Permis valide obligatoire | Q4 : `PermisConduire.estValide(date)` ; OCL ; Q5 : `permisAhmed` valide | Q3.3 (`vérifierPermis` + `alt`) ; Q7.3 (garde vers `Actif`) ; Q8.3 (`Client.permisEstValide`) | Q9 : `CtrlContrat.vérifierPermis` ; Q1 : cas `Vérifier identité, permis et réservation` |
| **RG10** `kilométrageFinal ≥ kilométrageInitial` | Q4 : OCL sur `Retour` ; Q9 : `Contrat.validerKilométrage` | Q3.4 ; Q6.2 (boucle de correction) ; Q7.3 (garde de clôture) ; Q8.4 (`alt` + message d'erreur) | Q9 : `Retour`, `Contrat.clôturer` ; Q10 : contrôle applicatif |
| **RG11** Contrat clôturé → une facture | Q4 : `Contrat 1 — 0..1 Facture`, OCL ; Q5 : `facture` unique | Q3.4 (création de la facture) ; Q6.2 (facture définitive) ; Q7.3 → Q7.4 | Q9 : `IFactureRepository.sauvegarder`, `Facture` ; Q8.4 |
| **RG12** Facture réglable en plusieurs paiements | Q4 : `Facture ◆— 0..* Paiement`, OCL `soldeRestant` ; Q5 : deux paiements | Q3.5 (`loop` + `alt` partiel/soldé) ; Q7.4 (`Partiellement réglée`, auto-transition) ; Q8.5 | Q9 : `Facture.ajouterPaiement`, `mettreÀJourStatut`, `IPaiementRepository` |
| **RG13** Retard → frais supplémentaires | Q4 : `Retour.calculerJoursRetard`, `Facture.fraisRetard` ; OCL | Q3.4 (`fraisRetard`) ; Q6.2 (calcul des frais) ; Q8.4 (`calculerFraisRetard`) | Q9 : `ICalculateurFrais.calculerFraisRetard`, `CalculateurFrais` (H6) |
| **RG14** Réservation annulée → pas de contrat | Q4 : OCL de cohérence contrat / réservation | Q3.3 (refus si réservation non confirmée) ; Q7.2 (`Annulée` final) ; Q7.3 (garde) ; Q8.3 | Q9 : `Réservation.annuler`, `CtrlContrat.établirContrat` ; Q2.2 A1 |
| **RG15** Un seul contrat actif par véhicule | Q4 : OCL ; Q9 : `IContratRepository.trouverActifParVéhicule` | Q3.3 ; Q7.1 (`En location` exclusif) ; Q7.3 (garde vers `Actif`) ; Q8.3 | Q9 : `CtrlContrat` ; Q10 : transaction + contrainte de base |

### 7.3 Besoins non fonctionnels → mécanismes de conception

| Besoin | Réponse architecturale et de conception | Où le vérifier |
|---|---|---|
| **BNF01** Sécurité | Mot de passe haché, vérification par `Utilisateur.vérifierMotDePasse`, `CtrlAuthentification`, généralisation des acteurs (rôles). | Q1, Q9.1, Q9.3, Q10 |
| **BNF02** Intégrité | Contraintes OCL, multiplicités, compositions, transactions ; RG01, RG04, RG15. | Q4.4, Q7, Q9, Q10 |
| **BNF03** Atomicité | Contrôleurs transactionnels : création + sauvegarde dans la même opération ; `alt` d'erreur dans Q8. | Q8.1–Q8.5, Q9.3 |
| **BNF04** Auditabilité | Entité `Paiement` conservée, référence de transaction, historique par client. | Q4, Q5, Q7.4, Q9 |
| **BNF05** Performance | Requêtes dédiées des repositories (`trouverDisponibles`, `trouverConfirméesChevauchantes`, `trouverNonRéglées`), index sur immatriculation, dates et statuts. | Q9.2, Q10 |
| **BNF06** Maintenabilité | Architecture en couches, inversion de dépendance (`IRepository`, `ICalculateurFrais`, `IPasserellePaiement`), patron BCE. | Q8, Q9, Q10 |
| **BNF07** Ergonomie | IHM guidées par les cas d'utilisation, messages explicites (motif de refus, solde restant). | Q3, Q8, Q9.3 |
| **BNF08** Portabilité | Application Web : SPA + serveur applicatif + SGBD, sans installation côté client. | Q10.3 |
| **BNF09** Paiements fiables | Autorisation auprès de la passerelle avant enregistrement ; paiement refusé non conservé ; référence de transaction unique. | Q8.5, Q9.2, Q10.2 |

---

## 8. Conclusion

### 8.1 Bilan du travail

Le dossier couvre l'intégralité des questions Q1 à Q10 du mini-projet et les livrables transverses demandés par la fiche pédagogique :

| Question | Livrable | Fichiers source / image |
|---|---|---|
| Q1 | Diagramme global des cas d'utilisation + diagramme détaillé du sous-système Réservation | `Q01a_cas_utilisation_global`, `Q01b_cas_utilisation_reservation` |
| Q2 | Descriptions textuelles de 4 cas d'utilisation (Réserver, Établir un contrat, Restituer, Régler une facture) | section 2 du présent rapport (Q2) |
| Q3 | 5 diagrammes de séquence système (DSS) | `Q03a` à `Q03e` |
| Q4 | Diagramme de classes du domaine + contraintes OCL | `Q04_classes_domaine` |
| Q5 | Diagramme d'objets et vérification de conformité | `Q05_diagramme_objets` |
| Q6 | 2 diagrammes d'activité avec couloirs | `Q06a_activite_reservation`, `Q06b_activite_restitution` |
| Q7 | 4 machines à états | `Q07a` à `Q07d` |
| Q8 | 5 diagrammes de séquence de conception (BCE) | `Q08a` à `Q08e` |
| Q9 | Diagramme de classes de conception en 3 vues complémentaires | `Q09a`, `Q09b`, `Q09c` |
| Q10 | Diagrammes de paquetages, de composants et de déploiement | `Q10a_paquetages`, `Q10b_composants`, `Q10c_deploiement` |
| Transverse | Contexte, besoins, justifications, dictionnaire de données, matrice de traçabilité, conclusion | sections 1, 2, 4.3, 6, 7 et 8 |

### 8.2 Cohérence d'ensemble et choix structurants

La cohérence entre les modèles repose sur quelques décisions appliquées de bout en bout :

1. **Un langage métier commun.** Les mêmes noms d'acteurs (`Client`, `Employé`, `Responsable`), de classes (`Réservation`, `Contrat`, `Retour`, `Facture`, `Paiement`), d'états (`EN_ATTENTE`, `CONFIRMÉE`, `ACTIF`, `CLÔTURÉ`, `RÉGLÉE`…) et d'opérations (`estDisponible`, `clôturer`, `ajouterPaiement`, `autoriserPaiement`…) se retrouvent dans Q1, Q3, Q4, Q7, Q8, Q9 et Q10.
2. **Séparation analyse / conception.** Le modèle du domaine (Q4) reste indépendant de la technologie ; la conception (Q8–Q10) introduit le patron BCE, les repositories, les services et les ports, sans modifier les concepts métier.
3. **Règles de gestion explicites.** Chaque règle RG01–RG15 est traduite par une multiplicité, une contrainte OCL, une garde d'état, une décision d'activité ou un contrôle de conception, et tracée en section 7.2.
4. **Dynamique et états alignés.** Les DSS (Q3) décrivent les événements système, les activités (Q6) explicitent les enchaînements et les responsabilités par couloir, les machines à états (Q7) formalisent le cycle de vie des objets, et les séquences de conception (Q8) réalisent chaque DSS avec les objets de Q9.
5. **Architecture durable.** L'architecture en trois couches avec inversion de dépendance (Q10) rend le domaine testable et remplaçable (SGBD, interface, passerelle bancaire), ce qui prépare l'extension intelligente (dossier séparé, section 9) sans rupture.

### 8.3 Limites et perspectives

- **Périmètre.** Le projet livre un dossier de modélisation et non un logiciel exécutable, conformément à la consigne pédagogique. Les diagrammes sont reproductibles à partir des sources PlantUML fournies.
- **Hypothèses de calcul.** Les règles de calcul des frais (H4 à H6) sont volontairement simples ; une majoration de retard contractuelle ou une grille de carburant pourraient être ajoutées sans changer la structure (`CalculateurFrais`).
- **Aspects non développés.** L'authentification (jetons, MFA), les notifications (e-mail/SMS), la gestion multi-agences et la synchronisation concurrente des réservations sont évoquées mais non détaillées ; ils constitueraient des extensions naturelles du modèle (`Agence`, `Notification`, verrous optimistes).
- **Traçabilité.** La matrice de la section 7 couvre les 17 besoins fonctionnels, les 15 règles de gestion et les 9 besoins non fonctionnels. Chaque diagramme est justifié dans la section correspondante.
- **Ouverture.** Le dossier séparé d'extension (`extension/`, présenté en section 9) montre comment faire évoluer le système vers une plateforme intelligente (prédiction de la demande, tarification dynamique, recommandation, maintenance prédictive) en ajoutant des services et des composants, sans remettre en cause la conception initiale.

---

## 9. Extension facultative – dossier séparé

La **partie 8 facultative** de l'énoncé (*« Faire évoluer le système vers une plateforme intelligente »*) fait l'objet d'un **dossier séparé**, afin de ne pas alourdir le présent rapport et de bien distinguer le socle obligatoire (Q1 à Q10) de l'extension proposée. Le socle n'est pas modifié : les diagrammes Q1 à Q10, le dictionnaire de données et la matrice de traçabilité ci-dessus restent la référence.

Le dossier séparé se trouve dans le répertoire `extension/` :

| Élément | Fichier | Contenu |
|---|---|---|
| **Rapport d'extension** | `extension/rapport/Extension_Plateforme_Intelligente.html` (ou `.pdf`, source `.md`) | Objectif, nouveaux acteurs et cas d'utilisation, évolution du domaine, comportement dynamique, conception, architecture cible, exigences non fonctionnelles, feuille de route et conclusion. |
| **Cas d'utilisation IA** | `extension/diagrams/EXT01_cas_utilisation_IA.png` | Acteurs `Service IA` et `Data Scientist`, cas `UC-IA1` à `UC-IA7`, relations `«include»` / `«extend»` avec les cas existants. |
| **Domaine étendu** | `extension/diagrams/EXT02_classes_domaine_IA.png` | Paquetage `intelligence` : `ModèleIA`, `PrévisionDemande`, `PropositionTarifaire`, `Recommandation`, `ScoreRisqueMaintenance`, `ExécutionEntraînement`. |
| **DSS tarification et réservation** | `extension/diagrams/EXT03_dss_tarification_resa.png` | Offre tarifaire et recommandation, avec repli si le service IA est indisponible. |
| **Activité maintenance prédictive** | `extension/diagrams/EXT04_activite_maintenance_predictive.png` | Couloirs Service IA, Responsable et Système ; validation humaine du score de risque. |
| **États du modèle IA** | `extension/diagrams/EXT05_etats_modele_IA.png` | Cycle de vie de `ModèleIA` (Brouillon, En évaluation, En production, Archivé). |
| **Séquence de conception** | `extension/diagrams/EXT06_seq_conception_tarification_resa.png` | `CtrlRéservation`, `CtrlTarificationIA`, `AdaptateurServiceIA`, ports `I*IA` et repli. |
| **Composants IA** | `extension/diagrams/EXT07_composants_IA.png` | Plan transversal IA : services, adaptateur, Feature Store, registre de modèles et pipeline MLOps. |
| **Déploiement IA** | `extension/diagrams/EXT08_deploiement_IA.png` | Plateforme IA en conteneurs, entrepôt de données, serveur d'entraînement et registre de modèles. |

**Synthèse.** L'extension ajoute quatre capacités – **prédiction de la demande**, **tarification dynamique**, **recommandation de véhicules** et **maintenance prédictive** – sous forme de services périphériques appelés derrière des interfaces (`ITarificationDynamique`, `IRecommandationVéhicules`, `IMaintenancePrédictive`, `IPrédictionDemande`, `IRegistreModèles`). Les règles de gestion de la location (RG01–RG15) restent inchangées ; trois règles nouvelles (RG16–RG18) encadrent les propositions de l'IA : bornes tarifaires et validation, décision humaine pour la maintenance, historisation avec le modèle et sa version. En cas d'indisponibilité d'un service IA, le système applique le **tarif de base** et ne propose pas de recommandation : la réservation n'est jamais bloquée.

Pour régénérer les diagrammes et le rapport d'extension, voir le `README.md` à la racine (commandes `scripts\generate-extension.bat` et `scripts\build_extension.bat`).

---

## 10. Références et annexe

### 10.1 Références

- Énoncé du mini-projet : *« Gestion d'une agence de location de voitures »*, Licence Génie Logiciel – ILSI, module Modélisation UML 2, année 2026-2027 (`ticket sales force.pdf`).
- OMG, *Unified Modeling Language (UML) Specification*, version 2.5.1, 2017.
- OMG, *Object Constraint Language (OCL) Specification*, version 2.4, 2014.
- PlantUML, documentation officielle : <https://plantuml.com> (version 1.2026.10 utilisée pour ce projet).
- C. Larman, *Applying UML and Patterns: An Introduction to Object-Oriented Analysis and Design and Iterative Development*, 3ᵉ édition, Prentice Hall, 2004 (patron BCE, DSS, responsabilités GRASP).
- M. Fowler, *UML Distilled: A Brief Guide to the Standard Object Modeling Language*, 3ᵉ édition, Addison-Wesley, 2003.

### 10.2 Annexe – Reproductibilité

Tous les diagrammes sont générés par PlantUML à partir des sources du dossier `plantuml/`. Le dossier `diagrams/` contient les images PNG et SVG, le dossier `scripts/` contient les scripts de génération des diagrammes et du rapport, et le fichier `plantuml/style.iuml` centralise le style graphique commun. Le fichier `README.md` à la racine du projet décrit les prérequis et les commandes à exécuter pour régénérer les diagrammes et le rapport.

| Commande (depuis la racine du projet) | Effet |
|---|---|
| `powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1` | Régénère tous les diagrammes en PNG et SVG dans `diagrams/`. |
| `python scripts/build_report.py --pdf` | Régénère le rapport HTML autonome et, si Edge/Chrome est disponible, sa version PDF. |
| `powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Extension` | Régénère les 8 diagrammes de l'extension facultative dans `extension/diagrams/`. |
| `python scripts/build_report.py --extension --pdf` | Régénère le dossier d'extension (HTML autonome et PDF) dans `extension/rapport/`. |

*Fin du dossier principal. L'extension facultative (partie 8) fait l'objet du dossier séparé `extension/rapport/Extension_Plateforme_Intelligente.md`.
