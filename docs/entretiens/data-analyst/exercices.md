# Entretien Data Analyst : les exercices

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : data analyst, analyste qualité des données, analyste en contrôle du reporting réglementaire, business analyst qui se tourne vers la donnée.
    - **Usages** : je m'entraîne à un exercice en direct, comme « écrivez la requête qui trouve les transactions absentes du rapport » ; je veux un corrigé de référence pour une enquête sur un contrôle en échec ; je refais un script pandas à la main pour en voir les pièges ; je vérifie avec la grille finale que ma réponse n'oublie ni la qualification ni la cause.

Cette page rassemble des exercices avec corrigés détaillés. Elle complète [Entretien Data Analyst : les questions](questions.md). Il n'existe pas de réponse unique : je dispose ici de **réponses de référence concrètes** (requêtes, scripts, documents, grilles) et d'une formulation orale.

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

``` { .sql .ex-good title="Recommandé" }
-- Bien : la clé de rapprochement est unique dans la table des déclarations, sinon la jointure multiplie les lignes
SELECT trade_id, COUNT(*) AS declarations
FROM reported_trades
WHERE trade_date = DATE '2026-06-02'
GROUP BY trade_id
HAVING COUNT(*) > 1;
```

Si la requête renvoie des lignes (une déclaration en `NACK` puis la même en `ACK`), je ne garde que la dernière déclaration acceptée de chaque transaction avant de rapprocher, sinon une transaction comptera deux fois.

#### 2. Ce qu'il ne faut pas faire

À éviter : la jointure interne. Elle ne garde que les transactions présentes des deux côtés : les absentes du rapport, l'anomalie la plus grave, ne sortent jamais. Elle compte aussi les `NACK` comme déclarés.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : jointure interne, NACK comptés comme déclarés, comparaison stricte
SELECT s.trade_id
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.notional <> r.notional OR s.counterparty_lei <> r.counterparty_lei;
```

Ce `<>` a un second défaut : si l'un des deux LEI est `NULL`, la comparaison renvoie `NULL`, et la ligne disparaît du résultat alors que c'est un écart.

#### 3. La réconciliation complète

``` { .sql .ex-good title="Recommandé · reconciliation_2026_06_02.sql" }
-- Bien : on ne rapproche que les déclarations acceptées, une seule par transaction
WITH accepted AS (
    SELECT DISTINCT ON (trade_id) trade_id, trade_date, counterparty_lei, notional
    FROM reported_trades
    WHERE trade_date = DATE '2026-06-02' AND ack_status = 'ACK'
    ORDER BY trade_id, received_at DESC
),
source_day AS (
    SELECT trade_id, trade_date, counterparty_lei, notional
    FROM source_trades
    WHERE trade_date = DATE '2026-06-02'
),
-- Bien : jointure externe, un statut par ligne, tolérance d'un centime
classified AS (
    SELECT
        COALESCE(s.trade_id, a.trade_id) AS trade_id,
        CASE
            WHEN a.trade_id IS NULL THEN 'manquante'
            WHEN s.trade_id IS NULL THEN 'en trop'
            WHEN ABS(s.notional - a.notional) > 0.01 THEN 'écart notionnel'
            WHEN s.counterparty_lei IS DISTINCT FROM a.counterparty_lei THEN 'écart LEI'
            ELSE 'ok'
        END AS status,
        s.notional AS source_notional,
        a.notional AS reported_notional
    FROM source_day s
    FULL OUTER JOIN accepted a ON a.trade_id = s.trade_id
)
-- Exemple : le total par statut, la première chose que je montre
SELECT status, COUNT(*) AS trades
FROM classified
GROUP BY status
ORDER BY trades DESC;
```

Les filtres de date sont dans les deux CTE, avant la jointure : un `WHERE s.trade_date = ...` après la jointure ferait disparaître les lignes « en trop », dont `s.trade_date` est `NULL`.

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
| écart notionnel (52) | je calcule le rapport `reported_notional / source_notional` : un rapport constant (0,001) signe une erreur d'unité, des rapports variés une erreur de conversion de devise |
| écart LEI (21) | je compare avec la fiche client : maison mère au lieu de la filiale, ou LEI expiré remplacé |
| en trop (3) | je cherche si la transaction a été annulée dans `trade-store` sans message d'annulation au référentiel |

#### Ce qu'un analyste ajoute

- Les totaux de contrôle avant le détail : nombre de lignes et somme des notionnels par produit, des deux côtés. Si les totaux concordent, le détail va vite.
- Je transforme la requête en contrôle quotidien, avec un seuil par statut ([Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle)).

#### Réponse orale possible

> « Je vérifie d'abord que la clé est unique côté déclarations, et je ne garde que les déclarations acceptées, parce qu'un rejet n'existe pas pour le régulateur. Ensuite une jointure externe entre la source et le rapport, avec un statut par ligne : manquante, en trop, écart de notionnel avec une tolérance d'un centime, écart de LEI avec IS DISTINCT FROM pour ne pas perdre les NULL. Je filtre la date avant la jointure, sinon je perds les lignes en trop. Je montre d'abord le total par statut, puis j'attaque les manquantes, qui sont les plus graves. »

**À relire** : [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources), [Trouver ce qui manque](../../knowledge/sql.md#trouver-ce-qui-manque-left-join-is-null), [NULL ne se compare pas avec =](../../knowledge/sql.md#null-ne-se-compare-pas-avec)

## Exercice 2. Garder la dernière version de chaque transaction et trouver les doublons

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

À éviter : `MAX(version)` puis une jointure sur la version seule. Si deux transactions ont une version 2, la jointure mélange leurs lignes, et le résultat contient des doublons.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : la jointure sur la seule version mélange les transactions
SELECT e.*
FROM trade_events e
JOIN (SELECT MAX(version) AS v FROM trade_events GROUP BY trade_id) last
  ON e.version = last.v;
```

