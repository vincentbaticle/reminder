# Entretien Data Analyst : les exercices

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : data analyst, analyste qualité des données, analyste en contrôle du reporting réglementaire, business analyst qui se tourne vers la donnée.
    - **Usages** : je m'entraîne à un exercice en direct, comme « écrivez la requête qui trouve les transactions absentes du rapport » ; je veux un corrigé de référence pour une enquête sur un contrôle en échec ; je refais un script pandas à la main pour en voir les pièges ; je vérifie avec la grille finale que ma réponse n'oublie ni la qualification ni la cause.

Cette page rassemble des exercices avec corrigés détaillés. Elle complète [Entretien Data Analyst : les questions](questions.md). Il n'existe pas de réponse unique : je dispose ici de **réponses de référence concrètes** (requêtes, scripts, documents, grilles) et d'une formulation orale.

Chaque exercice commence par une partie **En clair** : la situation racontée simplement, les mots à connaître avant de lire l'énoncé, une image de la vie courante, et ce que le recruteur cherche vraiment. Si je découvre le sujet, je lis cette partie d'abord.

Le métier se teste souvent par un exercice : une requête SQL à écrire au tableau ou sur un poste partagé, un fichier à analyser en Python, une anomalie décrite en quelques lignes à investiguer à voix haute, un document à rédiger. La banque `my-bank`, ses applications (`trade-store`, la base des transactions ; `report-builder`, qui fabrique les rapports ; `ctrl-hub`, l'outil de contrôle), les personnes (ada l'analyste, grace la responsable IT, alan le middle office, katherine la conformité) et tous les chiffres sont des exemples inventés.

## Comment utiliser ces exercices

En entretien, le recruteur regarde surtout **comment** je raisonne, pas seulement où j'arrive. Pour chaque exercice :

1. Je lis l'énoncé sans regarder le corrigé.
2. **Je pose deux ou trois questions avant de répondre** : « quelle est la clé de rapprochement ? », « une transaction peut-elle avoir plusieurs versions ? », « quelle tolérance sur les montants ? ». Je montre ainsi que je cherche les pièges avant d'écrire.
3. **J'annonce ma démarche** en une phrase, puis je la suis.
4. **Je dis combien de lignes j'attends** avant de lancer une requête, puis je compare avec le résultat.
5. Je termine par la limite de ma réponse et par ce que j'automatiserais.
6. **Je relie à un exemple vécu** : « dans mon poste actuel, une réconciliation m'a fait découvrir... ». Les corrigés sont théoriques, c'est mon expérience chiffrée qui fait la différence.

Les requêtes sont en SQL (PostgreSQL), les scripts en Python avec pandas, les documents en Markdown. Les chiffres sont des exemples, à remplacer par ceux du cas réel.

## Exercice 1. Réconcilier la source et le rapport en SQL

### En clair

**La situation.** La banque doit déclarer chaque jour ses contrats au régulateur. J'ai deux listes : ce que la banque a réellement conclu, et ce qu'elle a déclaré. J'écris la requête SQL qui compare les deux et range chaque transaction dans une case : manquante, en trop, montant différent, contrepartie différente, ou ok.

**Les mots à connaître.**

- **EMIR** : la règle européenne qui oblige les banques à déclarer leurs contrats dérivés (swaps, contrats à terme) à un référentiel central.
- **Référentiel central** : l'organisme qui reçoit les déclarations pour le régulateur. Il répond `ACK` (acceptée) ou `NACK` (rejetée).
- **Notionnel** : le montant de référence du contrat, par exemple 10 000 000 EUR pour un swap.
- **LEI** : un code de 20 caractères qui identifie une entreprise dans le monde entier, ici la contrepartie, c'est-à-dire le client de la banque.
- **Jointure externe** (`FULL OUTER JOIN`) : une jointure qui garde aussi les lignes présentes d'un seul côté, en mettant `NULL` dans les colonnes de l'autre côté.
- **Réconciliation** : comparer deux sources ligne à ligne pour trouver ce qui manque ou ce qui diffère.

!!! noob "As noob"
    C'est comme pointer mon relevé bancaire avec mes tickets de caisse. Je cherche les achats sans ligne sur le relevé, les lignes du relevé sans ticket, et les montants qui ne collent pas. Si je ne regarde que les achats présents des deux côtés, je rate justement les oublis. **Je compare dans les deux sens, et je garde ce qui n'existe que d'un côté.**

**Ce que le recruteur regarde.** Que je vérifie la clé avant de joindre, que je choisisse une jointure qui ne perd pas les transactions manquantes, et que je pense aux `NULL` et aux déclarations rejetées.

### Énoncé

Deux tables. `source_trades` contient les transactions de `trade-store` éligibles au reporting EMIR ; `reported_trades` contient les déclarations envoyées au référentiel central, avec leur statut de retour (`ACK` ou `NACK`). Pour la journée du 2 juin 2026, je dois produire : les transactions absentes du rapport, les déclarations sans transaction source, les écarts de notionnel et de LEI de contrepartie, puis un total par catégorie.

**Ce qu'on me demande**, en 30 minutes, en SQL (PostgreSQL) :

1. La requête qui donne un statut par transaction (manquante, en trop, écart de notionnel, écart de LEI, ok), puis le total par statut.
2. À l'oral, ce que je regarde ensuite pour chaque statut.

