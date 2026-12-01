# Entretien Software Architect : les exercices en direct

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : architecte logiciel, architecte de solution, Staff Engineer, tech lead, développeur senior qui vise un poste d'architecte.
    - **Usages** : je prépare un exercice de conception au tableau, comme le raccourcisseur d'URL, et je veux un corrigé complet ; je m'entraîne à écrire un ADR en vingt minutes ; je révise le calcul de disponibilité composée avant une revue d'architecture ; je veux un code de saga ou de client résilient que je sais expliquer à voix haute.

Cette page rassemble des exercices pratiques avec leurs corrigés détaillés. Elle complète [la page des questions](questions.md) : là où les questions demandent un raisonnement, les exercices demandent un résultat au tableau. Il n'existe pas de réponse unique ; je cherche plutôt des **réponses de référence concrètes** : schémas, estimations, décisions écrites, code de résilience et formulation orale.

Chaque exercice commence par une partie **En clair** : la situation racontée simplement, les mots à connaître avant de lire l'énoncé, une image de la vie courante, et ce que le recruteur cherche vraiment. Si je découvre le sujet, je lis cette partie d'abord.

Le poste visé est celui d'une personne qui conçoit des systèmes répartis sur plusieurs équipes et qui défend ses compromis. Les exercices sont donc surtout des exercices de conception au tableau, avec quelques morceaux de code là où l'architecture se joue dans le détail (saga, client résilient, règles de dépendances). Chaque exercice renvoie, par une ligne **À relire**, aux sections de Knowledge qui expliquent les notions dont il a besoin.

## Comment utiliser cette page

Un exercice d'architecture en direct (conception au tableau, « system design », revue d'un schéma) ne se juge pas sur le dessin final. Le recruteur regarde comment je passe d'un besoin flou à une solution argumentée, et si je sais dire ce que ma solution sacrifie. Pour chaque exercice :

1. **Je clarifie le besoin avant de dessiner** (5 minutes) : qui utilise le système, pour quoi faire, et surtout les <span class="term" data-term="quality-attribute">attributs de qualité</span> attendus (disponibilité, latence, cohérence, coût, sécurité). Je les écris au tableau : ils serviront à justifier chaque choix.
2. **J'estime les ordres de grandeur** (5 minutes) : requêtes par seconde en moyenne et en pic, volume stocké sur la durée de vie, rapport lectures sur écritures. J'arrondis franchement et j'annonce mes hypothèses à voix haute.
3. **Je dessine des boîtes simples, puis je zoome** (15 minutes) : d'abord une version qui marche pour le besoin de base, ensuite seulement la mise à l'échelle. Chaque flèche porte un verbe et un protocole.
4. **Je discute les <span class="term" data-term="trade-off">compromis</span>** (10 minutes) : pour chaque choix fort, je nomme l'option écartée et pourquoi. « J'ai choisi X parce que l'attribut Y compte plus que Z ici. »
5. **Je dis ce que je ne ferais pas** (5 minutes) : la file de messages inutile, le découpage en services prématuré, le cache sans stratégie d'invalidation. Refuser une complexité est une compétence d'architecte.
6. **Je garde 5 minutes pour les limites** : points de défaillance, ce qui casse en premier si le trafic est multiplié par dix, ce que je mesurerais.

Au total, je vise 45 minutes. Si le recruteur m'emmène sur un détail, je le suis : il teste souvent ma profondeur sur un point précis (génération d'identifiants, cohérence, reprise après panne). Les chiffres des corrigés sont des exemples pour l'exercice, pas des références de production. Le code est en Python, volontairement court.

---

## Exercice 1. Concevoir un raccourcisseur d’URL

### En clair

**La situation.** Je conçois un service qui transforme une adresse web très longue en lien court, facile à partager dans un message. Quand quelqu'un clique sur le lien court, le service le renvoie vers la vraie adresse et compte le clic. Un lien est ouvert bien plus souvent qu'il n'est créé : c'est la redirection qui doit être rapide et ne jamais tomber.

**Les mots à connaître.**

- **Redirection** : la réponse du serveur qui dit au navigateur « la page est ailleurs, à cette adresse » (codes `301` ou `302`).
- **Ordre de grandeur** : un calcul arrondi, fait de tête, pour savoir si je parle de 40 ou de 40 000 requêtes par seconde.
- **p99** : le temps de réponse sous lequel passent 99 requêtes sur 100. « p99 sous 50 ms » veut dire qu'une requête sur cent au plus dépasse 50 ms.
- **Base62** : écrire un nombre avec 62 symboles (chiffres, minuscules, majuscules). Avec 7 symboles, j'ai environ 3 500 milliards de codes possibles.
- **Cache** : une copie en mémoire des réponses fréquentes, bien plus rapide à lire que la base (ici Redis).
- **Réplica en lecture** : une copie de la base qui sert les lectures. Elle reçoit les changements avec un petit retard.

!!! noob "As noob"
    C'est le vestiaire d'un théâtre. Je dépose un long manteau, on me donne un petit ticket ; plus tard, n'importe qui avec le ticket récupère le manteau. Si les numéros des tickets se suivent, un curieux peut demander les tickets 41, 42, 43 et voir tous les manteaux : d'où des codes tirés au hasard. Limite de l'image : ici, le même ticket est présenté des centaines de fois, donc le comptoir doit surtout être rapide à rendre, pas à recevoir. **Créer est rare, ouvrir est constant : je conçois pour la lecture.**

**Ce que le recruteur regarde.** Que je pose les chiffres avant de dessiner, que j'explique le choix du code court et du `302`, et que je refuse la complexité inutile (microservices, partitionnement) tant que les chiffres ne la demandent pas.

### Énoncé

On me demande de concevoir un service qui transforme une URL longue en lien court (`https://sho.rt/aZ3k9Qx`) et qui redirige quiconque ouvre le lien court vers l’URL d’origine. Les liens sont créés par des utilisateurs connectés, ouverts par n’importe qui. Le produit veut aussi savoir combien de fois chaque lien est ouvert.

**Ce qu'on me demande**, en 45 minutes, au tableau :

1. Les exigences et les ordres de grandeur (requêtes par seconde, stockage).
2. L'API de création et de redirection, et le modèle de données.
3. La génération du code court, en quelques lignes de Python.
4. Le schéma des composants qui tient la charge en lecture, et ce qui casse en premier si le trafic est multiplié par dix.