#### 2. La dernière version avec une fonction de fenêtre

``` { .sql .ex-good title="Recommandé" }
-- Bien : un rang par transaction, tri stable par version puis horodatage
WITH ranked AS (
    SELECT
        e.*,
        ROW_NUMBER() OVER (
            PARTITION BY trade_id
            ORDER BY version DESC, event_ts DESC
        ) AS rn
    FROM trade_events e
)
SELECT trade_id, version, event, notional, uti
FROM ranked
WHERE rn = 1
  AND event <> 'TERM';
```

Sur l'extrait : T-1001 en version 2 (12 000 000), T-1003 en version 1 ; T-1002 est exclue car terminée. Trois transactions en entrée, deux lignes en sortie, je le dis avant d'exécuter.

#### 3. Les UTI partagés par plusieurs transactions

``` { .sql .ex-good title="Recommandé" }
-- Bien : un UTI doit désigner une seule transaction, on compte les transactions distinctes
SELECT uti, COUNT(DISTINCT trade_id) AS trades, STRING_AGG(DISTINCT trade_id, ', ') AS trade_ids
FROM trade_events
GROUP BY uti
HAVING COUNT(DISTINCT trade_id) > 1;
```

``` { .text .ex-illus title="Illustration · résultat" }
uti            trades  trade_ids
UTI-AAA-1002   2       T-1002, T-1003
```

`COUNT(*)` aurait compté les versions de T-1001 comme des doublons : je compte les transactions distinctes, pas les lignes.

#### Ce qu'un analyste ajoute

- La cause probable : la règle de génération des UTI réutilise un compteur, ou une transaction a été rejouée sous un nouvel identifiant. Je regarde quand T-1003 a été créée et par quel système.
- Le risque : le référentiel rejette la seconde déclaration, ou pire, l'accepte comme une modification de la première.

#### Réponse orale possible

> « Pour l'état actuel, je numérote les versions de chaque transaction avec ROW_NUMBER, partitionné par trade_id, trié par version puis horodatage pour un résultat stable, et je garde le rang 1 dans une requête englobante, parce que WHERE ne voit pas le rang. J'exclus les transactions terminées si on parle de l'encours. Pour les UTI, je compte les transactions distinctes par UTI, pas les lignes, sinon chaque modification passe pour un doublon. »

