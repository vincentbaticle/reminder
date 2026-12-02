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

**En clair.** Chez `my-bank`, le directeur demande pourquoi le rapport EMIR d'hier compte 40 swaps de moins que la base `trade-store`. Le data engineer a construit le tuyau qui copie les données, le data scientist prédirait les volumes de demain ; ada, l'analyste, trouve les 40 lignes, explique pourquoi elles manquent et le dit en une phrase au directeur. L'analyste répond à une question avec les données qui existent déjà.

- Le data analyst répond à des questions avec les données existantes : il interroge, compare, explique un écart et le rend compréhensible pour quelqu'un qui décide.
- Le data engineer construit et fait tourner les tuyaux qui transportent les données ; le data scientist construit des modèles qui prédisent.
- Dans une équipe de contrôle, l'analyste est le premier à voir une anomalie et le dernier à vérifier qu'elle est corrigée ; il ne corrige pas lui-même les systèmes des autres.
- Exemple : je ne réponds pas de « la requête tourne », mais de « le régulateur reçoit des montants justes, et on le prouve chaque jour ».

**La phrase à éviter** : « Le data analyst, c'est celui qui fait des tableaux de bord. » Le recruteur d'une équipe de contrôle entend quelqu'un qui présente des chiffres, pas quelqu'un qui trouve ce qui est faux et le fait corriger.

**Ma réponse en 30 secondes** :

> « Le data analyst répond à des questions avec les données qui existent déjà : il interroge, compare, explique un écart et le rend compréhensible pour quelqu'un qui décide. Le data engineer construit les tuyaux qui transportent ces données, et le data scientist construit des modèles qui prédisent. Par exemple, si le rapport d'hier compte 40 transactions de moins que la base source, c'est moi qui trouve lesquelles, pourquoi, et qui l'explique au responsable. Dans une équipe de contrôle, je suis le premier à voir l'anomalie et le dernier à vérifier qu'elle est corrigée, mais je ne corrige pas moi-même les systèmes des autres équipes. Ce dont je réponds, ce n'est pas que ma requête tourne, c'est que le régulateur reçoit des montants justes et qu'on peut le prouver chaque jour. »