``` { .sql .ex-illus title="Illustration · les deux tables" }
-- Exemple : la source de vérité, une ligne par transaction
CREATE TABLE source_trades (
    trade_id          text PRIMARY KEY,
    trade_date        date NOT NULL,
    product_code      text NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2) NOT NULL,
    currency          char(3) NOT NULL
);

-- Exemple : ce qui a été envoyé, une ligne par déclaration
CREATE TABLE reported_trades (
    trade_id          text,
    uti               text NOT NULL,
    trade_date        date NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2),
    ack_status        text NOT NULL CHECK (ack_status IN ('ACK', 'NACK')),
    received_at       timestamptz NOT NULL
);
```

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- `trade_id` est-il unique dans `reported_trades` ? Une transaction peut-elle avoir été déclarée deux fois (une déclaration rejetée puis renvoyée) ? (Non, il n'est pas unique : une déclaration rejetée en `NACK` puis renvoyée laisse deux lignes pour le même `trade_id`.)
- Une déclaration en `NACK` compte-t-elle comme déclarée ? (Non : pour le régulateur, elle n'existe pas.)
- Quelle tolérance sur le notionnel ? Les deux tables sont-elles dans la même devise ? (Un centime. Les deux tables sont dans la devise de la transaction, la même des deux côtés.)

#### 1. Vérifier la clé avant de joindre

``` { .sql .ex-good title="Recommandé · check_key.sql" }
--8<-- "data-analyst/01-reconciliation/fr/check_key.sql"
```

Si la requête renvoie des lignes, une même transaction a plusieurs déclarations, par exemple une en `NACK`, puis la même renvoyée en `ACK`. Si je joins tel quel, cette transaction comptera deux fois. Donc, avant de rapprocher, je ne garde que la dernière déclaration acceptée de chaque transaction.

#### 2. Ce qu'il ne faut pas faire

À éviter : la jointure interne (`JOIN`). Elle ne garde que les transactions présentes des deux côtés. Donc les transactions absentes du rapport, l'anomalie la plus grave, ne sortent jamais. Elle compte aussi les `NACK` comme déclarés, alors qu'ils n'existent pas pour le régulateur.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : jointure interne, NACK comptés comme déclarés, comparaison stricte
SELECT s.trade_id
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.notional <> r.notional OR s.counterparty_lei <> r.counterparty_lei;
```

Ce `<>` a un second défaut. Si l'un des deux LEI est `NULL` (vide), la comparaison ne répond ni vrai ni faux : elle répond `NULL`. Or `WHERE` ne garde que les lignes où la condition est vraie. Donc la ligne disparaît du résultat, alors que c'est bien un écart.

#### 3. La réconciliation complète

``` { .sql .ex-good title="Recommandé · reconciliation_2026_06_02.sql" }
--8<-- "data-analyst/01-reconciliation/fr/reconciliation_2026_06_02.sql"
```

Les filtres de date sont dans les deux CTE (les sous-requêtes nommées en tête de la requête), donc appliqués avant la jointure. Pourquoi : une ligne « en trop » n'existe que côté déclarations, donc toutes ses colonnes côté source, dont `s.trade_date`, valent `NULL`. Un `WHERE s.trade_date = ...` placé après la jointure la rejetterait, et les lignes en trop disparaîtraient du résultat.

``` { .text .ex-illus title="Illustration · résultat" }
status            trades
ok                12 391
écart notionnel       52
manquante             40
écart LEI             21
en trop                3
```

#### 4. Lire le résultat

| Statut | Ce que je fais ensuite |
|---|---|
| manquante (40) | je regarde la répartition par `product_code` et par système source : si les 40 viennent du même produit, c'est probablement du sourcing ; je vérifie aussi combien sont en `NACK` |
| écart notionnel (52) | je calcule le rapport `reported_notional / source_notional`. S'il est le même partout (par exemple 0,001, soit 1 000 fois trop petit), c'est une erreur d'unité. S'il varie d'une ligne à l'autre, c'est plutôt une erreur de conversion de devise |
| écart LEI (21) | je compare avec la fiche client : maison mère au lieu de la filiale, ou LEI expiré remplacé |
| en trop (3) | je cherche si la transaction a été annulée dans `trade-store` sans message d'annulation au référentiel |

#### Ce qu'un analyste ajoute

- Les totaux de contrôle avant le détail : nombre de lignes et somme des notionnels par produit, des deux côtés. Si les totaux concordent, le détail va vite.
- Je transforme la requête en contrôle quotidien, avec un seuil par statut ([Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle)).

#### Réponse orale possible

> « Je vérifie d'abord que la clé est unique côté déclarations, et je ne garde que les déclarations acceptées, parce qu'un rejet n'existe pas pour le régulateur. Ensuite une jointure externe entre la source et le rapport, avec un statut par ligne : manquante, en trop, écart de notionnel avec une tolérance d'un centime, écart de LEI avec IS DISTINCT FROM pour ne pas perdre les NULL. Je filtre la date avant la jointure, sinon je perds les lignes en trop. Je montre d'abord le total par statut, puis j'attaque les manquantes, qui sont les plus graves. »

<div class="exec-run" data-exercise="data-analyst/01-reconciliation"></div>

**À relire** : [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources), [Trouver ce qui manque](../../knowledge/sql.md#trouver-ce-qui-manque-left-join-is-null), [NULL ne se compare pas avec =](../../knowledge/sql.md#null-ne-se-compare-pas-avec)

## Exercice 2. Garder la dernière version de chaque transaction et trouver les doublons

### En clair

**La situation.** Un contrat vit : il est conclu, parfois modifié, puis il se termine. La table garde une ligne par événement, donc plusieurs lignes par transaction. Je dois sortir l'état actuel de chaque transaction (sa dernière ligne), puis trouver les identifiants UTI que plusieurs transactions partagent à tort.

**Les mots à connaître.**

- **Version** : le numéro de la ligne dans l'histoire d'une transaction : 1 à la conclusion, 2 à la première modification, et ainsi de suite.
- **NEWT, MODI, TERM** : les types d'événement : nouvelle transaction, modification, fin du contrat.
- **UTI** : l'identifiant unique d'une transaction déclarée. Deux transactions différentes ne doivent jamais avoir le même.
- **Fonction de fenêtre** : un calcul fait sur un groupe de lignes sans les fusionner. Par exemple, `ROW_NUMBER()` numérote les lignes de chaque transaction, de la plus récente (rang 1) à la plus ancienne.
- **Encours** : les transactions encore vivantes aujourd'hui, donc pas terminées.

!!! noob "As noob"
    C'est une armoire de dossiers de location, chacun avec plusieurs avenants. Pour connaître le contrat en vigueur, je prends le dernier avenant de chaque dossier, pas « tous les avenants numéro 2 de l'armoire ». Et deux dossiers différents rangés sous la même référence, c'est une erreur de classement. **Je numérote dans chaque dossier, je garde le dernier, et je compte des dossiers, pas des feuilles.**

**Ce que le recruteur regarde.** Que je numérote les versions transaction par transaction, que j'annonce le nombre de lignes attendu avant d'exécuter, et que je compte des transactions distinctes, pas des lignes.

### Énoncé

La table `trade_events` contient chaque événement de la vie d'un contrat : conclusion, modification, fin. Une transaction a donc plusieurs lignes. Je dois (a) obtenir l'état actuel de chaque transaction, (b) trouver les UTI utilisés par plus d'une transaction, une cause de rejet fréquente.

**Ce qu'on me demande**, en 20 minutes, en SQL (PostgreSQL) : les deux requêtes, et le nombre de lignes que j'attends sur l'extrait, annoncé avant de les exécuter.

``` { .text .ex-illus title="Illustration · extrait de trade_events" }
trade_id  version  event_ts             event   notional     uti
T-1001    1        2026-06-01 10:02:11  NEWT    10 000 000   UTI-AAA-1001
T-1001    2        2026-06-03 15:40:00  MODI    12 000 000   UTI-AAA-1001
T-1002    1        2026-06-01 11:15:30  NEWT     5 000 000   UTI-AAA-1002
T-1003    1        2026-06-02 09:00:00  NEWT     7 500 000   UTI-AAA-1002
T-1002    2        2026-06-04 08:00:00  TERM     5 000 000   UTI-AAA-1002
```

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- La version est-elle toujours croissante, ou faut-il trier par horodatage ? Deux événements peuvent-ils avoir le même horodatage ? (La version croît toujours pour une transaction donnée ; deux événements peuvent partager un horodatage.)
- Une transaction terminée (`TERM`) fait-elle partie de « l'état actuel » ? (Non : l'état actuel, c'est l'encours, une transaction terminée en sort.)

#### 1. Ce qu'il ne faut pas faire

À éviter : `MAX(version)` puis une jointure sur la version seule. La sous-requête renvoie des numéros de version sans dire à quelle transaction ils appartiennent. Donc la jointure garde toute ligne dont la version vaut l'un de ces numéros, quelle que soit sa transaction : les lignes se mélangent. Sur l'extrait, les maximums valent 2, 2 et 1 : chaque ligne en version 2 sort deux fois (des doublons), et la version 1 de T-1001, pourtant dépassée, sort aussi.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : la jointure sur la seule version mélange les transactions
SELECT e.*
FROM trade_events e
JOIN (SELECT MAX(version) AS v FROM trade_events GROUP BY trade_id) last
  ON e.version = last.v;
```

#### 2. La dernière version avec une fonction de fenêtre

``` { .sql .ex-good title="Recommandé · latest_version.sql" }
--8<-- "data-analyst/02-latest-version/fr/latest_version.sql"
```

Sur l'extrait : T-1001 en version 2 (12 000 000), T-1003 en version 1 ; T-1002 est exclue car terminée. Trois transactions en entrée, deux lignes en sortie, je le dis avant d'exécuter.

#### 3. Les UTI partagés par plusieurs transactions

``` { .sql .ex-good title="Recommandé · shared_uti.sql" }
--8<-- "data-analyst/02-latest-version/fr/shared_uti.sql"
```

``` { .text .ex-illus title="Illustration · résultat" }
uti            trades  trade_ids
UTI-AAA-1002   2       T-1002, T-1003
```

`COUNT(*)` compte des lignes. T-1001 a deux lignes (ses deux versions) avec le même UTI, donc `COUNT(*)` aurait signalé un doublon à tort. Je compte les transactions distinctes (`COUNT(DISTINCT trade_id)`), pas les lignes.

#### Ce qu'un analyste ajoute

- La cause probable : la règle de génération des UTI réutilise un compteur, ou une transaction a été rejouée sous un nouvel identifiant. Je regarde quand T-1003 a été créée et par quel système.
- Le risque : le référentiel rejette la seconde déclaration, ou pire, l'accepte comme une modification de la première.

#### Réponse orale possible

> « Pour l'état actuel, je numérote les versions de chaque transaction avec ROW_NUMBER, partitionné par trade_id, trié par version puis horodatage pour un résultat stable, et je garde le rang 1 dans une requête englobante, parce que WHERE ne voit pas le rang. J'exclus les transactions terminées si on parle de l'encours. Pour les UTI, je compte les transactions distinctes par UTI, pas les lignes, sinon chaque modification passe pour un doublon. »

<div class="exec-run" data-exercise="data-analyst/02-latest-version"></div>

**À relire** : [Fonctions de fenêtre](../../knowledge/sql.md#fonctions-de-fenetre), [Trouver des doublons](../../knowledge/sql.md#trouver-des-doublons), [COUNT(*) ou COUNT(colonne)](../../knowledge/sql.md#count-ou-countcolonne), [Les identifiants qui font tomber les rapports](../../knowledge/reporting-reglementaire.md#les-identifiants-qui-font-tomber-les-rapports)

## Exercice 3. Écrire un contrôle de qualité en Python

### En clair

**La situation.** Chaque jour, le référentiel rejette une vingtaine de déclarations mal remplies. On me donne le fichier du jour, et j'écris un script Python qui repère, avant l'envoi, chaque ligne qui enfreint une règle, avec le nom de la règle. J'écris aussi un test qui prouve que le script marche.

**Les mots à connaître.**

- **pandas** : la bibliothèque Python qui charge un tableau (un CSV, par exemple) et calcule sur des colonnes entières.
- **Type explicite** (`dtype`) : je dis à pandas quel type a chaque colonne, pour qu'un identifiant comme `00123` reste du texte et garde ses zéros.
- **NaN et NaT** : ce que pandas met dans une case vide ou illisible, `NaN` pour un nombre, `NaT` pour une date. Toute comparaison avec eux est fausse.
- **Vectorisé** : une règle appliquée à toute une colonne d'un coup, au lieu d'une boucle ligne par ligne.
- **Clé de contrôle MOD 97** : les deux derniers chiffres du LEI, calculés à partir des 18 premiers caractères. Une faute de frappe rend presque toujours la clé fausse, comme pour un IBAN.

!!! noob "As noob"
    C'est un correcteur qui relit des formulaires avec une liste de règles. S'il s'arrête à la première faute, l'auteur corrige et revient trois fois. S'il ne voit pas les cases vides, il laisse passer les pires formulaires. **Je note toutes les fautes de chaque ligne, et une case vide compte comme une faute.**

**Ce que le recruteur regarde.** Que les valeurs vides soient attrapées, qu'une ligne puisse avoir plusieurs erreurs, que le LEI soit vérifié par sa clé et pas par sa longueur, et qu'un test le prouve.

### Énoncé

Le référentiel central rejette chaque jour une vingtaine de déclarations pour des champs mal remplis. On me donne un export CSV des déclarations du jour (`trade_id`, `counterparty_lei`, `currency`, `notional`, `trade_date`, `maturity_date`) et on me demande un script qui signale, avant l'envoi, chaque ligne en écart avec la règle qu'elle viole.

Règles : LEI présent et valide ; devise dans la liste autorisée (`EUR`, `USD`, `GBP`, `JPY`, `CHF`) ; notionnel strictement positif ; date d'échéance postérieure à la date de transaction. Les dates sont au format `AAAA-MM-JJ`, le fichier s'appelle `declarations.csv`.

**Ce qu'on me demande**, en 30 minutes, en Python avec pandas :

1. Le script qui produit une ligne par couple transaction et règle violée, dans `breaks.csv`.
2. Un test qui prouve que chaque règle attrape son cas et laisse passer une ligne propre.
3. À l'oral, ce qu'il faudrait ajouter pour la production.

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Le script bloque-t-il l'envoi, ou produit-il seulement une liste ? Qui reçoit la liste ? (Seulement une liste, envoyée à l'équipe propriétaire de la donnée.)
- « Valide », pour le LEI, c'est le format seul ou aussi la clé de contrôle ? (Le format et la clé de contrôle ; le statut actif ou expiré n'est pas demandé ici.)
- Combien de lignes par jour ? (Quelques dizaines de milliers : pandas suffit.)
- Une ligne peut-elle violer plusieurs règles ? (Oui : je veux toutes les règles violées, pas la première.)

#### 1. Ce qu'il ne faut pas faire

À éviter : une boucle ligne par ligne, en laissant pandas deviner les types. Trois problèmes :

- pandas lit un identifiant comme `00123` comme un nombre, donc il perd ses zéros ;
- une cellule vide devient `NaN` et échappe aux règles ;
- le script s'arrête à la première règle violée de chaque ligne.

``` { .python .ex-bad title="À éviter" }
import pandas as pd

# À éviter : types devinés, boucle ligne à ligne, une seule erreur par ligne, LEI vérifié par sa longueur
df = pd.read_csv("declarations.csv")
for _, row in df.iterrows():
    if len(str(row["counterparty_lei"])) != 20:
        print(row["trade_id"], "LEI invalide")
    elif row["notional"] < 0:
        print(row["trade_id"], "notionnel négatif")
```

Ici, un LEI vide devient le texte `nan`, de 3 caractères : il est donc signalé, mais par chance. Un notionnel vide passe, parce que `NaN < 0` est faux. Un notionnel à zéro passe aussi, parce que `0 < 0` est faux, alors que la règle exige un notionnel strictement positif.

#### 2. Un contrôle par règle, vectorisé, testable

``` { .python .ex-good title="Recommandé · checks.py" }
--8<-- "data-analyst/03-quality-check/fr/checks.py"
```

Chaque règle est écrite comme « la ligne est correcte si... », puis inversée avec `~`, le « non » de pandas. C'est ce qui attrape les valeurs vides. Avec un notionnel vide : `NaN > 0` est faux, donc `~(NaN > 0)` est vrai, et la ligne est signalée. Même chose pour une date illisible : `errors="coerce"` la transforme en `NaT` au lieu de faire planter le script, toute comparaison avec `NaT` est fausse, donc la ligne est signalée aussi.

#### 3. Le test qui prouve que le contrôle marche

``` { .python .ex-good title="Recommandé · test_checks.py" }
--8<-- "data-analyst/03-quality-check/fr/test_checks.py"
```

#### Ce qu'un analyste ajoute

- La liste des devises autorisées vient d'un référentiel (ISO 4217), pas d'une constante en dur, dès que le contrôle passe en production.
- Le statut du LEI (actif ou expiré) se vérifie contre le fichier public de la GLEIF, en plus de la clé.
- Le script vit dans un dépôt, tourne dans l'outil de contrôle, et sa sortie va à l'équipe propriétaire de la donnée.

#### Réponse orale possible

> « Je lis le fichier avec des types explicites : les identifiants en texte, les montants et les dates convertis avec une erreur visible. J'écris une règle par contrôle, sous la forme "la ligne est correcte si", puis je l'inverse : comme ça, une valeur vide est toujours signalée, puisque NaN ne vérifie aucune condition. Chaque ligne peut violer plusieurs règles, donc je produis une ligne par couple transaction et règle. Je vérifie le LEI par sa clé MOD 97, pas sa longueur. Et j'écris un test avec une ligne cassée par règle et une ligne propre. »

<div class="exec-run" data-exercise="data-analyst/03-quality-check"></div>

**À relire** : [Analyser et automatiser avec pandas](../../knowledge/donnees-decision.md#analyser-et-automatiser-avec-pandas), [Les identifiants qui font tomber les rapports](../../knowledge/reporting-reglementaire.md#les-identifiants-qui-font-tomber-les-rapports), [Tester la qualité des données](../../knowledge/donnees-decision.md#tester-la-qualite-des-donnees)

## Exercice 4. Enquêter sur un contrôle en échec

### En clair

**La situation.** Lundi matin, un contrôle qui compare le montant déclaré au montant réel passe au rouge : 3 412 écarts au lieu de quelques-uns. Je raconte à voix haute ce que je fais : mesurer la gravité, trouver où l'erreur se concentre, suivre une transaction pour trouver l'étape fautive, prouver la cause, puis organiser la correction.

**Les mots à connaître.**

- **Qualifier** : décrire l'anomalie en quelques faits (quoi, combien, depuis quand, déjà envoyé ou pas, est-ce que ça continue) pour juger sa gravité.
- **Délimiter** : chercher sur quoi l'anomalie se concentre : un produit, une date, un système.
- **Chaîne de traitement** : les étapes qu'une transaction traverse avant d'être déclarée : la base `trade-store`, l'enrichissement (ajout d'informations), le mapping (traduction au format du régulateur), puis le fichier envoyé.
- **Table de mapping** : la table qui dit, pour chaque code produit, comment traduire ses champs, par exemple « ce montant est exprimé en milliers ».
- **Rapport** (*ratio*) : le montant déclaré divisé par le montant source. Un rapport de 0,001 veut dire « 1 000 fois trop petit ».
- **5 pourquoi** : je demande « pourquoi ? » à chaque réponse, jusqu'à une cause sur laquelle je peux agir.

!!! noob "As noob"
    C'est une fuite d'eau dans un immeuble. D'abord je mesure (combien d'eau, depuis quand, ça coule encore ?) et je préviens le syndic. Ensuite je regarde quels appartements sont mouillés, puis je remonte le tuyau jusqu'au raccord qui fuit. Je vérifie : si c'est ce raccord, tous les appartements sous lui sont mouillés, et aucun autre. **Mesurer et prévenir d'abord, chercher ensuite, et prouver la cause avant de réparer.**