**À relire** : [Fonctions de fenêtre](../../knowledge/sql.md#fonctions-de-fenetre), [Trouver des doublons](../../knowledge/sql.md#trouver-des-doublons), [COUNT(*) ou COUNT(colonne)](../../knowledge/sql.md#count-ou-countcolonne), [Les identifiants qui font tomber les rapports](../../knowledge/reporting-reglementaire.md#les-identifiants-qui-font-tomber-les-rapports)

## Exercice 3. Écrire un contrôle de qualité en Python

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

À éviter : une boucle ligne par ligne avec des types devinés. Les identifiants perdent leurs zéros, une cellule vide devient `NaN` et échappe aux règles, et le script s'arrête à la première règle violée.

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

Ici, un LEI vide devient `nan`, de longueur 3, donc signalé par chance ; mais un notionnel vide (`NaN < 0` est faux) et un notionnel à zéro passent tous les deux.

#### 2. Un contrôle par règle, vectorisé, testable

``` { .python .ex-good title="Recommandé · checks.py" }
"""Pre-submission data quality checks on the daily declarations file."""

import re

import pandas as pd

ALLOWED_CURRENCIES = frozenset({"EUR", "USD", "GBP", "JPY", "CHF"})
LEI_PATTERN = re.compile(r"^[A-Z0-9]{18}[0-9]{2}$")
LEI_MOD = 97
LEI_REMAINDER = 1


# Bien : la clé de contrôle du LEI, pas seulement sa longueur
def lei_is_valid(lei: object) -> bool:
    """Return True when the value is a LEI with valid ISO 7064 check digits."""
    if not isinstance(lei, str) or not LEI_PATTERN.match(lei):
        return False
    return int("".join(str(int(char, 36)) for char in lei)) % LEI_MOD == LEI_REMAINDER


# Bien : types explicites à la lecture, dates et montants convertis avec erreur visible
def load(path: str) -> pd.DataFrame:
    """Read the declarations with explicit types."""
    frame = pd.read_csv(path, dtype={"trade_id": "string", "counterparty_lei": "string", "currency": "string"})
    frame["notional"] = pd.to_numeric(frame["notional"], errors="coerce")
    frame["trade_date"] = pd.to_datetime(frame["trade_date"], format="%Y-%m-%d", errors="coerce")
    frame["maturity_date"] = pd.to_datetime(frame["maturity_date"], format="%Y-%m-%d", errors="coerce")
    return frame


# Bien : une règle par entrée, chaque règle renvoie le masque des lignes en écart
def run_checks(frame: pd.DataFrame) -> pd.DataFrame:
    """Return one row per (trade_id, broken rule)."""
    rules = {
        "LEI absent ou invalide": ~frame["counterparty_lei"].map(lei_is_valid, na_action=None).astype(bool),
        "devise non autorisée": ~frame["currency"].isin(ALLOWED_CURRENCIES).fillna(False),
        "notionnel absent ou non positif": ~(frame["notional"] > 0),
        "dates absentes ou incohérentes": ~(frame["maturity_date"] > frame["trade_date"]),
    }
    breaks = [
        pd.DataFrame({"trade_id": frame.loc[mask, "trade_id"], "rule": name})
        for name, mask in rules.items()
    ]
    return pd.concat(breaks, ignore_index=True)


if __name__ == "__main__":
    result = run_checks(load("declarations.csv"))
    print(result["rule"].value_counts())
    result.to_csv("breaks.csv", index=False)
```

Chaque règle est écrite comme « la ligne est correcte si... », puis inversée avec `~`. C'est ce qui attrape les valeurs vides : `NaN > 0` est faux, donc `~(NaN > 0)` est vrai, et le notionnel vide est signalé. Une date illisible devient `NaT` grâce à `errors="coerce"`, et la comparaison est fausse, donc signalée aussi.

#### 3. Le test qui prouve que le contrôle marche

``` { .python .ex-good title="Recommandé · test_checks.py" }
"""Each rule catches its broken case and stays silent on a clean row."""

import pandas as pd

from checks import run_checks

VALID_LEI = "506700GE1G29325QX363"


# Bien : une ligne propre et une ligne cassée par règle, le résultat attendu écrit à la main
def test_each_rule_catches_its_case() -> None:
    frame = pd.DataFrame({
        "trade_id": pd.array(["ok", "bad-lei", "bad-ccy", "bad-notional", "bad-dates"], dtype="string"),
        "counterparty_lei": pd.array([VALID_LEI, "506700GE1G29325QX364", VALID_LEI, VALID_LEI, VALID_LEI], dtype="string"),
        "currency": pd.array(["EUR", "EUR", "EURO", "EUR", "EUR"], dtype="string"),
        "notional": [1_000_000.0, 1_000_000.0, 1_000_000.0, None, 1_000_000.0],
        "trade_date": pd.to_datetime(["2026-06-02"] * 5),
        "maturity_date": pd.to_datetime(["2031-06-02"] * 4 + ["2026-06-01"]),
    })
    result = run_checks(frame)
    assert set(zip(result["trade_id"], result["rule"])) == {
        ("bad-lei", "LEI absent ou invalide"),
        ("bad-ccy", "devise non autorisée"),
        ("bad-notional", "notionnel absent ou non positif"),
        ("bad-dates", "dates absentes ou incohérentes"),
    }
```

#### Ce qu'un analyste ajoute

- La liste des devises autorisées vient d'un référentiel (ISO 4217), pas d'une constante en dur, dès que le contrôle passe en production.
- Le statut du LEI (actif ou expiré) se vérifie contre le fichier public de la GLEIF, en plus de la clé.
- Le script vit dans un dépôt, tourne dans l'outil de contrôle, et sa sortie va à l'équipe propriétaire de la donnée.

#### Réponse orale possible

> « Je lis le fichier avec des types explicites : les identifiants en texte, les montants et les dates convertis avec une erreur visible. J'écris une règle par contrôle, sous la forme "la ligne est correcte si", puis je l'inverse : comme ça, une valeur vide est toujours signalée, puisque NaN ne vérifie aucune condition. Chaque ligne peut violer plusieurs règles, donc je produis une ligne par couple transaction et règle. Je vérifie le LEI par sa clé MOD 97, pas sa longueur. Et j'écris un test avec une ligne cassée par règle et une ligne propre. »

**À relire** : [Analyser et automatiser avec pandas](../../knowledge/donnees-decision.md#analyser-et-automatiser-avec-pandas), [Les identifiants qui font tomber les rapports](../../knowledge/reporting-reglementaire.md#les-identifiants-qui-font-tomber-les-rapports), [Tester la qualité des données](../../knowledge/donnees-decision.md#tester-la-qualite-des-donnees)

## Exercice 4. Enquêter sur un contrôle en échec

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

``` { .sql .ex-good title="Recommandé" }
-- Bien : la répartition des écarts par produit et par rapport entre les deux montants
SELECT
    s.product_code,
    ROUND(r.notional / NULLIF(s.notional, 0), 6) AS ratio,
    COUNT(*) AS breaks
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id AND r.ack_status = 'ACK'
WHERE s.trade_date >= DATE '2026-06-02'
  AND ABS(s.notional - r.notional) > 0.01
GROUP BY s.product_code, ratio
ORDER BY breaks DESC;
```

``` { .text .ex-illus title="Illustration · résultat" }
product_code  ratio      breaks
IRS-K         0.001000   3 409
FXF-STD       0.998700       3
```

Deux constats : les écarts sont presque tous sur un seul code produit, avec un rapport constant de 1/1 000 (une erreur d'unité, pas de calcul) ; les 3 lignes `FXF-STD` ont une autre signature (un arrondi de change), je les traite à part. Ici, la jointure interne est volontaire : je cherche des écarts entre lignes présentes des deux côtés, les manquantes sont l'affaire d'un autre contrôle.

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

**À relire** : [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine), [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Rejets, corrections et déclarations tardives](../../knowledge/reporting-reglementaire.md#rejets-corrections-et-declarations-tardives)

## Exercice 5. Rédiger l'expression de besoin d'une remédiation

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
-- Bien : la population est celle à envoyer aujourd'hui, la sortie donne de quoi enquêter sans relancer de requête
SELECT
    d.trade_id,
    d.action_type,
    s.product_code,
    s.notional AS source_notional,
    d.notional AS declared_notional,
    ROUND(d.notional / NULLIF(s.notional, 0), 6) AS ratio
FROM declarations_to_send d
JOIN source_trades s ON s.trade_id = d.trade_id
WHERE d.action_type IN ('NEWT', 'MODI', 'CORR')
  AND (s.currency <> d.currency OR ABS(s.notional - d.notional) > 0.01);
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

**À relire** : [Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle), [Le cycle de vie d'un contrôle](../../knowledge/donnees-decision.md#le-cycle-de-vie-dun-controle), [Recetter une correction ou un contrôle](../../knowledge/conception-tests.md#recetter-une-correction-ou-un-controle), [Partitions d'équivalence et valeurs limites](../../knowledge/conception-tests.md#partitions-dequivalence-et-valeurs-limites)

## Exercice 7. Prioriser un stock d'anomalies et suivre le plan d'action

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

Le volume ne décide pas : A-1 (8 000 lignes par jour) passe après A-2 (12 lignes), parce qu'une transaction absente est une obligation manquée, et après A-5 (140 lignes), parce qu'un sens inversé fausse la lecture du risque.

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
