# Entretien Data Analyst : les questions

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : data analyst, analyste qualité des données, analyste en contrôle du reporting réglementaire, business analyst qui se tourne vers la donnée, QA qui vise un poste data.
    - **Usages** : je prépare un entretien de data analyst dans une équipe de contrôle de la donnée et je veux la liste des questions avec un plan de réponse ; la veille, je relis un seul thème, comme la réconciliation ; je cherche quelle page Knowledge explique une notion que je veux citer, comme les dimensions de la qualité ; je prépare une histoire vécue par thème, comme une anomalie dont j'ai trouvé la cause.

Cette page liste, thème par thème, les questions qu'on pose à un <span class="term" data-term="data-analyst">data analyst</span>, telles que le recruteur les formule. Elle vise surtout les postes de **contrôle de la qualité des données**, par exemple dans une équipe qui garantit les rapports réglementaires d'une banque (EMIR, MiFIR, SFTR) : environ deux tiers d'investigation d'anomalies, le reste en conception de contrôles, scripts Python et recette. Pour chaque question, je lis le plan de réponse (quelques lignes, à la première personne), puis j'ouvre la section Knowledge liée, qui donne l'explication complète, les exemples et les pièges. Le plan ne se récite pas : il sert à structurer **une histoire vécue**, avec mes propres chiffres. Quand je n'ai pas vécu un cas, je le présente comme un scénario et j'explique mon raisonnement.

Un entretien de data analyst mêle des questions de comportement (« racontez-moi une anomalie difficile »), des questions techniques (SQL, Python, qualité des données) et souvent un exercice en direct : une requête à écrire, un fichier à analyser, une anomalie à investiguer. La banque `my-bank`, ses applications (`trade-store`, la base des transactions ; `report-builder`, qui fabrique les rapports ; `ctrl-hub`, l'outil de contrôle), les personnes (ada l'analyste, grace la responsable IT, alan le middle office, katherine la conformité) et tous les chiffres sont des exemples inventés. Les exercices en direct, avec requêtes, scripts et documents corrigés, sont dans [Entretien Data Analyst : les exercices](exercices.md).

## Le rôle de data analyst

### « Qu'est-ce qu'un data analyst, et en quoi diffère-t-il d'un data engineer ou d'un data scientist ? »

- Le data analyst répond à des questions avec les données existantes : il interroge, compare, explique un écart et le rend compréhensible pour quelqu'un qui décide.
- Le data engineer construit et fait tourner les tuyaux qui transportent les données ; le data scientist construit des modèles qui prédisent.
- Dans une équipe de contrôle, l'analyste est le premier à voir une anomalie et le dernier à vérifier qu'elle est corrigée ; il ne corrige pas lui-même les systèmes des autres.
- Exemple : je ne réponds pas de « la requête tourne », mais de « le régulateur reçoit des montants justes, et on le prouve chaque jour ».