**Ce que le recruteur regarde.** L'ordre : prévenir avant de connaître la cause, délimiter avant de fouiller, et vérifier la cause par une prédiction chiffrée.

### Énoncé

Lundi matin, le contrôle d'exactitude du notionnel EMIR (déclaré contre source) est rouge : 3 412 écarts, contre 0 à 5 d'habitude. Le recruteur me demande de raconter, à voix haute, ce que je fais dans la première heure, puis jusqu'à la clôture. Il répond à mes questions au fur et à mesure.

**Ce qu'on me demande**, en 30 minutes, à l'oral : la première heure (qualifier, délimiter, trouver la cause et la vérifier), puis les actions jusqu'à la clôture. Je peux écrire des requêtes sur les tables `source_trades` et `reported_trades` de l'exercice 1 : le recruteur me donne leur résultat, la valeur d'une transaction à chaque étape de la chaîne (`trade-store`, enrichissement, mapping de `report-builder`, fichier envoyé) et l'historique des changements de la table de mapping quand je le demande.

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Depuis quand le contrôle est-il rouge ? (Réponse : depuis le 3 juin, il est passé de 4 à environ 700 écarts, puis environ 700 de plus chaque jour ; personne n'a regardé.)
- Les déclarations concernées ont-elles été acceptées par le référentiel ? (Oui, toutes en `ACK`.)
- Y a-t-il eu des mises en production ou de nouveaux produits récemment ? (Je ne sais pas, à toi de chercher.)

#### 1. Qualifier (10 minutes)

``` { .text .ex-illus title="Illustration · qualification initiale" }
quoi          notionnel déclaré différent de la source
combien       3 412 déclarations
depuis        le 2 juin (transactions), visible au contrôle du 3 juin
déjà envoyé   oui, toutes acceptées (ACK)
continue ?    oui, environ 700 de plus par jour
champ         clé pour le régulateur (taille de l'exposition)
première      impact fort ; j'informe mon responsable maintenant, avant la cause
```

#### 2. Délimiter (20 minutes)

``` { .sql .ex-good title="Recommandé · breaks_by_product.sql" }
--8<-- "data-analyst/04-failing-check/fr/breaks_by_product.sql"
```

``` { .text .ex-illus title="Illustration · résultat" }
product_code  ratio      breaks
IRS-K         0.001000   3 409
FXF-STD       0.998700       3
```

Deux constats :

- Presque tous les écarts sont sur un seul code produit, `IRS-K`, avec un rapport constant de 1/1 000. Une erreur de calcul donnerait des rapports variés ; un rapport identique partout signe une erreur d'unité.
- Les 3 lignes `FXF-STD` ont une autre signature : un rapport proche de 1, typique d'un arrondi de change. Je les traite à part.

Ici, la jointure interne est volontaire : je cherche des écarts entre lignes présentes des deux côtés. Les transactions manquantes sont l'affaire d'un autre contrôle.

#### 3. Suivre une ligne (20 minutes)

Je prends T-88213 et je lis sa valeur à chaque étape :

| Étape | Valeur | Constat |
|---|---|---|
| `trade-store` | 25 000 000 EUR | juste |
| après enrichissement | 25 000 000 EUR | juste |
| après mapping (`report-builder`) | 25 000 EUR | la valeur change ici |
| fichier envoyé | 25 000 EUR | conséquence |

L'étape fautive est le mapping. Je cherche ce qui a changé au 2 juin : le code `IRS-K` a été créé ce jour-là pour un nouveau desk, et ajouté à la table de mapping dans le groupe des produits exprimés en milliers.

#### 4. Vérifier par une prédiction

Si la cause est la bonne, **toutes** les transactions `IRS-K` depuis le 2 juin sont fausses d'un facteur 1 000, et **aucune** autre transaction n'a ce rapport. Je compte : 3 409 transactions `IRS-K` depuis le 2 juin, 3 409 en écart ; aucun autre produit au rapport 0,001. La cause est confirmée.

#### 5. Les 5 pourquoi et les facteurs

``` { .text .ex-illus title="Illustration" }
pourquoi ? report-builder divise le notionnel des IRS-K par 1 000
pourquoi ? IRS-K est rangé dans le groupe « exprimé en milliers » de la table de mapping
pourquoi ? la ligne a été ajoutée à la main le 2 juin, par copie d'une ligne voisine
pourquoi ? la table n'impose pas d'indiquer l'unité, et aucun contrôle ne relit un ajout
facteur    le contrôle était rouge depuis 5 jours et personne ne l'a lu : il n'alerte pas
```

#### 6. Agir et clôturer

| Action | Qui | Quand |
|---|---|---|
| prévenir mon responsable et la conformité, avec la qualification | moi | dès la qualification |
| corriger la ligne `IRS-K` de la table de mapping | équipe IT de `report-builder` (grace) | aujourd'hui, via une expression de besoin |
| corriger l'historique : 3 409 corrections, d'abord un lot de 50, vérification des ACK, puis le reste | moi, avec l'IT | après la correction de la source |
| décider de la notification à l'autorité | conformité (katherine) | sur la base de ma qualification |
| empêcher la prochaine fois : unité obligatoire dans la table, alerte quand le contrôle dépasse 20 écarts | IT et moi | sous 2 semaines |
| clôturer | moi | quand le contrôle est vert 5 jours de suite et que les 3 409 corrections sont en ACK |

#### Réponse orale possible

> « D'abord je qualifie, en dix minutes : 3 412 écarts sur un champ clé, déjà acceptés, depuis le 2 juin, et ça continue. C'est grave, donc je préviens mon responsable tout de suite, sans attendre la cause. Ensuite je délimite par produit et par rapport entre les deux montants : presque tout est sur IRS-K, avec un rapport constant d'un millième, donc une erreur d'unité. Je suis une transaction étape par étape : la valeur change au mapping. Je cherche ce qui a changé le 2 juin : le code IRS-K a été créé et rangé dans les produits en milliers. Je vérifie par une prédiction : toutes les IRS-K depuis le 2 juin sont touchées, aucune autre. Puis expression de besoin pour l'IT, corrections historiques par petit lot, la conformité décide de la notification, et un contrôle qui alerte vraiment. »

<div class="exec-run" data-exercise="data-analyst/04-failing-check"></div>

**À relire** : [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine), [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Rejets, corrections et déclarations tardives](../../knowledge/reporting-reglementaire.md#rejets-corrections-et-declarations-tardives)

## Exercice 5. Rédiger l'expression de besoin d'une remédiation

### En clair

**La situation.** J'ai trouvé la cause à l'exercice 4. L'équipe informatique doit maintenant corriger, mais elle a dix autres demandes en attente. J'écris la demande de correction pour qu'elle comprenne vite le problème, son urgence, et comment vérifier que c'est réparé.

**Les mots à connaître.**

- **Expression de besoin** : le document où je décris le problème et le résultat attendu, sans imposer la solution technique.
- **Remédiation** : la correction d'une anomalie, à la source et sur les données déjà envoyées.
- **Critères d'acceptation** : des phrases vérifiables qui disent quand la correction est réussie, par exemple « un swap de 25 000 000 EUR est déclaré 25000000 ».
- **Non-régression** : la preuve que la correction ne casse rien d'autre.
- **Hors périmètre** : ce que la demande ne couvre pas, écrit noir sur blanc pour éviter les malentendus.
- **Recette** : la vérification, par l'équipe métier, que la correction fait bien ce qui était demandé.

!!! noob "As noob"
    C'est signaler une fuite au syndic. « Ça fuit, réparez vite » finit en bas de la pile. « Fuite au 3e depuis le 2 juin, 50 litres par jour, voici la photo ; je veux un plafond sec, et un détecteur qui prévienne la prochaine fois » se traite tout de suite. **Un problème prouvé, un résultat attendu et un coût du retard, pas une solution imposée.**

**Ce que le recruteur regarde.** Le besoin écrit comme un résultat, la preuve de la cause, des critères d'acceptation testables et une échéance justifiée.

### Énoncé

À la suite de l'exercice 4, je dois écrire, en 20 minutes, la demande de correction pour l'équipe IT de `report-builder`. Le recruteur lira le document comme le lirait grace, qui a dix autres demandes en attente.

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Quel outil reçoit la demande (un ticket, un document partagé) et y a-t-il un modèle imposé ? (Un ticket, sans modèle imposé ; je peux y joindre des fichiers.)
- Qui décide de la priorité côté IT ? (grace, chaque semaine, entre toutes les demandes en attente, selon l'impact et l'échéance.)
- L'anomalie a-t-elle déjà un numéro ? (Oui : A-1042 au registre des anomalies suivi par la conformité, qui est informée ; les 3 écarts `FXF-STD` sont ouverts à part sous A-1044.)

#### 1. Ce qu'il ne faut pas faire

À éviter : la demande d'une ligne. Elle donne une solution (« corrigez la ligne IRS-K ») sans le problème : l'IT corrige la ligne, mais rien n'empêche la prochaine erreur, et personne ne sait comment vérifier.

``` { .markdown .ex-bad title="À éviter" }
Titre : URGENT bug notionnel
Le notionnel est faux pour IRS-K, merci de corriger la table de mapping au plus vite.
```

#### 2. La demande complète

Bien : chaque section répond à une question que grace se poserait.

``` { .markdown .ex-good title="Recommandé · expression de besoin" }
# Notionnel des swaps IRS-K déclaré 1 000 fois trop petit (EMIR)

## Constat
Depuis le 2 juin 2026, les 3 409 swaps au code produit IRS-K sont déclarés avec un
notionnel divisé par 1 000. Exemple vérifiable : T-88213, 25 000 000 EUR dans
trade-store, 25 000 EUR dans la déclaration acceptée du 3 juin. Requête de contrôle
et liste complète jointes.

## Impact
Le notionnel est un champ clé pour le régulateur. Les déclarations sont acceptées :
l'historique devra être corrigé. Environ 700 déclarations fausses s'ajoutent chaque
jour. La conformité est informée (anomalie A-1042).

## Cause identifiée
La ligne IRS-K de la table de mapping, ajoutée le 2 juin, est dans le groupe
« exprimé en milliers ». Vérifié : toutes les IRS-K depuis le 2 juin sont touchées,
aucun autre produit.

## Besoin
1. Les swaps IRS-K sont déclarés avec le notionnel de trade-store, sans conversion.
2. Un code produit ne peut plus être ajouté au mapping sans unité explicite.

## Hors périmètre
- Les corrections des déclarations passées : préparées par l'équipe de contrôle,
  envoyées une fois le point 1 en production.
- Les 3 écarts FXF-STD (arrondi de change) : anomalie séparée A-1044.

## Critères d'acceptation
- Étant donné un swap IRS-K de 25 000 000 EUR, la déclaration contient 25000000.
- Sur la journée du 3 juin rejouée, seules les lignes IRS-K changent (non-régression).
- L'ajout d'un code produit sans unité est refusé par l'outil de mapping.

## Recette
Par l'équipe de contrôle, sur la journée du 3 juin complète, comparaison avant et
après ligne à ligne.

## Échéance souhaitée
Point 1 avant le 12 juin (chaque jour ajoute environ 700 corrections).
Point 2 avant le 30 juin.
```

#### Ce qu'un analyste ajoute

- Deux besoins séparés, parce qu'ils n'ont pas la même urgence : corriger aujourd'hui, protéger ensuite.
- L'échéance est justifiée par un coût du retard, pas par un « urgent » en majuscules.
- Je propose un échange de dix minutes avec grace plutôt que d'attendre ses questions par écrit.

#### Réponse orale possible

> « Je mets le constat avec un exemple que grace peut vérifier en une requête, l'impact en une phrase, la cause et comment je l'ai vérifiée. Le besoin est écrit comme un résultat, pas comme une solution, et il y en a deux : corriger maintenant, et empêcher la prochaine fois. Je dis ce qui est hors périmètre, notamment l'historique que je prends en charge. Les critères d'acceptation incluent la non-régression sur une journée réelle, et je justifie l'échéance par les 200 déclarations fausses de plus chaque jour. »

**À relire** : [Rédiger une expression de besoin](../../knowledge/conception-tests.md#rediger-une-expression-de-besoin), [Critères d'acceptation](../../knowledge/product-management.md#criteres-dacceptation)

## Exercice 6. Concevoir et recetter un nouveau contrôle

### En clair

**La situation.** Après l'anomalie de l'exercice 4, mon responsable veut un contrôle qui l'aurait vue dès le premier jour, sans inonder l'équipe de fausses alertes. Je décris ce contrôle, j'écris sa requête, je dis comment je le teste et à quelle condition je l'active.

**Les mots à connaître.**

- **Contrôle** : une vérification automatique qui tourne chaque jour et signale les lignes qui ne respectent pas une règle.
- **Tolérance** : l'écart accepté sans alerte, ici un centime.
- **Faux positif** : une alerte sur une ligne qui est en fait juste.
- **Valeur limite** : un cas juste à la frontière de la règle, comme un écart d'un centime pile, puis de deux centimes.
- **Exécution à blanc** : le contrôle tourne sur les vraies données sans alerter ni bloquer, pour voir ce qu'il aurait fait.

!!! noob "As noob"
    C'est un détecteur de fumée. Trop sensible, il sonne à chaque toast et tout le monde finit par l'ignorer ; pas assez, il rate le feu. Je le teste avec de la vraie fumée et avec un toast, puis je le laisse quelques jours en mode silencieux pour compter ses fausses alarmes, avant de le brancher pour de bon. **Je prouve qu'il voit le vrai problème et qu'il se tait le reste du temps, avant de l'activer.**

**Ce que le recruteur regarde.** La fiche avant la requête, des cas de test aux limites de la tolérance, et un critère d'activation écrit avant la période à blanc.

### Énoncé

Après l'exercice 4, le responsable demande un nouveau contrôle qui aurait détecté l'anomalie le premier jour, sans noyer l'équipe d'alertes. Je dois le concevoir (fiche), dire comment je le recette, et comment je décide de l'activer.

Les déclarations du jour à envoyer sont dans la table `declarations_to_send` (`trade_id`, `action_type`, `notional`, `currency`) ; la source est `source_trades`, celle de l'exercice 1.

**Ce qu'on me demande**, en 40 minutes :

1. La fiche du contrôle.
2. Sa requête, en SQL (PostgreSQL).
3. Les cas de recette.
4. Le critère qui décide de son activation.

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Combien de déclarations par jour, et quels écarts sont normaux (arrondis de change, valorisations) ? (Environ 12 500 par jour. Les deux montants sont dans la devise de la transaction, donc seul un arrondi d'un centime est normal ; les valorisations ne passent pas par ce contrôle.)
- Quels types de déclaration partent chaque jour ? (Surtout `NEWT`, `MODI` et `CORR`, qui portent un notionnel ; les fins de contrat ne sont pas concernées ici.)
- Le contrôle peut-il bloquer l'envoi, ou seulement alerter ? (Il peut retenir les lignes en écart, à condition de laisser partir les autres.)

#### 1. La fiche du contrôle

| Question | Réponse |
|---|---|
| règle et dimension | exactitude : le notionnel déclaré égale le notionnel de `trade-store`, à 0,01 près, dans la même devise |
| population | les déclarations EMIR du jour à envoyer, types d'action `NEWT`, `MODI`, `CORR` |
| source qui fait foi | `trade-store` |
| seuil | alerte dès une ligne en écart pour les types `NEWT` et `CORR` ; au-delà de 20 lignes, alerte au responsable |
| gravité | bloquante : les lignes en écart ne partent pas, les autres oui |
| propriétaire de l'anomalie | l'équipe IT de `report-builder` pour un écart de mapping ; le middle office pour un écart de saisie |
| preuve qu'il marche | il détecte un cas IRS-K injecté, il reste vert sur trois journées propres |

Le second seuil (20 lignes) répond au facteur de l'exercice 4 : un contrôle rouge pendant cinq jours sans que personne ne le lise.

#### 2. La requête du contrôle

``` { .sql .ex-good title="Recommandé · ctrl_emir_notional_accuracy.sql" }
--8<-- "data-analyst/06-notional-control/fr/ctrl_emir_notional_accuracy.sql"
```

La colonne `ratio` est dans la sortie parce qu'elle oriente tout de suite l'enquête (un rapport constant signe une erreur d'unité). Les déclarations sans transaction source sont l'affaire du contrôle de complétude, pas de celui-ci.

#### 3. La recette

| Cas | Données | Attendu |
|---|---|---|
| positif : erreur d'unité | une journée de recette avec un IRS-K divisé par 1 000 | 1 ligne en écart, ratio 0,001 |
| positif : devise différente | un swap déclaré en USD, source en EUR | 1 ligne en écart |
| négatif : journée propre | la journée du 1er juin, avant l'anomalie | 0 ligne |
| limite : écart d'un centime | notionnel 1 000 000,00 contre 1 000 000,01 | 0 ligne (dans la tolérance) |
| limite : écart de deux centimes | 1 000 000,00 contre 1 000 000,02 | 1 ligne |
| limite : notionnel source nul | une transaction à notionnel 0 | pas d'erreur de division, ligne signalée si le déclaré diffère |
| volume réel | les journées du 2 au 6 juin | 3 409 lignes IRS-K, les 3 FXF-STD hors tolérance, rien d'autre |

#### 4. Exécution à blanc, puis activation

- Deux semaines en parallèle : le contrôle tourne sur les vraies données, sans alerter ni bloquer ; je lis les résultats chaque jour.
- Critère d'activation écrit avant : moins de 5 % de faux positifs sur la période, et chaque vraie anomalie qu'il a trouvée confirmée.
- Si le critère n'est pas tenu, je retourne à la fiche (population, tolérance), pas au seuil au hasard.
- Une fois actif, une revue tous les six mois : faux positifs, anomalies trouvées, règle toujours en vigueur.

#### Réponse orale possible

> « J'écris d'abord la fiche : une règle d'exactitude contre trade-store, la population à envoyer, une tolérance d'un centime, bloquante pour les lignes en écart, et un second seuil qui prévient le responsable au-delà de 20 lignes, parce que la dernière fois le contrôle est resté rouge cinq jours. La sortie contient le rapport entre les montants pour orienter l'enquête. Je recette avec des cas positifs, une journée propre, les limites de la tolérance et une semaine réelle. Puis deux semaines à blanc, avec un critère d'activation écrit avant. »

<div class="exec-run" data-exercise="data-analyst/06-notional-control"></div>

**À relire** : [Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle), [Le cycle de vie d'un contrôle](../../knowledge/donnees-decision.md#le-cycle-de-vie-dun-controle), [Recetter une correction ou un contrôle](../../knowledge/conception-tests.md#recetter-une-correction-ou-un-controle), [Partitions d'équivalence et valeurs limites](../../knowledge/conception-tests.md#partitions-dequivalence-et-valeurs-limites)

## Exercice 7. Prioriser un stock d'anomalies et suivre le plan d'action

### En clair

**La situation.** J'arrive dans une équipe qui a 8 anomalies ouvertes, et un comité doit décider vendredi ce que l'informatique corrige ce mois-ci. Je les classe en trois niveaux de priorité, je prépare la page du comité avec un plan d'action, et je dis comment je suis ce plan jusqu'au bout.

**Les mots à connaître.**

- **MiFIR, SFTR, MMSR** : d'autres déclarations réglementaires : MiFIR pour les transactions sur instruments financiers, SFTR pour les prêts de titres et les pensions, MMSR pour les opérations du marché monétaire.
- **Stock d'anomalies** : toutes les anomalies connues et pas encore corrigées.
- **Les six questions de qualification** : quoi, combien, depuis quand, déjà envoyé, est-ce que ça continue, quel champ (comme à l'exercice 4).
- **Comité** : la réunion où l'IT, le middle office et la conformité décident ensemble quoi corriger et qui s'en charge.
- **Plan d'action** : une ligne par action, avec un propriétaire, une date et une condition de clôture.

!!! noob "As noob"
    C'est le tri aux urgences. On ne soigne pas d'abord la salle la plus pleine, mais le patient le plus grave : une fracture ouverte passe avant vingt petites coupures. **Je classe par gravité et par risque que ça s'aggrave, pas par nombre de lignes.**

**Ce que le recruteur regarde.** Que je ne classe pas au volume, que chaque action ait un propriétaire et une date, et que je ne clôture qu'après avoir vu l'effet.

### Énoncé

J'arrive dans l'équipe. Le stock contient 8 anomalies ouvertes, et le comité mensuel avec l'IT, le middle office et la conformité a lieu vendredi. Nous sommes le lundi 8 juin 2026, le comité se tient le vendredi 12 juin.

| Id | Description | Lignes | Depuis | Déjà envoyé |
|---|---|---|---|---|
| A-1 | heure d'exécution MiFIR arrondie à la seconde | 8 000 / jour | 6 mois | oui |
| A-2 | 12 prêts de titres jamais déclarés (SFTR), nouveau système de prêt | 12 | 3 semaines | non |
| A-3 | LEI expiré pour 2 clients, NACK chaque jour | 30 / jour | 10 jours | rejeté |
| A-4 | libellé de produit tronqué dans un champ facultatif | 2 000 | 1 an | oui |
| A-5 | sens (achat ou vente) inversé sur un type de swap | 140 | 2 mois | oui |
| A-6 | 3 déclarations en double | 3 | 1 jour | oui |
| A-7 | contrôle de complétude MMSR en échec le lundi seulement | 50 le lundi | 4 semaines | oui |
| A-8 | faux positifs du contrôle des devises (code `CNH`) | 60 / jour | 2 mois | sans objet |

**Ce qu'on me demande**, en 30 minutes :

1. Le classement des 8 anomalies en trois niveaux de priorité, justifié.
2. La page et le plan d'action que je présente au comité.
3. Comment je suis les actions jusqu'à la clôture.

### Corrigé attendu

#### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- La conformité a-t-elle déjà été informée pour certaines ? Y a-t-il des engagements pris auprès d'une autorité ? (Elle ne connaît que A-3 et A-6 ; aucun engagement n'est pris auprès d'une autorité.)
- Quelle capacité a l'IT ce mois-ci ? (De quoi traiter deux gros sujets ; c'est au comité de choisir lesquels.)

#### 1. Qualifier avec les six questions

``` { .text .ex-illus title="Illustration · classement" }
priorité 1, cette semaine
  A-5  sens inversé : champ clé (le régulateur lit l'inverse de notre position), envoyé, 2 mois
  A-2  transactions jamais déclarées : obligation manquée, cause active (nouveau système)
  A-3  LEI expiré : rejeté chaque jour, donc non déclaré ; correction rapide (relance client)

priorité 2, ce mois-ci
  A-7  complétude MMSR le lundi : probablement un problème d'horaire (week-end), à confirmer
  A-1  horodatage arrondi : gros volume, champ exigé à une précision donnée, 6 mois d'historique
  A-6  doublons : 3 lignes, annulation simple, mais cause à comprendre avant qu'elle grossisse

priorité 3, planifié
  A-8  faux positifs CNH : coûte du temps à l'équipe, pas d'impact réglementaire ; corriger la liste
  A-4  libellé tronqué : champ facultatif, impact faible
```

Le volume ne décide pas. A-1 touche 8 000 lignes par jour, et pourtant elle passe après :

- A-2 (12 lignes), parce qu'une transaction absente est une obligation manquée : le régulateur ne la voit pas du tout ;
- A-5 (140 lignes), parce qu'un sens inversé fausse la lecture du risque : le régulateur croit que la banque achète quand elle vend.

#### 2. Ce que je présente au comité

- Une page : le stock par priorité, les trois anomalies de priorité 1 avec leur phrase d'impact, ce que j'attends de chacun.
- Pour chaque anomalie de priorité 1, une ligne de plan d'action :

| Anomalie | Action | Propriétaire | Date | Clôture quand |
|---|---|---|---|---|
| A-5 | corriger la règle de sens dans le mapping, puis corriger 2 mois d'historique | IT `report-builder` | 20 juin | contrôle vert 5 jours, corrections en ACK |
| A-5 | décider de la notification à l'autorité | conformité | 15 juin | décision écrite |
| A-2 | ajouter le nouveau système de prêt au sourcing SFTR, déclarer les 12 en rattrapage | IT et middle office | 16 juin | 12 déclarations en ACK, contrôle de complétude vert |
| A-3 | relancer les 2 clients pour renouveler leur LEI | équipe des données client | 11 juin | NACK à zéro |

- La décision que j'attends du comité : la capacité IT pour A-5 et A-2 ce mois-ci.

#### 3. Suivre jusqu'à la clôture

- Un tableau partagé (une ligne par action, propriétaire, date, statut), lisible sans moi.
- Un point de 15 minutes chaque semaine avec les propriétaires des actions en retard, pas avec tout le monde.
- Je ne clos une anomalie qu'après avoir vérifié l'effet : le contrôle est vert plusieurs jours de suite et l'historique est corrigé.
- Chaque anomalie close laisse un contrôle qui l'aurait vue : je le note dans la clôture.

#### Réponse orale possible

> « Je qualifie les huit avec les mêmes six questions, et je ne classe pas au volume. En tête : le sens inversé, parce que le régulateur lit l'inverse de notre position depuis deux mois ; les prêts de titres jamais déclarés, parce que c'est une obligation manquée avec une cause encore active ; les LEI expirés, parce que les déclarations sont rejetées chaque jour et que c'est rapide à régler. Au comité, je présente une page avec ces trois-là, un plan d'action avec un propriétaire et une date par ligne, et la décision que j'attends : la capacité IT. Ensuite je suis chaque semaine les actions en retard et je ne clos qu'après avoir vu le contrôle vert plusieurs jours. »

**À relire** : [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Suivre les actions](../../knowledge/incidents.md#suivre-les-actions), [RACI](../../knowledge/culture-entreprise.md#raci)

## Grille de préparation pour un exercice en direct

Avant de conclure une réponse, je vérifie que j'ai abordé :

- [ ] **Clarification** : ai-je posé une ou deux questions sur la clé, les versions, la tolérance ou la population ?
- [ ] **Annonce** : ai-je dit combien de lignes j'attendais avant d'exécuter ?
- [ ] **Pièges SQL** : jointure externe quand je cherche ce qui manque, `NULL`, clé unique, filtre de date avant la jointure ?
- [ ] **Types** : identifiants en texte, montants avec une tolérance, dates avec leur fuseau ?
- [ ] **Qualification** : combien, depuis quand, quel champ, déjà envoyé, ça continue ?
- [ ] **Cause** : ai-je remonté jusqu'au maillon fautif et vérifié par une prédiction ?
- [ ] **Correction** : à la source, sur l'historique, par qui, avec quels critères de recette ?
- [ ] **Prévention** : quel contrôle aurait vu l'erreur le premier jour ?

### Si je bloque pendant l'entretien

Je peux verbaliser :

> « Je vais d'abord qualifier l'anomalie et délimiter sur quels produits elle porte, puis suivre une ligne de bout en bout pour trouver l'étape où la valeur change, et vérifier ma cause sur les autres lignes. »

C'est préférable à une réponse précipitée. Pour un data analyst en contrôle, la méthode et la preuve comptent autant que la requête elle-même.

### Priorité de révision si je manque de temps

1. Réconcilier la source et le rapport ([exercice 1](#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)).
2. Enquêter sur un contrôle en échec ([exercice 4](#exercice-4-enqueter-sur-un-controle-en-echec)).
3. Prioriser un stock d'anomalies ([exercice 7](#exercice-7-prioriser-un-stock-danomalies-et-suivre-le-plan-daction)).
4. Dernière version et doublons ([exercice 2](#exercice-2-garder-la-derniere-version-de-chaque-transaction-et-trouver-les-doublons)).
5. Un contrôle en Python ([exercice 3](#exercice-3-ecrire-un-controle-de-qualite-en-python)).
6. Concevoir et recetter un contrôle ([exercice 6](#exercice-6-concevoir-et-recetter-un-nouveau-controle)).
7. Rédiger une expression de besoin ([exercice 5](#exercice-5-rediger-lexpression-de-besoin-dune-remediation)).

Je ne récite pas ces réponses mot pour mot. Je les utilise comme structures, puis je les relie à mes propres expériences : une anomalie dont j'ai trouvé la cause, un contrôle que j'ai automatisé, une correction que j'ai fait prioriser, avec mes chiffres.

## Mesurer le succès

Je sais que mon entraînement marche quand je résous un exercice en temps limité sans oublier la qualification ni la cause, pas quand j'ai lu tous les corrigés. Avant de commencer, je note une **base** : je fais trois exercices à blanc, chronométrés, et je compte les cases de la grille que j'ai couvertes. Je refais **la même mesure** une semaine plus tard sur trois autres exercices. La **métrique garde-fou** est la part de mes réponses qui s'appuient sur une histoire vécue : si elle baisse pendant que ma vitesse monte, je suis en train de réciter les corrigés.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| requête SQL écrite sans aide | minutes pour une réconciliation juste du premier coup | 15 minutes au plus [À prendre avec précaution : durée d'exemple, selon le format de l'entretien] | sans objet : pas de contrat externe |
| nombre de lignes annoncé avant d'exécuter | part des requêtes dont j'ai annoncé le résultat juste | quatre sur cinq [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| grille relue en fin de réponse | cases de la grille couvertes, sur 8 | au moins 7 sur 8 [À prendre avec précaution : seuil d'exemple] | sans objet : pas de contrat externe |
| enquête à voix haute | minutes pour arriver à une cause vérifiée | 20 minutes au plus [À prendre avec précaution : durée d'exemple] | sans objet : pas de contrat externe |
| histoire vécue en conclusion | part des exercices conclus par un exemple vécu et chiffré | 100 % des trois premières priorités | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Joindre sans vérifier la clé** : je rapproche sur `trade_id` sans savoir s'il est unique. | Une transaction déclarée deux fois compte double, et les totaux sont faux. | Je vérifie l'unicité avant de joindre ([Exercice 1](#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)). |
| **Filtrer après la jointure externe** : je mets le filtre de date sur la source après le `FULL OUTER JOIN`. | Les lignes « en trop » disparaissent du résultat. | Je filtre chaque côté avant la jointure ([Exercice 1](#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)). |
| **Compter des lignes au lieu de transactions** : `COUNT(*)` pour trouver les UTI partagés. | Chaque modification passe pour un doublon. | `COUNT(DISTINCT trade_id)` ([Exercice 2](#exercice-2-garder-la-derniere-version-de-chaque-transaction-et-trouver-les-doublons)). |
| **Laisser pandas deviner les types** : je lis le CSV sans `dtype`. | Les identifiants perdent leurs zéros et ne se rapprochent plus ; les vides passent les règles. | Types explicites et règles écrites « correct si », puis inversées ([Exercice 3](#exercice-3-ecrire-un-controle-de-qualite-en-python)). |
| **Chercher la cause avant de qualifier** : je plonge dans le code dès l'alerte. | Une anomalie grave attend une heure avant que quelqu'un soit prévenu. | Qualifier en dix minutes, prévenir, puis enquêter ([Exercice 4](#exercice-4-enqueter-sur-un-controle-en-echec)). |
| **Activer un contrôle sans période à blanc** : je l'active le jour de la recette. | Des centaines d'alertes le premier jour, et l'équipe ignore le contrôle. | Deux semaines en parallèle avec un critère d'activation écrit ([Exercice 6](#exercice-6-concevoir-et-recetter-un-nouveau-controle)). |
| **Classer au volume** : je mets en tête l'anomalie à 8 000 lignes par jour. | Douze transactions jamais déclarées attendent. | Les six questions de qualification ([Exercice 7](#exercice-7-prioriser-un-stock-danomalies-et-suivre-le-plan-daction)). |