**À relire** : [Contrôler la qualité de la donnée](../../knowledge/donnees-decision.md#controler-la-qualite-de-la-donnee), [Plateforme de données](../../knowledge/donnees-decision.md#plateforme-de-donnees), [Data science et modèles prédictifs](../../knowledge/donnees-decision.md#data-science-et-modeles-predictifs)

### « Pourquoi le contrôle de la donnée réglementaire ? », « Que sais-tu de notre métier ? »

**En clair.** Le régulateur ne voit pas les salles de marché de `my-bank` : il ne voit que les déclarations qu'elle lui envoie chaque jour (un fichier par transaction, avec montant, contrepartie, date). Si un swap y apparaît mille fois plus petit, le régulateur sous-estime le risque de la banque sans le savoir. Mon métier, c'est que cette vue soit juste.

- Je montre que je comprends l'enjeu : le régulateur ne voit le marché qu'à travers ces déclarations, donc une ligne fausse est un trou dans sa vision.
- Je cite les régimes de l'équipe et ce qu'ils couvrent : EMIR pour les dérivés, MiFIR pour les transactions sur titres, SFTR pour les financements de titres, MMSR pour le marché monétaire.
- Je relie à mon goût du métier : chercher une cause, prouver par les données, faire bouger plusieurs équipes.
- Je n'invente pas une expérience de la finance que je n'ai pas : je dis ce que j'ai appris et ce que je transpose.

**La phrase à éviter** : « Je cherchais un poste dans la finance, et la donnée m'intéresse. » C'est vrai pour cent candidats, et ça ne montre pas que je comprends à quoi servent ces rapports.

**Ma réponse en 30 secondes** :

> « Le régulateur ne voit le marché qu'à travers ces déclarations : une ligne fausse, c'est un trou dans sa vision du risque. Les régimes couvrent chacun un type d'opération : EMIR les dérivés, MiFIR les transactions sur titres, SFTR les financements de titres comme les pensions, MMSR le marché monétaire. Ce qui m'attire, c'est ce que le poste demande au quotidien : chercher une cause, la prouver par les données et faire bouger plusieurs équipes pour la corriger. Je n'ai pas travaillé en salle de marché, donc je dis ce que j'ai appris de ces régimes et ce que je transpose de mon expérience, par exemple la recherche de cause sur des données qui ne collent pas. »

**À relire** : [Pourquoi ces rapports existent](../../knowledge/reporting-reglementaire.md#pourquoi-ces-rapports-existent), [Les principaux régimes](../../knowledge/reporting-reglementaire.md#les-principaux-regimes)

## SQL

### « Quelle différence entre INNER JOIN et LEFT JOIN ? Comment trouves-tu les transactions absentes du rapport ? »

**En clair.** La base `trade-store` contient 1 000 transactions d'hier, le rapport en contient 960. Un `INNER JOIN` (jointure qui ne garde que les lignes présentes des deux côtés) renvoie 960 lignes et cache les 40 absentes. Un `LEFT JOIN` qui part de la source garde les 1 000, et les 40 sans correspondance ont un rapport vide (`NULL`) : ce sont elles qu'on cherche.

- `INNER JOIN` garde ce qui existe des deux côtés ; `LEFT JOIN` garde toute la table de gauche, avec des `NULL` quand rien ne correspond.
- Pour trouver ce qui manque : `LEFT JOIN` du rapport sur la source, puis `WHERE r.trade_id IS NULL`.
- Pour une réconciliation complète (manquantes et en trop), `FULL OUTER JOIN` et un statut par ligne.
- Je dis combien de lignes renvoie chaque requête sur un petit exemple, c'est ce que le recruteur vérifie.

**La phrase à éviter** : « Je joins les deux tables sur l'identifiant et je regarde. » Sans dire quelle jointure, ou avec un `INNER JOIN`, je montre justement la requête qui ne voit jamais les manquantes, le critère éliminatoire de ce poste.

**Ma réponse en 30 secondes** :

> « Un INNER JOIN ne garde que ce qui existe des deux côtés, un LEFT JOIN garde toute la table de gauche et met des NULL quand rien ne correspond. Par exemple, avec 1 000 transactions dans la source et 960 dans le rapport, l'INNER JOIN renvoie 960 lignes et les 40 manquantes disparaissent. Pour les trouver, je pars de la source, je fais un LEFT JOIN du rapport, et je garde les lignes où l'identifiant côté rapport est NULL : j'obtiens exactement les 40. Si je veux aussi les lignes en trop dans le rapport, je passe à un FULL OUTER JOIN avec un statut par ligne : ok, manquante, en trop. »

**À relire** : [Trouver ce qui manque](../../knowledge/sql.md#trouver-ce-qui-manque-left-join-is-null), [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources), [Exercice 1](exercices.md#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)

### « Comment trouves-tu des doublons ? », « Comment gardes-tu la dernière version de chaque transaction ? »

**En clair.** Dans `trade-store`, la transaction T-1001 apparaît trois fois : une fois créée, deux fois modifiée (version 1, 2, 3). Ce n'est pas un doublon, ce sont trois versions, et le rapport ne doit garder que la dernière. Un vrai doublon, c'est deux lignes identiques pour la même version, qui feraient déclarer deux fois la même opération.

- Doublons : `GROUP BY` sur la clé métier, `HAVING COUNT(*) > 1`, puis je lis les lignes pour savoir si c'est un vrai doublon ou deux versions.
- Dernière version : `ROW_NUMBER() OVER (PARTITION BY trade_id ORDER BY version DESC)` dans une CTE, puis `WHERE rn = 1`.
- Je précise que `WHERE` ne peut pas filtrer directement sur le rang, d'où la requête englobante.
- Je cite le piège : deux versions avec le même horodatage, donc j'ajoute un second critère de tri pour un résultat stable.

**La phrase à éviter** : « J'utilise DISTINCT pour enlever les doublons. » DISTINCT ne supprime que les lignes strictement identiques : il garde les trois versions de T-1001, et il cache les vrais doublons au lieu de les signaler.

**Ma réponse en 30 secondes** :

> « Pour trouver les doublons, je fais un GROUP BY sur la clé métier, par exemple l'identifiant et la version, avec HAVING COUNT(*) supérieur à 1, puis je lis les lignes trouvées pour savoir si c'est un vrai doublon ou deux versions. Pour garder la dernière version de chaque transaction, je numérote les lignes avec ROW_NUMBER, partitionné par identifiant et trié par version décroissante, dans une CTE, puis je garde le rang 1. Je passe par une requête englobante parce que WHERE ne peut pas filtrer directement sur le résultat d'une fonction de fenêtre. Et si deux versions ont le même horodatage, j'ajoute un second critère de tri, sinon le résultat peut changer d'une exécution à l'autre. »

**À relire** : [Trouver des doublons](../../knowledge/sql.md#trouver-des-doublons), [Fonctions de fenêtre](../../knowledge/sql.md#fonctions-de-fenetre), [Sous-requête et CTE](../../knowledge/sql.md#sous-requete-et-cte-with), [Exercice 2](exercices.md#exercice-2-garder-la-derniere-version-de-chaque-transaction-et-trouver-les-doublons)

### « Quels pièges faussent une requête ? »

**En clair.** ada compare les montants avec `WHERE montant_source <> montant_rapport` et trouve zéro écart. Pourtant 12 lignes ont un montant vide (`NULL`, c'est-à-dire inconnu) dans le rapport : comparer avec `NULL` ne donne ni vrai ni faux, donc ces lignes sortent du résultat sans bruit. Une requête peut se tromper sans aucune erreur visible.

- `NULL` ne se compare pas avec `=` ni `<>` : `IS NULL`, `IS DISTINCT FROM`.
- La multiplication des lignes : une jointure sur une clé non unique double les sommes sans erreur visible.
- Les dates et fuseaux : une transaction à 0 h 30 à Paris est encore la veille en UTC, donc elle change de journée de déclaration.
- L'argent : jamais de type flottant, une tolérance écrite pour comparer deux montants calculés.

**La phrase à éviter** : « Si la requête tourne sans erreur, le résultat est bon. » Les pires pièges (NULL, jointure qui double les lignes, fuseau horaire) donnent un chiffre faux sans aucun message, et ce chiffre part chez le régulateur.

**Ma réponse en 30 secondes** :

> « Je surveille quatre pièges qui faussent un résultat sans aucun message d'erreur. Le premier, c'est NULL : il ne se compare pas avec égal ou différent, donc j'utilise IS NULL ou IS DISTINCT FROM. Le deuxième, c'est une jointure sur une clé qui n'est pas unique : chaque ligne est dupliquée et les sommes doublent. Le troisième, ce sont les fuseaux : une transaction à 0 h 30 à Paris est encore la veille en UTC, donc elle change de journée de déclaration. Le dernier, c'est l'argent : jamais de type flottant, et une tolérance écrite pour comparer deux montants calculés. »

**À relire** : [NULL ne se compare pas avec =](../../knowledge/sql.md#null-ne-se-compare-pas-avec), [Le piège de la multiplication](../../knowledge/sql.md#le-piege-de-la-multiplication), [Les dates et les fuseaux horaires](../../knowledge/sql.md#les-dates-et-les-fuseaux-horaires), [L'argent](../../knowledge/sql.md#largent)

## Qualité des données et contrôles

### « Quelles sont les dimensions de la qualité des données ? »

**En clair.** Le rapport d'hier a trois problèmes : 40 transactions absentes, une devise écrite `EURO` au lieu de `EUR`, et un notionnel (le montant de référence du contrat) de 1 000 au lieu de 1 000 000. Ce sont trois dimensions différentes : complétude, validité, exactitude. La dernière est la plus dangereuse, parce que la valeur a l'air correcte.

- Je cite les six dimensions de DAMA UK (2013) : complétude, unicité, ponctualité, validité, exactitude, cohérence.
- Un exemple par dimension, tiré du métier : 40 transactions absentes du rapport (complétude), une devise `EURO` (validité), un notionnel faux mais bien formé (exactitude).
- Je souligne que la validité se contrôle facilement et l'exactitude non : il faut une source qui fait foi.

**La phrase à éviter** : « La qualité, c'est que les données soient propres. » Le mot ne dit rien de mesurable, et il ne distingue pas un format faux, facile à voir, d'un montant faux mais bien formé, qui passe partout.

**Ma réponse en 30 secondes** :

> « Je pars des six dimensions de DAMA UK, publiées en 2013 : complétude, unicité, ponctualité, validité, exactitude et cohérence. Je donne un exemple pour chacune, tiré du métier : 40 transactions absentes du rapport, c'est la complétude ; une devise écrite EURO au lieu de EUR, c'est la validité ; un notionnel faux mais bien formé, c'est l'exactitude. La validité se contrôle facilement, avec une règle de format. L'exactitude non : il faut comparer à une source qui fait foi, par exemple la base des transactions ou la confirmation envoyée au client. »

**À relire** : [Les dimensions de la qualité](../../knowledge/donnees-decision.md#les-dimensions-de-la-qualite)

### « Comment conçois-tu un nouveau contrôle ? »

**En clair.** grace veut un contrôle qui vérifie que chaque swap déclaré a un LEI (l'identifiant officiel de l'entreprise contrepartie) valide. Si ada l'écrit et le branche le jour même, il peut sonner 500 fois le premier matin pour une table de référence périmée, et l'équipe apprend à l'ignorer. Un contrôle se conçoit, se teste et se rode avant d'alerter quelqu'un.

- Une fiche avant le code : règle et dimension, population, source qui fait foi, seuil, gravité, propriétaire de l'anomalie, preuve qu'il marche.
- Une recette : il détecte un cas injecté et reste vert sur une journée propre.
- Une exécution à blanc de deux à quatre semaines sur les vraies données avant d'alerter qui que ce soit.
- Une revue régulière : taux de faux positifs, anomalies trouvées, retrait s'il ne sert plus.

**La phrase à éviter** : « J'écris la requête et je la mets en production. » Sans fiche ni période de rodage, personne ne sait à qui va l'alerte ni si elle est juste, et le contrôle devient du bruit dès la première semaine.

**Ma réponse en 30 secondes** :

> « Avant d'écrire du code, je remplis une fiche : la règle et sa dimension, la population visée, la source qui fait foi, le seuil, la gravité, qui reçoit l'anomalie, et comment je prouve que le contrôle marche. Ensuite je le recette : il doit détecter un cas que j'injecte exprès et rester vert sur une journée propre. Puis je le fais tourner à blanc deux à quatre semaines sur les vraies données, sans alerter personne, pour mesurer ses faux positifs. Une fois en service, je le revois régulièrement, et je le retire s'il ne trouve plus rien d'utile. »

**À relire** : [Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle), [Le cycle de vie d'un contrôle](../../knowledge/donnees-decision.md#le-cycle-de-vie-dun-controle), [Exercice 6](exercices.md#exercice-6-concevoir-et-recetter-un-nouveau-controle)

### « Comment réconcilies-tu deux sources ? »

**En clair.** Réconcilier, c'est vérifier que deux systèmes disent la même chose : ici `trade-store` et le rapport envoyé. ada compare d'abord les totaux du jour, 1 000 lignes et 5 milliards d'un côté, 998 lignes et 4,9 milliards de l'autre [chiffres d'exemple]. Le total dit qu'il y a un écart, puis la comparaison ligne à ligne dit lequel.

- D'abord les totaux de contrôle (nombre de lignes, somme des notionnels par jour et par produit), puis la ligne quand ils divergent.
- Une clé de rapprochement stable, unique des deux côtés, vérifiée avant de joindre.
- Une jointure externe et quatre statuts : ok, écart, manquante, en trop ; une tolérance écrite pour les montants.
- Je finis par les totaux par statut, lisibles par quelqu'un qui n'a pas écrit la requête.

**La phrase à éviter** : « Je compare les deux fichiers ligne par ligne dans Excel. » Sur des milliers de lignes, je rate des écarts, je ne peux pas refaire la comparaison demain, et personne ne peut la vérifier.

**Ma réponse en 30 secondes** :

> « Je commence par les totaux de contrôle : le nombre de lignes et la somme des notionnels par jour et par produit. Si les totaux collent, je m'arrête là ; s'ils divergent, je descends à la ligne. Avant de joindre, je vérifie que ma clé de rapprochement est stable et unique des deux côtés, sinon la jointure multiplie les lignes. Je fais une jointure externe et je donne à chaque ligne un statut : ok, écart, manquante ou en trop, avec une tolérance écrite pour les montants. Je finis par un total par statut, lisible par quelqu'un qui n'a pas écrit la requête. »

**À relire** : [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources), [Exercice 1](exercices.md#exercice-1-reconcilier-la-source-et-le-rapport-en-sql)

### « Un contrôle génère 300 alertes par jour et l'équipe les ignore, que fais-tu ? »

**En clair.** Le contrôle de LEI envoie 300 alertes chaque matin, et l'équipe les supprime sans les lire. ada en prend 30 au hasard : 27 sont des faux positifs (des alertes sur des lignes justes), parce que la table de référence des LEI n'a pas été mise à jour depuis un mois [chiffres d'exemple]. Un contrôle ignoré ne contrôle plus rien.

- Je mesure : sur un échantillon, combien sont de vraies anomalies, combien sont des <span class="term" data-term="false-positive">faux positifs</span>, et pourquoi.
- Je corrige la règle (population mal définie, seuil trop bas, source de référence périmée) plutôt que d'augmenter le seuil au hasard.
- Je repasse en exécution à blanc le temps de valider la nouvelle version.
- Je retire le contrôle s'il ne trouve rien qu'un autre contrôle ne trouve déjà.

**La phrase à éviter** : « Je monte le seuil pour qu'il y ait moins d'alertes. » Je réduis le bruit au hasard, et je risque de faire taire aussi les trois vraies anomalies du jour.

**Ma réponse en 30 secondes** :

> « Je commence par mesurer : sur un échantillon, par exemple 30 alertes, je compte combien sont de vraies anomalies et combien sont des faux positifs, et pour quelle raison. Ensuite je corrige la cause dans la règle : une population mal définie, un seuil trop bas, ou une source de référence périmée. Je ne monte pas le seuil au hasard, parce que je risque de cacher aussi les vraies anomalies. Je repasse la nouvelle version en exécution à blanc le temps de la valider. Et si le contrôle ne trouve rien qu'un autre contrôle ne trouve déjà, je le retire. »

**À relire** : [Concevoir un contrôle](../../knowledge/donnees-decision.md#concevoir-un-controle), [Le dispositif de contrôle](../../knowledge/reporting-reglementaire.md#le-dispositif-de-controle)

## Investigation d'anomalies

### « Un contrôle est en échec ce matin, que fais-tu ? »

**En clair.** À 8 h, le contrôle d'exactitude du notionnel est rouge sur 3 400 swaps. ada ne commence pas par corriger : elle demande combien, depuis quand, quel champ, est-ce déjà parti chez le régulateur. Le regroupement montre que toutes les lignes viennent du même système source depuis le 2 juin [chiffres d'exemple] : la cause est presque trouvée.

- Je qualifie d'abord : combien de lignes, depuis quand, quel champ, déjà envoyé ou non, la cause est-elle encore active ?
- Je délimite par un `GROUP BY` (produit, client, système source, date) : la répartition dit souvent la famille de cause.
- Je suis une ligne étape par étape (source, enrichissement, mapping, fichier envoyé) jusqu'au maillon où la valeur change.
- Je cherche ce qui a changé à la date du début, puis je vérifie ma cause par une prédiction sur d'autres lignes.
- Je préviens tôt les bonnes personnes avec une phrase d'impact, avant d'avoir tout compris.

**La phrase à éviter** : « Je corrige les lignes dans le rapport pour qu'il passe. » C'est le critère éliminatoire du poste : je cache le symptôme, l'erreur revient demain, et personne ne sait ce qui a déjà été envoyé faux.

**Ma réponse en 30 secondes** :

> « D'abord je qualifie : combien de lignes, depuis quand, quel champ, est-ce déjà envoyé, et la cause est-elle encore active ? Ensuite je délimite avec un GROUP BY par produit, client, système source et date, parce que la répartition montre souvent la famille de cause. Puis je suis une ligne étape par étape, de la source jusqu'au fichier envoyé, pour trouver le maillon où la valeur change, et je cherche ce qui a changé à la date du début. Je vérifie ma cause en prédisant quelles autres lignes doivent être touchées. Et je préviens tôt les bonnes personnes avec une phrase d'impact, sans attendre d'avoir tout compris. »

**À relire** : [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine), [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Exercice 4](exercices.md#exercice-4-enqueter-sur-un-controle-en-echec)

### « Comment trouves-tu la cause racine, et comment sais-tu que c'est la bonne ? »

**En clair.** 3 400 swaps sont déclarés mille fois trop petits. ada remonte : le notionnel est divisé par mille dans `report-builder`, parce que la table de correspondance des unités (le mapping) a été modifiée le 2 juin, parce que personne ne relit les changements de cette table [exemple]. La cause racine, c'est le maillon qu'une équipe peut corriger pour que l'erreur ne revienne pas.

- Je classe la cause dans une famille : sourcing, mapping, transformation, données de référence, horaire, saisie manuelle.
- Je demande pourquoi jusqu'à une cause qu'une équipe peut corriger (les « 5 pourquoi »), et je note aussi ce qui a laissé passer l'erreur.
- Une cause est confirmée quand elle prédit juste : toutes les lignes qu'elle explique sont touchées, les autres non.
- Je ne m'arrête pas à « quelqu'un a mal saisi » : je cherche pourquoi le système l'a permis.

**La phrase à éviter** : « C'est une erreur de saisie de quelqu'un. » Je m'arrête au coupable au lieu de la cause : rien n'empêche la même erreur demain, et l'équipe se met à cacher ses erreurs.

**Ma réponse en 30 secondes** :

> « Je range d'abord la cause dans une famille : arrivée des données, mapping, transformation, données de référence, horaire ou saisie manuelle. Ensuite je demande pourquoi, plusieurs fois, jusqu'à une cause qu'une équipe peut corriger, c'est la méthode des cinq pourquoi, et je note aussi ce qui a laissé passer l'erreur. Je sais que c'est la bonne cause quand elle prédit juste : toutes les lignes qu'elle explique sont touchées, et les autres non. Par exemple, si je pense que c'est un mapping de devise, toutes les lignes de cette devise doivent être fausses, et aucune autre. Et si quelqu'un a mal saisi, je cherche pourquoi le système l'a permis. »

**À relire** : [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine), [Trouver la cause](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable)

### « Comment évalues-tu l'impact d'une anomalie ? Comment priorises-tu ? »

**En clair.** ada a deux anomalies ouvertes : 3 000 transactions avec une heure arrondie à la minute, et 3 transactions jamais déclarées. Au volume, la première semble plus grave. Pourtant, trois opérations totalement invisibles pour le régulateur sont une faute plus lourde qu'une heure imprécise : la gravité ne se lit pas au nombre de lignes.

- Six questions : quelle obligation, quel champ, combien de lignes, depuis quand, déjà envoyé, la cause continue-t-elle ?
- Je ne juge pas au volume : trois transactions jamais déclarées passent avant 3 000 heures arrondies.
- J'écris une phrase d'impact pour un non-spécialiste : « depuis le 2 juin, le régulateur voit nos swaps mille fois plus petits ».
- Je laisse la décision de notifier l'autorité à la conformité, avec ma qualification écrite.

**La phrase à éviter** : « Je traite d'abord l'anomalie qui touche le plus de lignes. » Je laisse traîner l'anomalie qui compte vraiment pour le régulateur, et je fais croire aux équipes IT que tout dépend du volume.

**Ma réponse en 30 secondes** :

> « Je qualifie chaque anomalie avec six questions : quelle obligation, quel champ, combien de lignes, depuis quand, est-ce déjà envoyé, et la cause continue-t-elle ? Je ne juge pas au volume : trois transactions jamais déclarées passent avant 3 000 heures arrondies à la minute. J'écris ensuite une phrase d'impact qu'un non-spécialiste comprend, par exemple : depuis le 2 juin, le régulateur voit nos swaps mille fois plus petits. Enfin, la décision de prévenir l'autorité n'est pas la mienne : je la laisse à la conformité, avec ma qualification écrite. »

**À relire** : [Évaluer l'impact d'une anomalie](../../knowledge/reporting-reglementaire.md#evaluer-limpact-dune-anomalie), [Exercice 7](exercices.md#exercice-7-prioriser-un-stock-danomalies-et-suivre-le-plan-daction)

## Reporting réglementaire

### « Qu'est-ce qu'EMIR, MiFIR, SFTR ? Quelle différence ? »

**En clair.** `my-bank` signe un swap de taux avec une autre banque, achète une action pour un client, et prête des obligations contre du cash. Ce sont trois opérations différentes, déclarées sous trois régimes (trois règlements européens) : EMIR pour le swap, MiFIR pour l'achat d'action, SFTR pour le prêt de titres. Tous trois se déclarent le lendemain, en T+1.

- EMIR : les dérivés, déclarés en T+1 à un référentiel central, par les deux contreparties, et suivis pendant toute leur vie.
- MiFIR : les transactions sur instruments financiers, déclarées en T+1 à l'autorité, souvent via un ARM, par l'entreprise qui exécute.
- SFTR : les financements de titres (pensions, prêts de titres), déclarés en T+1 à un référentiel central.
- Je cite aussi MMSR (marché monétaire, pour la BCE) et les équivalents britanniques depuis le Brexit, en disant ce que je dois encore vérifier.

**La phrase à éviter** : « Ce sont trois règlements européens de reporting. » C'est exact mais creux : je ne dis ni ce que chacun couvre, ni à qui on déclare, ni qui déclare.

**Ma réponse en 30 secondes** :

> « Ce sont trois régimes de déclaration, chacun pour un type d'opération, tous à déclarer le lendemain, en T+1. EMIR couvre les dérivés, comme un swap de taux : les deux contreparties déclarent à un référentiel central, et suivent la transaction pendant toute sa vie. MiFIR couvre les transactions sur instruments financiers, comme l'achat d'une action : l'entreprise qui exécute déclare à l'autorité, souvent via un ARM, un intermédiaire agréé pour transmettre ces déclarations. SFTR couvre les financements de titres, comme les pensions et les prêts de titres, déclarés à un référentiel central. Je cite aussi MMSR pour le marché monétaire, transmis à la BCE, et les équivalents britanniques depuis le Brexit, en disant ce que je dois encore vérifier. »

**À relire** : [Les principaux régimes](../../knowledge/reporting-reglementaire.md#les-principaux-regimes), [La chaîne d'un rapport transactionnel](../../knowledge/reporting-reglementaire.md#la-chaine-dun-rapport-transactionnel)

### « Qu'est-ce qu'un LEI, un UTI ? Pourquoi une déclaration est-elle rejetée ? »

**En clair.** Le swap T-88213 de `my-bank` avec une autre banque porte deux identifiants : le LEI, un code de 20 caractères qui identifie chaque entreprise, et l'UTI, le numéro unique de la transaction, que les deux banques doivent déclarer à l'identique. Si le LEI de la contrepartie a expiré ou si les deux UTI diffèrent, la déclaration est rejetée. Ces identifiants causent une grande part des rejets.

- Le <span class="term" data-term="lei">LEI</span> identifie une entité juridique (20 caractères, ISO 17442), renouvelé chaque année ; l'<span class="term" data-term="uti">UTI</span> identifie une transaction, partagé par les deux contreparties.
- Rejets fréquents : LEI absent, mal formé ou expiré, UTI différent de celui de la contrepartie, ISIN inconnu, champ obligatoire vide, format de date.
- Je contrôle avant l'envoi : format et clé MOD 97-10 du LEI, puis son statut dans le fichier public de la GLEIF.

**La phrase à éviter** : « Une déclaration est rejetée quand les données sont mauvaises. » Trop vague : le recruteur attend les causes précises, et la preuve que je sais les contrôler avant l'envoi.

**Ma réponse en 30 secondes** :

> « Le LEI identifie une entité juridique : c'est un code de 20 caractères défini par la norme ISO 17442, qui se renouvelle chaque année. L'UTI identifie une transaction, et les deux contreparties doivent déclarer le même. Les rejets fréquents sont un LEI absent, mal formé ou expiré, un UTI différent de celui de la contrepartie, un ISIN, le code d'un titre, inconnu, un champ obligatoire vide, ou un mauvais format de date. Je contrôle avant l'envoi : le format du LEI et sa clé de contrôle MOD 97-10, puis son statut dans le fichier public de la GLEIF, l'organisme qui gère les LEI. »

**À relire** : [Les identifiants qui font tomber les rapports](../../knowledge/reporting-reglementaire.md#les-identifiants-qui-font-tomber-les-rapports)

### « Une déclaration acceptée est-elle juste ? », « Tu découvres qu'un champ est faux depuis trois mois, que fais-tu ? »

**En clair.** Le référentiel central renvoie un accusé « accepté » pour le swap T-88213, alors que son notionnel est de 1 000 au lieu de 1 000 000. L'accusé vérifie seulement que le fichier est bien formé : bon format, champs remplis. « Accepté » ne veut pas dire « juste ».

- L'accusé de réception valide le format, pas la vérité : un notionnel mille fois trop petit passe.
- Je qualifie, je fais corriger à la source, puis j'envoie les corrections de l'historique par petit lot, en vérifiant les accusés.
- Je fais décider la conformité sur la notification à l'autorité.
- J'ajoute le contrôle d'exactitude qui aurait vu l'erreur le premier jour.

**La phrase à éviter** : « Si c'est accepté, c'est bon. » Je laisse partir des mois de montants faux sans les voir, et l'erreur est découverte par le régulateur au lieu d'être signalée par la banque.

**Ma réponse en 30 secondes** :

> « Non, l'accusé de réception valide le format, pas la vérité : un notionnel mille fois trop petit passe sans problème. Si je découvre qu'un champ est faux depuis trois mois, je qualifie d'abord l'anomalie par écrit : combien de lignes, depuis quand, quel impact. Je fais corriger la cause à la source, puis j'envoie les corrections de l'historique par petits lots, en vérifiant chaque accusé de réception. La décision de prévenir l'autorité revient à la conformité, je la lui soumets. Et j'ajoute le contrôle d'exactitude qui aurait vu l'erreur dès le premier jour. »

**À relire** : [Rejets, corrections et déclarations tardives](../../knowledge/reporting-reglementaire.md#rejets-corrections-et-declarations-tardives), [Le dispositif de contrôle](../../knowledge/reporting-reglementaire.md#le-dispositif-de-controle)

## Python et automatisation

### « Comment compares-tu deux fichiers en Python ? »

**En clair.** ada compare deux exports CSV de 200 000 lignes avec pandas, la bibliothèque Python des tableaux de données. À la lecture, l'identifiant `00123` devient le nombre `123` d'un côté seulement, et 5 000 lignes semblent manquantes alors qu'elles sont là. Le piège n'est pas la comparaison, c'est la lecture.

- pandas : lecture avec des types explicites (les identifiants en texte, sinon `00123` devient `123`).
- `merge(how="outer", indicator=True, validate="one_to_one")` : la jointure externe voit ce qui manque, `validate` échoue sur une clé en double au lieu de multiplier les lignes.
- Une tolérance sur les montants, et `NaN` traité à part, parce que `NaN == NaN` est faux.
- Au-delà de quelques gigaoctets, je filtre en SQL avant, ou j'utilise Polars ou DuckDB.

**La phrase à éviter** : « Je fais une boucle sur les lignes des deux fichiers. » C'est lent, ça ne voit pas les clés en double, et ça compare des types différents sans le dire.

**Ma réponse en 30 secondes** :

> « J'utilise pandas, et je lis les fichiers avec des types explicites : les identifiants en texte, sinon 00123 devient 123 et ne correspond plus. Ensuite je fais un merge externe avec indicator, qui me dit pour chaque ligne si elle est des deux côtés ou d'un seul, et validate one_to_one, qui échoue si une clé est en double au lieu de multiplier les lignes en silence. Pour les montants, j'applique une tolérance, et je traite les NaN à part, parce que NaN égal NaN renvoie faux. Au-delà de quelques gigaoctets, je filtre d'abord en SQL, ou je passe à Polars ou DuckDB. »

**À relire** : [Analyser et automatiser avec pandas](../../knowledge/donnees-decision.md#analyser-et-automatiser-avec-pandas), [Exercice 3](exercices.md#exercice-3-ecrire-un-controle-de-qualite-en-python)

### « Quel contrôle as-tu automatisé, et comment le rends-tu fiable ? »

**En clair.** Chaque matin, ada passait une heure à lancer une requête, coller le résultat dans un tableur et l'envoyer par mail. Elle en fait un script planifié, testé et rangé dans Git, qui produit le même résultat seul à 7 h [exemple]. Un contrôle automatisé n'est fiable que s'il ne dépend plus d'elle.

- Je raconte un contrôle lancé à la main que j'ai transformé en script planifié, avec le temps gagné [chiffres d'exemple].
- Le script vit dans un dépôt Git, avec des tests sur un petit jeu de données qui contient les cas en erreur.
- Il tourne dans l'outil de contrôle ou l'orchestrateur, pas sur mon portable, et a un propriétaire.
- Il produit une sortie lisible : un total par statut et la liste des lignes en écart.

**La phrase à éviter** : « J'ai écrit un script qui tourne sur mon poste tous les matins. » Le jour où je suis en congé ou où mon portable est éteint, le contrôle ne tourne plus, et personne ne s'en aperçoit.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : chaque matin, je passais une heure à lancer à la main un contrôle de LEI et à coller le résultat dans un tableur. J'en ai fait un script planifié, rangé dans un dépôt Git, avec des tests sur un petit jeu de données qui contient exprès les cas en erreur. Il tourne dans l'outil de contrôle de l'équipe, pas sur mon portable, et il a un propriétaire nommé. Il produit une sortie lisible : un total par statut et la liste des lignes en écart. Résultat, cinq heures gagnées par semaine [chiffres d'exemple], et le contrôle tourne aussi quand je suis absent. »

**À relire** : [Analyser et automatiser avec pandas](../../knowledge/donnees-decision.md#analyser-et-automatiser-avec-pandas), [Orchestrer les traitements](../../knowledge/donnees-decision.md#orchestrer-les-traitements), [Tester la qualité des données](../../knowledge/donnees-decision.md#tester-la-qualite-des-donnees)

## Expression de besoin et recette

### « Comment rédiges-tu une expression de besoin pour une équipe IT ? »

**En clair.** Une expression de besoin, c'est le document qui dit à l'IT ce qui ne va pas et quel résultat on attend. ada écrit : « depuis le 2 juin, 3 400 swaps sont déclarés mille fois trop petits, exemple T-88213 ; j'attends que le notionnel déclaré soit égal à celui de `trade-store` » [exemple]. Elle décrit le résultat, pas la table à modifier.

- Constat chiffré avec un exemple vérifiable, impact en une phrase, cause si je la connais.
- Le besoin écrit comme un résultat attendu, pas comme une solution technique.
- Le hors périmètre, les <span class="term" data-term="acceptance-criteria">critères d'acceptation</span> (dont la non-régression) et une échéance justifiée.
- Je la fais relire par quelqu'un qui ne connaît pas l'anomalie : s'il ne comprend pas en deux minutes, je réécris.

**La phrase à éviter** : « Il faut modifier la colonne unit dans la table de mapping. » J'impose une solution technique, j'en deviens responsable, et l'IT ne propose pas mieux.

**Ma réponse en 30 secondes** :

> « Je commence par un constat chiffré avec un exemple vérifiable, par exemple 3 400 swaps faux depuis le 2 juin dont la transaction T-88213, puis l'impact en une phrase, et la cause si je la connais. J'écris le besoin comme un résultat attendu, pas comme une solution technique : le notionnel déclaré doit être égal à celui de la source. J'ajoute ce qui est hors périmètre, les critères d'acceptation, c'est-à-dire les conditions pour dire que c'est fini, dont la non-régression, et une échéance justifiée. Avant de l'envoyer, je la fais relire par quelqu'un qui ne connaît pas l'anomalie : s'il ne comprend pas en deux minutes, je réécris. »

**À relire** : [Rédiger une expression de besoin](../../knowledge/conception-tests.md#rediger-une-expression-de-besoin), [Exercice 5](exercices.md#exercice-5-rediger-lexpression-de-besoin-dune-remediation)

### « Comment recettes-tu une correction ou un nouveau contrôle ? »

**En clair.** L'IT livre la correction du notionnel. Recetter, c'est vérifier avant la mise en service que ça marche. ada vérifie que T-88213 est maintenant juste, mais aussi que les 50 000 autres lignes du jour n'ont pas bougé : une correction qui casse autre chose est pire que pas de correction.

- Cas positifs : le cas du ticket est corrigé, ou détecté par le contrôle.
- Cas négatifs : rien d'autre ne change, et le contrôle reste vert sur une journée propre.
- Limites (montant nul, minuit UTC, devise sans décimales) et une journée réelle complète comparée avant et après, ligne à ligne.
- Je signe ou je refuse par écrit, avec les preuves.

**La phrase à éviter** : « Je vérifie que le cas du ticket est corrigé. » Je ne vois pas la régression : la correction répare les swaps et casse peut-être les devises sans décimales.

**Ma réponse en 30 secondes** :

> « Je teste quatre choses. Les cas positifs : le cas du ticket est corrigé, ou détecté si c'est un nouveau contrôle. Les cas négatifs : rien d'autre ne change, et le contrôle reste vert sur une journée propre. Les limites : un montant nul, une transaction à minuit UTC, une devise sans décimales comme le yen. Et une journée réelle complète, comparée avant et après la correction, ligne à ligne. À la fin, je signe ou je refuse par écrit, avec les preuves. »

**À relire** : [Recetter une correction ou un contrôle](../../knowledge/conception-tests.md#recetter-une-correction-ou-un-controle), [Tests de caractérisation et golden master](../../knowledge/conception-tests.md#tests-de-caracterisation-et-golden-master), [Exercice 6](exercices.md#exercice-6-concevoir-et-recetter-un-nouveau-controle)

## Parties prenantes et suivi

### « L'équipe IT ne priorise pas ta correction, que fais-tu ? »

**En clair.** ada a envoyé sa demande de correction il y a trois semaines, et l'équipe IT de `report-builder` a d'autres urgences. Chaque jour de retard ajoute 170 déclarations fausses au stock qu'il faudra renvoyer [chiffres d'exemple]. Ce chiffre, plus qu'une relance, fait bouger les priorités.

- Je vérifie que ma demande est claire et que l'impact est écrit pour un non-spécialiste.
- Je chiffre le coût du retard : combien de déclarations fausses s'ajoutent chaque jour au stock à corriger.
- Je propose une solution provisoire contrôlée si elle existe, et je documente le <span class="term" data-term="accepted-risk">risque accepté</span> s'il n'y en a pas.
- J'escalade par le circuit prévu (comité de suivi, responsable du régime), avec les faits, pas contre une personne.

**La phrase à éviter** : « Je relance tous les jours jusqu'à ce qu'ils s'en occupent. » Je deviens pénible sans donner d'argument, et je fais de la priorité une affaire de personnes.

**Ma réponse en 30 secondes** :

> « D'abord je vérifie que ma demande est claire et que l'impact est écrit pour un non-spécialiste, parce que le problème vient parfois de là. Ensuite je chiffre le coût du retard : par exemple, combien de déclarations fausses s'ajoutent chaque jour au stock à corriger. Je propose une solution provisoire contrôlée s'il en existe une ; sinon, je fais documenter le risque accepté, c'est-à-dire qu'un responsable décide par écrit d'attendre en connaissant le coût. Si rien ne bouge, j'escalade par le circuit prévu, comme le comité de suivi ou le responsable du régime, avec des faits, jamais contre une personne. »

**À relire** : [Cartographier et aligner les parties prenantes](../../knowledge/product-management.md#cartographier-et-aligner-les-parties-prenantes), [Communiquer un compromis](../../knowledge/product-management.md#communiquer-un-compromis), [Dérogation datée et acceptation du risque](../../knowledge/qualite.md#derogation-datee-et-acceptation-du-risque)

### « Comment coordonnes-tu IT, front office, middle office et conformité ? », « Comment suis-tu un plan d'action ? »

**En clair.** Pour l'anomalie des swaps, quatre équipes sont concernées : l'IT corrige `report-builder`, alan au middle office (l'équipe qui vérifie les opérations après leur signature) valide les montants, katherine à la conformité décide de prévenir l'autorité. Si chacun pense que c'est l'autre, rien n'avance. Mon rôle est que chacun sache ce qu'il fait et quand.

- Je nomme qui fait quoi pour chaque anomalie (une matrice <span class="term" data-term="raci">RACI</span>) : l'IT corrige, le middle office valide la donnée, la conformité décide de la notification.
- Un plan d'action par anomalie grave : action, propriétaire, date, critère de clôture.
- Un point court et régulier, et un tableau partagé que chacun peut lire sans moi.
- Je ne clos qu'après avoir vérifié l'effet en production : le contrôle est vert plusieurs jours de suite.

**La phrase à éviter** : « J'organise une grande réunion avec tout le monde. » Sans responsable par action ni date, la réunion finit sans décision et l'anomalie reste ouverte des mois.

**Ma réponse en 30 secondes** :

> « Pour chaque anomalie, je nomme qui fait quoi avec une matrice RACI, un tableau qui dit qui réalise, qui décide, qui est consulté et qui est informé : l'IT corrige, le middle office valide la donnée, la conformité décide de la notification. Pour chaque anomalie grave, j'écris un plan d'action avec l'action, le propriétaire, la date et le critère de clôture. Je tiens un point court et régulier, et un tableau partagé que chacun peut lire sans moi. Et je ne clos une action qu'après avoir vérifié l'effet en production, par exemple le contrôle vert plusieurs jours de suite. »

**À relire** : [RACI](../../knowledge/culture-entreprise.md#raci), [Suivre les actions](../../knowledge/incidents.md#suivre-les-actions), [Exercice 7](exercices.md#exercice-7-prioriser-un-stock-danomalies-et-suivre-le-plan-daction)

### « Comment présentes-tu tes résultats à un manager pressé ? »

**En clair.** grace a deux minutes entre deux réunions. Si ada commence par sa méthode, grace repart sans savoir quoi décider. Si elle commence par « le stock d'anomalies graves a baissé de moitié, il me faut un accord pour corriger l'historique » [exemple], grace décide tout de suite.

- La conclusion d'abord, en une phrase, puis le chiffre qui la prouve, puis ce que j'attends de lui.
- Un graphique simple : l'évolution du stock d'anomalies, ou les anomalies par cause.
- Je dis ce que je ne sais pas encore et quand je le saurai.

**La phrase à éviter** : « Je présente ma démarche dans l'ordre, puis les résultats. » Le manager décroche avant la conclusion et ne sait pas ce que j'attends de lui.

**Ma réponse en 30 secondes** :

> « Je donne la conclusion d'abord, en une phrase, puis le chiffre qui la prouve, puis ce que j'attends de la personne. Par exemple : le stock d'anomalies graves a baissé de moitié en un mois, la cause principale est corrigée, et j'ai besoin de votre accord pour renvoyer l'historique. Si un graphique aide, je montre un seul graphique simple, comme l'évolution du stock d'anomalies ou les anomalies par cause. Je dis aussi ce que je ne sais pas encore et quand je le saurai. La méthode, je la garde pour les questions. »

**À relire** : [Visualiser les données](../../knowledge/donnees-decision.md#visualiser-les-donnees), [Décider avec les données](../../knowledge/donnees-decision.md#decider-avec-les-donnees)

## Questions de comportement

### « Raconte une anomalie difficile que tu as résolue »

**En clair.** Le recruteur ne cherche pas l'anomalie la plus technique : il veut voir ma démarche sur un cas réel, du premier signal jusqu'au contrôle qui empêche le retour. La méthode STAR (situation, tâche, action, résultat) donne l'ordre du récit. Je finis toujours par ce que j'ai appris.

- J'utilise la <span class="term" data-term="star-method">méthode STAR</span> : situation, tâche, action, résultat, puis ce que j'ai appris.
- Je montre ma démarche : qualification, délimitation, une ligne suivie de bout en bout, la cause vérifiée par une prédiction.
- Je finis par la correction pérenne et le contrôle ajouté, avec un chiffre : « l'anomalie n'est jamais revenue, le contrôle a trouvé deux cas semblables le trimestre suivant » [chiffres d'exemple].

**La phrase à éviter** : « J'ai résolu beaucoup d'anomalies, je suis assez bon pour ça. » Sans histoire précise, le recruteur n'a aucune preuve, et il passe au candidat suivant qui en a une.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : un lundi, le contrôle d'exactitude a signalé 3 400 swaps déclarés mille fois trop petits. Ma tâche était de trouver la cause et de faire corriger avant que l'erreur ne grossisse. J'ai qualifié l'anomalie, je l'ai délimitée à un seul système source, j'ai suivi une transaction de bout en bout et j'ai trouvé une table de mapping modifiée le 2 juin, puis j'ai vérifié que cette cause prédisait exactement les lignes touchées. L'IT a corrigé la table et l'historique a été renvoyé ; j'ai ajouté un contrôle d'exactitude, l'anomalie n'est jamais revenue et le contrôle a trouvé deux cas semblables le trimestre suivant [chiffres d'exemple]. J'en ai retenu qu'une table de référence non relue est un risque à part entière. »

**À relire** : [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star), [Enquêter sur une anomalie](../../knowledge/donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine)

### « Raconte une erreur que tu as commise »

**En clair.** Le recruteur ne cherche pas quelqu'un qui ne se trompe jamais, mais quelqu'un qui voit son erreur, la signale et change sa façon de faire. Exemple : ada avait écrit un contrôle avec un `INNER JOIN`, qui ne pouvait pas voir les transactions absentes du rapport. Ce qu'elle a fait ensuite compte plus que l'erreur.

- Un vrai cas, par exemple une requête de contrôle avec un `INNER JOIN` qui ne voyait pas les lignes manquantes.
- Comment je l'ai découverte, ce que j'ai fait tout de suite (prévenir, corriger), et ce que j'ai changé dans ma façon de faire (une recette avec un cas manquant injecté).
- Pas de faux défaut : le recruteur cherche quelqu'un qui signale ses erreurs, pas quelqu'un qui n'en fait pas.

**La phrase à éviter** : « Mon défaut, c'est que je suis trop perfectionniste. » C'est un faux défaut que tout recruteur reconnaît : il en conclut que je cache mes vraies erreurs.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : j'avais écrit une requête de contrôle avec un INNER JOIN, et pendant deux semaines elle n'a pas vu les transactions absentes du rapport. Je m'en suis aperçu en comparant les totaux à la main pour une autre raison. J'ai prévenu tout de suite mon responsable, j'ai corrigé la requête avec une jointure externe et j'ai relancé le contrôle sur les deux semaines : trois transactions manquaient [chiffres d'exemple]. Depuis, chaque contrôle que j'écris passe une recette avec un cas manquant injecté exprès. J'en ai retenu qu'un contrôle qui ne sonne jamais doit aussi être vérifié. »

**À relire** : [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star), [Réconcilier deux sources](../../knowledge/donnees-decision.md#reconcilier-deux-sources)

### « Tu as trouvé une erreur dans un rapport déjà envoyé, et ton manager te dit d'attendre. Que fais-tu ? »

**En clair.** ada découvre que des montants faux sont partis chez le régulateur depuis deux mois, et son manager lui dit d'attendre la fin du trimestre. Attendre fait grossir le stock à corriger, et une erreur découverte par le régulateur coûte plus cher qu'une erreur signalée par la banque. Ce n'est ni à ada ni à son manager de décider seuls : c'est le rôle de la conformité.

- Je documente l'anomalie et ma qualification par écrit, avec les chiffres.
- J'explique le risque d'attendre : le stock à corriger grossit, et une erreur découverte par le régulateur coûte plus cher qu'une erreur signalée.
- Je propose de faire décider la conformité, qui en a la responsabilité.
- Je ne cache pas l'anomalie et je ne la corrige pas en douce.

**La phrase à éviter** : « Si mon manager dit d'attendre, j'attends. » Ou à l'inverse : « je corrige moi-même sans rien dire. » Dans les deux cas, la banque porte un risque que personne de responsable n'a décidé.

**Ma réponse en 30 secondes** :

> « Je documente d'abord l'anomalie et ma qualification par écrit, avec les chiffres : combien de déclarations, depuis quand, quel impact. J'explique à mon manager le risque d'attendre : le stock à corriger grossit chaque jour, et une erreur découverte par le régulateur coûte plus cher qu'une erreur signalée. Je lui propose de soumettre la décision à la conformité, qui en a la responsabilité, et je reste ouvert à ses raisons. Je ne cache pas l'anomalie, et je ne la corrige pas en douce non plus. Mon rôle est que la bonne personne décide en connaissant les faits. »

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