**À relire** : [Contrôler la qualité de la donnée](../../knowledge/donnees-decision.md#controler-la-qualite-de-la-donnee), [Plateforme de données](../../knowledge/donnees-decision.md#plateforme-de-donnees), [Data science et modèles prédictifs](../../knowledge/donnees-decision.md#data-science-et-modeles-predictifs)

### « Pourquoi le contrôle de la donnée réglementaire ? », « Que sais-tu de notre métier ? »

- Je montre que je comprends l'enjeu : le régulateur ne voit le marché qu'à travers ces déclarations, donc une ligne fausse est un trou dans sa vision.
- Je cite les régimes de l'équipe et ce qu'ils couvrent : EMIR pour les dérivés, MiFIR pour les transactions sur titres, SFTR pour les financements de titres, MMSR pour le marché monétaire.
- Je relie à mon goût du métier : chercher une cause, prouver par les données, faire bouger plusieurs équipes.
- Je n'invente pas une expérience de la finance que je n'ai pas : je dis ce que j'ai appris et ce que je transpose.

**À relire** : [Pourquoi ces rapports existent](../../knowledge/reporting-reglementaire.md#pourquoi-ces-rapports-existent), [Les principaux régimes](../../knowledge/reporting-reglementaire.md#les-principaux-regimes)

## SQL

### « Quelle différence entre INNER JOIN et LEFT JOIN ? Comment trouves-tu les transactions absentes du rapport ? »

- `INNER JOIN` garde ce qui existe des deux côtés ; `LEFT JOIN` garde toute la table de gauche, avec des `NULL` quand rien ne correspond.
- Pour trouver ce qui manque : `LEFT JOIN` du rapport sur la source, puis `WHERE r.trade_id IS NULL`.
- Pour une réconciliation complète (manquantes et en trop), `FULL OUTER JOIN` et un statut par ligne.
- Je dis combien de lignes renvoie chaque requête sur un petit exemple, c'est ce que le recruteur vérifie.

**À relire** : [Trouver ce qui manque](../../knowledge/sql.md#trouver-ce-qui-manque-left-join-is-null), [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources), [Exercice 1](exercices.md#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)

### « Comment trouves-tu des doublons ? », « Comment gardes-tu la dernière version de chaque transaction ? »

- Doublons : `GROUP BY` sur la clé métier, `HAVING COUNT(*) > 1`, puis je lis les lignes pour savoir si c'est un vrai doublon ou deux versions.
- Dernière version : `ROW_NUMBER() OVER (PARTITION BY trade_id ORDER BY version DESC)` dans une CTE, puis `WHERE rn = 1`.
- Je précise que `WHERE` ne peut pas filtrer directement sur le rang, d'où la requête englobante.
- Je cite le piège : deux versions avec le même horodatage, donc j'ajoute un second critère de tri pour un résultat stable.

**À relire** : [Trouver des doublons](../../knowledge/sql.md#trouver-des-doublons), [Fonctions de fenêtre](../../knowledge/sql.md#fonctions-de-fenetre), [Sous-requête et CTE](../../knowledge/sql.md#sous-requete-et-cte-with), [Exercice 2](exercices.md#exercice-2-garder-la-derniere-version-de-chaque-transaction-et-trouver-les-doublons)

### « Quels pièges faussent une requête ? »

- `NULL` ne se compare pas avec `=` ni `<>` : `IS NULL`, `IS DISTINCT FROM`.
- La multiplication des lignes : une jointure sur une clé non unique double les sommes sans erreur visible.
- Les dates et fuseaux : une transaction à 23 h 30 à Paris est le lendemain en UTC, donc elle change de journée de déclaration.
- L'argent : jamais de type flottant, une tolérance écrite pour comparer deux montants calculés.

**À relire** : [NULL ne se compare pas avec =](../../knowledge/sql.md#null-ne-se-compare-pas-avec), [Le piège de la multiplication](../../knowledge/sql.md#le-piege-de-la-multiplication), [Les dates et les fuseaux horaires](../../knowledge/sql.md#les-dates-et-les-fuseaux-horaires), [L'argent](../../knowledge/sql.md#largent)

## Qualité des données et contrôles

### « Quelles sont les dimensions de la qualité des données ? »

- Je cite les six dimensions de DAMA UK (2013) : complétude, unicité, ponctualité, validité, exactitude, cohérence.
- Un exemple par dimension, tiré du métier : 40 transactions absentes du rapport (complétude), une devise `EURO` (validité), un notionnel faux mais bien formé (exactitude).
- Je souligne que la validité se contrôle facilement et l'exactitude non : il faut une source qui fait foi.

**À relire** : [Les dimensions de la qualité](../../knowledge/donnees-decision.md#les-dimensions-de-la-qualite)

### « Comment conçois-tu un nouveau contrôle ? »

- Une fiche avant le code : règle et dimension, population, source qui fait foi, seuil, gravité, propriétaire de l'anomalie, preuve qu'il marche.
- Une recette : il détecte un cas injecté et reste vert sur une journée propre.
- Une exécution à blanc de deux à quatre semaines sur les vraies données avant d'alerter qui que ce soit.
- Une revue régulière : taux de faux positifs, anomalies trouvées, retrait s'il ne sert plus.

**À relire** : [Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle), [Le cycle de vie d'un contrôle](../../knowledge/donnees-decision.md#le-cycle-de-vie-dun-controle), [Exercice 6](exercices.md#exercice-6-concevoir-et-recetter-un-nouveau-controle)

### « Comment réconcilies-tu deux sources ? »

- D'abord les totaux de contrôle (nombre de lignes, somme des notionnels par jour et par produit), puis la ligne quand ils divergent.
- Une clé de rapprochement stable, unique des deux côtés, vérifiée avant de joindre.
- Une jointure externe et quatre statuts : ok, écart, manquante, en trop ; une tolérance écrite pour les montants.
- Je finis par les totaux par statut, lisibles par quelqu'un qui n'a pas écrit la requête.

**À relire** : [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources), [Exercice 1](exercices.md#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)

### « Un contrôle génère 300 alertes par jour et l'équipe les ignore, que fais-tu ? »

- Je mesure : sur un échantillon, combien sont de vraies anomalies, combien sont des <span class="term" data-term="false-positive">faux positifs</span>, et pourquoi.
- Je corrige la règle (population mal définie, seuil trop bas, source de référence périmée) plutôt que d'augmenter le seuil au hasard.
- Je repasse en exécution à blanc le temps de valider la nouvelle version.
- Je retire le contrôle s'il ne trouve rien qu'un autre contrôle ne trouve déjà.

**À relire** : [Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle), [Le dispositif de contrôle](../../knowledge/reporting-reglementaire.md#le-dispositif-de-controle)

## Investigation d'anomalies

### « Un contrôle est en échec ce matin, que fais-tu ? »

- Je qualifie d'abord : combien de lignes, depuis quand, quel champ, déjà envoyé ou non, la cause est-elle encore active ?
- Je délimite par un `GROUP BY` (produit, client, système source, date) : la répartition dit souvent la famille de cause.
- Je suis une ligne étape par étape (source, enrichissement, mapping, fichier envoyé) jusqu'au maillon où la valeur change.
- Je cherche ce qui a changé à la date du début, puis je vérifie ma cause par une prédiction sur d'autres lignes.
- Je préviens tôt les bonnes personnes avec une phrase d'impact, avant d'avoir tout compris.

**À relire** : [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine), [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Exercice 4](exercices.md#exercice-4-enqueter-sur-un-controle-en-echec)

### « Comment trouves-tu la cause racine, et comment sais-tu que c'est la bonne ? »

- Je classe la cause dans une famille : sourcing, mapping, transformation, données de référence, horaire, saisie manuelle.
- Je demande pourquoi jusqu'à une cause qu'une équipe peut corriger (les « 5 pourquoi »), et je note aussi ce qui a laissé passer l'erreur.
- Une cause est confirmée quand elle prédit juste : toutes les lignes qu'elle explique sont touchées, les autres non.
- Je ne m'arrête pas à « quelqu'un a mal saisi » : je cherche pourquoi le système l'a permis.

**À relire** : [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine), [Trouver la cause](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable)

### « Comment évalues-tu l'impact d'une anomalie ? Comment priorises-tu ? »

- Six questions : quelle obligation, quel champ, combien de lignes, depuis quand, déjà envoyé, la cause continue-t-elle ?
- Je ne juge pas au volume : trois transactions jamais déclarées passent avant 3 000 heures arrondies.
- J'écris une phrase d'impact pour un non-spécialiste : « depuis le 2 juin, le régulateur voit nos swaps mille fois plus petits ».
- Je laisse la décision de notifier l'autorité à la conformité, avec ma qualification écrite.

**À relire** : [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Exercice 7](exercices.md#exercice-7-prioriser-un-stock-danomalies-et-suivre-le-plan-daction)

## Reporting réglementaire

### « Qu'est-ce qu'EMIR, MiFIR, SFTR ? Quelle différence ? »

- EMIR : les dérivés, déclarés en T+1 à un référentiel central, par les deux contreparties, et suivis pendant toute leur vie.
- MiFIR : les transactions sur instruments financiers, déclarées en T+1 à l'autorité, souvent via un ARM, par l'entreprise qui exécute.
- SFTR : les financements de titres (pensions, prêts de titres), déclarés en T+1 à un référentiel central.
- Je cite aussi MMSR (marché monétaire, pour la BCE) et les équivalents britanniques depuis le Brexit, en disant ce que je dois encore vérifier.

**À relire** : [Les principaux régimes](../../knowledge/reporting-reglementaire.md#les-principaux-regimes), [La chaîne d'un rapport transactionnel](../../knowledge/reporting-reglementaire.md#la-chaine-dun-rapport-transactionnel)

### « Qu'est-ce qu'un LEI, un UTI ? Pourquoi une déclaration est-elle rejetée ? »

- Le <span class="term" data-term="lei">LEI</span> identifie une entité juridique (20 caractères, ISO 17442), renouvelé chaque année ; l'<span class="term" data-term="uti">UTI</span> identifie une transaction, partagé par les deux contreparties.
- Rejets fréquents : LEI absent, mal formé ou expiré, UTI différent de celui de la contrepartie, ISIN inconnu, champ obligatoire vide, format de date.
- Je contrôle avant l'envoi : format et clé MOD 97-10 du LEI, puis son statut dans le fichier public de la GLEIF.

**À relire** : [Les identifiants qui font tomber les rapports](../../knowledge/reporting-reglementaire.md#les-identifiants-qui-font-tomber-les-rapports)

### « Une déclaration acceptée est-elle juste ? », « Tu découvres qu'un champ est faux depuis trois mois, que fais-tu ? »

- L'accusé de réception valide le format, pas la vérité : un notionnel mille fois trop petit passe.
- Je qualifie, je fais corriger à la source, puis j'envoie les corrections de l'historique par petit lot, en vérifiant les accusés.
- Je fais décider la conformité sur la notification à l'autorité.
- J'ajoute le contrôle d'exactitude qui aurait vu l'erreur le premier jour.

**À relire** : [Rejets, corrections et déclarations tardives](../../knowledge/reporting-reglementaire.md#rejets-corrections-et-declarations-tardives), [Le dispositif de contrôle](../../knowledge/reporting-reglementaire.md#le-dispositif-de-controle)

## Python et automatisation

### « Comment compares-tu deux fichiers en Python ? »

- pandas : lecture avec des types explicites (les identifiants en texte, sinon `00123` devient `123`).
- `merge(how="outer", indicator=True, validate="one_to_one")` : la jointure externe voit ce qui manque, `validate` échoue sur une clé en double au lieu de multiplier les lignes.
- Une tolérance sur les montants, et `NaN` traité à part, parce que `NaN == NaN` est faux.
- Au-delà de quelques gigaoctets, je filtre en SQL avant, ou j'utilise Polars ou DuckDB.

**À relire** : [Analyser et automatiser avec pandas](../../knowledge/donnees-decision.md#analyser-et-automatiser-avec-pandas), [Exercice 3](exercices.md#exercice-3-ecrire-un-controle-de-qualite-en-python)

### « Quel contrôle as-tu automatisé, et comment le rends-tu fiable ? »

- Je raconte un contrôle lancé à la main que j'ai transformé en script planifié, avec le temps gagné [chiffres d'exemple].
- Le script vit dans un dépôt Git, avec des tests sur un petit jeu de données qui contient les cas en erreur.
- Il tourne dans l'outil de contrôle ou l'orchestrateur, pas sur mon portable, et a un propriétaire.
- Il produit une sortie lisible : un total par statut et la liste des lignes en écart.

**À relire** : [Analyser et automatiser avec pandas](../../knowledge/donnees-decision.md#analyser-et-automatiser-avec-pandas), [Orchestrer les traitements](../../knowledge/donnees-decision.md#orchestrer-les-traitements), [Tester la qualité des données](../../knowledge/donnees-decision.md#tester-la-qualite-des-donnees)

## Expression de besoin et recette

### « Comment rédiges-tu une expression de besoin pour une équipe IT ? »

- Constat chiffré avec un exemple vérifiable, impact en une phrase, cause si je la connais.
- Le besoin écrit comme un résultat attendu, pas comme une solution technique.
- Le hors périmètre, les <span class="term" data-term="acceptance-criteria">critères d'acceptation</span> (dont la non-régression) et une échéance justifiée.
- Je la fais relire par quelqu'un qui ne connaît pas l'anomalie : s'il ne comprend pas en deux minutes, je réécris.

**À relire** : [Rédiger une expression de besoin](../../knowledge/conception-tests.md#rediger-une-expression-de-besoin), [Exercice 5](exercices.md#exercice-5-rediger-lexpression-de-besoin-dune-remediation)

### « Comment recettes-tu une correction ou un nouveau contrôle ? »

- Cas positifs : le cas du ticket est corrigé, ou détecté par le contrôle.
- Cas négatifs : rien d'autre ne change, et le contrôle reste vert sur une journée propre.
- Limites (montant nul, minuit UTC, devise sans décimales) et une journée réelle complète comparée avant et après, ligne à ligne.
- Je signe ou je refuse par écrit, avec les preuves.

**À relire** : [Recetter une correction ou un contrôle](../../knowledge/conception-tests.md#recetter-une-correction-ou-un-controle), [Tests de caractérisation et golden master](../../knowledge/conception-tests.md#tests-de-caracterisation-et-golden-master), [Exercice 6](exercices.md#exercice-6-concevoir-et-recetter-un-nouveau-controle)

## Parties prenantes et suivi

### « L'équipe IT ne priorise pas ta correction, que fais-tu ? »

- Je vérifie que ma demande est claire et que l'impact est écrit pour un non-spécialiste.
- Je chiffre le coût du retard : combien de déclarations fausses s'ajoutent chaque jour au stock à corriger.
- Je propose une solution provisoire contrôlée si elle existe, et je documente le <span class="term" data-term="accepted-risk">risque accepté</span> s'il n'y en a pas.
- J'escalade par le circuit prévu (comité de suivi, responsable du régime), avec les faits, pas contre une personne.

**À relire** : [Cartographier et aligner les parties prenantes](../../knowledge/product-management.md#cartographier-et-aligner-les-parties-prenantes), [Communiquer un compromis](../../knowledge/product-management.md#communiquer-un-compromis), [Dérogation datée et acceptation du risque](../../knowledge/qualite.md#derogation-datee-et-acceptation-du-risque)

### « Comment coordonnes-tu IT, front office, middle office et conformité ? », « Comment suis-tu un plan d'action ? »

- Je nomme qui fait quoi pour chaque anomalie (une matrice <span class="term" data-term="raci">RACI</span>) : l'IT corrige, le middle office valide la donnée, la conformité décide de la notification.
- Un plan d'action par anomalie grave : action, propriétaire, date, critère de clôture.
- Un point court et régulier, et un tableau partagé que chacun peut lire sans moi.
- Je ne clos qu'après avoir vérifié l'effet en production : le contrôle est vert plusieurs jours de suite.

**À relire** : [RACI](../../knowledge/culture-entreprise.md#raci), [Suivre les actions](../../knowledge/incidents.md#suivre-les-actions), [Exercice 7](exercices.md#exercice-7-prioriser-un-stock-danomalies-et-suivre-le-plan-daction)

### « Comment présentes-tu tes résultats à un manager pressé ? »

- La conclusion d'abord, en une phrase, puis le chiffre qui la prouve, puis ce que j'attends de lui.
- Un graphique simple : l'évolution du stock d'anomalies, ou les anomalies par cause.
- Je dis ce que je ne sais pas encore et quand je le saurai.

**À relire** : [Visualiser les données](../../knowledge/donnees-decision.md#visualiser-les-donnees), [Décider avec les données](../../knowledge/donnees-decision.md#decider-avec-les-donnees)

## Questions de comportement

### « Raconte une anomalie difficile que tu as résolue »

- J'utilise la <span class="term" data-term="star-method">méthode STAR</span> : situation, tâche, action, résultat, puis ce que j'ai appris.
- Je montre ma démarche : qualification, délimitation, une ligne suivie de bout en bout, la cause vérifiée par une prédiction.
- Je finis par la correction pérenne et le contrôle ajouté, avec un chiffre : « l'anomalie n'est jamais revenue, le contrôle a trouvé deux cas semblables le trimestre suivant » [chiffres d'exemple].

**À relire** : [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star), [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine)

### « Raconte une erreur que tu as commise »

- Un vrai cas, par exemple une requête de contrôle avec un `INNER JOIN` qui ne voyait pas les lignes manquantes.
- Comment je l'ai découverte, ce que j'ai fait tout de suite (prévenir, corriger), et ce que j'ai changé dans ma façon de faire (une recette avec un cas manquant injecté).
- Pas de faux défaut : le recruteur cherche quelqu'un qui signale ses erreurs, pas quelqu'un qui n'en fait pas.

**À relire** : [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star), [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources)

### « Tu as trouvé une erreur dans un rapport déjà envoyé, et ton manager te dit d'attendre. Que fais-tu ? »

- Je documente l'anomalie et ma qualification par écrit, avec les chiffres.
- J'explique le risque d'attendre : le stock à corriger grossit, et une erreur découverte par le régulateur coûte plus cher qu'une erreur signalée.
- Je propose de faire décider la conformité, qui en a la responsabilité.
- Je ne cache pas l'anomalie et je ne la corrige pas en douce.

**À relire** : [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Rejets, corrections et déclarations tardives](../../knowledge/reporting-reglementaire.md#rejets-corrections-et-declarations-tardives)

## Critères éliminatoires

Trois questions où une seule mauvaise réponse suffit à écarter un candidat data analyst en contrôle de la donnée.

| Question du recruteur | Réponse qui élimine | Ce que je réponds | À relire |
|---|---|---|---|
| « Comment trouves-tu ce qui manque dans le rapport ? » | « Je compare les deux tables avec une jointure sur l'identifiant. » (sans préciser laquelle, ou avec un `INNER JOIN`) | Une jointure externe qui part de la source, un statut par ligne, et les totaux par statut ; je dis que l'`INNER JOIN` cache justement les manquantes. | [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources) |
| « Un contrôle est en échec, que fais-tu ? » | « Je corrige les lignes dans le rapport pour qu'il passe. » | Je qualifie, je cherche la cause à la source, je fais corriger le maillon fautif par son propriétaire et je vérifie l'effet. | [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine) |
| « Tu découvres une erreur ancienne déjà envoyée au régulateur ? » | « Si personne ne l'a vue, ce n'est pas urgent. » | Je la qualifie par écrit, je préviens mon responsable et la conformité, qui décide de la notification ; je fais corriger la source et l'historique. | [Rejets, corrections et déclarations tardives](../../knowledge/reporting-reglementaire.md#rejets-corrections-et-declarations-tardives) |

## Les 3 choses qu'un data analyst en contrôle fait en permanence

1. **Prouver par les données, pas par l'intuition.** Chaque affirmation vient avec une requête, un chiffre et un exemple vérifiable. Exemple : « 3 400 swaps depuis le 2 juin, dont T-88213 », pas « il y a un souci sur les swaps ».
2. **Remonter à la cause, et la faire corriger là.** Une correction dans le rapport est un pansement ; la remédiation pérenne est chez le propriétaire du maillon fautif. Exemple : la table de mapping corrigée et protégée, plutôt que 200 lignes retouchées chaque jour.
3. **Transformer chaque anomalie en contrôle.** Ce qui a été trouvé à la main une fois doit être trouvé seul la fois suivante. Exemple : un contrôle d'exactitude du notionnel contre la source, ajouté après l'enquête.

## Structure simple pour répondre à l'oral

Pour une question de comportement, je suis la méthode STAR et je finis par ce que j'ai appris ([Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star)). Pour une étude de cas (une anomalie, un contrôle à concevoir), je déroule ce fil :

1. **Clarifier** : quelle donnée, quelle règle, quel délai ? Une ou deux questions, pas dix.
2. **Qualifier** : combien, depuis quand, quel champ, déjà envoyé, ça continue ?
3. **Délimiter** : par produit, client, système, date.
4. **Remonter** : une ligne suivie de bout en bout, ce qui a changé à la date du début.
5. **Vérifier** : la cause prédit-elle juste les autres lignes ?
6. **Corriger** : qui corrige quoi, à la source et sur l'historique, avec quels critères de recette.
7. **Prévenir** : le contrôle qui l'aurait vue le premier jour.

L'idée centrale : un data analyst en contrôle de la donnée ne se juge pas au nombre de requêtes écrites. Il trouve vite ce qui est faux, prouve pourquoi, fait corriger la source par la bonne équipe, et laisse derrière lui un contrôle qui empêche l'erreur de revenir.

## Mesurer le succès

On me demande souvent « comment sais-tu que ton travail a servi ? ». Ma réponse suit la même forme : une **base** mesurée avant (par exemple, 60 % des anomalies trouvées par nos contrôles, le reste par le référentiel ou par d'autres équipes), la **même mesure après** sur la période suivante, et une **métrique garde-fou** qui ne doit pas se dégrader (le taux de faux positifs des contrôles). Puis je donne, par solution, un <span class="term" data-term="sli">SLI</span> et un <span class="term" data-term="slo">SLO</span> interne ; un <span class="term" data-term="sla">SLA</span> n'existe que quand un contrat le prévoit, par exemple quand la banque déclare pour le compte d'un client.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| contrôles quotidiens | part des anomalies trouvées par nos contrôles plutôt que par le référentiel ou le régulateur | au moins 95 % [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| investigation | délai médian entre l'alerte et la cause identifiée | 2 jours ouvrés au plus [À prendre avec précaution : valeur d'exemple, selon la complexité] | sans objet : pas de contrat externe |
| plans de remédiation | anomalies graves ouvertes depuis plus de 30 jours | aucune [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| qualité des contrôles | taux de faux positifs par contrôle sur le mois | moins de 10 % [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| reporting pour un client en délégation | part des déclarations du client acceptées en T+1 | au moins 99,5 % | selon le contrat de délégation, avec pénalités éventuelles |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Réciter les régimes** : je récite les articles d'EMIR sans dire ce que le régulateur fait des données. | Le recruteur voit une fiche apprise, pas une compréhension. | Je pars de ce que le régulateur ne voit pas à cause d'une erreur ([Reporting réglementaire](#reporting-reglementaire)). |
| **Corriger sans chercher** : à « un contrôle est en échec », je réponds par une correction de lignes. | Critère éliminatoire : je montre que je traite le symptôme. | Qualifier, délimiter, remonter, vérifier, faire corriger la source ([Investigation d'anomalies](#investigation-danomalies)). |
| **Jointure interne** : j'écris un `INNER JOIN` pour trouver les écarts. | Les manquantes, l'anomalie la plus grave, n'apparaissent pas. | Jointure externe et statut par ligne ([SQL](#sql)). |
| **Tout est critique** : je présente chaque anomalie comme urgente. | Les équipes IT ne savent plus quoi faire d'abord. | Les six questions de qualification, une phrase d'impact ([Investigation d'anomalies](#investigation-danomalies)). |
| **Écrire la solution à la place de l'IT** : mon expression de besoin dit quelle table modifier. | Je deviens responsable d'un choix technique, et l'IT ne propose pas mieux. | Le besoin comme un résultat attendu, avec des critères d'acceptation ([Expression de besoin et recette](#expression-de-besoin-et-recette)). |
| **Répondre au conditionnel** : je dis « je ferais » sans aucune histoire vécue. | La réponse ressemble à un manuel récité. | Une histoire STAR par thème, avec mes chiffres ([Questions de comportement](#questions-de-comportement)). |
| **Cacher une erreur** : je laisse entendre qu'une erreur ancienne peut attendre si personne ne l'a vue. | Le recruteur entend un risque pour la banque. | Je qualifie, je préviens et la conformité décide ([Questions de comportement](#questions-de-comportement)). |