**À relire** : [Estimer la capacité](../../knowledge/architecture.md#estimer-la-capacite), [Où placer un cache](../../knowledge/architecture.md#ou-placer-un-cache), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse), [Des réplicas en lecture](../../knowledge/sql.md#des-replicas-en-lecture), [Exemple : un raccourcisseur d'URL](../../knowledge/architecture.md#exemple-un-raccourcisseur-durl), [Énumération des comptes](../../knowledge/securite.md#enumeration-des-comptes)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quelles fonctions en plus du lien court : alias, expiration, suppression ? » (Un alias personnalisé optionnel, une date d'expiration optionnelle, et le propriétaire peut supprimer ses liens.)
- « Quel volume ? » (Environ 100 millions de liens créés par mois, chacun ouvert en moyenne 100 fois. Les liens sont gardés 5 ans.)
- « Quelle exigence pour la redirection ? » (C'est le parcours critique : moins de 50 ms côté serveur au p99, et elle doit marcher même si les statistiques sont en panne. Un lien doit fonctionner dès sa création.)
- « Les statistiques doivent-elles être exactes et en temps réel ? » (Non : quelques minutes de retard et une légère approximation sont acceptées.)
- « Les codes peuvent-ils se suivre ? » (Non : un tiers ne doit pas pouvoir parcourir tous les liens en essayant les codes un par un.)

### Corrigé attendu

#### 1. Clarifier les exigences

<span class="term" data-term="requirements">Exigences</span> fonctionnelles à confirmer :

- Créer un lien court pour une URL longue, avec un alias personnalisé optionnel.
- Rediriger le lien court vers l’URL longue.
- Expiration optionnelle, suppression par le propriétaire.
- Compter les clics par lien (statistiques consultables avec quelques minutes de retard).

<span class="term" data-term="non-functional-requirement">Exigences non fonctionnelles</span>, celles qui dessinent l’architecture :

- La redirection est le chemin critique : très disponible, rapide (exemple de cible : p99 sous 50 ms côté serveur).
- Le code ne doit pas être devinable : on ne veut pas qu’un tiers énumère tous les liens.
- Un lien créé doit être utilisable immédiatement par son créateur.
- Les statistiques peuvent être en retard et légèrement approximatives.

#### 2. Estimer les ordres de grandeur

Hypothèses d’exemple, à annoncer comme telles : 100 millions de liens créés par mois, 100 lectures pour une écriture, conservation 5 ans, 500 octets par lien.

| Grandeur | <span class="term" data-term="back-of-envelope">Calcul de coin de table</span> | Résultat |
|---|---|---|
| Écritures | 100 M / (30 j x 86 400 s) | environ 40 par seconde |
| Lectures | 40 x 100 | environ 4 000 par seconde, 12 000 en pic (x3) |
| Liens sur 5 ans | 100 M x 12 x 5 | 6 milliards |
| Stockage | 6 milliards x 500 octets | environ 3 To |
| Espace des codes | 62 puissance 7 | environ 3 500 milliards de codes |

Conclusion à dire à voix haute : le système est très orienté lecture, l’écriture est modeste, le volume tient dans une base bien dimensionnée. Le vrai sujet est la latence et la disponibilité de la redirection.

#### 3. L’API

``` { .http .ex-ref title="Référence · création d'un lien" }
POST /api/links
Authorization: Bearer <token>
Content-Type: application/json

{"url": "https://example.com/a/very/long/path", "alias": null, "expires_at": null}

201 Created
{"code": "aZ3k9Qx", "short_url": "https://sho.rt/aZ3k9Qx"}
```

``` { .http .ex-ref title="Référence · redirection" }
GET /aZ3k9Qx

302 Found
Location: https://example.com/a/very/long/path
```

Le choix du code de <span class="term" data-term="http-redirect">redirection</span> est un vrai compromis (RFC 9110, 2022). Deux codes sont possibles :

- `301` (redirection permanente) : le navigateur la garde en mémoire. Au clic suivant, il va directement à la destination sans repasser par le service. Donc moins de charge, mais ces clics ne sont pas comptés, et la destination ne peut plus changer.
- `302` (redirection temporaire) : le navigateur repasse par le service à chaque clic. Donc chaque clic est compté, et les statistiques sont justes.

Comme le produit veut compter les clics, je prendrais `302`.

#### 4. Le modèle de données

``` { .sql .ex-illus title="Illustration · table des liens" }
-- Exemple : une ligne par lien, lue par son code
CREATE TABLE links (
    code        VARCHAR(16) PRIMARY KEY,
    long_url    TEXT        NOT NULL,
    owner_id    BIGINT      NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at  TIMESTAMPTZ NULL
);
-- Exemple : lister les liens d'un propriétaire
CREATE INDEX links_owner_idx ON links (owner_id, created_at);
```

Le seul accès critique est « trouver `long_url` par `code` » : une lecture par clé. Une base relationnelle suffit à ce volume ; une <span class="term" data-term="key-value-store">base clé-valeur</span> distribuée devient intéressante si le volume ou la répartition géographique l’exigent.

#### 5. Générer le code court

| Méthode | Principe | Avantage | Limite |
|---|---|---|---|
| Hachage de l’URL tronqué | Les 7 premiers caractères d’un hachage | Même URL, même code | Collisions à gérer, code lié au contenu |
| Compteur + <span class="term" data-term="base62">Base62</span> | Un compteur global encodé en Base62 | Aucune collision, codes courts | Codes devinables, compteur central à protéger |
| Blocs de compteur par instance | Chaque instance réserve 1 000 identifiants d’un coup | Pas d’appel central à chaque création | Trous dans la séquence, toujours devinable sans brouillage |
| Aléatoire + contrainte d’unicité | Tirer 7 caractères au hasard, insérer, retirer en cas de conflit | Simple, non devinable | Une requête de plus en cas de collision |

Je prendrais l’aléatoire avec une <span class="term" data-term="unique-constraint">contrainte d’unicité</span> : avec 6 milliards de liens dans 3 500 milliards de codes possibles, la probabilité de collision à l’insertion reste sous 0,2 % en fin de vie, donc un second essai de temps en temps.

La première idée, à éviter : un compteur encodé en Base62 donne des codes qui se suivent, donc n'importe qui énumère tous les liens en incrémentant le dernier code reçu.

``` { .python .ex-bad title="À éviter" }
# À éviter : des codes qui se suivent, donc devinables
def new_code(counter) -> str:
    return to_base62(counter.next())
```

La version retenue : des codes aléatoires et une contrainte d'unicité.

``` { .python .ex-good title="Recommandé · shortener.py" }
--8<-- "software-architect/01-url-shortener/fr/shortener.py"
```

#### 6. Tenir la charge en lecture

- **Instances <span class="term" data-term="stateless">sans état</span>** derrière un répartiteur de charge : on en ajoute selon la charge.
- **Cache en <span class="term" data-term="cache-aside">cache-aside</span>** devant la base : les liens récents et populaires concentrent l’essentiel des clics (hypothèse à vérifier sur les vraies données). 10 millions de liens chauds x 500 octets font 5 Go, une seule instance Redis suffit. Pas d’invalidation complexe : un lien ne change presque jamais, une suppression efface la clé.
- **Cache négatif** court pour les codes inexistants, sinon un robot qui teste des codes au hasard tape directement la base.
- **<span class="term" data-term="read-replica">Réplicas en lecture</span>** pour les défauts de cache (le code demandé n'est pas dans le cache). Un piège : un réplica reçoit les nouveautés avec un petit retard. Si le créateur ouvre son lien juste après l'avoir créé et que la lecture tombe sur un réplica pas encore à jour, il obtient un `404`. Donc ce cas lit le primaire (ou le cache, rempli dès l'écriture).
- **Clics hors du chemin critique** : la redirection publie un événement dans une file, un consommateur agrège les compteurs. Si la file est lente, la redirection ne l’est pas.
- **<span class="term" data-term="sharding">Partitionnement</span>** par hachage du code seulement si une base ne suffit plus en écriture ou en taille, ce que les estimations ne montrent pas.

```mermaid
flowchart LR
    U["Navigateur"] --> LB["Répartiteur de charge"]
    LB --> API["link-service (sans état, N instances)"]
    API -- "GET code" --> C["Redis (cache-aside)"]
    API -- "défaut de cache" --> R["PostgreSQL réplica"]
    API -- "création" --> P["PostgreSQL primaire"]
    P -. "réplication" .-> R
    API -- "événement clic" --> Q["File de messages"]
    Q --> W["click-aggregator"]
    W --> S["Base de statistiques"]
```

#### Ce qu’un Software Architect doit ajouter

- Les abus : un raccourcisseur sert aussi à masquer du hameçonnage. Vérifier les URL soumises contre une liste de domaines malveillants, limiter le débit de création par compte.
- Ce que je ne ferais pas : des microservices séparés pour la création et la redirection dès le départ, une base NoSQL choisie « pour l’échelle » alors que 3 To et 40 écritures par seconde tiennent dans PostgreSQL.
- Ce qui casse en premier si le trafic est multiplié par dix : le cache (taille, nombre de connexions), puis la file des clics. La base primaire, elle, ne voit que les écritures.

#### Réponse orale possible

> « Je commence par les exigences : la redirection est le chemin critique, elle doit être rapide et disponible, les statistiques peuvent être en retard. À 100 millions de liens par mois, ça fait 40 écritures et 4 000 lectures par seconde : un système de lecture. Je génère des codes aléatoires de 7 caractères en Base62 avec une contrainte d’unicité, parce qu’ils sont non devinables et que les collisions restent rares. Je réponds en 302 pour compter les clics, je mets un cache devant la base et j’envoie les clics dans une file pour ne pas ralentir la redirection. Je ne partitionne pas la base tant que les chiffres ne le demandent pas. »

<div class="exec-run" data-exercise="software-architect/01-url-shortener"></div>

---

## Exercice 2. Rédiger un ADR : quelle base pour un catalogue produits ?

### En clair

**La situation.** Deux équipes se disputent sur la base qui doit stocker le catalogue produits : PostgreSQL, déjà exploité dans l'entreprise, ou une base « orientée documents », plus souple. Je dois trancher par écrit, dans un document court qui dit la décision, ce qu'elle coûte et quand la revoir. Puis je montre la table qui en découle.

**Les mots à connaître.**

- **ADR** (*Architecture Decision Record*) : une page courte qui garde une décision d'architecture : le contexte, le choix, les options écartées, les conséquences.
- **Base orientée documents** : une base qui range chaque produit comme un document JSON complet, sans colonnes fixées à l'avance (MongoDB par exemple).
- **JSONB** : un type de colonne PostgreSQL qui stocke du JSON dans une table classique et sait chercher dedans, par exemple « les produits dont `color` vaut `red` ».
- **Grille de critères** : un tableau qui note chaque option sur des critères pondérés, choisis avant de noter.
- **JSON Schema** : un fichier qui décrit la forme attendue d'un JSON (champs obligatoires, valeurs permises), pour refuser un produit mal rempli.
- **Transaction** : un groupe de modifications qui réussissent toutes ou échouent toutes, comme changer le produit, son prix et son stock d'un coup.

!!! noob "As noob"
    C'est choisir un rangement pour une boutique. Une étagère à cases étiquetées (les colonnes) pour ce que tous les produits ont en commun, plus une boîte libre par produit (le JSONB) pour ce qui varie, plutôt qu'un deuxième meuble que personne ne sait entretenir. L'ADR est le mot collé sur le meuble : pourquoi ce rangement, et à partir de quand il faudra en changer. **Une décision écrite avec son prix et sa condition de révision, pas une préférence.**

**Ce que le recruteur regarde.** Que les critères et leurs poids soient posés avant de noter, que le coût d'exploitation compte, et que l'ADR dise ce que je sacrifie et quand je rouvre la décision.

### Énoncé

`catalog-service` doit stocker 200 000 produits (exemple), répartis en 30 catégories. Chaque catégorie a ses propres attributs : un livre a un ISBN et un nombre de pages, un vêtement une taille et une couleur, un téléviseur une diagonale et une classe énergétique. Deux équipes s’opposent : l’une veut PostgreSQL, que l’entreprise exploite déjà pour les commandes, l’autre veut une base orientée documents « parce que le schéma est variable ». Je dois rédiger l’<span class="term" data-term="adr">ADR</span> qui tranche.

**Ce qu'on me demande**, en 30 minutes : la grille de critères qui compare les options, l'ADR rempli en Markdown (contexte, décision, options écartées, conséquences), puis la table SQL ou le modèle de document qui en découle.

**À relire** : [ADR](../../knowledge/architecture.md#adr), [Choisir le type de base](../../knowledge/architecture.md#choisir-le-type-de-base), [Concevoir avant de coder](../../knowledge/livraison.md#concevoir-avant-de-coder), [Remplacer un ADR dépassé](../../knowledge/architecture.md#remplacer-un-adr-depasse)

### Corrigé attendu

#### 1. Questions à poser avant d’écrire

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Qui lit le catalogue et comment ? Pages produit (lecture par identifiant), listes filtrées par attributs, recherche plein texte. (Surtout les pages produit, par identifiant. Les listes filtrées et la recherche plein texte passent par le moteur de recherche ; l'administration filtre parfois par attribut.)
- La recherche à facettes (« taille M, couleur rouge, moins de 50 euros ») est-elle déjà confiée à un moteur de recherche ? Si oui, la base n’a pas à la servir. (Oui : le moteur de recherche existant, alimenté par des événements, sert déjà les facettes.)
- Faut-il des mises à jour transactionnelles avec d’autres données (prix, stock) ? (Oui : certains écrans d'administration modifient le produit, son prix et son stock d'un coup, et le prix et le stock sont déjà dans PostgreSQL.)
- Qui exploite la base la nuit ? Une nouvelle technologie, c’est une nouvelle astreinte. (L'équipe plateforme, qui exploite déjà PostgreSQL avec sauvegardes, astreinte et supervision. Personne n'a encore exploité de base orientée documents en production.)

#### 2. Les options

- **A. PostgreSQL** : colonnes typées pour les champs communs (nom, prix, catégorie), une colonne <span class="term" data-term="jsonb">JSONB</span> pour les attributs propres à la catégorie.
- **B. Une <span class="term" data-term="document-store">base orientée documents</span>** (par exemple MongoDB) : un document par produit, validé par un schéma JSON.
- **C. Modèle entité-attribut-valeur** dans PostgreSQL (une ligne par attribut et par produit). Je l’écarte d’emblée devant le recruteur : requêtes illisibles, aucun typage, jointures en cascade.

#### 3. La grille de critères

Les <span class="term" data-term="decision-criteria">critères de décision</span> et leurs poids sont posés avec les deux équipes **avant** de noter les options. Notes de 1 à 5, chiffres d’exemple.

| Critère | Poids | A. PostgreSQL + JSONB | B. Base documents |
|---|---|---|---|
| Attributs variables par catégorie | 3 | 4 (JSONB, validation par contrainte ou applicative) | 5 (natif, schéma JSON optionnel) |
| Requêtes sur les attributs | 2 | 4 (index GIN, opérateur `@>`) | 4 (index sur champs) |
| Transactions avec prix et stock | 2 | 5 (même base, une transaction) | 3 (transactions multi-documents depuis MongoDB 4.0, 2018) |
| Compétences et exploitation existantes | 3 | 5 (sauvegardes, astreinte, supervision déjà en place) | 2 (nouvelle technologie à exploiter) |
| Mise à l’échelle au-delà d’un serveur | 1 | 3 (réplicas en lecture, partitionnement plus coûteux) | 4 (partitionnement intégré) |
| **Total pondéré** | | **48** | **39** |

Le total n’est pas la décision : il rend la discussion explicite. Si l’équipe opposée conteste un poids, on discute le poids, pas la conclusion.

#### 4. L’ADR rempli

Format de Michael Nygard, « Documenting Architecture Decisions » (2011) : contexte, décision, conséquences.

``` { .markdown .ex-illus title="Illustration · ADR-012" }
# ADR-012 : Stocker le catalogue produits dans PostgreSQL avec une colonne JSONB

Statut : Accepté (2026-11-02, exemple)
Décideurs : ada (architecte), team-catalog, team-orders

## Contexte
- 200 000 produits, 30 catégories, attributs propres à chaque catégorie (exemples).
- La recherche à facettes est servie par le moteur de recherche existant, alimenté par événements.
- Le prix et le stock sont mis à jour avec le produit dans certains écrans d’administration.
- L’équipe plateforme exploite déjà PostgreSQL (sauvegardes, astreinte, supervision).

## Décision
Nous stockons les produits dans PostgreSQL : colonnes typées pour les champs communs,
une colonne `attributes JSONB` pour les attributs de catégorie, un index GIN sur cette colonne.
Le schéma de chaque catégorie est un JSON Schema versionné dans le dépôt et vérifié par l’application.

## Options écartées
- Base orientée documents : bien adaptée au schéma variable, mais une technologie de plus à exploiter,
  sans besoin de volume qui la justifie aujourd’hui.
- Entité-attribut-valeur : requêtes complexes, pas de typage.

## Conséquences
- Positives : une seule technologie de base, transactions avec prix et stock, outillage connu.
- Négatives : la validation des attributs est à notre charge ; les requêtes JSONB sont moins lisibles
  que des colonnes ; les attributs filtrés très souvent devront être promus en colonnes.
- À revoir si : le catalogue dépasse 50 millions de produits, ou si plus de la moitié des requêtes
  ne passent plus par le moteur de recherche.
```

#### 5. Ce que la décision donne en SQL

``` { .sql .ex-illus title="Illustration · le catalogue en SQL · catalog.sql" }
--8<-- "software-architect/02-product-catalog/fr/catalog.sql"
```

``` { .sql .ex-illus title="Illustration · les t-shirts rouges en M · red_m_tshirts.sql" }
--8<-- "software-architect/02-product-catalog/fr/red_m_tshirts.sql"
```

L’<span class="term" data-term="gin-index">index GIN</span> est un index fait pour chercher à l’intérieur d’un JSON. Avec l’option `jsonb_path_ops`, il sert l’opérateur de contenance `@>`, qui répond à « ce JSON contient-il ces paires clé-valeur ? ». Il est plus compact que l’option par défaut, mais ne sert qu’à cet opérateur (documentation PostgreSQL, à vérifier pour la version utilisée). JSONB existe depuis PostgreSQL 9.4 (2014).

Le <span class="term" data-term="json-schema">JSON Schema</span> cité dans l’ADR : un document JSON qui décrit la forme attendue d’un autre document JSON (champs obligatoires, types, valeurs permises), ici dans sa version 2020-12. Celui de la catégorie `tshirt`, vérifié par l’application avant l’`INSERT` :

``` { .json .ex-ref title="Référence · JSON Schema de la catégorie tshirt · tshirt.schema.json" }
--8<-- "software-architect/02-product-catalog/fr/tshirt.schema.json"
```

Les attributs `{"color": "red", "size": "XXL"}` sont refusés avant d’atteindre la base, avec le message `'XXL' is not one of ['S', 'M', 'L', 'XL']` (bibliothèque Python `jsonschema`). Un champ inconnu, comme `{"colour": "red", ...}`, est refusé aussi grâce à `additionalProperties: false` : c’est ce qui évite qu’une faute de frappe crée un nouvel attribut en silence.

#### Ce qu’un Software Architect doit ajouter

- La clause « à revoir si » : une décision sans condition de révision devient un dogme. Les seuils doivent être mesurables.
- Le coût d’exploitation est un critère à part entière : il pèse souvent plus que la souplesse du modèle.
- Le risque de <span class="term" data-term="vendor-lock-in">dépendance au fournisseur</span> : JSONB et les opérateurs `@>` sont propres à PostgreSQL. C’est accepté, et écrit.
- Ce que je ne ferais pas : choisir une base pour un futur volume hypothétique, ou laisser chaque équipe choisir sa base sans ADR.

#### Réponse orale possible

> « Je pose d’abord les critères et leurs poids avec les deux équipes, avant de noter les options, pour que le débat porte sur ce qui compte. Le schéma variable est réel, mais JSONB le couvre, et la recherche à facettes est déjà dans le moteur de recherche. Ce qui fait pencher vers PostgreSQL, c’est l’exploitation existante et les transactions avec le prix et le stock. J’écris l’ADR avec les options écartées, les conséquences négatives assumées et des seuils de révision mesurables : au-delà, on rouvre la décision. »

<div class="exec-run" data-exercise="software-architect/02-product-catalog"></div>

---

## Exercice 3. Dessiner les vues C4 d’une plateforme de réservation

### En clair

**La situation.** Une plateforme permet de réserver un créneau chez un coiffeur ou un coach, de payer en ligne et de recevoir une confirmation. Je la dessine au tableau à deux niveaux de zoom : une vue d'ensemble pour la direction, les briques techniques pour les équipes. Puis j'explique comment deux clients ne peuvent jamais obtenir le même créneau.

**Les mots à connaître.**

- **Modèle C4** : une façon de dessiner un logiciel en quatre niveaux de zoom, du plus large (le contexte) au plus fin (le code), comme une carte du pays puis le plan d'une ville.
- **Vue de contexte** : le système dessiné comme une seule boîte, entouré de ses utilisateurs et des systèmes externes dont il dépend.
- **Conteneur** (au sens C4) : toute chose qui tourne ou stocke des données à part : une application web, une API, une base. Rien à voir avec Docker.
- **Webhook** : un appel HTTP qu'un service externe m'envoie quand un événement arrive, par exemple « le paiement 42 a réussi ».
- **Courtier de messages** : une boîte aux lettres entre services. Un service y dépose un message, un autre le traite plus tard.
- **Contrainte d'exclusion** : une règle PostgreSQL qui refuse deux réservations dont les horaires se chevauchent chez le même prestataire.

!!! noob "As noob"
    La vue de contexte est la carte du pays, la vue de conteneurs le plan de la ville : chaque public reçoit la bonne échelle, et une carte sans légende ni nom de rues ne sert à rien. Pour les créneaux, c'est le carnet de rendez-vous unique de l'accueil : deux clients peuvent appeler en même temps, mais un seul carnet tranche, et c'est la base. **Une vue par public, des flèches qui disent quoi et comment, et la base comme seul arbitre des créneaux.**

**Ce que le recruteur regarde.** Des schémas lisibles (chaque boîte a un rôle, chaque flèche un verbe et un protocole), les dépendances externes repérées comme des risques, et une vraie garantie contre la double réservation.

### Énoncé

`booking-platform` permet à des clients de réserver des créneaux chez des prestataires (coiffeurs, coachs, salles). Le client paie en ligne, reçoit une confirmation par e-mail ou SMS, et le prestataire voit ses réservations dans un agenda qu’il peut synchroniser avec un calendrier externe. **Ce qu'on me demande**, en 30 minutes, au tableau : les vues de contexte et de conteneurs (en Mermaid ou à main levée), une phrase sur le public de chacune, puis la façon dont j'empêche deux clients de réserver le même créneau.

**À relire** : [Modèle C4](../../knowledge/architecture.md#modele-c4), [Webhook](../../knowledge/api-rest-async.md#webhook), [Écritures concurrentes](../../knowledge/sql.md#ecritures-concurrentes), [Contrainte d'exclusion : pas de créneaux qui se chevauchent](../../knowledge/sql.md#contrainte-dexclusion-pas-de-creneaux-qui-se-chevauchent)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Qui utilise la plateforme, et par quels canaux ? » (Les clients, sur le site web et sur une application mobile iOS et Android ; les prestataires, sur le site web ; une équipe support, qui traite les litiges et les remboursements.)
- « Comment les utilisateurs se connectent-ils ? » (Par un fournisseur d'identité externe, en OpenID Connect.)
- « Qui encaisse le paiement ? » (Une plateforme de paiement externe. Elle confirme le résultat quelques secondes plus tard, par un appel HTTP vers nous.)
- « Avec quelles technologies l'équipe travaille-t-elle ? » (Python côté serveur, TypeScript côté web, PostgreSQL et Redis ; un courtier de messages est déjà exploité.)
- « Deux clients peuvent-ils obtenir le même créneau ? » (Jamais : c'est la première chose que je dois garantir.)

### Corrigé attendu

#### 1. Le modèle C4 en deux phrases

Le <span class="term" data-term="c4-model">modèle C4</span> de Simon Brown (site c4model.com, popularisé au début des années 2010, date exacte à vérifier) décrit un logiciel en quatre niveaux de zoom : **contexte** (le système et son entourage), **conteneurs** (les applications et bases déployables), **composants** (les blocs à l’intérieur d’un conteneur), **code**. « Conteneur » ne veut pas dire conteneur Docker : c’est toute chose qui s’exécute ou stocke des données séparément (application web, API, base, file).

| Vue | Question à laquelle elle répond | Public | Durée de vie |
|---|---|---|---|
| Contexte | Qui utilise le système, de quoi dépend-il ? | Tout le monde, y compris le métier | Années |
| Conteneurs | Quelles briques techniques, comment communiquent-elles ? | Équipes techniques, sécurité, exploitation | Mois |
| Composants | Comment un conteneur est-il découpé ? | L’équipe du conteneur | Semaines (souvent généré ou omis) |
| Code | Classes et fonctions | Personne en entretien | Généré par l’outil, jamais dessiné à la main |

En entretien, les deux premières suffisent presque toujours.

#### 2. Vue de contexte

```mermaid
flowchart TB
    client["Client<br/>[Personne]<br/>Cherche et réserve un créneau"]
    provider["Prestataire<br/>[Personne]<br/>Gère ses créneaux et réservations"]
    support["Support<br/>[Personne]<br/>Traite les litiges et remboursements"]
    platform["booking-platform<br/>[Système logiciel]<br/>Réservation et paiement de créneaux"]
    psp["Plateforme de paiement<br/>[Système externe]"]
    notif["Fournisseur e-mail et SMS<br/>[Système externe]"]
    cal["Calendrier externe<br/>[Système externe]"]
    idp["Fournisseur d'identité<br/>[Système externe]"]

    client -- "Réserve, paie [HTTPS]" --> platform
    provider -- "Publie ses disponibilités [HTTPS]" --> platform
    support -- "Annule, rembourse [HTTPS]" --> platform
    platform -- "Débite, rembourse [HTTPS, API]" --> psp
    platform -- "Envoie les confirmations [HTTPS, API]" --> notif
    platform -- "Synchronise les agendas [CalDAV ou API]" --> cal
    platform -- "Délègue l'authentification [OpenID Connect]" --> idp
```

Cette vue tient sur une diapositive pour un comité de direction. Elle montre la <span class="term" data-term="system-boundary">frontière</span> du système et ses dépendances externes, donc les premiers risques : si la plateforme de paiement tombe, personne ne réserve. La synchronisation d’agenda passe par <span class="term" data-term="caldav">CalDAV</span>, le protocole standard d’échange d’agendas, ou par l’API du calendrier.

#### 3. Vue de conteneurs

```mermaid
flowchart TB
    client["Client"]
    provider["Prestataire"]
    subgraph platform["booking-platform"]
        web["Application web<br/>[SPA, TypeScript]<br/>Recherche et réservation"]
        mobile["Application mobile<br/>[iOS et Android]"]
        api["booking-api<br/>[Python, conteneur]<br/>Créneaux, réservations, paiements"]
        db[("Base réservations<br/>[PostgreSQL]<br/>Créneaux, réservations")]
        cache[("Cache<br/>[Redis]<br/>Disponibilités, verrous courts")]
        broker["Courtier de messages<br/>[Kafka ou équivalent]<br/>Événements métier"]
        notifier["notification-worker<br/>[Python]<br/>Envoie e-mails et SMS"]
        sync["calendar-sync-worker<br/>[Python]<br/>Synchronise les agendas"]
    end
    psp["Plateforme de paiement"]
    notif["Fournisseur e-mail et SMS"]
    cal["Calendrier externe"]

    client -- "HTTPS" --> web
    client -- "HTTPS" --> mobile
    provider -- "HTTPS" --> web
    web -- "Appelle [JSON, HTTPS]" --> api
    mobile -- "Appelle [JSON, HTTPS]" --> api
    api -- "Lit, écrit [SQL]" --> db
    api -- "Lit, écrit [RESP]" --> cache
    api -- "Publie BookingConfirmed [Kafka]" --> broker
    api -- "Crée un paiement [HTTPS]" --> psp
    psp -- "Notifie le résultat [webhook HTTPS]" --> api
    broker -- "Consomme" --> notifier
    broker -- "Consomme" --> sync
    notifier -- "HTTPS" --> notif
    sync -- "CalDAV ou API" --> cal
```

Lecture à faire au recruteur : une seule API qui porte la logique métier, une base qui est la source de vérité des créneaux, et des tâches lentes ou peu fiables (e-mails, synchronisation d’agenda) sorties du chemin de réservation par un <span class="term" data-term="message-broker">courtier de messages</span>. Si le fournisseur de SMS est lent, la réservation ne l’est pas.

La flèche « <span class="term" data-term="webhook">webhook</span> » de la plateforme de paiement : un webhook est un appel HTTP que le prestataire fait vers nous quand un événement se produit, au lieu que nous l’interrogions en boucle. Le paiement devient donc asynchrone :

```mermaid
sequenceDiagram
    participant C as Client
    participant A as booking-api
    participant P as Plateforme de paiement
    C->>A: POST /bookings/42/payment
    A->>P: Crée un paiement (clé d’idempotence)
    P-->>A: 201, payment_id, statut pending
    A-->>C: 202 Accepted, réservation en attente de paiement
    Note over P: Le client valide son paiement, quelques secondes plus tard
    P->>A: POST /webhooks/psp (payment_id, status succeeded, signature)
    A-->>P: 200, après vérification de la signature et enregistrement
    A->>A: Réservation confirmée, publie BookingConfirmed
```

Pièges à citer : vérifier la signature (sinon n’importe qui confirme un paiement), traiter le webhook de façon idempotente (le prestataire le renvoie tant qu’il n’a pas reçu de 200), et ne pas dépendre du webhook seul : une tâche interroge le prestataire pour les paiements restés `pending` trop longtemps.

#### 4. La décision clé que la vue fait apparaître : pas de double réservation

Deux clients qui cliquent en même temps sur le même créneau, c'est le scénario qui compte. La version naïve vérifie puis insère, à éviter : deux instances de l'API passent la vérification au même instant, puis insèrent toutes les deux, donc deux clients obtiennent le même créneau.

``` { .python .ex-bad title="À éviter" }
# À éviter : vérifier puis insérer, en deux requêtes séparées
def book(db, provider_id: int, during) -> None:
    if not db.has_overlap(provider_id, during):
        db.insert_booking(provider_id, during)
```

La version qui tient : la base l'empêche, pas le cache ni le code applicatif.

``` { .sql .ex-good title="Recommandé · bookings.sql" }
--8<-- "software-architect/03-booking-overlap/fr/bookings.sql"
```

La <span class="term" data-term="exclusion-constraint">contrainte d’exclusion</span> refuse deux réservations actives qui se chevauchent pour le même prestataire, même si deux instances de l’API écrivent en même temps.

#### 5. Règles de notation à respecter

- Chaque boîte a un nom, un type entre crochets, une technologie et une phrase de rôle.
- Chaque flèche a un verbe et un protocole. Une flèche sans libellé ne dit rien.
- Une légende et un titre par vue, la date ou la version du schéma.
- Les diagrammes vivent dans le dépôt, sous forme de texte (Mermaid, <span class="term" data-term="structurizr-dsl">Structurizr DSL</span>), et sont relus comme du code.

#### Ce qu’un Software Architect doit ajouter

- Une vue de déploiement (régions, zones, réseaux) quand la question porte sur la disponibilité, et une vue dynamique (diagramme de séquence) pour le parcours « réserver et payer ».
- Les <span class="term" data-term="spof">points de défaillance unique</span> visibles sur la vue de conteneurs : la base, la plateforme de paiement. Pour chacun, ce qui se passe s’il tombe.
- Ce que je ne ferais pas : découper `booking-api` en cinq services sur le schéma pour faire « moderne », ou dessiner la vue de code à la main.

#### Réponse orale possible

> « Je dessine d’abord la vue de contexte : trois types d’utilisateurs, quatre systèmes externes. Elle sert au métier et montre tout de suite nos dépendances critiques, comme le paiement. Puis la vue de conteneurs : une API, une base PostgreSQL source de vérité, un cache, et deux workers derrière un courtier de messages pour sortir les e-mails et la synchronisation d’agenda du chemin de réservation. Chaque flèche a un verbe et un protocole. La double réservation est empêchée par une contrainte d’exclusion dans la base, pas par le cache. Je ne descends au niveau composants que si on me le demande. »

<div class="exec-run" data-exercise="software-architect/03-booking-overlap"></div>

---

## Exercice 4. Découper un monolithe e-commerce en bounded contexts

### En clair

**La situation.** Une boutique en ligne est une seule grosse application, avec une seule base de 20 tables. Quatre équipes y travaillent, et le changement de l'une bloque ou casse le travail des autres. Je propose comment la découper en parties autonomes, je montre qui dépend de qui, et je dis quelle partie sortir en premier.

**Les mots à connaître.**

- **Monolithe** : une application unique, déployée d'un seul bloc. Un petit changement oblige à tout redéployer.
- **Bounded context** : une partie du métier où chaque mot a un seul sens. « Produit » ne veut pas dire la même chose au catalogue (photos, description) et à l'expédition (poids, dimensions).
- **Event Storming** : un atelier où le métier et la technique collent au mur, sur des post-it, les événements du métier dans l'ordre du temps (« commande passée », « colis expédié »).
- **Carte de contextes** : le schéma qui montre quel contexte dépend de quel autre, et comment ils se parlent.
- **Couche anticorruption** : un traducteur entre mon modèle et celui d'un système externe, pour que ses mots n'envahissent pas mon code.
- **Figuier étrangleur** : remplacer l'ancien système morceau par morceau, le nouveau prenant la main petit à petit, au lieu de tout réécrire d'un coup.

!!! noob "As noob"
    C'est une grande cuisine où quatre brigades partagent le même plan de travail et le même frigo : chacune gêne les autres. Je ne construis pas quatre restaurants d'un coup. Je trace d'abord des zones au sol, je vérifie que chacun les respecte, puis je déménage la brigade la plus facile à isoler. **Des frontières qui suivent le métier et les équipes, vérifiées dans le code avant de devenir des services séparés.**

**Ce que le recruteur regarde.** Que le découpage réponde à un problème nommé, que les frontières viennent du métier et pas des tables, et que l'ordre d'extraction soit justifié par le risque et le couplage.

### Énoncé

`shop-monolith` est une application unique avec une base partagée de 20 tables : `customers`, `addresses`, `products`, `categories`, `product_images`, `prices`, `promotions`, `stock_levels`, `warehouses`, `carts`, `cart_items`, `orders`, `order_lines`, `payments`, `refunds`, `invoices`, `shipments`, `carriers`, `reviews`, `newsletter_subscriptions`. Quatre équipes y travaillent et se bloquent à chaque livraison. Je dois proposer, en 45 minutes au tableau, un découpage, une carte des relations et l’ordre d’extraction.

**À relire** : [Découper le système](../../knowledge/architecture.md#decouper-le-systeme), [Event storming](../../knowledge/architecture.md#event-storming), [Carte de contextes](../../knowledge/architecture.md#carte-de-contextes), [Monolithe modulaire](../../knowledge/architecture.md#monolithe-modulaire), [Figuier étrangleur](../../knowledge/architecture.md#figuier-etrangleur)

### Corrigé attendu

#### 1. Questions à poser

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Quel problème veut-on résoudre : livraisons bloquées, charge inégale, fiabilité ? Le découpage ne se justifie que par un problème nommé. (Les livraisons bloquées : un seul déploiement par semaine pour les quatre équipes, et le changement d'une équipe casse régulièrement le code d'une autre.)
- Quelles parties changent le plus souvent ? L’historique Git le dit. (L'expédition, qui ajoute un transporteur presque chaque mois, et dont les appels aux API des transporteurs sont lents. La commande et le catalogue changent moins.)
- Quelles équipes existent, et pour quelles parties du métier ? D’après la <span class="term" data-term="conway-law">loi de Conway</span>, les frontières techniques suivront les frontières d’équipes. (Quatre équipes : catalogue et tarification, panier et commande, paiement et facturation, logistique pour le stock et l'expédition.)

#### 2. Résultat d’un atelier d’Event Storming

L’<span class="term" data-term="event-storming">Event Storming</span> (Alberto Brandolini, présenté à partir de 2013) réunit métier et technique devant un mur : on colle les <span class="term" data-term="domain-event">événements métier</span> dans l’ordre du temps, puis les commandes qui les déclenchent, puis on cherche où le vocabulaire change. Résultat condensé de l’atelier (exemple) :

| Commande | Événement métier | Données principales | Contexte candidat |
|---|---|---|---|
| Publier un produit | `ProductPublished` | `products`, `categories`, `product_images` | Catalogue |
| Changer un prix | `PriceChanged` | `prices`, `promotions` | Tarification |
| Recevoir du stock | `StockReceived` | `stock_levels`, `warehouses` | Stock |
| Ajouter au panier | `ItemAddedToCart` | `carts`, `cart_items` | Panier |
| Passer commande | `OrderPlaced` | `orders`, `order_lines` | Commande |
| Payer | `PaymentCaptured` | `payments`, `refunds` | Paiement |
| Facturer | `InvoiceIssued` | `invoices` | Facturation |
| Expédier | `ShipmentDispatched` | `shipments`, `carriers` | Expédition |
| Laisser un avis | `ReviewPosted` | `reviews` | Avis |
| S’inscrire | `CustomerRegistered` | `customers`, `addresses`, `newsletter_subscriptions` | Client |

Le signal le plus utile : le mot « produit » n’a pas le même sens partout. Pour le Catalogue, c’est une description et des images ; pour la Tarification, un prix et des règles ; pour le Stock, une référence et une quantité par entrepôt ; pour l’Expédition, un poids et des dimensions. Chaque sens distinct est un <span class="term" data-term="bounded-context">bounded context</span> candidat, avec son <span class="term" data-term="ubiquitous-language">langage omniprésent</span> (Eric Evans, « Domain-Driven Design », 2003). Erreur à éviter : un seul modèle `Product` partagé par tous.

#### 3. La carte de contextes

La <span class="term" data-term="context-map">carte de contextes</span> montre qui dépend de qui (U pour amont, D pour aval) et le type de relation, avec le vocabulaire d’Evans (2003).

```mermaid
flowchart LR
    CAT["Catalogue"]
    PRI["Tarification"]
    STK["Stock"]
    CART["Panier"]
    ORD["Commande"]
    PAY["Paiement"]
    INV["Facturation"]
    SHP["Expédition"]
    CAR["Transporteurs (externe)"]
    PSP["Prestataire de paiement (externe)"]

    CAT -- "U/D, événements publiés" --> CART
    PRI -- "U/D, client-fournisseur" --> CART
    CART -- "U/D, OrderPlaced" --> ORD
    ORD -- "U/D, événements publiés" --> PAY
    ORD -- "U/D, événements publiés" --> STK
    PAY -- "U/D, PaymentCaptured" --> INV
    PAY -- "U/D, PaymentCaptured" --> SHP
    CAR -- "U/D, conformiste derrière une couche anticorruption" --> SHP
    PSP -- "U/D, couche anticorruption" --> PAY
```

Relations à nommer :

- **client-fournisseur** : l’aval exprime ses besoins, l’amont planifie pour y répondre.
- **conformiste** : l’aval subit le modèle de l’amont tel quel.
- **<span class="term" data-term="anti-corruption-layer">couche anticorruption</span>** : une traduction protège notre modèle d’un modèle externe.
- **langage publié** : des événements au format versionné.

Je n’utiliserais pas de **noyau partagé** (un modèle commun à deux contextes) : c’est la base partagée sous un autre nom.

#### 4. Quoi extraire en premier, et pourquoi

| Critère | Expédition | Commande | Catalogue |
|---|---|---|---|
| Tables et <span class="term" data-term="foreign-key">clés étrangères</span> traversant la frontière | Peu (`shipments` lit l’adresse et les lignes) | Beaucoup (tout le monde lit `orders`) | Beaucoup (tout le monde lit `products`) |
| Couplage d’exécution | Asynchrone par nature (après paiement) | Synchrone au cœur du parcours | Lecture partout |
| Fréquence de changement | Élevée (nouveaux transporteurs) | Moyenne | Moyenne |
| Raison propre d’être séparé | Appels lents aux transporteurs, à isoler | Aucune immédiate | Charge de lecture, servie par un cache |
| Risque en cas d’erreur | Faible (retard d’expédition) | Élevé (perte de commandes) | Moyen |

Je commencerais par l’Expédition : peu de dépendances entrantes, un déclencheur naturel par événement (`PaymentCaptured`), une raison concrète de l’isoler, et un risque faible pour apprendre le chemin d’extraction. C’est le conseil de Sam Newman, « Monolith to Microservices » (2019) : commencer par un contexte facile et peu risqué, puis viser ceux qui rapportent le plus. La Commande, au centre de tout, passe en dernier, voire reste dans le monolithe.

#### 5. Le chemin d’extraction

1. **D’abord un <span class="term" data-term="modular-monolith">monolithe modulaire</span>** : chaque contexte devient un module, avec une règle qui interdit de lire les tables d’un autre module. Les violations se mesurent dans la CI (règles d’architecture) avant tout déploiement séparé.
2. **Remplacer les jointures par des appels ou des événements** : `shipments` ne joint plus `orders`, il reçoit les lignes et l’adresse dans l’événement `PaymentCaptured`.
3. **Étrangler progressivement** selon le <span class="term" data-term="strangler-fig">figuier étrangleur</span> (Martin Fowler, article « StranglerFigApplication », 2004) : le nouveau `shipping-service` reçoit d’abord les événements en parallèle, ses résultats sont comparés à ceux du monolithe, puis il prend la main transporteur par transporteur.
4. **Séparer les données** en dernier : copie initiale, synchronisation par <span class="term" data-term="cdc">CDC</span> pendant la transition, bascule, puis suppression des tables dans le monolithe.

#### Ce qu’un Software Architect doit ajouter

- Le piège du <span class="term" data-term="distributed-monolith">monolithe distribué</span> : extraire des services qui partagent encore la base ou s’appellent en chaîne donne tous les coûts du distribué sans aucun bénéfice.
- Une équipe propriétaire par contexte extrait, avec ses propres déploiements et astreintes. Sans propriétaire, pas d’extraction.
- Ce que je ne ferais pas : extraire les dix contextes. Avis, Client et Facturation peuvent très bien rester des modules du monolithe si rien ne les pousse dehors.

#### Réponse orale possible

> « Je demande d’abord quel problème on veut régler, parce qu’un découpage sans problème nommé ne fait qu’ajouter du réseau. Un atelier d’Event Storming fait apparaître les contextes : le mot produit n’a pas le même sens au catalogue, au stock et à l’expédition, c’est là que passent les frontières. Je dessine la carte de contextes avec des couches anticorruption vers les systèmes externes. J’extrairais l’Expédition en premier : peu de dépendances, un déclenchement par événement, un risque faible. Avant tout, je passerais par un monolithe modulaire pour vérifier les frontières dans le code, et je laisserais la Commande au centre tant qu’elle n’a pas de raison de partir. »

---

## Exercice 5. Saga de commande : paiement, stock, livraison et compensations

### En clair

**La situation.** Une commande passe par trois services : l'un réserve le stock, l'autre débite le client, le dernier crée le colis. Chacun a sa propre base, donc je ne peux pas tout valider d'un seul coup. J'écris le programme qui enchaîne les étapes, qui annule proprement ce qui a été fait quand une étape échoue, et qui reprend là où il en était après un plantage.

**Les mots à connaître.**

- **Saga** : une suite de petites transactions, une par service, à la place d'une grande transaction impossible entre plusieurs bases.
- **Compensation** : l'action métier qui annule une étape réussie : rembourser un paiement, libérer un stock réservé.
- **Orchestrateur** : le programme central qui dit à chaque service quoi faire, dans quel ordre, et qui retient où en est chaque commande.
- **Clé d'idempotence** : un identifiant joint à chaque demande (`o-42:charge_payment`). Si la même demande revient, le service répond « déjà fait » au lieu de débiter deux fois.
- **Outbox** : une table où j'écris l'événement à publier, dans la même transaction que le changement d'état. Un relais le publie ensuite.
- **Machine à états** : la liste des états possibles d'une commande et des passages autorisés entre eux.

!!! noob "As noob"
    C'est organiser un voyage : je réserve l'hôtel (annulable), puis je paie le vol, puis la voiture de location. Si le paiement du vol est refusé, je n'efface pas le passé : j'annule l'hôtel. Et si la ligne coupe pendant un paiement sans que je sache s'il est passé, je rappelle avec le même numéro de dossier, pour ne pas payer deux fois. **Des étapes que je sais annuler, dans le bon ordre, et que je peux rejouer sans doublon.**

**Ce que le recruteur regarde.** L'ordre des étapes (la plus dure à annuler en dernier), la différence entre un refus et un délai dépassé, l'idempotence de chaque appel, et le cas d'un arrêt au pire moment.

### Énoncé

Une commande traverse trois services : `stock-service` réserve les articles, `payment-service` débite le client, `shipping-service` crée l’expédition. Chaque service a sa propre base : une transaction unique est impossible. **Ce qu'on me demande**, en 45 minutes, en Python :

1. L'ordre des étapes, et ce qui se passe quand l'une d'elles échoue.
2. Le code de l'orchestrateur, qui reprend là où il s'était arrêté après un redémarrage au mauvais moment.
3. Les tests de ces deux cas, sans réseau.
4. La façon dont l'état de la commande et l'événement de fin sont enregistrés sans perdre l'un des deux.

**À relire** : [Saga orchestrée ou chorégraphiée](../../knowledge/architecture.md#saga-orchestree-ou-choregraphiee), [Outbox](../../knowledge/architecture.md#outbox), [Idempotence](../../knowledge/architecture.md#idempotence), [Garanties de livraison](../../knowledge/api-rest-async.md#garanties-de-livraison), [Autorisation et capture du paiement](../../knowledge/architecture.md#autorisation-et-capture-du-paiement)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Les trois services acceptent-ils une clé d'idempotence ? » (Pas encore : je peux demander à leurs équipes de l'ajouter, elles sont d'accord.)
- « Une réservation de stock peut-elle être annulée ? » (Oui, `stock-service` sait libérer une réservation, et une réservation non confirmée expire seule au bout de 15 minutes.)
- « Un paiement peut-il être annulé ? » (Seulement par un remboursement : `payment-service` passe par un prestataire de paiement externe, qui ne participe à aucune transaction distribuée.)
- « Une expédition créée peut-elle être annulée ? » (Non : c'est la dernière étape, le colis part.)
- « Comment publie-t-on les événements ? » (Un courtier de messages existe déjà, et chaque service a sa base PostgreSQL. La fin de la saga doit publier `OrderConfirmed` ou `OrderCancelled`.)

### Corrigé attendu

#### 1. Pourquoi une saga, et laquelle

Sans transaction distribuée, on enchaîne des transactions locales : c’est une <span class="term" data-term="saga-pattern">saga</span> (Hector Garcia-Molina et Kenneth Salem, « Sagas », 1987). Chaque étape réussie a une <span class="term" data-term="compensation">compensation</span> qui l’annule métier : on ne revient pas en arrière, on rembourse et on libère le stock.

| Style | Principe | Avantage | Limite |
|---|---|---|---|
| <span class="term" data-term="saga-orchestration">Orchestrée</span> | Un orchestrateur dit à chaque service quoi faire et garde l’état | Flux lisible en un seul endroit, état visible, facile à tester | Un composant de plus, risque d’y mettre de la logique métier des autres |
| <span class="term" data-term="saga-choreography">Chorégraphiée</span> | Chaque service réagit aux événements des autres | Pas de coordinateur | Flux éparpillé, cycles d’événements, difficile à suivre au-delà de trois étapes |

Avec trois étapes et des compensations, je choisirais l’orchestration : le flux et l’état de chaque commande se lisent à un seul endroit.

#### 2. L’ordre des étapes

Réserver le stock d’abord (facile à annuler, avec expiration automatique de la réservation), puis payer, puis expédier. L’étape la plus difficile à annuler (le paiement) passe le plus tard possible. Les compensations s’exécutent dans l’ordre inverse.

#### 3. L’orchestrateur comme machine à états

Les <span class="term" data-term="state-machine">états possibles</span> et les transitions autorisées sont explicites : une transition interdite lève une erreur au lieu de corrompre la commande.

``` { .python .ex-good title="Recommandé · saga.py" }
--8<-- "software-architect/05-order-saga/fr/saga.py"
```

Deux types d’erreur, deux traitements :

- `StepRejected` (carte refusée, stock épuisé) est une réponse définitive : le service a dit non. Donc on compense.
- Un délai dépassé ne dit pas si l’étape a eu lieu : le débit a peut-être été fait, ou pas. Donc on ne compense pas à l’aveugle : l’exception remonte, l’état sauvegardé reste celui d’avant, et une tâche de reprise relance `run` plus tard avec la même clé.

#### 4. L’étape idempotente, côté participant

Chaque appel porte une <span class="term" data-term="idempotency-key">clé d’idempotence</span> stable (`o-42:charge_payment`). Le participant la stocke avec une contrainte d’unicité et renvoie le résultat déjà enregistré si la clé revient :

``` { .sql .ex-good title="Recommandé · charges.sql" }
--8<-- "software-architect/05-order-saga/fr/charges.sql"
```

Les compensations suivent la même règle, et doivent accepter « rien à annuler » : rembourser un paiement qui n’a jamais eu lieu répond succès sans rien faire.

#### 5. L’outbox : changer l’état et publier sans perdre l’événement

Écrire en base puis publier dans le courtier est une <span class="term" data-term="dual-write">double écriture</span>, à éviter : un arrêt entre les deux perd l'événement.

``` { .python .ex-bad title="À éviter" }
# À éviter : écrire en base, puis publier dans le courtier
def save(db, broker, saga, event) -> None:
    db.update_saga(saga)
    broker.publish(event)
```

Avec le <span class="term" data-term="outbox-pattern">pattern outbox</span>, `store.save` fait les deux dans une seule transaction locale :

``` { .sql .ex-good title="Recommandé · outbox.sql" }
--8<-- "software-architect/05-order-saga/fr/outbox.sql"
```

Un relais lit la table `outbox` et publie chaque événement dans le courtier. S’il s’arrête après avoir publié mais avant de noter l’événement comme envoyé, il le republie au redémarrage. La livraison est donc <span class="term" data-term="at-least-once">au moins une fois</span> : un événement peut arriver deux fois, jamais zéro. Les consommateurs dédoublonnent sur `event_id` : un `event_id` déjà vu est ignoré.

#### 6. Le chemin d’échec en séquence

```mermaid
sequenceDiagram
    participant O as order-saga
    participant S as stock-service
    participant P as payment-service
    participant DB as Base saga + outbox
    O->>S: reserve(o-42, key=o-42:reserve_stock)
    S-->>O: réservé
    O->>DB: state=stock_reserved
    O->>P: charge(o-42, 4990, key=o-42:charge_payment)
    P-->>O: refusé (carte expirée)
    O->>DB: state=compensating
    O->>S: release(o-42, key=o-42:reserve_stock:undo)
    S-->>O: libéré
    O->>DB: state=cancelled + outbox OrderCancelled
```

#### 7. Chronologie d’un arrêt au pire moment

| Instant | Ce qui se passe | État sauvegardé |
|---|---|---|
| t0 | Stock réservé, état sauvegardé | `stock_reserved`, `done=[reserve_stock]` |
| t1 | `charge` envoyé, `payment-service` débite et enregistre la clé | `stock_reserved` |
| t2 | L’orchestrateur s’arrête avant de sauvegarder `paid` | `stock_reserved` |
| t3 | Redémarrage, la tâche de reprise relance `run` | `stock_reserved` |
| t4 | `charge` renvoyé avec la même clé : `payment-service` renvoie le résultat de t1 sans redébiter | `paid` |
| t5 | Expédition créée, `OrderConfirmed` dans l’outbox | `completed` |

Sans clé d’idempotence, t4 débiterait le client deux fois.

#### 8. Les tests

``` { .python .ex-good title="Recommandé · test_saga.py" }
--8<-- "software-architect/05-order-saga/fr/test_saga.py"
```

`build` (dans `fakes.py`) assemble l’orchestrateur avec des faux services qui journalisent chaque appel réussi et ignorent une clé déjà vue, et un faux stockage qui garde les événements de l’outbox.

#### Ce qu’un Software Architect doit ajouter

- La <span class="term" data-term="eventual-consistency">cohérence à terme</span> se voit côté client : la commande passe par « en cours » avant « confirmée ». Le produit doit valider cet affichage.
- Une variante plus sûre pour le paiement : <span class="term" data-term="payment-authorization-capture">autoriser au moment de la commande, capturer à l’expédition</span>. Un échec d’expédition annule l’autorisation au lieu de rembourser.
- Une saga bloquée (compensation qui échoue encore et encore) doit alerter et finir dans une file de traitement manuel, avec un tableau de bord des sagas par état et par âge.
- Ce que je ne ferais pas : un <span class="term" data-term="two-phase-commit">commit à deux phases</span> entre trois services et un prestataire de paiement externe, qui ne le supporte de toute façon pas.

#### Réponse orale possible

> « Pas de transaction distribuée possible, donc une saga orchestrée : un orchestrateur, une machine à états explicite, l’étape la plus dure à annuler en dernier. Une réponse métier négative déclenche les compensations dans l’ordre inverse ; un délai dépassé ne prouve rien, donc on réessaie plus tard avec la même clé d’idempotence, et chaque participant ignore une clé déjà vue. L’état et l’événement de fin sont écrits dans la même transaction grâce à l’outbox, et les consommateurs dédoublonnent. Le scénario que je teste en priorité : un arrêt entre l’appel au paiement et la sauvegarde de l’état. »

<div class="exec-run" data-exercise="software-architect/05-order-saga"></div>

**Voir aussi** : [Entretien Staff Engineer : les exercices](../staff-engineer/exercices.md), pour l'idempotence d'une API de création et la double soumission.

---

## Exercice 6. Client résilient : timeout, retry avec backoff et jitter, circuit breaker

### En clair

**La situation.** Hier, le service des prix a ralenti pendant dix minutes. Le service des commandes l'attendait sans limite, il s'est bloqué à son tour, puis tout le site est tombé. J'écris le client HTTP qui empêche la lenteur d'un service de faire tomber les autres, avec ses tests.

**Les mots à connaître.**

- **Délai d'attente** (*timeout*) : le temps maximal que j'accepte d'attendre une réponse avant d'abandonner.
- **Retry** : refaire un appel qui a échoué, au cas où l'erreur était passagère.
- **Backoff exponentiel et jitter** : attendre de plus en plus longtemps entre deux essais (100 ms, puis 200 ms, puis 400 ms), avec une part de hasard pour que tous les clients ne réessaient pas au même instant.
- **Disjoncteur** (*circuit breaker*) : après plusieurs échecs, j'arrête d'appeler le service malade pendant un moment, puis je fais un essai.
- **Idempotent** : un appel que je peux refaire sans effet de plus, comme lire un prix. Débiter une carte ne l'est pas.
- **Budget de retries** : une limite sur la part des requêtes qui ont le droit d'être réessayées, par exemple 10 %.

!!! noob "As noob"
    C'est appeler un service client. Je ne reste pas en ligne indéfiniment (délai d'attente), je rappelle un peu plus tard et pas toutes les secondes (backoff), et si la ligne est saturée depuis une heure, j'arrête et je réessaie plus tard (disjoncteur). Si toute la ville rappelle à la même seconde, la ligne ne se libère jamais : d'où le hasard dans l'attente. **Échouer vite et réessayer avec mesure, pour qu'une panne reste locale.**

**Ce que le recruteur regarde.** Que je sache expliquer pourquoi la panne s'est propagée, que je ne réessaie que les appels sans risque, et que je voie l'effet multiplicateur des retries empilés sur plusieurs couches.

### Énoncé

`orders-service` appelle `pricing-service` en HTTP à chaque commande. Hier, `pricing-service` a ralenti pendant dix minutes : les threads de `orders-service` ont tous attendu, puis `orders-service` est tombé à son tour, puis le site entier. **Ce qu'on me demande**, en 45 minutes, en Python :

1. Le client HTTP de `orders-service` vers `pricing-service`, qui empêche que cela se reproduise.
2. Ses tests, sans réseau ni attente réelle.
3. Une explication orale des tempêtes de retries, et de la façon de les éviter.

**À relire** : [Timeout](../../knowledge/architecture.md#timeout), [Retry, backoff exponentiel et gigue](../../knowledge/architecture.md#retry-backoff-exponentiel-et-gigue), [Budget de retry](../../knowledge/architecture.md#budget-de-retry), [Disjoncteur](../../knowledge/architecture.md#disjoncteur), [Les méthodes HTTP](../../knowledge/api-rest-async.md#les-methodes-http), [Simuler un tiers en erreur ou lent](../../knowledge/qualite.md#simuler-un-tiers-en-erreur-ou-lent)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Combien de temps répond `pricing-service` en temps normal ? » (Son p99.9 tourne autour de 400 ms ; pendant l'incident, plus de 30 secondes.)
- « Quel appel fait-on ? » (`GET /prices/{product_id}`, sans effet de bord. `orders-service` fait aussi des `POST` vers d'autres services, sans clé d'idempotence.)
- « Qui d'autre réessaie dans la chaîne ? » (La passerelle `gateway` devant `orders-service` réessaie jusqu'à 3 fois, et `pricing-service` réessaie aussi jusqu'à 3 fois vers sa base.)
- « Que doit faire une commande si le prix n'arrive pas ? » (Rien n'est décidé : le produit attend ma proposition.)

### Corrigé attendu

#### 1. Ce qui s’est passé

Sans <span class="term" data-term="timeout">délai d’attente</span>, chaque appel lent garde un thread et une connexion. Quand tous sont occupés, `orders-service` ne répond plus, et ses propres appelants attendent à leur tour : ce sont des <span class="term" data-term="cascading-calls">appels en cascade</span>. Michael Nygard décrit ce scénario et ses parades dans « Release It! » (2007, 2e édition 2018).

#### 2. Les quatre parades, dans l’ordre

| Parade | Ce qu’elle évite | Réglage de départ (exemple) |
|---|---|---|
| Délai d’attente | Attendre indéfiniment | Un peu au-dessus du <span class="term" data-term="p999">p99.9</span> de la dépendance, par exemple 500 ms |
| Retry avec <span class="term" data-term="exponential-backoff">backoff exponentiel</span> et <span class="term" data-term="jitter">jitter</span> | Échouer sur une erreur passagère | 3 tentatives au plus, délai aléatoire entre 0 et 100 ms, 200 ms, plafonné à 2 s |
| <span class="term" data-term="retry-budget">Budget de retries</span> | Multiplier la charge quand la dépendance est malade | Retries limités à 10 % des requêtes |
| <span class="term" data-term="circuit-breaker">Disjoncteur</span> | Appeler une dépendance qu’on sait en panne | Ouvert après 5 échecs, essai après 30 s |

Règle absolue : on ne réessaie que les appels <span class="term" data-term="idempotency">idempotents</span>. Selon la RFC 9110 (2022), `GET`, `HEAD`, `PUT` et `DELETE` le sont, `POST` et `PATCH` non. Un `POST` devient réessayable s’il porte une clé d’idempotence que le serveur respecte.

#### 3. Le code

Le client d'hier, à éviter : aucun délai d'attente, donc chaque appel lent garde un thread jusqu'à ce que tous soient pris.

``` { .python .ex-bad title="À éviter" }
import requests


# À éviter : un appel sans délai d'attente ni retry borné
def get_price(product_id: str) -> int:
    response = requests.get(f"http://pricing-service/prices/{product_id}")
    return response.json()["cents"]
```

La version qui tient :

``` { .python .ex-good title="Recommandé · resilient_client.py" }
--8<-- "software-architect/06-resilient-client/fr/resilient_client.py"
```

Choix à expliquer :

- `operation` reçoit le délai d’attente et le passe au client HTTP.
- Seules les erreurs passagères comptent pour le disjoncteur. Un `400` est une erreur de l’appelant (une requête mal formée), pas une panne de la dépendance : il ne doit pas ouvrir le disjoncteur.
- L’horloge, le `sleep` et le générateur aléatoire sont injectés. Les tests les remplacent par des faux, donc ils vérifient les attentes sans attendre réellement.

Le jitter « complet » vient de Marc Brooker, « Exponential Backoff And Jitter », AWS Architecture Blog (2015).

#### 4. Les états du disjoncteur

```mermaid
stateDiagram-v2
    state "Fermé" as Closed
    state "Ouvert" as Open
    state "Mi-ouvert" as HalfOpen
    [*] --> Closed
    Closed --> Open: 5 échecs consécutifs
    Open --> HalfOpen: 30 s écoulées
    HalfOpen --> Closed: appel d'essai réussi
    HalfOpen --> Open: appel d'essai en échec
```

Ouvert, le client échoue tout de suite sans appeler : `orders-service` peut répondre avec un prix en cache ou un message clair au lieu de s’effondrer. Cette version laisse passer tous les appels en mi-ouvert ; une version de production n’en laisserait passer qu’un nombre limité.

#### 5. Les tests

``` { .python .ex-good title="Recommandé · test_resilient_client.py" }
--8<-- "software-architect/06-resilient-client/fr/test_resilient_client.py"
```

`FlakyDependency(failures=n)` (dans `fakes.py`) échoue `n` fois puis répond `"ok"` ; `make_client` injecte une liste pour `sleep`, une horloge modifiable et un générateur aléatoire à graine fixe.

#### 6. Les tempêtes de retries

Une <span class="term" data-term="retry-storm">tempête de retries</span>, c’est quand les retries censés aider une dépendance fragile l’achèvent. Exemple avec trois couches (`gateway`, `orders-service`, `pricing-service`) qui font chacune jusqu’à 3 retries, soit 4 tentatives :

1. La base derrière `pricing-service` sature et répond en erreur.
2. `pricing-service` essaie 4 fois vers la base.
3. `orders-service` reçoit une erreur et rappelle `pricing-service` jusqu’à 4 fois en tout : 4 x 4 essais sur la base.
4. `gateway` fait de même avec `orders-service`.

Une seule requête utilisateur devient 4 x 4 x 4 = 64 requêtes sur cette base, au moment exact où elle a le moins de marge. Et sans jitter, tous les clients réessaient au même instant, par vagues.

Les parades se combinent :

- **Retry à un seul niveau** de la pile, celui qui appelle directement la dépendance ; les autres échouent vite.
- **Budget de retries** : Google, « Site Reliability Engineering » (2016), chapitre sur la surcharge, propose au plus 3 tentatives par requête et un ratio de retries de 10 % par client. Concrètement, un client ne réessaie pas plus d’une requête sur dix. Quand la dépendance est malade, ce budget s’épuise vite, et la charge reste à environ 1,1 fois le trafic normal au lieu de 3 fois.
- **Jitter** pour étaler les retries dans le temps.
- **Respecter `Retry-After`** et ne jamais réessayer un `429` ou un `503` avant le délai indiqué.
- **Propager une échéance** : si la requête d’origine a 2 s au total, inutile de lancer un retry à 1,9 s.

#### Ce qu’un Software Architect doit ajouter

- Le comportement dégradé est une décision produit : prix en cache de moins de 5 minutes, ou refus de la commande ? Il se décide avant l’incident.
- Les bibliothèques existent (Resilience4j en Java, Polly en .NET, tenacity en Python, ou un <span class="term" data-term="service-mesh">maillage de services</span> comme Envoy) : en production, j’en prendrais une plutôt que ce code, qui sert à montrer que je comprends le mécanisme.
- Des métriques par dépendance : taux de retries, état du disjoncteur, délais dépassés. Un disjoncteur qui s’ouvre doit être visible sur un tableau de bord.
- Ce que je ne ferais pas : des retries à chaque couche, un délai d’attente plus long que celui de l’appelant, ou des retries sur un `POST` sans clé d’idempotence.

#### Réponse orale possible

> « La panne vient de l’absence de délai d’attente : les threads ont attendu, et la lenteur s’est propagée. Je mets un délai calé sur le p99.9 de la dépendance, des retries uniquement sur les appels idempotents, avec backoff exponentiel et jitter complet, plafonnés par un budget de 10 %. Un disjoncteur coupe les appels après plusieurs échecs et laisse passer un essai après 30 secondes. Je ne réessaie qu’à un seul niveau de la pile, sinon trois couches de trois retries font 64 fois la charge sur la dépendance malade. Et je décide avec le produit ce qu’on affiche quand le disjoncteur est ouvert. »

<div class="exec-run" data-exercise="software-architect/06-resilient-client"></div>

---

## Exercice 7. Estimation de capacité : un service de notifications pour 10 millions d’utilisateurs

### En clair

**La situation.** Une application de 10 millions d'inscrits envoie des notifications (push, e-mail, dans l'application). J'estime au tableau, de tête, combien de messages par seconde, combien de stockage et combien de serveurs il faut. Personne n'attend le chiffre exact : le recruteur regarde si mes hypothèses sont claires et mon calcul juste.

**Les mots à connaître.**

- **Calcul de coin de table** : un calcul rapide avec des chiffres ronds, pour obtenir un ordre de grandeur.
- **QPS** : le nombre de requêtes par seconde.
- **Pic** : le moment le plus chargé, ici l'heure de pointe ou une campagne envoyée à tout le monde d'un coup.
- **Loi de Little** : requêtes en cours = débit × durée de chaque requête. 100 appels par seconde qui durent 0,1 s chacun font 10 appels en cours à tout instant.
- **Worker** : un programme qui prend les messages dans une file et les traite.
- **Durée de conservation** : combien de temps je garde les données avant de les supprimer ou de les archiver.

!!! noob "As noob"
    C'est prévoir les caisses d'un supermarché. Je pars du nombre de clients par jour, je repère l'heure de pointe, puis je calcule combien de caisses ouvrir. Ce qui dimensionne vraiment, ce n'est pas le samedi ordinaire mais le premier jour des soldes, quand tout le monde arrive à 9 h pile ; et étaler l'arrivée sur une heure coûte bien moins que multiplier les caisses. **Des hypothèses écrites, des chiffres ronds, et la recherche du cas qui dimensionne tout.**

**Ce que le recruteur regarde.** Des hypothèses annoncées avant le calcul, la campagne repérée comme le vrai pic, et les décisions que les chiffres font remonter au produit (durée de la campagne, conservation).

### Énoncé

On me demande de dimensionner `notifications-service` : il envoie des notifications push, e-mail et in-app aux 10 millions d’utilisateurs inscrits d’une application. Le marketing veut aussi pouvoir envoyer une campagne à tout le monde d’un coup. Je dois donner, en 20 minutes et au tableau, le nombre de requêtes par seconde (moyenne et pic), le stockage sur un an, la bande passante et le nombre d’instances. Pas de bonne réponse unique : on regarde mes hypothèses et mon raisonnement.

**À relire** : [QPS moyen et pic](../../knowledge/architecture.md#qps-moyen-et-pic), [Loi de Little](../../knowledge/architecture.md#loi-de-little), [Et la base de données](../../knowledge/architecture.md#et-la-base-de-donnees), [Quoi utiliser pour scaler](../../knowledge/kubernetes-echelle.md#quoi-utiliser-pour-scaler)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Combien d'utilisateurs sont actifs chaque jour, et que reçoivent-ils ? » (Environ 30 % des inscrits. Un actif reçoit 5 notifications par jour en moyenne et ouvre sa boîte in-app environ 4 fois.)
- « Le trafic est-il régulier dans la journée ? » (Non : la nuit est creuse, et l'heure de pointe monte à environ 5 fois la moyenne.)
- « La campagne doit-elle partir en 10 minutes ? » (C'est ce que le marketing a demandé, sans dire pourquoi.)
- « Combien de temps garde-t-on les notifications ? » (Rien n'est décidé.)
- « Que sait-on du fournisseur push et de l'hébergement ? » (Un appel au fournisseur prend environ 100 ms ; ses quotas sont dans un contrat que je n'ai pas sous la main. Le service tournera sur trois zones d'une même région.)

### Corrigé attendu

#### 1. Poser les hypothèses avant de calculer

Un <span class="term" data-term="back-of-envelope">calcul de coin de table</span> ne vaut que par ses hypothèses : les écrire au tableau, les faire valider, et garder des chiffres ronds. **Tous les chiffres ci-dessous sont des exemples**, à remplacer par ceux du contexte réel.

| Hypothèse | Valeur d’exemple | Question à poser pour la valider |
|---|---|---|
| Utilisateurs inscrits | 10 millions | Donnée de l’énoncé |
| Utilisateurs actifs par jour | 30 %, soit 3 millions | Quel ratio actifs / inscrits aujourd’hui ? |
| Notifications par utilisateur actif et par jour | 5 | Combien de types de notifications, quelle fréquence ? |
| Consultations de la boîte in-app | 4 par utilisateur actif et par jour | L’in-app est-il paginé, mis en cache ? |
| Facteur de pic journalier | × 5 la moyenne | Y a-t-il des heures creuses la nuit ? |
| Campagne à tous les inscrits | 10 millions en 10 minutes | Le délai de 10 minutes est-il un vrai besoin ? |
| Taille d’une notification stockée | 500 octets (identifiants, type, texte, statut, dates) | Texte riche, images, traductions ? |
| Taille d’un appel au fournisseur push | 2 Ko avec les en-têtes HTTP | Payload maximal du fournisseur (à vérifier dans sa documentation) |
| Latence d’un appel au fournisseur push | 100 ms | Mesurée ou supposée ? |

Astuce de calcul mental : une journée compte 86 400 secondes, qu’on arrondit à 100 000 (10^5). Diviser un volume journalier par 10^5 donne une moyenne par seconde légèrement sous-estimée, ce qui est acceptable pour un ordre de grandeur.

#### 2. Requêtes par seconde : moyenne, pic, campagne

On compte en <span class="term" data-term="qps">QPS</span>, séparément pour l’écriture (envoi) et la lecture (boîte in-app), parce qu’elles ne se dimensionnent pas pareil.

| Grandeur | Calcul | Résultat (exemple) |
|---|---|---|
| Notifications par jour | 3 M actifs × 5 | 15 millions |
| Envois, moyenne | 15 M / 86 400 s | ≈ 175 /s |
| Envois, pic journalier | 175 × 5 | ≈ 870 /s |
| Envois, campagne en 10 min | 10 M / 600 s | ≈ 16 700 /s |
| Envois, campagne en 1 h | 10 M / 3 600 s | ≈ 2 800 /s |
| Lectures in-app, moyenne | 3 M × 4 / 86 400 s | ≈ 140 /s |
| Lectures in-app, pic | 140 × 5 | ≈ 700 /s |

Le chiffre qui dimensionne le système n’est ni la moyenne ni le pic journalier, mais **la campagne** : 20 fois le pic normal. C’est la première chose à dire au recruteur, et la première décision à faire remonter : étaler la campagne sur une heure divise le besoin par six.

#### 3. Stockage sur un an

| Grandeur | Calcul | Résultat (exemple) |
|---|---|---|
| Notifications, brut par jour | 15 M × 500 o | 7,5 Go |
| Notifications, brut par an | 7,5 Go × 365 | ≈ 2,7 To |
| Avec les index (+ 50 %) | 2,7 To × 1,5 | ≈ 4,1 To |
| Avec 3 copies (réplication) | 4,1 To × 3 | ≈ 12,3 To |
| Si on ne garde que 90 jours en base | 7,5 Go × 90 × 1,5 × 3 | ≈ 3 To |
| Événements de suivi (envoyé, reçu, ouvert) | 15 M × 3 × 200 o × 365 | ≈ 3,3 To par an, en stockage objet |

La décision qui change le plus le résultat est la **durée de conservation** : personne ne relit une notification d’il y a deux ans. Je proposerais 90 jours en base, puis un archivage en stockage objet (moins cher, interrogeable si besoin).

#### 4. Bande passante sortante

| Grandeur | Calcul | Résultat (exemple) |
|---|---|---|
| Moyenne | 175 /s × 2 Ko × 8 bits | ≈ 2,8 Mbit/s |
| Campagne en 10 min | 16 700 /s × 2 Ko × 8 bits | ≈ 270 Mbit/s |

La bande passante n’est pas le problème ici. La vraie limite sera plutôt celle du fournisseur push (quotas, <span class="term" data-term="rate-limit">limite de débit</span>), à vérifier dans son contrat.

#### 5. Nombre d’instances

Les envois partent dans un <span class="term" data-term="message-broker">broker de messages</span> et sont consommés par des <span class="term" data-term="worker">workers</span>. Pour savoir combien d’appels sont en vol en même temps, on utilise la <span class="term" data-term="littles-law">loi de Little</span> (John D. C. Little, 1961) : requêtes en cours = débit × durée de chaque requête.

| Grandeur | Calcul | Résultat (exemple) |
|---|---|---|
| Appels en vol pendant la campagne | 16 700 /s × 0,1 s | ≈ 1 700 appels simultanés |
| Capacité d’un worker asynchrone | 200 appels simultanés / 0,1 s | 2 000 /s en théorie |
| Capacité utile (cible 50 % d’utilisation) | 2 000 × 0,5 | 1 000 /s par worker |
| Workers pour la campagne en 10 min | 16 700 / 1 000, + 2 de marge | ≈ 19 |
| Workers pour la campagne en 1 h | 2 800 / 1 000, + 2 de marge | ≈ 5 |
| Instances de l’API de lecture in-app | 700 /s / 250 /s utiles par instance | 3, minimum 3 pour couvrir trois zones |
| Messages en attente dans le broker au départ d’une campagne | 10 M × 1 Ko | ≈ 10 Go |

La capacité d’une instance (200 appels simultanés, 250 requêtes utiles par seconde) est une hypothèse : elle se mesure avec un test de charge, jamais au tableau. Je le dirais explicitement.

#### 6. Ce que les chiffres changent dans la conception

- **Écriture en base pendant la campagne** : 16 700 insertions par seconde sur une seule base relationnelle est un risque. Options : insérer par lots, ne créer la ligne in-app qu’à l’ouverture de l’application, ou partitionner par `user_id`.
- **Absorber le pic** : le broker sert de tampon, l’<span class="term" data-term="autoscaling">autoscaling</span> des workers se règle sur la profondeur de la file, pas sur le CPU.
- **Doublons** : un broker livre <span class="term" data-term="at-least-once">au moins une fois</span>, donc un envoi doit être <span class="term" data-term="idempotency">idempotent</span> (clé `campaign_id` + `user_id`), sinon un redémarrage renvoie la notification.

#### Ce qu’un Software Architect doit ajouter

- Faire valider les trois hypothèses qui pèsent le plus (durée de campagne, conservation, ratio d’actifs) par le produit, et les écrire dans l’ADR.
- Mettre les chiffres en regard du coût : 19 workers pendant 10 minutes ou 5 workers pendant une heure, c’est une décision produit, pas technique.
- Prévoir un test de charge qui rejoue une campagne à l’échelle 1/10 avant la première vraie campagne.

#### Réponse orale possible

> « Je pose d’abord mes hypothèses : 30 % d’actifs, 5 notifications par jour, 500 octets par notification, ce sont des exemples à valider. Cela donne environ 175 envois par seconde en moyenne, 870 au pic, mais une campagne à 10 millions en 10 minutes monte à 16 700 par seconde : c’est elle qui dimensionne tout. Avec la loi de Little et 100 ms par appel, j’ai 1 700 appels en vol, soit une vingtaine de workers. Étaler la campagne sur une heure ramène ça à cinq : je poserais la question au produit. Côté stockage, 2,7 To bruts par an, mais 90 jours de conservation suffisent sans doute. Et je validerais la capacité réelle d’une instance par un test de charge. »

---

## Exercice 8. Revue d’architecture : trouver les points de défaillance unique

### En clair

**La situation.** Une équipe me montre le schéma de sa prise de commande avant un salon qui va tripler le trafic. Je cherche tout ce qui, en tombant seul, arrête les commandes. Je calcule la disponibilité réelle de l'ensemble, puis je propose des corrections, de la plus rentable à la moins rentable.

**Les mots à connaître.**

- **Point de défaillance unique** (SPOF) : un élément sans copie, dont la panne seule arrête tout.
- **Disponibilité** : la part du temps où un service marche. 99,9 % laisse environ 8,8 heures de panne par an.
- **En série, en parallèle** : en série, il faut A et B pour que ça marche ; en parallèle, A ou B suffit.
- **Zone et région** : une zone est un centre de données ; une région regroupe plusieurs zones proches les unes des autres.
- **Bascule** (*failover*) : la copie de secours prend automatiquement la place de l'élément tombé.
- **Rayon d'impact** : tout ce qu'une panne entraîne avec elle.

!!! noob "As noob"
    C'est une vieille guirlande électrique montée en série : une seule ampoule grillée, et toute la guirlande s'éteint, même si chaque ampoule est très fiable. Plus la chaîne compte d'ampoules, plus elle s'éteint souvent. Doubler une ampoule par une autre montée en parallèle règle le problème pour celle-là, tant que les deux ne grillent pas pour la même raison. **La disponibilité d'une chaîne est toujours plus faible que celle de son maillon le plus faible.**

**Ce que le recruteur regarde.** Une recherche méthodique en suivant le chemin d'une commande, un calcul juste avec son hypothèse (des pannes indépendantes), et un plan classé par coût et bénéfice plutôt qu'une liste de souhaits.

### Énoncé

Voici l’architecture actuelle de la prise de commande. L’équipe demande une revue avant un salon commercial qui doit tripler le trafic. Je dois, en 30 minutes, trouver les points faibles, chiffrer la disponibilité actuelle et proposer un plan, classé par rapport coût / bénéfice. Les disponibilités indiquées sont des exemples.

```mermaid
flowchart LR
    user["Clients"] --> lb["Répartiteur de charge<br/>1 VM, 99,95 %"]
    lb --> api1["my-api 1<br/>99,5 %"]
    lb --> api2["my-api 2<br/>99,5 %"]
    api1 --> orders["orders-service<br/>1 instance, 99,5 %"]
    api2 --> orders
    orders -- "HTTP synchrone" --> billing["billing-service<br/>1 instance, 99,5 %"]
    billing -- "HTTP synchrone" --> psp["Prestataire de paiement<br/>externe, 99,9 %"]
    orders --> db[("PostgreSQL<br/>1 seul serveur, 99,9 %<br/>partagé par 3 services")]
    billing --> db
    api1 --> db
    api2 --> db
    orders --> mq["RabbitMQ<br/>1 nœud"]
    mq --> notif["notifications-worker"]
    db -. "sauvegarde nocturne" .-> backup["Bucket<br/>même région"]
```

Le tout tourne dans une seule zone d’une seule région (zone : 99,9 %, exemple).

**À relire** : [Point unique de défaillance](../../knowledge/architecture.md#point-unique-de-defaillance), [Disponibilité composée](../../knowledge/architecture.md#disponibilite-composee), [Zones et régions](../../knowledge/architecture.md#zones-et-regions), [S'entraîner : game days et chaos engineering](../../knowledge/incidents.md#sentrainer-game-days-et-chaos-engineering)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quand a lieu le salon ? » (Dans six semaines ; l'équipe peut y consacrer quelques jours de travail.)
- « Quel objectif de disponibilité le métier vise-t-il ? » (Il parle de « 99,9 % » pour la prise de commande, sans l'avoir écrit nulle part.)
- « `orders-service` attend-il RabbitMQ pour répondre au client ? » (Personne n'en est sûr : il faudra lire le code.)
- « Quel budget pour l'infrastructure ? » (Une petite dépense passe sans discussion ; doubler le coût de la base demande une validation.)

### Corrigé attendu

#### 1. Lister les points de défaillance unique

Un <span class="term" data-term="spof">point de défaillance unique</span> (SPOF) est un élément dont la panne seule arrête le service. Je les cherche en suivant le chemin d’une commande, de gauche à droite.

| Élément | Pourquoi c’est un SPOF | Conséquence s’il tombe |
|---|---|---|
| Répartiteur de charge sur 1 VM | Aucune copie | Plus rien ne rentre |
| `orders-service`, 1 instance | Aucune copie, et chaque déploiement le coupe | Plus de commande |
| `billing-service`, 1 instance | Idem, et il est sur le chemin synchrone | Plus de commande |
| Prestataire de paiement | Externe, appelé en synchrone | Plus de commande, alors qu’on pourrait accepter et payer plus tard |
| PostgreSQL, 1 serveur | Aucune réplique, partagé par 3 services | Tout s’arrête, et une requête lente de l’un ralentit les autres : <span class="term" data-term="blast-radius">rayon d’impact</span> maximal |
| RabbitMQ, 1 nœud | Pas de cluster | Les notifications s’arrêtent, et la commande échoue si `orders-service` publie de façon bloquante |
| La zone (et la région) | Tout est au même endroit | Panne totale |
| Sauvegarde dans la même région | La sauvegarde partage le sort de la base | Perte de données en cas de sinistre régional |

À ajouter à voix haute, les SPOF cachés : le DNS, le certificat TLS (son expiration coupe tout), le compte cloud unique, le pipeline de déploiement, et la personne qui est la seule à savoir restaurer la base.

#### 2. Calculer la disponibilité composite

La <span class="term" data-term="composite-availability">disponibilité composite</span> se calcule avec deux règles :

- **En série** (il faut A **et** B) : on multiplie. A × B.
- **En parallèle** (il faut A **ou** B) : 1 moins le produit des indisponibilités. 1 - (1 - A) × (1 - B).

Les deux instances de `my-api` en parallèle : 1 - 0,005 × 0,005 = 99,9975 %.

Le chemin d’une commande est en série : répartiteur × paire `my-api` × `orders` × `billing` × prestataire × base × zone.

| Composant | Disponibilité (exemple) |
|---|---|
| Répartiteur | 0,9995 |
| Paire `my-api` | 0,999975 |
| `orders-service` | 0,995 |
| `billing-service` | 0,995 |
| Prestataire | 0,999 |
| Base | 0,999 |
| Zone | 0,999 |
| **Produit** | **≈ 0,9865, soit 98,65 %** |

98,65 %, c’est environ **118 heures d’indisponibilité par an**, alors que chaque brique affiche « au moins 99,5 % ». Une chaîne d’<span class="term" data-term="cascading-calls">appels en cascade</span> cumule les pannes : sa disponibilité est toujours inférieure à celle de son maillon le plus faible.

RabbitMQ n’est pas dans le produit : la notification est asynchrone. Il n’y entre que si `orders-service` échoue quand il ne peut pas publier. C’est un point à vérifier dans le code.

[À prendre avec précaution : la formule en parallèle suppose des pannes indépendantes. Deux instances qui reçoivent le même déploiement défectueux, ou qui sont dans la même zone, tombent ensemble. Le gain réel est plus faible que le calcul.]

#### 3. Proposer les corrections, classées par coût / bénéfice

| Rang | Correction | Coût (exemple) | Disponibilité du chemin après | Indisponibilité par an |
|---|---|---|---|---|
| 0 | Situation actuelle | | 98,65 % | ≈ 118 h |
| 1 | 2 instances de `orders` et `billing`, <span class="term" data-term="rolling-update">déploiement progressif</span> | Faible : 2 instances de plus | 99,64 % | ≈ 31 h |
| 2 | Répartir les instances sur 2 zones | Faible : configuration, un peu de trafic inter-zones | 99,74 % | ≈ 22 h |
| 3 | Base managée avec réplique synchrone dans une autre zone et <span class="term" data-term="failover">bascule</span> automatique | Moyen : environ × 2 sur le coût de la base | 99,84 % | ≈ 14 h |
| 4 | Sortir le paiement du chemin synchrone : commande acceptée, paiement par message (<span class="term" data-term="outbox-pattern">outbox</span> puis broker) | Moyen : changement produit (« paiement en cours ») et de code | 99,95 % | ≈ 5 h |
| 5 | Répartiteur managé multi-zones (99,99 %, exemple) | Faible | 99,985 % | ≈ 1,3 h |

Corrections qui ne changent pas ce chiffre mais sont indispensables :

- **Délais d’attente et <span class="term" data-term="circuit-breaker">disjoncteur</span>** sur chaque appel synchrone (Michael Nygard, « Release It! », 2007, 2e édition 2018) : sans eux, un `billing` lent bloque tous les threads de `orders`, et la panne se propage au lieu de rester locale. Coût très faible, à faire en premier.
- **RabbitMQ en cluster de 3 nœuds** sur 3 zones, avec des files « <span class="term" data-term="quorum">quorum</span> » : chaque message est recopié sur plusieurs nœuds, qui se mettent d’accord grâce à l’algorithme de consensus Raft. Concrètement, avec 3 nœuds, un message n’est confirmé à l’émetteur qu’une fois écrit sur 2 d’entre eux (la majorité). Donc la perte d’un nœud ne fait perdre aucun message confirmé, et la file reste disponible. J’ajoute l’outbox pour ne jamais perdre un message si le broker est indisponible.
- **Une base par service**, à terme : chaque service possède ses tables, les autres passent par son API ou ses événements.
- **Copier les sauvegardes dans une autre région** et **tester une restauration** chaque trimestre : une sauvegarde jamais restaurée n’est pas une sauvegarde.

La bascule de base n’est pas instantanée : compter une à deux minutes par bascule (à vérifier selon le fournisseur). Elle ne doit pas non plus créer un <span class="term" data-term="split-brain">split-brain</span> : c’est pour cela que je préférerais un service managé qui gère la promotion de la réplique plutôt qu’un script maison.

#### 4. Ce que je ferais avant le salon

Le salon arrive vite : je ferais les rangs 1, 2 et 5 et les délais d’attente (quelques jours de travail), la base HA si le budget le permet, et je garderais le rang 4 pour après, car il change l’expérience client et demande l’accord du produit. Puis un test de charge à × 3 et un exercice de <span class="term" data-term="chaos-engineering">chaos engineering</span> simple : couper une instance de chaque service pendant le test.

#### Ce qu’un Software Architect doit ajouter

- Comparer le résultat au <span class="term" data-term="slo">SLO</span> visé : si le métier demande 99,9 %, les rangs 1 à 4 sont nécessaires, le rang 5 est un confort.
- Écrire la revue comme un ADR : SPOF, calcul, options, décision, risques acceptés (par exemple la région unique, voir l’exercice 12).
- Rappeler que la disponibilité mesurée (incidents réels, déploiements compris) vaut mieux que les chiffres des fournisseurs.

#### Réponse orale possible

> « Je suis le chemin d’une commande et je cherche ce qui n’a pas de copie : le répartiteur, `orders`, `billing`, la base, le broker, la zone, et la sauvegarde dans la même région. Les disponibilités en série se multiplient : avec des briques à 99,5 % ou plus, le chemin tombe à 98,65 %, environ 118 heures de panne par an. Je classe les corrections par coût : doubler les instances sur deux zones, des délais d’attente et un disjoncteur, une base managée avec réplique dans une autre zone, puis sortir le paiement du chemin synchrone. On passe à environ 99,95 %. Je préviens que le calcul en parallèle suppose des pannes indépendantes, donc il est optimiste, et je validerais par un test de charge où l’on coupe des instances. »

---

## Exercice 9. Renommer une colonne sans interruption de service

### En clair

**La situation.** Une équipe veut renommer la colonne `mail` en `email` dans une table de 40 millions de lignes, sans jamais couper le service. Le piège : pendant une mise en production, l'ancienne et la nouvelle version de l'application tournent en même temps. J'explique pourquoi un renommage direct casse, puis je donne un plan en plusieurs étapes, chacune réversible.

**Les mots à connaître.**

- **Déploiement progressif** : les instances de l'application passent à la nouvelle version une par une, donc pendant un moment les deux versions tournent ensemble.
- **Expand / contract** : d'abord ajouter le nouveau à côté de l'ancien (*expand*), migrer, puis retirer l'ancien (*contract*).
- **Backfill** : recopier les données existantes dans la nouvelle colonne, par petits paquets.
- **Verrou** : une réservation que la base pose sur une table pendant une modification ; les autres requêtes attendent qu'il soit levé.
- **Retard de réplication** : le temps que met une copie de la base à recevoir les dernières modifications.
- **Rollback** : revenir à la version précédente de l'application quand quelque chose se passe mal.

!!! noob "As noob"
    C'est changer le nom d'une rue sans perdre de courrier. Je pose d'abord le nouveau panneau à côté de l'ancien, les facteurs apprennent les deux noms, je mets à jour les adresses existantes petit à petit, et je retire l'ancien panneau seulement quand plus personne ne l'utilise. Arracher l'ancien panneau d'un coup, c'est du courrier perdu le jour même. **Ajouter, migrer, puis retirer : chaque étape reste compatible avec la précédente.**

**Ce que le recruteur regarde.** Que je voie le vrai problème (deux versions en même temps, pas la durée du `RENAME`), que chaque étape ait son retour arrière, et que je pense aux verrous et aux autres lecteurs de la table.

### Énoncé

La table `users` (40 millions de lignes, exemple) a une colonne `mail`, obligatoire et unique. L’équipe veut la renommer en `email`. L’application tourne sur 6 instances déployées progressivement, et l’entreprise ne tolère pas d’interruption. Un développeur propose `ALTER TABLE users RENAME COLUMN mail TO email;` dans la prochaine release. Base : PostgreSQL 16, avec des réplicas en lecture.

**Ce qu'on me demande**, en 30 minutes : pourquoi ce renommage est risqué, puis le plan complet avec le retour arrière à chaque étape, les migrations SQL et le script de recopie des données en Python.

**À relire** : [Migrer un schéma sans interruption](../../knowledge/sql.md#migrer-un-schema-sans-interruption), [Backfill par lots](../../knowledge/sql.md#backfill-par-lots), [Les verrous : lock_timeout](../../knowledge/sql.md#les-verrous-lock_timeout), [Index et contraintes sans bloquer](../../knowledge/sql.md#index-et-contraintes-sans-bloquer), [Changer sans casser : expand and contract](../../knowledge/architecture.md#changer-sans-casser-expand-and-contract)

### Corrigé attendu

#### 1. Pourquoi le renommage direct casse

La proposition du développeur, à éviter pendant un déploiement progressif :

``` { .sql .ex-bad title="À éviter" }
-- À éviter : renommer en une seule étape
ALTER TABLE users RENAME COLUMN mail TO email;
```

Le `RENAME COLUMN` est instantané en base. Le problème est ailleurs : pendant un déploiement progressif, l’ancienne et la nouvelle version de l’application tournent **en même temps**.

| Moment | Instances v1 (lisent `mail`) | Instances v2 (lisent `email`) |
|---|---|---|
| Migration lancée avant le déploiement | Erreur : colonne `mail` inconnue | Pas encore déployées |
| Migration lancée après le déploiement | Fonctionnent | Erreur : colonne `email` inconnue |

Quel que soit l’ordre, une partie du parc est en erreur. Et le <span class="term" data-term="rollback">rollback</span> de l’application ne répare rien, puisque la base a déjà changé.

La solution est le pattern <span class="term" data-term="expand-contract">expand / contract</span> (décrit sous le nom « parallel change » par Danilo Sato, martinfowler.com, 2014, et dans Scott Ambler et Pramod Sadalage, « Refactoring Databases », 2006) : ajouter le nouveau, migrer, puis retirer l’ancien, en restant <span class="term" data-term="backward-compatibility">rétrocompatible</span> à chaque étape.

#### 2. Le plan, étape par étape

| Étape | Base | Version de l’application | Lit | Écrit | Retour arrière |
|---|---|---|---|---|---|
| 1. Expand | Ajout de `email`, nullable | v1 | `mail` | `mail` | `DROP COLUMN email` |
| 2. Double écriture | | v2 | `mail` | `mail` et `email` | Redéployer v1 |
| 3. Backfill | Copie par lots | v2 | `mail` | les deux | Rien à défaire, `mail` reste la référence |
| 4. Contraintes | `NOT NULL`, index unique sur `email` | v2 | `mail` | les deux | Supprimer index et contrainte |
| 5. Bascule de lecture | | v3 | `email` | les deux | Redéployer v2 |
| 6. Fin de double écriture | | v4 | `email` | `email` | Redéployer v3 (qui relit `email`) |
| 7. Contract | `DROP COLUMN mail` | v4 | `email` | `email` | Restauration de sauvegarde seulement |

#### 3. Les migrations SQL

Étape 1, ajout de la colonne :

``` { .sql .ex-good title="Recommandé · 01_expand.sql" }
--8<-- "software-architect/09-rename-column/fr/01_expand.sql"
```

Sans valeur par défaut, l’ajout ne réécrit pas la table : la base change seulement la description de la table (ses métadonnées), c’est instantané. Mais `ALTER TABLE` prend quand même un verrou exclusif, et c’est là le piège :

1. Une longue transaction est en cours sur la table.
2. L’`ALTER` attend qu’elle se termine pour poser son verrou.
3. Toutes les requêtes suivantes attendent derrière l’`ALTER`. La production est bloquée.

Le `lock_timeout` fait échouer la migration au bout de 3 secondes au lieu de bloquer la production. On la relance plus tard.

Étape 3, le <span class="term" data-term="backfill">backfill</span> par lots, lancé **seulement quand 100 % des instances sont en v2** (sinon une instance v1 écrit `mail` sans `email` après le passage du lot) :

``` { .python .ex-good title="Recommandé · backfill.py" }
--8<-- "software-architect/09-rename-column/fr/backfill.py"
```

- **Lots par plage de `id`** : chaque lot utilise la clé primaire, la transaction est courte, les verrous sont posés sur 5 000 lignes au plus.
- **La pause** laisse respirer la base et les réplicas : je surveillerais le <span class="term" data-term="replication-lag">retard de réplication</span> et j’arrêterais le script s’il dépasse quelques secondes.
- **Le script est reprenable** : `IS DISTINCT FROM` saute les lignes déjà copiées, on peut le relancer sans dommage.

Vérification avant de continuer :

``` { .sql .ex-good title="Recommandé · check_backfill.sql" }
--8<-- "software-architect/09-rename-column/fr/check_backfill.sql"
```

Le résultat doit être 0.

Étape 4, contraintes sans bloquer :

``` { .sql .ex-good title="Recommandé · 04_constraints.sql" }
--8<-- "software-architect/09-rename-column/fr/04_constraints.sql"
```

- `CONCURRENTLY` construit l’index sans bloquer les écritures. Deux contraintes : il ne peut pas tourner dans une transaction, et s’il échoue il laisse un index invalide, à supprimer avant de recommencer.
- `NOT VALID` puis `VALIDATE` découpe le travail en deux. `NOT VALID` ajoute la contrainte tout de suite, sans vérifier les lignes déjà présentes ; `VALIDATE` vérifie ensuite ces lignes existantes sans bloquer les écritures. Depuis PostgreSQL 12, `SET NOT NULL` réutilise la contrainte validée et évite de reparcourir la table (à vérifier dans la documentation de la version utilisée).

Étape 7, retrait de l’ancienne colonne, après une période d’observation (par exemple une release complète) :

``` { .sql .ex-good title="Recommandé · 07_contract.sql" }
--8<-- "software-architect/09-rename-column/fr/07_contract.sql"
```

#### 4. Les pièges côté application

- **L’ORM** : si le modèle déclare encore `mail`, chaque `SELECT` généré le cite et casse après l’étape 7. La v4 doit avoir retiré `mail` du modèle avant le `DROP`.
- **Les autres lecteurs** : rapports, exports, entrepôt de données, <span class="term" data-term="cdc">CDC</span>. Les chercher avant l’étape 7, ce sont eux qui cassent en silence.
- **Une alternative à la double écriture applicative** : un <span class="term" data-term="db-trigger">trigger</span> en base (une fonction que la base exécute d’elle-même à chaque `INSERT` ou `UPDATE` de la table) qui recopie `mail` dans `email`. Il couvre aussi les instances v1 et les scripts, mais c’est de la logique cachée dans la base, à retirer à la fin : avant la v4, qui n’écrit plus `mail` et verrait sinon `email` remis à `NULL` à chaque insertion.

    ``` { .sql .ex-illus title="Illustration · alternative par trigger" }
    -- Exemple : la fonction recopie mail dans email
    CREATE FUNCTION users_copy_mail() RETURNS trigger AS $$
    BEGIN
        NEW.email := NEW.mail;
        RETURN NEW;
    END $$ LANGUAGE plpgsql;

    -- Exemple : déclenchée à chaque écriture de mail
    CREATE TRIGGER users_copy_mail BEFORE INSERT OR UPDATE OF mail ON users
        FOR EACH ROW EXECUTE FUNCTION users_copy_mail();
    ```

#### Ce qu’un Software Architect doit ajouter

- Faire de ce plan le standard de l’équipe pour toute migration destructive (renommage, changement de type, découpage de table), et ajouter un contrôle en CI qui refuse un `RENAME COLUMN` ou `DROP COLUMN` sans validation explicite.
- Accepter le coût : quatre versions de l’application pour un renommage. Si la colonne n’est lue que par un service et qu’une courte coupure est acceptable, un renommage simple en maintenance peut suffire : c’est un arbitrage, pas un dogme.
- Prendre une sauvegarde juste avant l’étape 7, la seule irréversible.

#### Réponse orale possible

> « Le renommage direct casse pendant le déploiement progressif : l’ancienne et la nouvelle version tournent ensemble, et l’une des deux cherche une colonne qui n’existe pas. J’utiliserais expand / contract : j’ajoute `email`, la v2 écrit les deux colonnes, je recopie l’existant par lots de 5 000 avec une pause et en surveillant la réplication, je vérifie qu’il n’y a plus d’écart, j’ajoute les contraintes sans bloquer. Puis la v3 lit `email`, la v4 n’écrit plus que `email`, et je supprime `mail` une release plus tard. Chaque étape a son retour arrière, sauf la dernière, que je fais après une sauvegarde. »

<div class="exec-run" data-exercise="software-architect/09-rename-column"></div>

---

## Exercice 10. Modélisation des menaces STRIDE d’une API d’upload de fichiers

### En clair

**La situation.** Une API va permettre d'envoyer des documents que les collègues de la même organisation pourront télécharger. Avant d'écrire le code, je liste ce qu'un attaquant pourrait faire, les protections à mettre en face et l'ordre dans lequel les mettre en place. Puis je code les deux protections les plus importantes.

**Les mots à connaître.**

- **Modélisation des menaces** : chercher méthodiquement ce qui peut mal tourner, avant de construire.
- **STRIDE** : une liste de six familles de menaces à passer en revue : usurpation, altération, contestation, fuite, déni de service, élévation de privilège.
- **Frontière de confiance** : l'endroit où une donnée passe d'une zone peu sûre (le navigateur) à une zone plus sûre (mes serveurs). C'est là que je vérifie tout.
- **URL présignée** : un lien temporaire, signé par le serveur, qui autorise une seule action précise sur le stockage, comme « déposer ce fichier, pendant 5 minutes ».
- **BOLA** : lire l'objet de quelqu'un d'autre en changeant simplement son identifiant dans l'URL, parce que le serveur ne vérifie pas à qui il appartient.
- **Octets magiques** : les premiers octets d'un fichier, qui disent son vrai type (`%PDF` pour un PDF), quel que soit le nom ou le type déclaré.

!!! noob "As noob"
    C'est la loge d'un immeuble qui reçoit les colis. Chaque colis passe d'abord par une pièce de quarantaine où il est contrôlé, jamais directement dans l'appartement d'un voisin. Ensuite, seul le destinataire, vérifié, peut le retirer, et pas n'importe qui donnant un numéro d'appartement au hasard. **Je cherche chaque endroit où la donnée change de mains, et je vérifie à chacun.**

**Ce que le recruteur regarde.** Un diagramme de flux d'abord, des menaces concrètes plutôt qu'une liste théorique, une priorisation par probabilité et impact, et des protections testables.

### Énoncé

`my-api` va permettre aux utilisateurs d’envoyer des documents (PDF, images PNG ou JPEG, 20 Mo au plus, exemple), que les autres membres de la même organisation pourront télécharger. On me demande, en 45 minutes, une <span class="term" data-term="threat-model">modélisation des menaces</span> avant le développement : diagramme des flux, menaces, mesures de protection, l’ordre dans lequel les traiter, et le code Python des deux protections les plus critiques.

**À relire** : [Modéliser les menaces (STRIDE)](../../knowledge/securite.md#modeliser-les-menaces-stride), [Les failles les plus courantes des API](../../knowledge/securite.md#les-failles-les-plus-courantes-des-api), [XSS, CSRF, CORS : les failles côté navigateur](../../knowledge/securite.md#xss-csrf-cors-les-failles-cote-navigateur), [Envoi de fichiers : URL présignée, quarantaine et domaine séparé](../../knowledge/securite.md#envoi-de-fichiers-url-presignee-quarantaine-et-domaine-separe)

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Qui peut télécharger un fichier ? » (Les membres de l'organisation de l'auteur, et personne d'autre : pas de lien public.)
- « Où sont stockés les fichiers, et passent-ils par `my-api` ? » (Dans S3. L'équipe veut un envoi direct du navigateur vers le stockage par URL présignée, pour ne pas faire transiter 20 Mo par l'API.)
- « Les fichiers sont-ils affichés dans le navigateur ? » (Non, ils sont téléchargés ; un aperçu des images viendra peut-être plus tard.)
- « Existe-t-il déjà un antivirus ? » (Non, à moi de proposer.)

### Corrigé attendu

#### 1. Dessiner le flux de données

On commence par un <span class="term" data-term="data-flow-diagram">diagramme de flux de données</span> : qui envoie quoi à qui. Les <span class="term" data-term="trust-boundary">frontières de confiance</span> (les endroits où la donnée passe d’une zone à une autre moins sûre) sont là où se cachent les menaces.

La conception proposée utilise des <span class="term" data-term="presigned-url">URL présignées</span> : le client envoie le fichier directement au stockage objet, sans le faire passer par l’API.

```mermaid
flowchart LR
    subgraph internet["Internet (non fiable)"]
        client["Navigateur"]
    end
    subgraph app["Zone applicative"]
        api["my-api"]
        db[("Base : métadonnées")]
        scanner["scan-worker<br/>antivirus + type réel"]
    end
    subgraph storage["Stockage objet privé"]
        quarantine["Bucket quarantaine<br/>écriture via URL présignée"]
        clean["Bucket fichiers sains<br/>lecture via URL présignée"]
    end
    client -- "(1) POST /uploads (nom, type, taille)" --> api
    api -- "(2) URL présignée, 5 min" --> client
    client -- "(3) Envoi du fichier" --> quarantine
    quarantine -- "(4) Événement : objet créé" --> scanner
    scanner -- "(5) Copie si sain" --> clean
    scanner -- "(6) Statut" --> db
    client -- "(7) GET /files/id" --> api
    api -- "(8) URL de lecture, 1 min" --> client
    client -- "(9) Téléchargement" --> clean
```

#### 2. Appliquer STRIDE à chaque flux

<span class="term" data-term="stride">STRIDE</span> (Loren Kohnfelder et Praerit Garg, Microsoft, « The threats to our products », 1999) donne six familles de menaces à passer en revue sur chaque élément du diagramme.

| Famille | Menace concrète | Élément | Protection |
|---|---|---|---|
| **S**poofing (usurpation) | Un jeton volé permet d’envoyer au nom d’un autre ; une URL présignée fuitée est réutilisée | 1, 3 | Authentification forte, URL valable 5 minutes, clé d’objet générée par le serveur (UUID), un seul objet par URL |
| **T**ampering (altération) | Le fichier est remplacé après le scan ; un nom `../../config` vise un autre chemin ; le type déclaré ment | 3, 5 | Le client n’écrit que dans la quarantaine, jamais dans le bucket sain ; le nom du client n’est jamais utilisé comme chemin ; somme de contrôle SHA-256 signée dans la requête |
| **R**epudiation (contestation) | Un utilisateur nie avoir envoyé un fichier malveillant | 1, 6 | Journal d’audit : qui, quand, adresse IP, empreinte SHA-256, clé d’objet ; journaux non modifiables |
| **I**nformation disclosure (fuite) | Un utilisateur change l’`id` dans `GET /files/id` et lit le fichier d’une autre organisation (<span class="term" data-term="bola">BOLA</span>) ; bucket public ; coordonnées GPS dans les métadonnées d’une photo ; URL de lecture dans les logs | 7, 8, 9 | Vérifier l’organisation du fichier à chaque lecture, buckets privés avec blocage de l’accès public, URL de lecture courte, suppression des métadonnées EXIF, pas d’URL présignée dans les logs |
| **D**enial of service (déni de service) | Fichiers énormes, milliers d’envois, archive zip qui se décompresse en 100 Go | 1, 3, 4 | Taille maximale imposée par le stockage, <span class="term" data-term="rate-limit">limite de débit</span> et quota par utilisateur, limites de décompression dans le scanner, suppression automatique de la quarantaine après 24 h |
| **E**levation of privilege (élévation) | Un SVG ou un HTML contenant du script, servi depuis le domaine de l’application, devient une faille <span class="term" data-term="xss">XSS</span> ; une faille dans la bibliothèque d’images donne la main sur le scanner | 4, 9 | Liste blanche de types vérifiés par les <span class="term" data-term="magic-bytes">octets magiques</span>, téléchargement servi depuis un autre domaine avec `Content-Disposition: attachment` et `X-Content-Type-Options: nosniff`, scanner isolé avec le <span class="term" data-term="least-privilege">moindre privilège</span> |

Les deux en-têtes de la dernière ligne, sur la réponse de `GET /files/id` :

``` { .http .ex-ref title="Référence · en-têtes de téléchargement" }
HTTP/1.1 200 OK
Content-Type: image/svg+xml
Content-Disposition: attachment; filename="logo.svg"
X-Content-Type-Options: nosniff
```

| En-tête | Sans | Avec |
|---|---|---|
| `Content-Disposition: attachment` | Le navigateur affiche le SVG dans l’onglet, son `<script>` s’exécute avec les droits du domaine qui le sert | Le navigateur enregistre le fichier sans l’afficher, rien ne s’exécute |
| `X-Content-Type-Options: nosniff` | Le navigateur peut deviner le type d’après le contenu (« <span class="term" data-term="mime-sniffing">MIME sniffing</span> ») : un fichier déclaré `text/plain` qui ressemble à du HTML risque d’être rendu comme une page | Le navigateur s’en tient au `Content-Type` déclaré et refuse de charger comme script ou feuille de style une ressource au type incohérent |

Comportement des navigateurs à vérifier sur la documentation MDN de chaque en-tête. Ces en-têtes ne remplacent pas le domaine séparé : ils limitent les dégâts si un fichier piégé passe le scanner.

#### 3. Le code des deux points critiques

La taille maximale doit être imposée **par le stockage**, pas seulement vérifiée par l’API, puisque le fichier ne passe pas par l’API. Avec S3, un « presigned POST » accepte une condition de taille (exemple avec boto3) :

``` { .python .ex-good title="Recommandé · upload.py" }
--8<-- "software-architect/10-upload-guard/fr/upload.py"
```

Une URL présignée en `PUT` ne permet pas de fixer une plage de taille (on peut seulement signer une taille exacte, à vérifier selon le fournisseur) : c’est pour cela que je choisirais le POST ici.

Le scanner ne fait jamais confiance au type déclaré. Il lit les premiers octets du fichier :

``` { .python .ex-good title="Recommandé · scanner.py" }
--8<-- "software-architect/10-upload-guard/fr/scanner.py"
```

Puis l’antivirus (par exemple ClamAV, logiciel libre), puis la copie dans le bucket sain. Le statut `pending`, `clean` ou `rejected` est stocké en base, et `GET /files/id` refuse tout fichier qui n’est pas `clean`.

#### 4. Prioriser

Toutes les menaces ne se valent pas. Je classerais par probabilité × impact :

1. **BOLA sur le téléchargement** : très probable (il suffit de changer un identifiant), impact fort (fuite entre clients). C’est le premier risque de l’OWASP API Security Top 10 (édition 2023). Test automatique obligatoire.
2. **Fichier actif servi depuis le domaine de l’application** : XSS stockée, impact fort.
3. **Taille et quotas** : facile à exploiter, coût cloud et panne.
4. **Malware** : impact sur les autres utilisateurs qui téléchargent.
5. **Contestation** : le journal d’audit, peu coûteux s’il est prévu dès le départ.

#### Ce qu’un Software Architect doit ajouter

- Garder le modèle dans le dépôt, à côté du code, et le relire à chaque changement du flux (nouveau type de fichier, partage public). Adam Shostack, « Threat Modeling: Designing for Security » (2014), résume la démarche en quatre questions : que construit-on, qu’est-ce qui peut mal tourner, que fait-on, a-t-on bien travaillé ?
- Transformer chaque protection en critère d’acceptation testable (« un utilisateur de l’organisation B reçoit 404 sur un fichier de l’organisation A »).
- S’appuyer sur l’OWASP File Upload Cheat Sheet (date de mise à jour non indiquée, à vérifier) pour la liste complète.

#### Réponse orale possible

> « Je dessine d’abord le flux : le client demande une URL présignée, envoie le fichier dans un bucket de quarantaine, un worker le scanne et le copie dans un bucket sain, et la lecture passe par l’API qui donne une URL courte. Puis je passe STRIDE sur chaque flèche. Les deux risques prioritaires sont l’accès au fichier d’une autre organisation en changeant l’identifiant, et un fichier actif comme un SVG servi depuis notre domaine. J’impose la taille par le stockage avec un presigned POST, je vérifie le type réel par les premiers octets, et je sers les téléchargements depuis un autre domaine en pièce jointe. Chaque protection devient un test. »

<div class="exec-run" data-exercise="software-architect/10-upload-guard"></div>

---

## Exercice 11. Écrire une fitness function qui protège les dépendances entre couches

### En clair

**La situation.** Dans un service organisé en couches, le cœur métier ne doit dépendre ni de la base de données ni du framework web. Pourtant, en revue, ces imports interdits reviennent sans cesse. J'écris un test automatique qui fait échouer la CI dès qu'un tel import apparaît, puis j'explique comment l'introduire dans un code qui en contient déjà 37.

**Les mots à connaître.**

- **Architecture hexagonale** : le métier au centre, la technique (base, HTTP) autour, branchée par des prises standard. Le centre ne connaît pas la technique.
- **Fitness function** : un test automatique qui vérifie une règle d'architecture, comme un test unitaire vérifie une règle métier.
- **Port** : une interface déclarée par le métier, par exemple « je dois pouvoir enregistrer une commande », sans dire comment.
- **Adaptateur** : le code technique qui réalise un port, par exemple avec SQLAlchemy.
- **Inversion des dépendances** : c'est la technique qui dépend du métier, jamais l'inverse.
- **Gel des violations** (*freeze*) : enregistrer les violations déjà présentes pour ne bloquer que les nouvelles.

!!! noob "As noob"
    C'est une prise électrique murale. L'appareil déclare la prise dont il a besoin, et peu importe la centrale qui produit le courant derrière le mur. La fitness function est le contrôle de l'électricien à chaque chantier : un appareil câblé en direct sur la centrale, et le chantier est refusé. **La règle d'architecture devient un test qui casse, pas une phrase dans un wiki.**

**Ce que le recruteur regarde.** Une règle écrite d'abord en phrase, un test qui casse vraiment, une introduction réaliste dans un code existant, et la correction d'une violation par un port.

### Énoncé

Le service `orders` suit une <span class="term" data-term="hexagonal-architecture">architecture hexagonale</span> (Alistair Cockburn, 2005). En revue, on retrouve régulièrement des imports de la base de données ou du framework HTTP dans le domaine (SQLAlchemy, requests, FastAPI). Je dois écrire, en 30 minutes, en Python (import-linter) ou en Java (ArchUnit), un test automatique qui fait échouer la CI quand la règle est violée, puis expliquer comment l’introduire dans un code qui a déjà des violations (37 aujourd'hui, exemple).

Structure du code :

``` { .text .ex-illus title="Illustration · arborescence du service" }
orders/
├── domain/          # entités, règles métier, ports (interfaces)
├── application/     # cas d’usage, orchestre le domaine
├── infrastructure/  # adaptateurs : base, broker, clients HTTP
└── http/            # contrôleurs, point d’entrée
```

**À relire** : [Fitness functions](../../knowledge/architecture.md#fitness-functions), [Architecture hexagonale et clean architecture](../../knowledge/architecture.md#architecture-hexagonale-et-clean-architecture), [D : inversion des dépendances](../../knowledge/principes-conception.md#d-inversion-des-dependances)

### Corrigé attendu

#### 1. Écrire les règles en phrases d’abord

Une <span class="term" data-term="fitness-function">fitness function</span> (Neal Ford, Rebecca Parsons et Patrick Kua, « Building Evolutionary Architectures », 2017, 2e édition 2023) est une vérification automatique d’une caractéristique de l’architecture. Ici, c’est une <span class="term" data-term="architecture-rule">règle d’architecture</span> sur le sens des dépendances :

1. `domain` n’importe ni `application`, ni `infrastructure`, ni `http`, ni les bibliothèques techniques (SQLAlchemy, requests, FastAPI).
2. `application` n’importe ni `infrastructure` ni `http`.
3. `infrastructure` peut importer `domain` : c’est l’adaptateur qui implémente le port (<span class="term" data-term="dependency-inversion">inversion des dépendances</span>).

#### 2. Le code de la règle

=== "Python"

    Avec import-linter, dans `pyproject.toml` :

    ``` { .toml .ex-good title="Recommandé · pyproject.toml" }
    --8<-- "software-architect/11-fitness-function/fr/pyproject.toml"
    ```

    Et un test pytest, pour que la règle tourne avec les autres tests et soit visible dans le rapport :

    ``` { .python .ex-good title="Recommandé · test_architecture.py" }
    --8<-- "software-architect/11-fitness-function/fr/test_architecture.py"
    ```

=== "Java"

    Avec ArchUnit et JUnit 5, dans `src/test/java` :

    ``` { .java .ex-good title="Recommandé" }
    import com.tngtech.archunit.core.importer.ImportOption;
    import com.tngtech.archunit.junit.AnalyzeClasses;
    import com.tngtech.archunit.junit.ArchTest;
    import com.tngtech.archunit.lang.ArchRule;

    import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
    import static com.tngtech.archunit.library.Architectures.layeredArchitecture;

    // Bien : analyser le code de production, pas les tests
    @AnalyzeClasses(
        packages = "com.example.orders",
        importOptions = ImportOption.DoNotIncludeTests.class)
    class ArchitectureTest {

        // Bien : les couches dans un seul sens
        @ArchTest
        static final ArchRule layersGoOneWay = layeredArchitecture()
            .consideringOnlyDependenciesInLayers()
            .layer("Http").definedBy("..http..")
            .layer("Application").definedBy("..application..")
            .layer("Domain").definedBy("..domain..")
            .layer("Infrastructure").definedBy("..infrastructure..")
            .whereLayer("Http").mayNotBeAccessedByAnyLayer()
            .whereLayer("Application").mayOnlyBeAccessedByLayers("Http")
            .whereLayer("Infrastructure").mayNotBeAccessedByAnyLayer();

        // Bien : aucune dépendance technique dans le domaine
        @ArchTest
        static final ArchRule domainHasNoTechnicalDependency = noClasses()
            .that().resideInAnyPackage("..domain..", "..application..")
            .should().dependOnClassesThat().resideInAnyPackage(
                "..infrastructure..",
                "jakarta.persistence..",
                "org.springframework..");
    }
    ```

Points à expliquer :

- **Le câblage** : il faut bien un endroit qui connaît à la fois l’adaptateur et le port (la configuration Spring, ou la fonction qui construit l’application en Python). Ce point d’assemblage est hors des couches contrôlées, ou déclaré explicitement comme exception.
- **Tester la règle elle-même** : ajouter volontairement `from orders.infrastructure.db import Session` dans `orders/domain/order.py`, vérifier que le test échoue avec un message lisible, puis retirer l’import. Une règle qui ne casse jamais ne protège rien.
- **Syntaxe à vérifier** selon la version d’import-linter et d’ArchUnit (exemple écrit pour ArchUnit 1.x).

#### 3. L’introduire dans un code qui a déjà des violations

Si le code compte déjà 37 violations (exemple), la règle ne peut pas être bloquante dès le premier jour. On fige l’existant et on interdit les nouvelles :

=== "Python"

    ``` { .toml .ex-good title="Recommandé · legacy/pyproject.toml" }
    --8<-- "software-architect/11-fitness-function/fr/legacy/pyproject.toml"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommandé" }
    import static com.tngtech.archunit.library.freeze.FreezingArchRule.freeze;

    // Bien : freeze enregistre l'existant et ne bloque que les nouvelles violations
    @ArchTest
    static final ArchRule domainHasNoTechnicalDependency = freeze(
        noClasses()
            .that().resideInAnyPackage("..domain..", "..application..")
            .should().dependOnClassesThat().resideInAnyPackage(
                "..infrastructure..", "jakarta.persistence.."));
    ```

La liste des exceptions est versionnée dans le dépôt : elle ne doit que diminuer. Je suivrais sa taille comme un indicateur, et chaque correction retire une ligne. `FreezingArchRule` d’ArchUnit enregistre les violations existantes dans un fichier et ne fait échouer que les nouvelles.

#### 4. Corriger une violation : passer par un port

La violation typique, à éviter : le domaine importe SQLAlchemy, donc tester une règle métier demande une base, et changer d'ORM touche au métier.

``` { .python .ex-bad title="À éviter" }
# orders/domain/order.py
# À éviter : le domaine importe la technique et valide la transaction
from sqlalchemy.orm import Session


def confirm(order, session: Session) -> None:
    order.status = "confirmed"
    session.commit()
```

La correction : le domaine déclare un port, l'infrastructure le fournit.

``` { .python .ex-good title="Recommandé · ports.py" }
--8<-- "software-architect/11-fitness-function/fr/orders/domain/ports.py"
```

``` { .python .ex-good title="Recommandé · sql_order_repository.py" }
--8<-- "software-architect/11-fitness-function/fr/orders/infrastructure/sql_order_repository.py"
```

Le domaine déclare ce dont il a besoin (`OrderRepository`), l’infrastructure le fournit. La flèche d’import va de l’infrastructure vers le domaine, jamais l’inverse.

#### Ce qu’un Software Architect doit ajouter

- Mettre la règle dans le <span class="term" data-term="ci-pipeline">pipeline CI</span> comme <span class="term" data-term="quality-gate">quality gate</span> bloquante, et la documenter dans l’ADR qui a choisi l’architecture hexagonale : la règle est la décision, rendue exécutable.
- Ne pas en écrire trop : trois ou quatre règles qui protègent les décisions importantes valent mieux que trente qui figent des détails.
- Réutiliser le même principe pour d’autres caractéristiques : un test de performance avec seuil, un contrôle de taille d’image Docker, un test de contrat d’API sont aussi des fitness functions.

#### Réponse orale possible

> « J’écris d’abord la règle en une phrase : le domaine et l’application n’importent rien de technique, et l’infrastructure dépend du domaine, pas l’inverse. En Python, je la traduis en contrats import-linter, lancés par un test pytest en CI ; en Java, en règles ArchUnit. Je vérifie que la règle casse vraiment en ajoutant un import interdit. Si le code a déjà des violations, je les fige dans une liste d’exceptions versionnée qui ne peut que diminuer, et la règle bloque uniquement les nouvelles. Pour corriger une violation, le domaine déclare un port et l’infrastructure fournit l’adaptateur. »

<div class="exec-run" data-exercise="software-architect/11-fitness-function"></div>

---

## Exercice 12. Arbitrer un coût : passer en multi-région ou non ?

### En clair

**La situation.** Après une grosse panne chez un fournisseur cloud, la direction demande s'il faut dupliquer le service dans une deuxième région. Je chiffre ce qu'une panne coûte vraiment, je compare avec le prix de chaque option, et je présente la recommandation en une page, sans jargon.

**Les mots à connaître.**

- **Région** : un groupe de centres de données dans une même zone géographique. Une panne de région arrête tout ce qui y tourne.
- **RTO** : la durée maximale acceptée pour revenir en service après une panne.
- **RPO** : la quantité maximale de données que j'accepte de perdre, comptée en temps, par exemple « la dernière heure ».
- **Warm standby** : une copie réduite du service, allumée dans une autre région et agrandie au moment de la bascule.
- **Actif-actif** : deux régions qui servent les clients en même temps.
- **Perte annuelle attendue** : coût d'une panne × nombre de pannes par an, pour comparer avec un coût annuel.

!!! noob "As noob"
    C'est décider d'assurer une maison. Si la prime annuelle coûte dix fois les dégâts attendus en moyenne, je ne la prends pas, sauf si un seul sinistre pouvait me ruiner : là, je raisonne sur le pire cas. Et une assurance incendie ne protège pas d'un dégât des eaux, comme une deuxième région ne protège pas d'un mauvais déploiement. **Je compare le prix de la protection au coût réel du risque, en disant ce qu'elle couvre et ce qu'elle ne couvre pas.**

**Ce que le recruteur regarde.** Les bonnes questions avant le calcul (contre quoi, quel RTO et quel RPO), un chiffrage simple et honnête, et une note qu'un comité non technique peut lire et valider.

### Énoncé

Après la panne régionale très médiatisée d’un fournisseur cloud, le comité de direction demande : « Faut-il passer `orders-service` en multi-région ? ». Aujourd’hui, le service tourne dans une région, sur trois zones, avec une disponibilité mesurée de 99,95 %. **Tous les montants sont des exemples.**

**Ce qu'on me demande**, en 45 minutes : le coût d'une panne, la comparaison chiffrée des options, et une note d'une page qui présente la décision à des personnes non techniques.

| Donnée (exemple) | Valeur |
|---|---|
| Chiffre d’affaires passant par le service | 50 M€ par an |
| Coût actuel de l’infrastructure | 400 k€ par an |
| Part des ventes perdues pendant une panne (le reste revient plus tard) | 50 % |
| Coût fixe d’un incident majeur (support, pénalités, communication) | 20 k€ |
| Durée d'une panne régionale, d'après les post-mortems publics du fournisseur | 6 h |
| Fréquence d'une panne régionale chez ce fournisseur | une tous les 3 ans |
| Poids d'une heure ouvrée par rapport à l'heure moyenne (les ventes se font en journée) | × 1,5 |

**À relire** : [RTO et RPO](../../knowledge/architecture.md#rto-et-rpo), [Stratégies de reprise](../../knowledge/architecture.md#strategies-de-reprise), [CAP et PACELC](../../knowledge/architecture.md#cap-et-pacelc), [Présenter un compromis technique en termes métier](../../knowledge/culture-entreprise.md#presenter-un-compromis-technique-en-termes-metier)

### Corrigé attendu

#### 1. Poser les deux questions avant de chiffrer

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- **Contre quoi veut-on se protéger ?** Une panne de zone (déjà couverte par les trois zones), une panne de région entière, une perte de données (erreur humaine, rançongiciel), ou une exigence légale ? Ce ne sont pas les mêmes réponses. (Le comité pense à une panne de région comme celle de l'actualité. Aucune obligation légale ou contractuelle connue, et tous les clients sont en Europe.)
- **Combien de temps peut-on être arrêté, et combien de données peut-on perdre ?** C’est le <span class="term" data-term="rto">RTO</span> (durée maximale pour revenir en service) et le <span class="term" data-term="rpo">RPO</span> (quantité maximale de données perdues, exprimée en durée). C’est au métier de les fixer, avec leur prix en face. (Personne ne les a jamais fixés : le comité attend ma proposition, avec son prix.)

Une précision qui surprend souvent : **le multi-région ne protège pas de tout**. Un mauvais déploiement est déployé dans les deux régions, une suppression de données est répliquée en quelques millisecondes, et certains services du fournisseur sont globaux (identité, DNS). Contre la corruption de données, ce sont les sauvegardes qui protègent, pas une deuxième région.

#### 2. Chiffrer le coût d’une panne

| Grandeur | Calcul | Résultat (exemple) |
|---|---|---|
| Chiffre d’affaires moyen par heure | 50 M€ / 8 760 h | ≈ 5 700 €/h |
| Pondération heures ouvrées (les pannes en journée coûtent plus) | × 1,5 | ≈ 8 600 €/h |
| <span class="term" data-term="cost-of-downtime">Coût d’indisponibilité</span> réel (50 % des ventes perdues) | 8 600 × 0,5 | ≈ 4 300 €/h |
| Panne régionale de 6 h | 6 × 4 300 + 20 000 | ≈ 46 k€ par incident |
| Fréquence supposée d’une panne régionale | 1 tous les 3 ans | 0,33 par an |
| **Perte annuelle attendue** | 0,33 × 46 k€ | **≈ 15 k€ par an** |

[À prendre avec précaution : il n’existe pas de statistique officielle de fréquence des pannes régionales par fournisseur. La fréquence et la durée viennent ici d’une lecture des post-mortems publics, à refaire pour le fournisseur réel.]

#### 3. Comparer les options

Les quatre stratégies classiques sont décrites dans le livre blanc AWS « Disaster Recovery of Workloads on AWS: Recovery in the Cloud » (2021, à vérifier), et s’appliquent à tous les fournisseurs.

| Option | Principe | RPO typique | RTO typique | Surcoût infra (exemple) | Protège contre |
|---|---|---|---|---|---|
| Sauvegarde et restauration | Sauvegardes copiées dans une autre région, infrastructure recréée par <span class="term" data-term="infrastructure-as-code">infrastructure as code</span> | Heures | Heures à 1 jour | + 3 %, ≈ 12 k€ | Perte de région définitive, corruption, rançongiciel |
| <span class="term" data-term="pilot-light">Pilot light</span> | Base répliquée en continu dans la 2e région, serveurs applicatifs éteints | Minutes | Dizaines de minutes à quelques heures | + 10 %, ≈ 40 k€ | Panne régionale longue |
| <span class="term" data-term="warm-standby">Warm standby</span> | Copie complète réduite et allumée dans la 2e région, agrandie au moment de la bascule | Secondes à minutes | Minutes | + 35 %, ≈ 140 k€ | Panne régionale de quelques heures |
| <span class="term" data-term="active-active">Actif-actif</span> | Les deux régions servent du trafic en permanence | Proche de 0 à quelques secondes | Proche de 0 à quelques minutes | + 90 %, ≈ 360 k€, plus ≈ 200 k€ de travail d’ingénierie une fois | Panne régionale, et latence pour des clients éloignés |

[À prendre avec précaution : les RPO et RTO dépendent de l’implémentation et doivent être mesurés par un exercice de bascule réel. Les surcoûts sont des ordres de grandeur d’exemple.]

Le seuil de rentabilité se calcule simplement : le warm standby coûte 140 k€ par an, une heure de panne coûte 4 300 €. Il faudrait éviter **environ 33 heures de panne régionale par an** pour qu’il se rembourse, alors que l’hypothèse en donne 2 en moyenne.

#### 4. Ce que cache l’actif-actif

C’est l’option la plus demandée et la plus difficile, car c’est un problème de système distribué :

- **Le théorème <span class="term" data-term="cap-theorem">CAP</span>** (Eric Brewer, 2000, démontré par Seth Gilbert et Nancy Lynch, 2002) : si le lien entre les régions est coupé, chaque région ne sait plus ce que fait l’autre. Elle doit choisir : refuser les écritures pour rester cohérente, ou les accepter pour rester disponible, quitte à ce que les deux régions divergent. Le modèle PACELC (Daniel Abadi, 2012) ajoute : même sans coupure, il faut choisir entre latence et cohérence, car attendre la confirmation de l’autre région prend du temps.
- **La réplication synchrone entre régions** ajoute un aller-retour réseau à chaque écriture (environ 10 à 20 ms entre deux régions européennes voisines, 70 à 100 ms entre l’Europe et la côte est des États-Unis, ordres de grandeur à mesurer). La réplication asynchrone évite ce coût mais perd les dernières écritures en cas de bascule (RPO non nul).
- **Les conflits d’écriture** : si la même commande est modifiée dans les deux régions, « la dernière écriture gagne » perd silencieusement une modification. La solution habituelle est qu’une seule région soit propriétaire de chaque entité (par exemple par client), ce qui demande de revoir le modèle de données.
- **La bascule elle-même** : éviter le <span class="term" data-term="split-brain">split-brain</span>, compter avec le TTL DNS et les clients qui gardent l’ancienne adresse, et vérifier que la région de secours aura de la capacité alors que tous les clients du fournisseur basculent en même temps. Une bascule jamais testée ne marche pas le jour venu.

```mermaid
flowchart LR
    users["Clients"] --> dns["DNS avec contrôle de santé"]
    dns -- "trafic normal" --> a["Région A : active<br/>3 zones, 100 % de capacité"]
    dns -. "après bascule" .-> b["Région B : warm standby<br/>25 % de capacité, agrandie à la bascule"]
    a -- "réplication asynchrone<br/>RPO de quelques secondes" --> b
```

#### 5. Présenter la décision à des non-techniques

Une page, sans jargon, avec le chiffre en premier :

``` { .text .ex-illus title="Illustration · note d'une page" }
Question : faut-il doubler notre infrastructure dans une deuxième région ?

Recommandation : non pour l'instant. Oui pour des sauvegardes
dans une deuxième région (12 k€ par an).

Pourquoi :
- Une panne de région nous coûterait environ 46 k€ (6 heures, ventes
  perdues et support). Si elle arrive une fois tous les trois ans, cela
  représente environ 15 k€ par an.
- Repartir en quelques minutes dans une autre région coûte 140 k€
  par an, environ 10 fois ce qu'on éviterait.
- Nos pannes des deux dernières années (à reprendre de l'historique
  réel) venaient de nos déploiements, pas du fournisseur. Une deuxième
  région ne les aurait pas évitées.

Ce que nous acceptons : en cas de panne de région, jusqu'à 6 heures
d'arrêt (on attend le fournisseur). En cas de destruction de la
région, jusqu'à 24 heures pour repartir, avec au plus 1 heure de
données perdues.

Ce qui changerait la décision : une obligation légale ou contractuelle,
un chiffre d'affaires par heure 10 fois plus élevé, ou des clients sur
un autre continent. Nous revoyons ce choix chaque année.
```

L’espérance de perte ne suffit pas toujours : si une seule panne longue pouvait mettre l’entreprise en danger (contrat perdu, sanction), on raisonne comme pour une assurance, sur le pire cas et pas sur la moyenne. Et une obligation réglementaire peut trancher indépendamment du calcul : par exemple le règlement européen DORA (Digital Operational Resilience Act, règlement (UE) 2022/2554, applicable depuis janvier 2025) pour les entités financières.

#### Ce qu’un Software Architect doit ajouter

- Faire valider par écrit le RTO et le RPO acceptés : c’est un risque accepté par le métier, pas une décision technique cachée.
- Tester la sauvegarde et restauration chaque trimestre, chronomètre en main : le RTO réel est celui de l’exercice, pas celui du document.
- Investir d’abord là où les pannes arrivent vraiment : déploiements progressifs, <span class="term" data-term="feature-flag">feature flags</span>, temps de rétablissement (<span class="term" data-term="mttr">MTTR</span>).

#### Réponse orale possible

> « Je demande d’abord contre quoi on veut se protéger, et quel RTO et RPO le métier accepte. Puis je chiffre : une heure de panne nous coûte environ 4 300 €, une panne régionale de six heures environ 46 k€, et à une tous les trois ans, cela fait 15 k€ par an. En face, un warm standby coûte 140 k€ par an et l’actif-actif plus du double, avec des problèmes de cohérence entre régions qui touchent le modèle de données. Je recommanderais donc des sauvegardes dans une autre région, testées chaque trimestre, et j’écrirais ce que l’on accepte et ce qui ferait changer la décision : une obligation légale, des pénalités contractuelles ou des clients sur un autre continent. »

---

## Mesurer le succès

Je sais que ma préparation marche quand je finis un exercice dans le temps, à voix haute, sans relire le corrigé. Avant de commencer, je note une base : je fais deux exercices chronométrés à froid (par exemple le raccourcisseur d'URL et la revue de points de défaillance unique) et je relève le temps passé et les étapes oubliées (hypothèses non annoncées, compromis non nommé, limites non dites). Je refais la même mesure deux semaines plus tard sur deux autres exercices. La métrique garde-fou est le temps de préparation : si je passe mes soirées à apprendre des corrigés par cœur, je récite au lieu de raisonner, et le recruteur le voit dès qu'il change une hypothèse.

Je suis un <span class="term" data-term="sli">SLI</span> (le chiffre mesuré), je me fixe un <span class="term" data-term="slo">SLO</span> (ma cible interne), et le <span class="term" data-term="sla">SLA</span> (la promesse contractuelle faite à un client) n'a pas de sens ici.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| faire chaque exercice chronométré, à voix haute | part des exercices finis en 45 minutes | 10 exercices sur 12 | sans objet : pas de contrat externe |
| annoncer les hypothèses et les ordres de grandeur avant de dessiner | part des exercices où les chiffres sont posés dans les 10 premières minutes | 100 % des exercices de conception | sans objet : pas de contrat externe |
| nommer l'option écartée à chaque choix fort | nombre de compromis nommés par exercice, relevés en me réécoutant | au moins trois par exercice | sans objet : pas de contrat externe |
| dire ce que je ne ferais pas et ce qui casse à dix fois la charge | part des exercices terminés par les limites | 100 % | sans objet : pas de contrat externe |
| refaire un exercice raté une semaine plus tard | temps gagné entre le premier et le second essai | au moins 10 minutes de moins | sans objet : pas de contrat externe |

[À prendre avec précaution : ordres de grandeur d'exemple, à ajuster à mon niveau de départ et au format annoncé par le recruteur]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Dessiner tout de suite** : je trace des boîtes avant d'avoir posé les attributs de qualité. | Je ne peux justifier aucun choix, et le recruteur me demande « pourquoi ? » à chaque flèche. | Je clarifie le besoin et j'écris les attributs de qualité au tableau d'abord ([Comment utiliser cette page](#comment-utiliser-cette-page)). |
| **Calculer sans hypothèses** : j'annonce « 10 000 requêtes par seconde » sans dire d'où vient le chiffre. | Le recruteur change une hypothèse et je ne sais plus refaire le calcul. | J'écris chaque hypothèse dans un tableau avant de calculer, comme dans l'[estimation de capacité](#exercice-7-estimation-de-capacite-un-service-de-notifications-pour-10-millions-dutilisateurs). |
| **Sur-concevoir pour impressionner** : j'ajoute microservices, Kafka et sharding dès la première version. | Je montre que je ne sais pas refuser une complexité, alors que 40 écritures par seconde tiennent dans une base. | Je commence par la version la plus simple et je dis ce que je ne ferais pas ([Exercice 1](#exercice-1-concevoir-un-raccourcisseur-durl)). |
| **Oublier les pannes** : mon schéma ne parle que du cas nominal. | Le recruteur coupe la base ou le prestataire de paiement, et mon système tombe en entier. | Je cherche les points de défaillance unique et je calcule la disponibilité composée ([Exercice 8](#exercice-8-revue-darchitecture-trouver-les-points-de-defaillance-unique)). |
| **Réciter le corrigé** : j'apprends ces réponses par cœur. | Je bloque dès que l'énoncé diffère un peu, et ma réponse sonne apprise. | Je refais chaque exercice avec d'autres chiffres et je compare mon raisonnement au corrigé, pas mes mots. |
| **Décider seul ce qui revient au métier** : je fixe le RTO, la durée de conservation ou le comportement dégradé moi-même. | Je cache un risque que le métier n'a jamais accepté. | Je pose la question et je fais valider par écrit, comme dans le [choix multi-région](#exercice-12-arbitrer-un-cout-passer-en-multi-region-ou-non). |
| **Coder sans test** : je montre une saga ou un client résilient sans dire comment je le vérifie. | Le recruteur ne sait pas si je maîtrise le cas d'échec, qui est tout l'intérêt du code. | Je cite le scénario d'échec testé en priorité, comme l'arrêt entre l'appel au paiement et la sauvegarde de l'état ([Exercice 5](#exercice-5-saga-de-commande-paiement-stock-livraison-et-compensations)). |
