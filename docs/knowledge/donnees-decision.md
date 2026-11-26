# Données et décision

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : product owner, data analyst, data engineer, développeur back-end, engineering manager.
    - **Usages** : je prépare un entretien sur l'A/B testing ou les plateformes de données ; je lis le résultat d'une expérience avant de garder une version ; je choisis entre entrepôt, lac et lakehouse ; je relis une requête qui calcule un taux de conversion ; je prouve une économie cloud par un coût unitaire ; un contrôle de qualité est en échec ce matin et je cherche la cause de l'anomalie.

!!! abstract "Les échelles"
    Les pastilles de couleur sous les titres disent à quelle échelle une notion s'applique :

    - <span class="pill pill-scope pill-scope-code">Code</span> les classes, fonctions et modules d'un programme ;
    - <span class="pill pill-scope pill-scope-app">Application</span> un service ou une application et son découpage interne ;
    - <span class="pill pill-scope pill-scope-system">Système</span> plusieurs services qui communiquent par le réseau ;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> les serveurs, le réseau, les zones et les clusters, physiques ou virtuels ;
    - <span class="pill pill-scope pill-scope-enterprise">Entreprise</span> le système d'information entier et son organisation.

    Détail et mots ambigus : [carte des échelles](architecture.md#carte-des-echelles).

« On ne peut pas améliorer ce qu'on ne mesure pas. » Cette page explique comment passer d'une donnée brute à une décision : choisir ce qu'on mesure, l'avoir à temps, le montrer clairement, expérimenter pour prouver un effet, prédire, gouverner les données, construire la plateforme qui les transporte, contrôler chaque jour la qualité des données produites par d'autres, et suivre ce que tout cela coûte. Le site `my-shop` et ses chiffres sont fictifs.

:material-swap-horizontal: Les outils cités dans cette page : lesquels se remplacent, lesquels se combinent ? Voir [Complémentaires ou concurrents](outils.md#complementaires-ou-concurrents).
{ .doc-ref }

## Vocabulaire

**Donnée** : un fait enregistré (« la commande 42 a été payée à 10:03 »). **Métrique** : un chiffre calculé à partir des données (« 1 200 commandes payées hier »). **KPI** (Key Performance Indicator) : la poignée de métriques qu'une équipe a choisi de suivre parce qu'elles disent si elle atteint son objectif.

**Tableau de bord** : une page qui affiche des métriques, mise à jour automatiquement.

Un <span class="term" data-term="sli">SLI</span> (Service Level Indicator) est l'indicateur que je mesure vraiment, par exemple la part des jours où le tableau de bord du chiffre d'affaires est à jour avant 9 h. Un <span class="term" data-term="slo">SLO</span> (Service Level Objective) est la cible interne que l'équipe se fixe sur cet indicateur, par exemple 99 % des jours. Un <span class="term" data-term="sla">SLA</span> (Service Level Agreement) est la promesse écrite dans un contrat avec un client, avec une pénalité si elle n'est pas tenue, par exemple 97 % des jours, sinon un avoir sur la facture ; il est en général plus lâche que le SLO, pour que l'équipe soit alertée avant de devoir payer.

**Traitement par lots (batch)** : les données sont collectées puis traitées d'un bloc, par exemple chaque nuit. **Flux (streaming)** : chaque événement est traité dès qu'il arrive, en quelques secondes.

``` { .text .ex-illus title="Illustration" }
batch       00:00 à 23:59  les commandes s'accumulent
            02:00          le job nocturne calcule les chiffres de la veille
            09:00          le tableau de bord montre « hier : 1 200 commandes »

streaming   10:03:12       la commande 42 est payée
            10:03:14       le compteur du tableau de bord passe à 431 pour aujourd'hui
```

```mermaid
flowchart LR
    EV["Commandes payées"] --> ST[("Stockage")]
    ST -- "job nocturne, 02:00" --> BD["Tableau de bord<br/>chiffres d'hier"]
    EV -- "chaque événement, en secondes" --> FL["Traitement en flux"]
    FL --> RT["Compteur du jour"]
```

## Décider avec les données

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

<a class="pill pill-dora" href="https://dora.dev/capabilities/monitoring-systems/">DORA · Monitoring systems to inform business decisions</a>

J'ouvre un tableau de bord en espérant qu'il me dise quoi faire : il ne le fera pas. Une décision **pilotée par les données** (data-driven decision making) part d'une question, pas d'un tableau de bord. J'écris **avant** de regarder les chiffres ce que je ferai selon le résultat, sinon je risque de trouver après coup une histoire qui colle aux chiffres.

``` { .text .ex-illus title="Illustration" }
Question   les clients abandonnent-ils le paiement à cause de l'étape 3-D Secure ?
Mesure     taux d'abandon à chaque étape du paiement, sur 30 jours
Décision   si plus de 20 % (exemple) des abandons ont lieu à l'étape 3-D Secure,
           on teste le paiement en un clic pour les cartes déjà enregistrées
```

```mermaid
flowchart LR
    Q["Question"] --> RG["Règle de décision<br/>écrite avant"]
    RG --> MS["Mesure"]
    MS --> DC{"Seuil atteint ?"}
    DC -- "oui" --> A1["Action prévue"]
    DC -- "non" --> A2["Pas de changement"]
```

Pièges :

- **métrique de vanité** : un chiffre qui monte toujours et ne décide de rien (« nombre total de comptes créés depuis 2015 ») ;
- **corrélation n'est pas causalité** : les clients qui utilisent l'application mobile achètent plus, mais ce sont peut-être les clients fidèles qui l'installent ; seule une expérience (voir A/B testing) prouve un effet ;
- la <span class="term" data-term="goodhart-law">loi de Goodhart</span> : une mesure qui devient un objectif cesse d'être une bonne mesure ;
- regarder les chiffres d'abord, puis trouver une histoire qui leur va.

!!! noob "As noob"
    Les ventes de glaces et les noyades montent ensemble chaque été : les glaces ne font pas couler les gens, c'est la chaleur qui pousse à faire les deux. Un troisième facteur caché, ici la fidélité des clients, peut de la même façon faire monter ensemble l'usage de l'application et les achats. La phrase à retenir : **deux chiffres qui bougent ensemble ne disent pas lequel cause l'autre, ni même si l'un cause l'autre.**

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | une personne écrit parfois la question et le seuil avant d'ouvrir les chiffres, souvent après coup |
    | N2 | chaque décision importante a sa fiche (question, mesure, seuil, action prévue), écrite avant de regarder, dans un modèle partagé |
    | N3 | le seuil est branché sur la mesure : quand il est franchi, l'action prévue part toute seule (ticket créé, fonctionnalité coupée, alerte au responsable) |
    | N4 | l'équipe compte combien de décisions ont suivi leur règle écrite et combien de règles se sont révélées mal calibrées, et revoit ses seuils d'après ces chiffres |

    **Je mesure** : la part des décisions produit du trimestre qui ont une règle de décision datée d'avant la lecture des chiffres, lue dans l'historique des fiches de décision ; la part des KPI suivis qui ont déjà déclenché une action, lue dans les tickets.

## Time to insight

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le <span class="term" data-term="time-to-insight">time to insight</span> est le délai entre le moment où quelque chose se passe et le moment où quelqu'un peut décider à partir de cette information.

``` { .text .ex-illus title="Illustration" }
10:00  une mise en production casse le paiement par carte étrangère
10:00  batch nocturne : visible le lendemain à 09:00 dans le rapport   time to insight : 23 h
10:05  streaming + alerte sur le taux d'erreur du paiement             time to insight : 5 min
```

Raccourcir ce délai coûte cher (infrastructure de streaming, astreinte). On ne le fait que là où décider vite change le résultat : un paiement cassé fait perdre des ventes à chaque minute, alors que le chiffre d'affaires du mois peut attendre le lendemain matin.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | on découvre les incidents métier par le rapport du lendemain ou par un client qui appelle |
    | N2 | les parcours qui rapportent (paiement, inscription) ont une métrique mise à jour en minutes, sur un tableau de bord |
    | N3 | une alerte prévient l'astreinte quand la métrique sort de sa plage, sans que personne ne regarde l'écran |
    | N4 | l'équipe mesure pour chaque parcours le délai entre l'incident et sa détection, et décide d'après ce délai où payer du temps réel et où garder le batch |

    **Je mesure** : le délai médian entre le début d'un incident et sa détection, lu dans les comptes rendus d'incident ; la part des incidents détectés par une alerte plutôt que par un client.

## Analytique en temps réel

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

L'<span class="term" data-term="real-time-analytics">analytique en temps réel</span> calcule des métriques en continu, sur un flux d'événements, au lieu d'attendre un traitement par lots. Outils courants : Kafka avec Flink ou Kafka Streams, l'ingestion en flux de BigQuery, ClickHouse (voir [Panorama des outils](outils.md)).

*BigQuery : concurrent de Snowflake, Databricks, ClickHouse ; complémentaire de PostgreSQL, dbt*
{ .tool-rel }

| Besoin | Temps réel ? |
|---|---|
| je dois bloquer une fraude pendant que le client paie, avant que la commande ne parte | oui : la décision se prend en quelques secondes |
| je veux voir tout de suite qu'une mise en production a cassé un parcours, comme le paiement par carte étrangère | oui, mais une métrique d'observabilité suffit souvent |
| le comité de direction veut le chiffre d'affaires du mois, qu'il regarde une fois par mois | non : un batch nocturne est moins cher et plus simple |
| mon équipe data science entraîne un modèle de recommandation de produits | non en général : on entraîne sur l'historique |

**Risques.** Un flux coûte en continu, même la nuit où personne ne regarde : je réserve le temps réel aux décisions qui se prennent en secondes. Un flux qui prend du retard affiche un chiffre faux sans le dire : je surveille le retard des consommateurs et j'affiche l'heure de la dernière mise à jour. Les événements en double ou arrivés en retard faussent les compteurs : je dédoublonne par identifiant et je recalcule la journée en batch pour corriger.

:material-book-open-variant: Doc de référence : [Apache Kafka, documentation](https://kafka.apache.org/documentation/) (consultée en novembre 2026) ; [Apache Flink, documentation](https://nightlies.apache.org/flink/flink-docs-stable/) (version stable, consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un script ou une requête lancée à la main toutes les quelques minutes sert de « temps réel » |
    | N2 | un pipeline de flux (Kafka, Flink) calcule les métriques en continu, déployé et surveillé comme un service |
    | N3 | le flux décide seul : une transaction suspecte est bloquée ou une alerte part, sans intervention humaine |
    | N4 | l'équipe suit le retard du flux, le coût mensuel de chaque métrique temps réel et le nombre de décisions qu'elle a vraiment changées, et repasse en batch ce qui ne sert pas |

    **Je mesure** : le retard du flux en secondes, lu dans la supervision de Kafka (retard des consommateurs) ; le coût mensuel de l'infrastructure de flux divisé par le nombre de métriques temps réel encore utilisées.

## A/B testing

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

<a class="pill pill-practice" href="../livraison/#deploiement-progressif" title="niveau 4 : elle est pilotée par la mesure">Pratique · Déploiement progressif · N4</a>
<a class="pill pill-dora" href="https://dora.dev/capabilities/team-experimentation/">DORA · Team experimentation</a> <a class="pill pill-dora" href="https://dora.dev/capabilities/customer-feedback/">DORA · Customer feedback</a>

Un <span class="term" data-term="ab-test">A/B test</span> (expérience contrôlée) montre deux versions à deux groupes d'utilisateurs tirés au hasard, en même temps, et compare un indicateur choisi à l'avance. Le hasard rend les deux groupes comparables : la différence vient de la version, pas des utilisateurs.

!!! noob "As noob"
    C'est le principe d'un essai de médicament : on tire au sort qui reçoit le nouveau traitement, pour que les deux groupes se ressemblent en tout (âge, habitudes, saison) sauf sur ce qu'on teste. Si on laissait les gens choisir, les plus curieux prendraient la nouveauté et fausseraient la comparaison. La phrase à retenir : **c'est le tirage au sort qui permet de dire que la différence vient de la version.**

À éviter, la comparaison avant et après la mise en ligne, sans groupe témoin : tout ce qui a changé en même temps (une campagne d'e-mails lancée le même lundi, la paie de fin de mois, une panne chez un concurrent) est mis au crédit du nouveau bouton.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : avant et après la mise en ligne du bouton, sans groupe témoin
select case when day < '2026-11-02' then 'avant' else 'après' end as periode,
       sum(orders) * 1.0 / sum(visitors) as conversion
from daily_traffic
where day between '2026-10-19' and '2026-11-15'
group by 1;
```

Le même bouton mesuré en A/B test, les deux groupes sur la même période :

``` { .text .ex-illus title="Illustration" }
version A (bouton actuel)        10 000 visiteurs   300 commandes   3,00 %
version B (bouton « en 1 clic ») 10 000 visiteurs   345 commandes   3,45 %
écart : +0,45 point, soit +15 % relatifs
test statistique (z sur deux proportions) : p = 0,07 environ
```

B semble meilleure de 15 %, mais le résultat n'est **pas** <span class="term" data-term="statistical-significance">statistiquement significatif</span> au seuil habituel de 5 % : avec ce volume, un écart pareil arrive par hasard environ 7 fois sur 100. Il faut plus de visiteurs avant de conclure. (Chiffres d'exemple, calcul à refaire avec un outil.)

!!! noob "As noob"
    Je lance une pièce dix fois : sept « pile » n'ont rien d'extraordinaire, même avec une pièce parfaitement équilibrée. Le p = 0,07 dit la même chose : si les deux versions étaient en réalité équivalentes, on verrait un écart au moins aussi grand environ 7 fois sur 100, par simple hasard. La phrase à retenir : **« pas significatif » ne veut pas dire « pas d'effet », mais « pas assez de données pour écarter le hasard ».**

L'**intervalle de confiance** dit la même chose en image : c'est la plage des écarts compatibles avec les données observées, ici à 95 %. Écart estimé : +0,45 point ; intervalle : environ -0,04 à +0,94 point. Il contient 0, donc « aucune différence » reste plausible. Avec deux fois plus de visiteurs et les mêmes taux (hypothèse), l'intervalle se resserre autour du même point, de +0,10 à +0,80 point, et ne contient plus 0 : on peut conclure. On lit un résultat d'A/B test dans cet ordre : l'intervalle contient-il 0, puis sa borne basse vaut-elle encore le changement. [À prendre avec précaution : intervalles calculés à la main avec l'approximation normale des deux proportions.]

!!! noob "As noob"
    L'intervalle de confiance, c'est la fourchette d'un sondage : « entre 48 et 52 % » plutôt qu'un seul chiffre qui ferait croire à une précision qu'on n'a pas. Ici, la fourchette va d'un léger recul à un net gain : on ne sait pas encore de quel côté on est. La phrase à retenir : **si la fourchette contient zéro, l'écart peut encore venir du hasard.**

<figure class="diagram"><svg viewBox="0 0 320 128" role="img" aria-label="Intervalle de confiance à 95 % de l'écart entre B et A"><line class="set" x1="40" y1="95" x2="300" y2="95"/><line class="set" x1="105" y1="15" x2="105" y2="92" stroke-dasharray="3 2"/><rect class="hit" x="99.8" y="30" width="127.4" height="10"/><circle class="layer layer-3" cx="163.5" cy="35" r="3"/><rect class="hit" x="118" y="70" width="91" height="10"/><circle class="layer layer-3" cx="163.5" cy="75" r="3"/><text x="40" y="24" text-anchor="start">10 000 par groupe : de -0,04 à +0,94, contient 0</text><text x="40" y="64" text-anchor="start">20 000 par groupe (hypothèse) : de +0,10 à +0,80</text><text x="40" y="107" text-anchor="middle">-0,5</text><text x="105" y="107" text-anchor="middle">0</text><text x="170" y="107" text-anchor="middle">+0,5</text><text x="235" y="107" text-anchor="middle">+1</text><text x="300" y="107" text-anchor="middle">+1,5</text><text x="170" y="122" text-anchor="middle">écart B moins A, en points de conversion</text></svg><figcaption>Même écart estimé, deux tailles d'échantillon (chiffres d'exemple)</figcaption></figure>

```mermaid
flowchart LR
    H["Hypothèse, indicateur,<br/>taille d'échantillon"] --> V["Visiteurs"]
    V --> RND{"Tirage au hasard"}
    RND -- "50 %" --> A["Version A"]
    RND -- "50 %" --> B["Version B"]
    A --> MES["Indicateur mesuré<br/>pendant la durée fixée"]
    B --> MES
    MES --> STAT["Test statistique"]
    STAT --> DEC["Garder B, garder A,<br/>ou ne pas conclure"]
```

Règles :

- fixer **avant** l'indicateur principal, la durée et le nombre de visiteurs nécessaires (calcul de taille d'échantillon) ;
- ne pas s'arrêter dès que le résultat « a l'air bon » (le « peeking » multiplie les faux positifs) ;
- laisser tourner au moins une semaine complète, pour couvrir les jours creux et les jours pleins ;
- se méfier de l'effet de nouveauté : un nouveau bouton attire au début, puis l'effet retombe ;
- tester le dispositif avant de lire le résultat : chaque variante marche, la mesure part dans les deux, la répartition observée colle à la prévue ([Qualité : tester une fonctionnalité en A/B test](qualite.md#tester-une-fonctionnalite-en-ab-test)).

Le **calcul de taille d'échantillon** dit combien de visiteurs il faut par groupe pour voir un écart donné, s'il existe. Il dépend du taux de départ, de l'écart minimal qu'on veut détecter, du seuil de significativité (5 %) et de la puissance (80 % : la chance de voir l'écart s'il est réel).

!!! noob "As noob"
    Pour entendre un murmure, il faut écouter plus longtemps que pour entendre un cri : plus l'écart cherché est petit, plus il faut de visiteurs pour le distinguer du bruit. Une puissance de 80 % veut dire qu'un écart réel de cette taille serait repéré 8 fois sur 10, et raté 2 fois. La phrase à retenir : **on calcule le nombre de visiteurs avant de lancer le test, pas après avoir vu le résultat.**

``` { .text .ex-illus title="Illustration" }
taux de départ        3 % de conversion (version A)
écart à détecter      +0,5 point, soit 3,5 %
seuil et puissance    5 % (bilatéral), 80 %
résultat              environ 20 000 visiteurs par groupe, soit 40 000 au total
```

[À prendre avec précaution : nombre calculé à la main avec la formule approchée des deux proportions, à refaire avec un calculateur de taille d'échantillon.] L'exemple du dessus, à 10 000 visiteurs par groupe, en avait donc deux fois trop peu pour conclure sur un écart de cet ordre.

| A/B test ou canary ? | Canary | A/B test |
|---|---|---|
| but | vérifier qu'une version ne casse rien | mesurer si une version fait mieux |
| indicateur | erreurs, latence | conversion, panier moyen, rétention |
| durée | minutes à heures | une à plusieurs semaines |
| issue | on garde ou on revient en arrière | on garde la version gagnante, ou aucune |

Les trois indicateurs du tableau, en une ligne chacun :

- **taux de conversion** = commandes / visiteurs ; version A plus haut : 300 / 10 000 = 3,00 % ;
- **panier moyen** = chiffre d'affaires / nombre de commandes ; par exemple 13 500 € / 300 commandes = 45 € ;
- **rétention à 30 jours** = utilisateurs d'une cohorte encore actifs 30 jours après / taille de la cohorte ; par exemple 1 200 / 4 000 inscrits de mars = 30 %.

À éviter, le mauvais dénominateur : diviser les commandes par les seuls visiteurs qui ont vu le panier, et pas par tous les visiteurs affectés à la variante, donne un taux dix fois plus haut que la réalité, et un écart entre variantes qui dépend de qui arrive au panier.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : le dénominateur ne compte que les visiteurs qui ont vu le panier
select count(distinct o.order_id) * 1.0 / count(distinct c.visitor_id) as conversion
from cart_views c
left join orders o on o.visitor_id = c.visitor_id;
```

``` { .sql .ex-good title="Recommandé" }
-- Bien : commandes passées après l'affectation, divisées par tous les visiteurs de la variante
select a.variant,
       count(distinct o.order_id) * 1.0 / count(distinct a.visitor_id) as conversion
from ab_assignments a
left join orders o on o.visitor_id = a.visitor_id and o.created_at >= a.assigned_at
group by a.variant;
```

Les deux s'appuient souvent sur les mêmes <span class="term" data-term="feature-flag">feature flags</span> : voir [Déploiement progressif](livraison.md#deploiement-progressif). Source : Ron Kohavi, Diane Tang et Ya Xu, « Trustworthy Online Controlled Experiments » (2020).

:material-book-open-variant: Doc de référence : [Ron Kohavi, Diane Tang et Ya Xu, « Trustworthy Online Controlled Experiments »](https://experimentguide.com/) (2020) ; [Evan Miller, Sample Size Calculator](https://www.evanmiller.org/ab-testing/sample-size.html) (date de publication non indiquée)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | quelques tests sont lancés à la main, souvent lus avant la fin et sans calcul de taille d'échantillon |
    | N2 | chaque test passe par un outil d'expérimentation qui tire au hasard, fixe la durée et la taille à l'avance et calcule l'intervalle de confiance |
    | N3 | l'outil protège seul : il vérifie que la répartition observée colle à la prévue, coupe une variante qui dégrade une métrique garde-fou (taux d'erreur, chiffre d'affaires par visiteur) et n'affiche aucun verdict avant la taille prévue |
    | N4 | l'équipe suit la part de tests qui concluent, l'effet moyen des versions gardées et la part de tests arrêtés trop tôt, et revoit ses hypothèses et ses tailles d'échantillon d'après ces chiffres |

    **Je mesure** : la part des tests du trimestre dont la taille d'échantillon était fixée avant le lancement, lue dans l'outil d'expérimentation ; la part des tests qui concluent (gain, perte ou absence d'effet démontrée).

## Visualiser les données

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

<a class="pill pill-dora" href="https://dora.dev/capabilities/visual-management/">DORA · Visual management</a>

Une bonne visualisation répond à une question en un coup d'œil. Choisir le graphique d'après la question :

| Question | Graphique |
|---|---|
| comment ça évolue dans le temps, par exemple les commandes jour après jour sur trois mois ? | courbe |
| qui est le plus grand, par exemple quels pays rapportent le plus ? | barres horizontales, triées |
| quelle part du total, par exemple combien de paiements par carte et combien par virement ? | barres empilées à 100 % ; un camembert seulement avec 2 ou 3 parts |
| deux grandeurs sont-elles liées, par exemple le temps de chargement d'une page et le taux d'abandon du panier ? | nuage de points |
| où sont les valeurs extrêmes, par exemple les quelques requêtes beaucoup plus lentes que les autres ? | histogramme, boîte à moustaches |
| un seul chiffre compte vraiment, comme le nombre de commandes du jour | un grand nombre, avec sa tendance |

À éviter, résumer un montant ou une durée par sa seule moyenne : 300 commandes à 40 € et 3 commandes professionnelles à 5 000 € donnent un panier moyen de 89 €, un montant que presque aucun client ne dépense.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : la moyenne seule, tirée vers le haut par quelques très grosses commandes
select avg(total_eur) as panier_moyen
from fct_orders_paid;
```

``` { .sql .ex-good title="Recommandé" }
-- Bien : le nombre de commandes, la moyenne, la médiane et le p95 côte à côte (syntaxe PostgreSQL)
select count(*) as commandes,
       avg(total_eur) as moyenne,
       percentile_cont(0.5) within group (order by total_eur) as mediane,
       percentile_cont(0.95) within group (order by total_eur) as p95
from fct_orders_paid;
```

Pièges :

- des barres dont l'axe ne part pas de zéro : un écart de 2 % paraît énorme ;
- deux axes verticaux sur le même graphique : on peut faire dire n'importe quoi au croisement des courbes ;
- trop de couleurs : chacune doit avoir un sens ;
- un tableau de bord de 40 graphiques que personne ne lit : partir des 3 à 5 décisions qu'il doit aider à prendre.

Sources : Edward Tufte, « The Visual Display of Quantitative Information » (1983) ; Cole Nussbaumer Knaflic, « Storytelling with Data » (2015).

:material-book-open-variant: Doc de référence : [Edward Tufte, site de l'auteur](https://www.edwardtufte.com/) (consulté en novembre 2026) ; [Storytelling with Data, site de Cole Nussbaumer Knaflic](https://www.storytellingwithdata.com/) (consulté en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | chacun fait ses graphiques à sa façon, dans un tableur, sans règle commune |
    | N2 | l'équipe a un outil de tableaux de bord partagé et des règles écrites : axe à zéro pour les barres, médiane et p95 à côté de la moyenne, 3 à 5 graphiques par tableau |
    | N3 | les tableaux de bord sont décrits dans un fichier versionné, relu en merge request, et un tableau que personne n'a ouvert depuis 90 jours (exemple) est archivé automatiquement |
    | N4 | l'équipe suit le nombre de consultations de chaque tableau de bord et supprime ou refait ceux que personne n'ouvre |

    **Je mesure** : le nombre de tableaux de bord ouverts au moins une fois dans le mois divisé par le nombre total, lu dans les statistiques d'usage de l'outil ; le nombre moyen de graphiques par tableau.

## Gouvernance des données

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

<a class="pill pill-dora" href="https://dora.dev/capabilities/healthy-data-ecosystems/">DORA · Healthy data ecosystems</a>

La <span class="term" data-term="data-governance">gouvernance des données</span> fixe qui est responsable de chaque donnée, quelles règles de qualité elle doit respecter, qui peut y accéder, et combien de temps on la garde. Sans elle, deux tableaux de bord affichent deux « chiffres d'affaires » différents et personne ne sait lequel croire.

| Rôle | Responsabilité | Exemple |
|---|---|---|
| propriétaire (data owner) | décide des règles et des accès | la responsable produit des commandes |
| intendant (data steward) | fait respecter la qualité au quotidien | l'équipe `orders-service` |
| consommateur | utilise la donnée selon les règles | l'équipe qui fait les rapports financiers |

Un <span class="term" data-term="data-contract">contrat de données</span> écrit ces règles pour un jeu de données précis, et la CI peut le vérifier :

!!! noob "As noob"
    Un contrat de données, c'est le cahier des charges entre un fournisseur et un restaurant : quels produits, quel calibre, livrés à quelle heure, et qui appeler en cas de problème. Si le fournisseur change de calibre sans prévenir, le contrat le signale avant que les plats ne sortent ratés. La phrase à retenir : **le producteur d'une donnée s'engage par écrit sur ce qu'il livre, et la CI vérifie qu'il tient parole.**

``` { .yaml .ex-ref title="Référence" }
# Exemple : contrat de données (responsable, schéma, fraîcheur, rétention, accès)
dataset: orders_paid
owner: team-orders
schema:
  order_id: { type: integer, required: true, unique: true }
  total_cents: { type: integer, required: true, minimum: 0 }
  customer_email: { type: string, pii: true }
freshness: "données de moins de 15 minutes"
retention: "3 ans, puis anonymisation"
access: "lecture : finance, data ; customer_email masqué pour les autres"
```

Ce que la gouvernance couvre aussi :

- la **qualité** : complétude, unicité, fraîcheur, valeurs possibles ;
- le **<span class="term" data-term="data-lineage">lignage</span>** : d'où vient une donnée et par quelles transformations elle est passée ;
- le **catalogue** : la liste des jeux de données, avec leur description et leur propriétaire ;
- la **conformité** : données personnelles, durée de conservation, droit à l'effacement du <span class="term" data-term="gdpr">RGPD</span>.

**Risques.** Une gouvernance trop lourde (une validation pour chaque accès, un comité pour chaque colonne) pousse les équipes à copier les données dans des tableurs, hors de tout contrôle : je commence par les jeux de données qui servent à décider et je donne des accès par défaut raisonnables. Un catalogue que personne ne met à jour ment : je le génère depuis le code (modèles dbt, contrats) plutôt qu'à la main. Sans gouvernance, une fuite de données personnelles ou une demande d'effacement oubliée peut coûter une amende : je marque les colonnes personnelles dès le contrat.

Source : DAMA International, « DAMA-DMBOK: Data Management Body of Knowledge », 2e édition (2017).

:material-book-open-variant: Doc de référence : [DAMA International, DAMA-DMBOK](https://www.dama.org/cpages/body-of-knowledge) (2e édition, 2017)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | chaque jeu de données a un responsable connu de bouche à oreille, et les définitions vivent dans la tête des gens |
    | N2 | un catalogue liste les jeux de données, leur propriétaire et leur définition, et les plus importants ont un contrat de données écrit |
    | N3 | la CI bloque un changement de schéma qui casse un contrat, et les colonnes personnelles sont masquées par défaut, sans demande manuelle |
    | N4 | l'équipe suit la part de jeux de données avec propriétaire et contrat et le nombre de ruptures de contrat par mois, et s'attaque d'abord aux sources qui cassent le plus |

    **Je mesure** : la part des tables utilisées par un tableau de bord qui ont un propriétaire et un contrat, lue dans le catalogue ; le nombre de changements bloqués par le contrôle de contrat en CI, lu dans l'historique des pipelines.

## Data science et modèles prédictifs

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La **data science** extrait des connaissances des données avec des statistiques et de l'apprentissage automatique (machine learning). Un <span class="term" data-term="predictive-model">modèle prédictif</span> apprend sur l'historique pour estimer ce qui va probablement se passer.

``` { .text .ex-illus title="Illustration" }
Question     quels clients vont résilier leur abonnement le mois prochain ?
Historique   24 mois de clients, avec leurs usages et s'ils ont résilié ou non
Entraînement sur les 18 premiers mois
Évaluation   sur les 6 derniers mois, que le modèle n'a jamais vus
Résultat     parmi les 500 clients jugés « à risque », 210 ont vraiment résilié (exemple)
Décision     l'équipe client appelle en priorité ces 500 clients
```

Pièges :

- la **<span class="term" data-term="data-leakage">fuite de données</span>** : le modèle voit pendant l'entraînement une information qu'il n'aura pas en vrai (par exemple la date de résiliation), et ses résultats sont trop beaux pour être vrais ;
- la **dérive** : le monde change (nouvelle offre, nouvelle saison) et le modèle se trompe de plus en plus ; il faut surveiller ses résultats en production et le réentraîner ;
- un modèle que personne n'utilise : partir de la décision qu'il doit aider.

!!! noob "As noob"
    La fuite de données, c'est un élève qui révise avec le corrigé de l'examen sous les yeux : il a 20 sur 20 à l'entraînement, puis s'effondre le jour J, où personne ne lui donne le corrigé. Un modèle qui voit la date de résiliation pendant l'entraînement « devine » très bien qui résilie, avec une information qu'il n'aura jamais en production. La phrase à retenir : **un modèle ne doit apprendre qu'avec ce qu'il saura vraiment au moment de prédire.**

La dérive se voit sur une courbe mensuelle de la précision (parmi les clients jugés « à risque », la part qui a vraiment résilié, connue un mois plus tard) :

``` { .text .ex-illus title="Illustration" }
janvier   42 %   mise en production (210 sur 500)
février   41 %
mars      39 %   nouvelle offre lancée : les usages changent
avril     33 %   sous le seuil de 35 % fixé à l'avance : réentraînement déclenché
mai       43 %   modèle réentraîné sur les 18 derniers mois, nouvelle offre comprise
```

(Chiffres et seuil d'exemple.)

:material-book-open-variant: Doc de référence : [scikit-learn, « Common pitfalls and recommended practices »](https://scikit-learn.org/stable/common_pitfalls.html) (version stable, consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un modèle tourne dans le notebook d'une seule personne, évalué une fois |
    | N2 | chaque modèle est évalué sur une période qu'il n'a jamais vue, avec un seuil de précision fixé avant |
    | N3 | la précision en production est recalculée chaque mois, et un réentraînement ou une alerte part seul sous le seuil, comme les 35 % de l'exemple |
    | N4 | l'équipe compare ce que le modèle rapporte (clients retenus, appels utiles) à ce qu'il coûte, et décide de le garder, de le réentraîner ou de le retirer d'après ce bilan |

    **Je mesure** : la précision mensuelle du modèle en production comparée au seuil fixé, lue dans le rapport de suivi ; la part de la liste « à risque » que l'équipe client a vraiment appelée, lue dans l'outil de relation client.

## IA prédictive et IA générative

| | IA prédictive (machine learning classique) | IA générative (<span class="term" data-term="llm">LLM</span>, modèles d'images) |
|---|---|---|
| ce qu'elle produit | un chiffre, une classe, une probabilité | du texte, du code, une image |
| exemple | « ce client a 70 % de risque de résilier » | « rédige l'email de relance pour ce client » |
| données nécessaires | un historique étiqueté propre à l'entreprise | un modèle déjà entraîné, plus le contexte de la demande |
| comment on l'évalue | précision sur des données jamais vues | jeux d'évaluation, relecture humaine |

Les deux se combinent : le modèle prédictif choisit **qui** contacter, le modèle génératif aide à rédiger **quoi** lui dire. Voir [Agents, skills et contexte](ia-agents.md) et [IA en entreprise](ia-entreprise.md).

**Risques.** Demander un chiffre à l'IA générative (« quel client va résilier ? ») donne une réponse plausible mais jamais mesurée : dès qu'il faut un chiffre, j'utilise un modèle prédictif évalué sur des données jamais vues. Un texte généré peut inventer un fait, comme une remise qui n'existe pas, envoyé tel quel au client : je garde une relecture ou un contrôle automatique avant l'envoi. Un modèle prédictif entraîné sur un historique biaisé reproduit ce biais : je compare ses résultats par segment de clients.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | l'équipe essaie l'une ou l'autre au cas par cas, sans critère de choix |
    | N2 | chaque besoin passe par la même question (un chiffre ou un texte ?) et chaque usage a son jeu d'évaluation |
    | N3 | les sorties sont contrôlées automatiquement avant d'arriver au client : seuil de probabilité pour le prédictif, vérifications automatiques pour le génératif, et un humain ne relit que ce qui est rejeté |
    | N4 | l'équipe suit la précision du prédictif et la part des textes générés corrigés à la relecture, et ajuste ses seuils et ses consignes d'après ces chiffres |

    **Je mesure** : la part des textes générés modifiés ou rejetés à la relecture, lue dans l'outil de relecture ; la précision du modèle prédictif sur le mois écoulé.

## Plateforme de données

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a>

<a class="pill pill-dora" href="https://dora.dev/capabilities/healthy-data-ecosystems/">DORA · Healthy data ecosystems</a>

!!! info "Section rédigée en novembre 2026"
    Les produits de données fusionnent, changent de nom et ajoutent des fonctions tous les ans. Les noms cités sont des exemples, et leurs capacités sont à vérifier au moment de la lecture.

Une **plateforme de données** est l'ensemble des briques qui amènent une donnée de l'application qui la produit jusqu'à la personne ou au modèle qui l'utilise. Les sections précédentes parlent de ce qu'on fait des chiffres ; celle-ci parle de la tuyauterie qui les fabrique.

``` { .text .ex-illus title="Illustration" }
sources          intégration          stockage             transformation        usage
orders-service ─┐                                                              ┌─ tableaux de bord
payments-service├─ CDC, connecteurs ─> entrepôt ou lac ─> dbt, Spark ─────────┼─ application de données
fichiers, API  ─┘                                                              └─ modèles (MLOps)
                 └──────────── orchestration (Airflow) et tests de qualité à chaque étape ───────────┘
```

Règle générale : commencer par le plus simple qui répond à la question. Pour `my-shop`, un entrepôt managé, un outil de connecteurs, dbt et un orchestrateur couvrent l'essentiel ; Spark, le lakehouse et le MLOps arrivent quand un besoin précis les demande.

*dbt : complémentaire de Airflow, Fivetran, Airbyte, BigQuery, Snowflake*
{ .tool-rel }


### Entrepôt, lac ou lakehouse

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="data-warehouse">entrepôt de données</span> stocke des tables structurées, optimisées pour l'analyse en SQL (BigQuery, Snowflake, Redshift). Un <span class="term" data-term="data-lake">lac de données</span> stocke des fichiers bruts de tous formats sur un stockage objet peu cher (buckets S3 ou GCS, fichiers Parquet, JSON, images). Le <span class="term" data-term="lakehouse">lakehouse</span> ajoute au lac ce qui manquait pour l'analyse : des transactions, un schéma, l'historique des versions, grâce à un <span class="term" data-term="open-table-format">format de table ouvert</span> (Delta Lake, Apache Iceberg, Apache Hudi).

*Snowflake : concurrent de BigQuery, Databricks, ClickHouse ; complémentaire de dbt*
{ .tool-rel }


!!! noob "As noob"
    L'entrepôt, c'est une bibliothèque : des livres rangés et catalogués, faciles à retrouver, mais il faut tout trier avant de ranger. Le lac, c'est un grenier : on y met tout, pour pas cher, sans trier, et retrouver quelque chose demande de fouiller. Le lakehouse, c'est ce grenier auquel on ajoute des étagères étiquetées et un registre des entrées et sorties. La phrase à retenir : **on choisit entre ranger avant (entrepôt) et ranger au moment de chercher (lac) ; le lakehouse essaie d'avoir les deux.**

| | Entrepôt | Lac | Lakehouse |
|---|---|---|---|
| ce qu'on y met | tables nettoyées | tout, brut | tout, avec des tables transactionnelles par-dessus |
| langage | SQL | code (Spark, Python) | SQL et code sur les mêmes fichiers |
| force | simple, rapide, peu d'exploitation | peu cher, garde tout, accepte texte et images | un seul stockage pour l'analyse et le machine learning |
| faiblesse | coût au volume calculé, données non structurées mal servies | devient vite un « marécage » sans catalogue ni qualité | plus de briques à comprendre et à régler |
| exemples | BigQuery, Snowflake | bucket + Parquet | Databricks, ou Iceberg lu par plusieurs moteurs |

**Quand** : un entrepôt dès que les rapports ralentissent la base de production (voir [Faire grandir une base de données](sql.md#faire-grandir-une-base-de-donnees)) ; un lac quand il faut garder beaucoup de données brutes ou non structurées (journaux, documents, images pour un modèle) ; un lakehouse quand l'équipe data science et l'équipe d'analyse travaillent sur les mêmes gros volumes et qu'on refuse de copier les données deux fois. **Pas** : un lakehouse pour quelques dizaines de gigaoctets de tables, qu'un entrepôt managé sert sans effort.

**Pourquoi** : séparer l'analyse de la production protège l'application et donne aux analystes des requêtes rapides sur tout l'historique. Le coût : une copie des données à tenir à jour et à gouverner. Les frontières bougent : BigQuery et Snowflake savent lire des tables Iceberg, Databricks propose un entrepôt SQL (à vérifier selon les offres).

*Databricks : concurrent de BigQuery, Snowflake ; complémentaire de Spark, dbt*
{ .tool-rel }


**Comment** : les données arrivent en trois couches, souvent nommées bronze, argent, or (*medallion architecture*, terme popularisé par Databricks) ou brut, préparé, métier.
``` { .text .ex-illus title="Illustration" }
raw.orders_events        copie brute des événements de orders-service, jamais modifiée
staging.stg_orders       une ligne par commande, types corrigés, doublons retirés
marts.fct_orders_paid    commandes payées, prêtes pour le tableau de bord du chiffre d'affaires
```

```mermaid
flowchart LR
    SRC["orders-service"] --> B["Bronze, brut<br/>raw.orders_events"]
    B -- "types, doublons" --> S["Argent, préparé<br/>staging.stg_orders"]
    S -- "règles métier" --> G["Or, métier<br/>marts.fct_orders_paid"]
    G --> D["Tableau de bord"]
    G --> ML["Modèles"]
```

:material-book-open-variant: Doc de référence : [Databricks, « What is a medallion architecture? »](https://www.databricks.com/glossary/medallion-architecture) (consultée en novembre 2026) ; [Michael Armbrust et al., « Lakehouse », CIDR](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf) (2021)
{ .doc-ref }

### Intégrer les données : ETL ou ELT

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

L'<span class="term" data-term="etl">ETL</span> (*Extract, Transform, Load*) transforme les données **avant** de les charger dans la destination. L'<span class="term" data-term="elt">ELT</span> les charge **brutes**, puis les transforme **dans** l'entrepôt, en SQL. L'ELT domine depuis que les entrepôts managés calculent vite et pas cher ; l'ETL reste utile quand il faut filtrer ou anonymiser avant que la donnée n'arrive (données personnelles, volumes énormes, destination qui ne sait pas calculer).

!!! noob "As noob"
    L'ETL, c'est éplucher les légumes au marché avant de les rapporter. L'ELT, c'est tout rapporter dans la cuisine (l'entrepôt), qui a de bons outils, et éplucher là-bas, en gardant les légumes bruts au cas où on change de recette. La phrase à retenir : **l'ELT garde la donnée brute et transforme dans l'entrepôt ; l'ETL filtre avant, quand certaines données ne doivent même pas arriver.**

```mermaid
flowchart LR
    subgraph ETL["ETL"]
        direction LR
        S1["Sources"] --> T1["Transformer<br/>serveur d'intégration"] --> W1[("Destination")]
    end
    subgraph ELT["ELT"]
        direction LR
        S2["Sources"] --> W2[("Entrepôt<br/>tables brutes")] --> T2["Transformer en SQL<br/>dbt, dans l'entrepôt"] --> W3[("Tables métier")]
    end
```

| Outil | Rôle | Quand le choisir |
|---|---|---|
| connecteurs managés (Fivetran, Airbyte) | Extract et Load depuis des centaines de sources (bases, SaaS, API) | ELT, sources standard, pas envie d'écrire des connecteurs |
| <span class="term" data-term="cdc">CDC</span> (Debezium, Datastream) | lit le journal de la base et copie chaque changement en continu | données de production fraîches sans charger la base ; voir [le piège de l'écriture puis de la publication](api-rest-async.md#le-piege-de-lecriture-puis-de-la-publication) |
| Apache NiFi | flux de données dessinés dans une interface graphique, routage et transformation au fil de l'eau | beaucoup de sources hétérogènes, équipe qui préfère configurer que coder |
| Snowflake Openflow | service d'intégration de Snowflake, construit sur NiFi (annoncé en 2025, à vérifier) | déjà sur Snowflake, besoin de flux gérés au même endroit |
| Google Cloud Data Fusion | ETL graphique managé de Google Cloud, construit sur le projet open source CDAP (à vérifier) | déjà sur Google Cloud, équipe peu à l'aise avec le code |
| dbt | le T de l'ELT : des modèles SQL versionnés, testés et documentés, exécutés dans l'entrepôt | toute transformation en SQL dans un entrepôt |

**Quand** : un outil graphique quand les flux sont nombreux, simples et maintenus par des personnes qui ne codent pas ; du code (dbt, Spark) dès que les transformations portent des règles métier qu'on veut relire en merge request et tester. **Pas** : un outil graphique pour des règles métier complexes, difficiles à relire et à tester hors de l'interface.

**Pourquoi** : écrire soi-même un connecteur par source coûte cher à maintenir (pagination, limites d'API, changements de schéma). Le gain des outils : la donnée arrive sans code ; le coût : une facture souvent au volume, et une dépendance au format de l'outil.

**Comment** : un modèle dbt est un `SELECT` dans un fichier ; `ref()` déclare la dépendance, dbt en déduit l'ordre d'exécution et le <span class="term" data-term="data-lineage">lignage</span>.

À éviter, le nom de table écrit en dur : dbt ne voit plus la dépendance, peut lancer ce modèle avant `stg_orders` et lire la version de la veille, et le lignage s'arrête là.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : table écrite en dur, dbt ignore la dépendance et l'ordre d'exécution
select order_id, customer_id, total_cents / 100.0 as total_eur, paid_at
from analytics.staging.stg_orders
where status = 'paid'
```

La version avec `ref()` :

``` { .sql .ex-good title="Recommandé" }
-- Bien : modèle dbt, un SELECT qui déclare sa dépendance avec ref()
select
    order_id,
    customer_id,
    total_cents / 100.0 as total_eur,
    paid_at
from {{ ref('stg_orders') }}
where status = 'paid'
```
``` { .bash .ex-ref title="Référence" }
dbt build --select fct_orders_paid
```
`dbt build` exécute le modèle puis ses tests (section suivante).

:material-book-open-variant: Doc de référence : [dbt, documentation des modèles](https://docs.getdbt.com/docs/build/models) (consultée en novembre 2026) ; [Debezium, documentation](https://debezium.io/documentation/) (consultée en novembre 2026)
{ .doc-ref }

### Spark : calculer sur beaucoup de machines

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>


*Spark : complémentaire de Airflow, Databricks*
{ .tool-rel }

<span class="term" data-term="spark">Apache Spark</span> découpe un calcul sur des données trop grosses pour une machine et le répartit sur un groupe de machines, en SQL, Python (PySpark), Scala ou Java. Databricks est la plateforme commerciale fondée par ses créateurs ; Dataproc (Google Cloud) et EMR (AWS) le proposent en service managé.

!!! noob "As noob"
    Spark, c'est un chef qui répartit l'épluchage de dix tonnes de pommes de terre entre cent commis, chacun avec son sac, puis rassemble les résultats. Quand il faut regrouper par variété, les commis doivent s'échanger des pommes de terre d'un poste à l'autre : c'est le mélange des données, l'étape la plus lente. Limite : pour un seul sac, appeler cent commis prend plus de temps que d'éplucher soi-même. La phrase à retenir : **Spark paie un coût d'organisation qui ne vaut la peine que pour des volumes qu'une machine ne tient pas.**

```mermaid
flowchart LR
    DRV["Driver<br/>SparkSession, plan"] <--> CM["Gestionnaire de grappe<br/>YARN, Kubernetes"]
    DRV --> E1["Exécuteur, machine 1<br/>tâches sur ses partitions"]
    DRV --> E2["Exécuteur, machine 2"]
    DRV --> E3["Exécuteur, machine 3"]
    E1 -. "mélange des données" .- E2
    E2 -.- E3
```

**Quand** : des téraoctets à transformer, des traitements que le SQL exprime mal (texte, calculs itératifs, préparation de données pour un modèle), un lac de données sans moteur SQL. **Pas** : des données qui tiennent dans l'entrepôt (le SQL y est plus simple), ou sur un portable : pandas, Polars ou DuckDB vont plus vite pour quelques gigaoctets, sans grappe à gérer.

**Pourquoi** : le gain, c'est l'échelle presque sans limite. Le coût : une grappe à dimensionner, des réglages (partitions, mémoire, mélange des données entre machines) et un temps de démarrage qui pénalise les petits traitements.

**Comment** : le chiffre d'affaires quotidien par pays, sur des fichiers Parquet d'un lac.

À éviter, ramener les données sur le driver pour les traiter avec pandas : `toPandas()` copie toutes les lignes dans la mémoire d'une seule machine, et le job s'arrête sur une erreur de mémoire dès que le lac dépasse quelques gigaoctets.

``` { .python .ex-bad title="À éviter" }
# À éviter : toutes les commandes copiées sur le driver, les exécuteurs ne servent à rien
orders = spark.read.parquet("gs://my-shop-lake/orders/").toPandas()
daily = orders[orders["status"] == "paid"].groupby(["paid_at", "country"])["total_cents"].sum()
```

La version qui laisse Spark répartir le calcul :

``` { .python .ex-good title="Recommandé" }
from pyspark.sql import SparkSession, functions as F

# Bien : chiffre d'affaires quotidien par pays avec Spark, lu et écrit en Parquet
spark = SparkSession.builder.appName("daily_revenue").getOrCreate()

orders = spark.read.parquet("gs://my-shop-lake/orders/")
daily = (
    orders.where(F.col("status") == "paid")
    .groupBy(F.to_date("paid_at").alias("day"), "country")
    .agg(F.sum("total_cents").alias("revenue_cents"))
)
daily.write.mode("overwrite").partitionBy("day").parquet("gs://my-shop-lake/daily_revenue/")
```

:material-book-open-variant: Doc de référence : [Apache Spark, « Cluster Mode Overview »](https://spark.apache.org/docs/latest/cluster-overview.html) (dernière version, consultée en novembre 2026) ; [Apache Spark, « Spark SQL, DataFrames and Datasets Guide »](https://spark.apache.org/docs/latest/sql-programming-guide.html) (dernière version, consultée en novembre 2026)
{ .doc-ref }

### Orchestrer les traitements

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="data-orchestrator">orchestrateur de données</span> lance les traitements dans le bon ordre, à l'heure prévue, relance ceux qui échouent, garde l'historique et permet de rejouer une période passée. Apache Airflow est le plus répandu ; Dagster et Prefect sont des alternatives plus récentes. Le fonctionnement d'Airflow, avec un exemple de DAG et la comparaison avec Temporal, est dans le [panorama des outils](outils.md).

*Airflow : concurrent de Dagster, Prefect ; concurrent en partie de Temporal, Argo Workflows ; complémentaire de dbt, Spark*<br>
*Dagster : concurrent de Airflow, Prefect*<br>
*Prefect : concurrent de Airflow, Dagster*<br>
*Temporal : concurrent en partie de Airflow, Argo Workflows*
{ .tool-rel }


!!! noob "As noob"
    Sans orchestrateur, c'est une équipe de cuisine où chacun commence à heure fixe : le pâtissier glace le gâteau à 16 h, que le four ait fini ou non. L'orchestrateur fait passer chaque étape quand la précédente est vraiment terminée, et prévient le chef si une étape échoue. La phrase à retenir : **une chaîne de traitements dépend de la fin de l'étape d'avant, pas d'une heure sur l'horloge.**

**Quand** : plusieurs traitements qui dépendent les uns des autres (charger, puis transformer, puis tester, puis rafraîchir le tableau de bord). **Pas** : un seul job nocturne, qu'une tâche planifiée (cron, planificateur du cloud) lance très bien.

**Pourquoi** : sans orchestrateur, les dépendances sont des horaires (« le chargement finit vers 3 h, on transforme à 4 h ») qui cassent le jour où le chargement prend plus longtemps. Le coût : un service de plus à héberger et à surveiller.

**Comment** : un DAG par chaîne de traitement, une tâche par étape (`extract`, `dbt build`, notification), des tentatives automatiques limitées, et une alerte quand la donnée finale n'est pas fraîche à l'heure promise.

```mermaid
flowchart LR
    X["extract"] --> L["load"] --> T["dbt build<br/>modèles et tests"] --> R["rafraîchir le tableau de bord"] --> N["notification"]
    T -. "échec : 2 tentatives, puis alerte" .-> A["astreinte data"]
```

:material-book-open-variant: Doc de référence : [Apache Airflow, « DAGs »](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html) (version stable, consultée en novembre 2026)
{ .doc-ref }

### Tester la qualité des données

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="data-quality-test">test de qualité des données</span> vérifie le contenu, pas le code : unicité, absence de valeurs vides, valeurs autorisées, cohérence entre tables, fraîcheur. C'est la mise en pratique du [contrat de données](#gouvernance-des-donnees).

**Quand** : à chaque étape où une donnée change de mains (après le chargement, après la transformation, avant la publication d'un tableau de bord ou l'entraînement d'un modèle). **Pas** : tout tester partout ; commencer par les colonnes dont dépend une décision.

**Pourquoi** : une donnée fausse ne fait pas planter le pipeline, elle donne juste un mauvais chiffre, que quelqu'un remarque des semaines plus tard. Le gain : l'erreur est arrêtée à l'endroit où elle apparaît. Le coût : des tests à maintenir, et des alertes à trier quand une source change.

```mermaid
flowchart LR
    SRC["Sources"] --> LOAD["Chargement<br/>tables brutes"]
    LOAD --> C1{"Contrôle 1<br/>fraîcheur, volume, schéma"}
    C1 -- "ok" --> TR["Transformation<br/>modèles dbt"]
    TR --> C2{"Contrôle 2<br/>unicité, non vide,<br/>relations, plages"}
    C2 -- "ok" --> PUB["Publication<br/>tableau de bord, modèle"]
    C2 -- "warn" --> WARN["Publication<br/>et alerte"]
    C1 -- "error" --> STOP["Arrêt en aval<br/>alerte au responsable"]
    C2 -- "error" --> STOP
```

Chaque test a une gravité : `error` arrête la suite, `warn` laisse passer et prévient (configuration `severity` de dbt). `dbt build` lance les tests juste après chaque modèle et saute les modèles en aval d'un test en échec : le tableau de bord garde le dernier chiffre juste plutôt que d'afficher un chiffre faux.

**Comment**, avec les tests de dbt, déclarés à côté du modèle :
``` { .yaml .ex-ref title="Référence" }
# Exemple : tests dbt déclarés à côté du modèle (unicité, non nul, relation, plage)
models:
  - name: fct_orders_paid
    columns:
      - name: order_id
        data_tests:
          - unique
          - not_null
      - name: customer_id
        data_tests:
          - relationships:
              to: ref('dim_customers')
              field: customer_id
      - name: total_eur
        data_tests:
          - dbt_utils.accepted_range:
              min_value: 0
```
(La clé s'appelle `tests` avant dbt 1.8, 2024, à vérifier ; `accepted_range` vient du paquet `dbt_utils`.)

Great Expectations (open source, Python) fait la même chose hors de dbt, sur un DataFrame ou une table, et publie un rapport lisible :
``` { .python .ex-ref title="Référence" }
import great_expectations as gx

# Exemple : la même vérification de plage avec Great Expectations, hors de dbt
context = gx.get_context()
batch = context.data_sources.pandas_default.read_csv("orders_paid.csv")
result = batch.validate(gx.expectations.ExpectColumnValuesToBeBetween(column="total_eur", min_value=0))
print(result.success)
```
(API de la version 1.x, qui a beaucoup changé par rapport aux versions 0.x, à vérifier.)

| | Tests dbt | Great Expectations |
|---|---|---|
| où | dans le projet dbt, sur les tables de l'entrepôt | n'importe où en Python : pipeline Spark, fichier, DataFrame |
| écriture | YAML, ou une requête SQL qui renvoie les lignes fautives | Python ou configuration |
| quand le choisir | la transformation est déjà en dbt | données hors entrepôt, contrôles avant chargement |

:material-book-open-variant: Doc de référence : [dbt, « Add data tests to your DAG »](https://docs.getdbt.com/docs/build/data-tests) (consultée en novembre 2026) ; [Great Expectations, documentation](https://docs.greatexpectations.io/) (version 1.x, consultée en novembre 2026) ; [dbt, severity](https://docs.getdbt.com/reference/resource-configs/severity) (consultée en novembre 2026)
{ .doc-ref }

### Applications de données : Streamlit

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Une <span class="term" data-term="data-app">application de données</span> est une petite application web qui permet d'interagir avec des données ou un modèle : choisir un filtre, lancer une simulation, corriger une valeur. Streamlit (open source, racheté par Snowflake en 2022) en fait une à partir d'un simple script Python ; Dash et Gradio jouent le même rôle.

**Quand** : un outil interne pour quelques dizaines de personnes, un prototype à montrer, l'exploration d'un modèle (« et si ce client avait 3 commandes de plus ? »). **Pas** : un produit public, des milliers d'utilisateurs, des droits fins par utilisateur : c'est alors une vraie application. Pour un simple tableau de bord, l'outil de tableaux de bord suffit.

**Pourquoi** : le gain, c'est le temps : une personne qui connaît Python livre un outil utilisable en une journée, sans équipe front. Le coût : chaque interaction relance le script, ce qui limite les performances, et l'application doit être hébergée, authentifiée et maintenue comme le reste.

**Comment** :
``` { .python .ex-ref title="Référence" }
import pandas as pd
import streamlit as st

# Exemple : application Streamlit, un filtre par pays et une courbe
st.title("Chiffre d'affaires par pays")
orders = pd.read_parquet("fct_orders_paid.parquet")
country = st.selectbox("Pays", sorted(orders["country"].unique()))
daily = orders[orders["country"] == country].groupby("day")["total_eur"].sum()
st.line_chart(daily)
```
``` { .bash .ex-ref title="Référence" }
streamlit run revenue_app.py
```

:material-book-open-variant: Doc de référence : [Streamlit, documentation](https://docs.streamlit.io/) (consultée en novembre 2026)
{ .doc-ref }

### MLOps : du notebook à la production

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le <span class="term" data-term="mlops">MLOps</span> applique au machine learning ce que le DevOps a fait pour le code : versionner, reproduire, déployer et surveiller les modèles. Il prolonge la section [Data science et modèles prédictifs](#data-science-et-modeles-predictifs), où la dérive apparaît sur une courbe.

**Quand** : un modèle qui sert des décisions réelles et doit être réentraîné régulièrement, ou plusieurs personnes qui entraînent des variantes. **Pas** : une analyse ponctuelle dans un notebook, qui ne sera pas rejouée.

**Pourquoi** : sans suivi, personne ne sait quel jeu de données et quels paramètres ont produit le modèle en production, ni s'il se trompe déjà. Le coût : de l'outillage et la discipline d'enregistrer chaque entraînement.

**Comment**, en deux parties.

```mermaid
flowchart LR
    DATA["Données<br/>versionnées"] --> TR["Entraînement<br/>run MLflow"]
    TR --> REG["Registre<br/>churn v7"]
    REG --> DEP["Déploiement"]
    DEP --> MON["Surveillance<br/>qualité, dérive, précision"]
    MON -- "dérive confirmée" --> DATA
    MON -- "bug de données" --> FIX["Correction de la source"]
```

**1. Suivre et versionner** avec MLflow (open source, créé par Databricks en 2018) : chaque entraînement enregistre ses paramètres, ses métriques et le modèle produit ; le <span class="term" data-term="model-registry">registre de modèles</span> garde les versions et indique laquelle sert en production.
``` { .python .ex-ref title="Référence" }
import mlflow
from sklearn.ensemble import RandomForestClassifier

# Exemple : un entraînement suivi par MLflow (paramètres, métrique, modèle enregistré)
with mlflow.start_run(run_name="churn-2026-11"):
    model = RandomForestClassifier(n_estimators=200, max_depth=8).fit(x_train, y_train)
    mlflow.log_params({"n_estimators": 200, "max_depth": 8, "train_months": 18})
    mlflow.log_metric("precision_at_500", 0.42)
    mlflow.sklearn.log_model(model, "model", registered_model_name="churn")
```
(Signature de `log_model` à vérifier selon la version de MLflow, l'argument du chemin a changé en 3.x.)

**2. Surveiller en production** : l'observabilité d'un modèle va plus loin que celle d'une API (latence, erreurs), car un modèle peut répondre vite et se tromper.

| Ce qu'on surveille | Question | Exemple de signal |
|---|---|---|
| qualité des variables d'entrée | les données reçues sont-elles saines ? | 30 % de `last_login_days` vides depuis hier, contre 1 % à l'entraînement |
| <span class="term" data-term="data-drift">dérive des données</span> | la population a-t-elle changé ? | la distribution de `orders_last_90d` s'est déplacée après la nouvelle offre |
| dérive du concept | le lien entre entrées et résultat a-t-il changé ? | à usage égal, les clients résilient moins : le modèle surestime le risque |
| <span class="term" data-term="training-serving-skew">écart entraînement / production</span> | la variable est-elle calculée pareil des deux côtés ? | `basket_avg` en euros à l'entraînement, en centimes en production |
| performance réelle | le modèle a-t-il raison ? | précision mensuelle, connue quand les vraies réponses arrivent |

Un rapport de dérive hebdomadaire compare la distribution de chaque variable à celle de l'entraînement, souvent avec le PSI (*Population Stability Index*) :
``` { .text .ex-illus title="Illustration" }
semaine 45, modèle churn v7, référence : jeu d'entraînement
variable             PSI    état
orders_last_90d      0.27   dérive forte  (> 0.2)
last_login_days      0.04   stable
basket_avg           0.31   dérive forte  : vérifier l'unité avant de réentraîner
part de valeurs vides : last_login_days 30 % (entraînement : 1 %)  alerte qualité
```
[À prendre avec précaution : les seuils 0,1 et 0,2 du PSI sont une règle d'usage répandue, pas une norme ; chiffres d'exemple.] Outils : Evidently (open source), ou la surveillance intégrée aux plateformes (Vertex AI Model Monitoring, SageMaker Model Monitor, Databricks Lakehouse Monitoring, à vérifier). Une dérive n'impose pas toujours un réentraînement : elle déclenche d'abord une enquête, car la cause est souvent un bug de données (ici l'unité de `basket_avg`).

:material-book-open-variant: Doc de référence : [MLflow, documentation](https://mlflow.org/docs/latest/) (dernière version, consultée en novembre 2026) ; [Google Cloud, « MLOps: Continuous delivery and automation pipelines in machine learning »](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) (consultée en novembre 2026)
{ .doc-ref }

### Quelle brique pour quel besoin

| Besoin | Brique | Exemples | Commencer sans si... |
|---|---|---|---|
| mes analystes veulent interroger tout l'historique des commandes en SQL, sans ralentir la base de production | entrepôt | BigQuery, Snowflake | une réplique en lecture suffit encore |
| je dois garder des données brutes ou non structurées, comme des journaux, des documents ou des images pour un modèle | lac | bucket + Parquet | tout est déjà tabulaire |
| l'équipe data science et l'équipe d'analyse travaillent sur les mêmes gros volumes, et je refuse de copier les données deux fois | lakehouse | Databricks, Iceberg | volumes modestes, une seule équipe |
| je dois copier les données de orders-service ou d'un outil SaaS vers l'entrepôt | connecteurs, CDC | Fivetran, Airbyte, Debezium | un export planifié suffit |
| j'ai beaucoup de flux simples, tenus par des personnes qui préfèrent configurer que coder | ETL graphique | NiFi, Openflow, Data Fusion | les flux portent des règles métier à relire |
| je veux que le calcul du chiffre d'affaires soit écrit en SQL, relu en merge request et testé comme du code | dbt | dbt Core, dbt Cloud | quelques vues SQL suffisent |
| mes données ne tiennent plus sur une machine, comme des téraoctets de commandes à transformer | Spark | Databricks, Dataproc, EMR | DuckDB ou l'entrepôt tiennent la charge |
| plusieurs traitements dépendent les uns des autres (charger, transformer, tester, rafraîchir) et je dois pouvoir rejouer une journée passée | orchestrateur | Airflow, Dagster | un seul job planifié |
| je veux qu'une donnée fausse, comme un total de commande négatif, n'arrive jamais jusqu'au tableau de bord | tests de qualité | tests dbt, Great Expectations | jamais : au moins sur les colonnes qui décident |
| une équipe veut un petit outil interne pour filtrer des données ou tester un modèle, sans équipe front | application de données | Streamlit | un tableau de bord suffit |
| un modèle sert des décisions réelles, et je dois savoir quelle version tourne et si elle commence à se tromper | MLOps | MLflow, Evidently | analyse ponctuelle, pas de modèle en production |

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les données sont copiées par des scripts lancés à la main ou par cron, sans tests ni ordre garanti |
    | N2 | entrepôt, connecteurs et dbt sont en place, les transformations sont relues en merge request et la chaîne est lancée par un orchestrateur |
    | N3 | la plateforme se protège seule : un test de qualité en échec arrête la publication, l'orchestrateur relance puis alerte, et une alerte part quand la donnée n'est pas prête à l'heure promise |
    | N4 | l'équipe suit la fraîcheur, la part des exécutions réussies, les incidents de données et le coût par traitement, et choisit ses chantiers (Spark, lakehouse, MLOps) d'après ces chiffres |

    **Je mesure** : la part des jours où les tables finales sont prêtes à l'heure promise, lue dans l'historique de l'orchestrateur ; le nombre d'erreurs de données arrêtées par un test, comparé à celles découvertes par un utilisateur, lu dans les alertes et les tickets.

## Contrôler la qualité de la donnée

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Les tests de qualité de [Tester la qualité des données](#tester-la-qualite-des-donnees) protègent un pipeline que mon équipe construit. Une équipe de contrôle fait un autre travail : elle surveille chaque jour des données produites par d'autres équipes (un rapport envoyé à un régulateur, une facturation, un fichier de paie), trouve les anomalies, cherche leur cause et fait corriger la source. C'est le cœur du métier de data analyst en contrôle de la donnée, par exemple sur le [reporting réglementaire](reporting-reglementaire.md) d'une banque. Les données de cette section viennent d'une banque fictive `my-bank` : `trade-store` (la base des transactions), `report-builder` (qui fabrique les rapports) et `ctrl-hub` (l'outil de contrôle).

### Les dimensions de la qualité

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

« La donnée est mauvaise » ne dit rien à l'équipe qui doit la corriger. Je dis **quelle** qualité manque, avec une <span class="term" data-term="data-quality-dimension">dimension de qualité</span>. Le livre blanc de DAMA UK (2013) en retient six, reprises par la plupart des équipes :

| Dimension | Question | Exemple d'anomalie |
|---|---|---|
| complétude | tout ce qui devait être là y est-il ? | 40 transactions de `trade-store` absentes du rapport ; le champ LEI vide sur 2 % des lignes |
| unicité | chaque chose n'apparaît-elle qu'une fois ? | la même transaction déclarée deux fois sous deux identifiants |
| ponctualité | la donnée est-elle arrivée à temps ? | le fichier du jour envoyé après l'heure limite |
| validité | la valeur respecte-t-elle le format et la liste autorisée ? | une devise `EURO` au lieu de `EUR` ; une date au format américain |
| exactitude | la valeur correspond-elle à la réalité, c'est-à-dire à la source qui fait foi ? | un notionnel déclaré de 1 000 pour un swap de 1 000 000 |
| cohérence | deux valeurs liées racontent-elles la même histoire ? | une date de fin antérieure à la date de début ; une contrepartie différente dans deux rapports |

**Quand** : chaque fois que je décris une anomalie ou que je conçois un contrôle. **Pourquoi** : la dimension oriente l'enquête (une complétude ratée se cherche dans le sourcing, une validité ratée dans le mapping) et permet de compter les anomalies par famille. **Comment** : je nomme la dimension dans le titre de chaque anomalie et de chaque contrôle.

**Risques.** La validité se contrôle facilement (un format), l'exactitude non (il faut une source qui fait foi) : une équipe qui ne contrôle que les formats se croit protégée alors qu'un montant faux mais bien formé passe. Je garde au moins un contrôle d'exactitude sur chaque champ clé.

:material-book-open-variant: Doc de référence : [DAMA International, DAMA-DMBOK](https://www.dama.org/cpages/body-of-knowledge) (2e édition, 2017)
{ .doc-ref }

### Concevoir un contrôle

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="data-quality-control">contrôle de qualité</span> est une règle qui tourne seule, sur une population définie, et qui produit la liste des lignes en écart. Avant de l'écrire, je réponds par écrit à sept questions : sinon le contrôle crie au loup ou ne voit rien.

| Question | Exemple pour « le LEI de la contrepartie est renseigné et valide » |
|---|---|
| quelle règle, dans quelle dimension ? | complétude et validité du LEI |
| sur quelle population ? | les déclarations EMIR du jour, hors transactions intragroupe exemptées |
| quelle source fait foi ? | le fichier public de la GLEIF pour le statut, la fiche client pour l'entité |
| quel seuil ? | zéro tolérance : une seule ligne en écart déclenche le contrôle |
| quelle gravité ? | bloquante : les lignes en écart ne partent pas avant correction |
| qui reçoit l'anomalie ? | l'équipe des données client, propriétaire de la fiche |
| comment je sais qu'il marche ? | il détecte un LEI expiré injecté en recette, et reste vert sur une journée propre |

**Quand** : chaque fois qu'une anomalie a été trouvée par quelqu'un d'autre que nos contrôles (le régulateur, un client, un collègue), ou qu'une nouvelle règle entre en vigueur. **Pourquoi** : une anomalie trouvée une fois à la main reviendra ; le contrôle la trouve le jour même la fois suivante. **Comment** : la fiche ci-dessus, une requête ou un script, puis une recette ([Expression de besoin et recette](conception-tests.md#expression-de-besoin-et-recette)).

**Risques.** Un seuil trop bas produit des <span class="term" data-term="false-positive">faux positifs</span> tous les jours, et l'équipe finit par ignorer le contrôle ; un seuil trop haut laisse passer de vraies erreurs. Je mesure le taux de faux positifs de chaque contrôle et je l'ajuste avec des chiffres, pas au ressenti.

### Réconcilier deux sources

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La <span class="term" data-term="reconciliation">réconciliation</span> compare deux sources qui devraient dire la même chose : les transactions de `trade-store` et les déclarations envoyées, ou nos déclarations et celles de la contrepartie. Elle classe chaque ligne en quatre cas : présente des deux côtés et identique, présente des deux côtés avec un écart, présente seulement dans la source (manquante), présente seulement dans le rapport (en trop).

Je commence par les **totaux de contrôle** (nombre de lignes, somme des notionnels par jour et par produit), rapides, puis je descends à la ligne quand les totaux divergent.

À éviter : un `INNER JOIN` entre la source et le rapport. Il ne garde que les lignes présentes des deux côtés, donc il ne voit jamais les transactions manquantes, l'anomalie la plus grave.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : l'INNER JOIN cache les transactions absentes du rapport
SELECT s.trade_id, s.notional, r.notional
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.notional <> r.notional;
```

``` { .sql .ex-good title="Recommandé · réconciliation ligne à ligne" }
-- Bien : FULL OUTER JOIN, puis un statut par ligne, avec une tolérance d'arrondi
SELECT
    COALESCE(s.trade_id, r.trade_id) AS trade_id,
    CASE
        WHEN r.trade_id IS NULL THEN 'manquante'
        WHEN s.trade_id IS NULL THEN 'en trop'
        WHEN ABS(s.notional - r.notional) > 0.01 THEN 'écart notionnel'
        WHEN s.counterparty_lei IS DISTINCT FROM r.counterparty_lei THEN 'écart LEI'
        ELSE 'ok'
    END AS status,
    s.notional AS source_notional,
    r.notional AS reported_notional
FROM source_trades s
FULL OUTER JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.trade_date = DATE '2026-06-02' OR r.trade_date = DATE '2026-06-02';
```

`IS DISTINCT FROM` traite deux `NULL` comme égaux et un `NULL` face à une valeur comme différents, alors que `<>` renvoie `NULL` et laisse passer la ligne ([NULL ne se compare pas avec =](sql.md#null-ne-se-compare-pas-avec)). Le filtre de date porte sur les deux côtés : filtrer seulement `s.trade_date` ferait disparaître les lignes « en trop ».

Le résultat se lit en totaux par statut :

``` { .text .ex-illus title="Illustration" }
status            lignes
ok                12 391
écart notionnel       52
écart LEI             21
manquante             40
en trop                3
```

**Quand** : chaque jour sur les champs clés, et après chaque changement d'un maillon de la chaîne. **Pourquoi** : c'est le seul contrôle qui voit ce qui manque. **Comment** : une clé de rapprochement stable (l'identifiant de transaction, l'UTI), une tolérance écrite pour les montants, un statut par ligne, des totaux par statut.

**Risques.** Une clé de rapprochement mal choisie fabrique de faux écarts : si le rapport change d'identifiant après une modification du contrat, la même transaction apparaît « manquante » et « en trop ». Je vérifie que la clé est unique des deux côtés avant de rapprocher ([Trouver des doublons](sql.md#trouver-des-doublons)).

:material-book-open-variant: Doc de référence : [PostgreSQL, Comparison Functions and Operators](https://www.postgresql.org/docs/current/functions-comparison.html) (version 18, consultée en novembre 2026)
{ .doc-ref }

### Enquêter sur une anomalie : la cause racine

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un contrôle me dit **quoi** est faux, pas **pourquoi**. L'<span class="term" data-term="root-cause-analysis">analyse de cause racine</span> remonte de l'endroit où l'erreur se voit jusqu'à l'endroit où elle est née, pour la faire corriger là et qu'elle ne revienne pas.

Les causes reviennent toujours dans les mêmes familles :

| Famille | Ce qui s'est passé | Indice typique |
|---|---|---|
| sourcing | la donnée n'est pas lue au bon endroit, ou pas du tout | une population entière manque, souvent un nouveau système ou un nouveau desk |
| <span class="term" data-term="data-mapping">mapping</span> | une valeur interne est mal traduite en valeur cible | une valeur par défaut qui apparaît soudain sur beaucoup de lignes |
| transformation | un calcul est faux : conversion, unité, arrondi, fuseau | un écart constant (×1 000, une heure de décalage) |
| <span class="term" data-term="reference-data">données de référence</span> | la fiche client, le LEI, le référentiel produits est faux ou périmé | l'anomalie touche un seul client ou un seul produit |
| horaire | une donnée arrive après l'heure de traitement | l'anomalie disparaît seule le lendemain |
| saisie manuelle | une correction ou une saisie à la main | une ligne isolée, modifiée par une personne |

Ma méthode, dans l'ordre :

1. **Délimiter** : combien de lignes, depuis quand, sur quels produits, clients ou systèmes. Un `GROUP BY` sur ces axes dit souvent déjà la famille.
2. **Suivre une ligne** : je prends une transaction en erreur et je lis sa valeur à chaque étape (source, après enrichissement, après mapping, fichier envoyé). L'étape où la valeur change est le maillon fautif.
3. **Chercher ce qui a changé** à la date du début : une mise en production, un nouveau produit, une nouvelle règle, une mise à jour du référentiel.
4. **Demander pourquoi** jusqu'à une cause qu'une équipe peut corriger (les « 5 pourquoi »), en notant aussi les facteurs qui ont laissé passer l'erreur.
5. **Vérifier par une prédiction** : si ma cause est la bonne, quelles autres lignes doivent être touchées ? Je vérifie qu'elles le sont, et que les autres ne le sont pas.

``` { .text .ex-illus title="Illustration · 5 pourquoi sur des notionnels faux" }
anomalie   3 400 swaps déclarés avec un notionnel 1 000 fois trop petit, depuis le 2 juin
pourquoi ? report-builder divise le notionnel par 1 000 pour ces swaps
pourquoi ? il les traite comme « exprimés en milliers », à cause du code produit IRS-K
pourquoi ? le code IRS-K a été créé le 2 juin pour un nouveau desk, et la table de mapping
           l'a rangé avec les anciens produits cotés en milliers
pourquoi ? la table de mapping est mise à jour à la main, sans règle ni recette
cause      une table de mapping maintenue à la main, sans contrôle à l'ajout d'un code
facteur    aucun contrôle d'exactitude du notionnel contre la source n'existait
```

La correction pérenne a deux volets : corriger la table pour `IRS-K` (et redéclarer depuis le 2 juin), et empêcher la prochaine erreur (un contrôle qui compare le notionnel déclaré à celui de la source, une recette obligatoire à chaque nouveau code produit).

**Quand** : pour chaque anomalie nouvelle ou qui revient, pas pour un cas isolé déjà expliqué. **Pourquoi** : corriger le rapport à la main règle la journée, corriger la cause règle toutes les suivantes. **Comment** : délimiter, suivre une ligne, chercher le changement, demander pourquoi, vérifier par une prédiction ; la méthode générale de débogage est dans [Trouver la cause](incidents.md#trouver-la-cause-deboguer-methodiquement).

**Risques.** S'arrêter à la première cause plausible (« c'est le nouveau desk qui saisit mal ») laisse la vraie cause en place et braque une équipe à tort. Une anomalie a souvent une cause et des facteurs qui l'ont laissée passer : je les écris tous, sans chercher un coupable ([Le postmortem sans recherche de coupable](incidents.md#le-postmortem-sans-recherche-de-coupable)).

### Analyser et automatiser avec pandas

<span class="pill pill-status pill-status-ok" title="Toujours valable pour pandas 2.x, vérifié en novembre 2026">Valable · 11/2026</span>

*pandas : concurrent de Polars, DuckDB ; complémentaire de SQL, Great Expectations*
{ .tool-rel }

pandas est la bibliothèque Python la plus répandue pour manipuler des tableaux de données : un <span class="term" data-term="dataframe">DataFrame</span> est une table en mémoire, avec des colonnes typées, que je filtre, regroupe et joins comme en SQL. Je m'en sers quand la donnée n'est pas dans une base (un fichier envoyé, un export d'un outil), quand je dois croiser deux systèmes qui n'ont pas de base commune, ou pour transformer une requête lancée à la main en contrôle qui tourne seul.

À éviter : lire les fichiers sans préciser les types et comparer avec `==`. pandas devine les types : un identifiant `00123` devient le nombre `123` et ne se rapproche plus de l'autre fichier ; un montant vide devient `NaN`, et `NaN == NaN` est faux ; deux montants égaux à l'arrondi près sont jugés différents ; le `merge` par défaut est une jointure interne qui cache les lignes manquantes.

``` { .python .ex-bad title="À éviter" }
import pandas as pd

# À éviter : types devinés, jointure interne, égalité stricte sur des montants
source = pd.read_csv("source_trades.csv")
reported = pd.read_csv("reported_trades.csv")
merged = source.merge(reported, on="trade_id")
breaks = merged[merged["notional_x"] != merged["notional_y"]]
```

``` { .python .ex-good title="Recommandé · reconcile.py" }
"""Reconcile the source trades with the reported trades and print one status per row."""

import pandas as pd

TOLERANCE = 0.01
KEY = "trade_id"


# Bien : les identifiants restent du texte, les montants sont des nombres explicites
def load(path: str) -> pd.DataFrame:
    """Read a trades file with explicit types."""
    frame = pd.read_csv(path, dtype={KEY: "string", "counterparty_lei": "string"})
    frame["notional"] = pd.to_numeric(frame["notional"], errors="raise")
    return frame


# Bien : jointure externe, indicateur de présence, unicité de la clé vérifiée par pandas
def reconcile(source: pd.DataFrame, reported: pd.DataFrame) -> pd.DataFrame:
    """Return every trade with a status: ok, missing, extra or a field break."""
    merged = source.merge(
        reported,
        on=KEY,
        how="outer",
        suffixes=("_src", "_rep"),
        indicator=True,
        validate="one_to_one",
    )
    gap = (merged["notional_src"] - merged["notional_rep"]).abs()
    lei_differs = merged["counterparty_lei_src"].fillna("") != merged["counterparty_lei_rep"].fillna("")
    merged["status"] = "ok"
    merged.loc[gap > TOLERANCE, "status"] = "écart notionnel"
    merged.loc[lei_differs, "status"] = "écart LEI"
    merged.loc[merged["_merge"] == "left_only", "status"] = "manquante"
    merged.loc[merged["_merge"] == "right_only", "status"] = "en trop"
    return merged


if __name__ == "__main__":
    result = reconcile(load("source_trades.csv"), load("reported_trades.csv"))
    print(result["status"].value_counts())
```

`validate="one_to_one"` fait échouer le script si une clé est en double d'un côté, au lieu de multiplier les lignes en silence ([Le piège de la multiplication](sql.md#le-piege-de-la-multiplication)). `indicator=True` ajoute la colonne `_merge` (`both`, `left_only`, `right_only`). Les statuts « manquante » et « en trop » sont posés en dernier, parce que leurs montants vides donnent un écart `NaN` qui ne doit pas être classé autrement.

| Je veux... | J'utilise |
|---|---|
| contrôler une table qui vit déjà dans l'entrepôt | SQL, ou les tests dbt |
| croiser un fichier reçu avec un export d'un autre système | pandas |
| un fichier de plusieurs gigaoctets sur mon portable | Polars ou DuckDB, plus rapides et plus sobres en mémoire |
| un contrôle qui tourne seul chaque jour avec un rapport lisible | un script pandas planifié, ou Great Expectations |

**Risques.** Un script lancé depuis le portable d'un analyste devient un contrôle dont personne d'autre ne sait qu'il existe : je le mets dans un dépôt Git, avec des tests et un propriétaire, et je le fais tourner par l'outil de contrôle ou l'orchestrateur. pandas charge tout en mémoire : au-delà de quelques gigaoctets, je filtre en SQL avant, ou je passe à Polars ou DuckDB.

:material-book-open-variant: Doc de référence : [pandas, Merge, join, concatenate and compare](https://pandas.pydata.org/docs/user_guide/merging.html) (pandas 2.x, consultée en novembre 2026) ; Wes McKinney, [« Python for Data Analysis »](https://wesmckinney.com/book/) (3e édition, 2022)
{ .doc-ref }

### Le cycle de vie d'un contrôle

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un contrôle n'est pas fini quand il tourne : il naît d'un besoin, passe une recette, tourne d'abord en parallèle sans alerter personne, devient actif, puis est revu et parfois retiré.

```mermaid
stateDiagram-v2
    [*] --> Conçu : fiche écrite (règle, population, seuil, gravité)
    Conçu --> Recetté : cas positifs et négatifs passés
    Recetté --> EnParallele : tourne sans alerter, 2 à 4 semaines
    EnParallele --> Conçu : trop de faux positifs
    EnParallele --> Actif : taux de faux positifs acceptable
    Actif --> Revu : revue périodique ou règle modifiée
    Revu --> Actif : toujours utile
    Revu --> Retiré : ne trouve plus rien, ou remplacé
    Retiré --> [*]
```

La phase **en parallèle** (<span class="term" data-term="shadow-run">exécution à blanc</span>) est celle qu'on saute le plus souvent, et celle qui évite d'inonder les équipes d'alertes le premier jour : le contrôle tourne sur les vraies données, je lis ses résultats moi-même, et je n'active les alertes que quand je sais ce qu'il trouve.

**Quand** : pour chaque contrôle nouveau ou modifié. **Pourquoi** : un contrôle activé sans période en parallèle produit souvent des centaines d'anomalies le premier jour, dont la plupart sont fausses, et l'équipe perd confiance dans tout l'outil. **Comment** : une fiche, une recette, deux à quatre semaines en parallèle, une revue annuelle de chaque contrôle avec son taux de faux positifs et ce qu'il a trouvé.

**Risques.** Un contrôle jamais revu continue de tourner sur une règle qui a changé : il reste vert alors que la nouvelle règle n'est pas respectée. Je relie chaque contrôle à la règle qui le justifie, pour le revoir quand elle change.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | des requêtes de contrôle existent, lancées à la main par l'analyste qui les connaît |
    | N2 | chaque contrôle a une fiche (règle, population, seuil, gravité, propriétaire), tourne seul chaque jour et passe une recette avant activation |
    | N3 | un contrôle bloquant en échec retient les lignes touchées et ouvre l'anomalie chez le propriétaire de la source, sans tri manuel |
    | N4 | l'équipe suit pour chaque contrôle son taux de faux positifs, les anomalies trouvées et leur cause, et retire ou réécrit les contrôles qui ne servent pas |

    **Je mesure** : la part des anomalies trouvées par nos contrôles plutôt que par un utilisateur ou un régulateur, lue dans l'outil de suivi ; le taux de faux positifs par contrôle sur le mois.

## Reproductibilité des calculs

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

Un chiffre de la donnée n'a de valeur que si je peux le recalculer : pour comparer deux versions d'un modèle, pour expliquer un tableau de bord à un auditeur, pour relancer le traitement d'hier après une panne. Le socle (graine, horloge, ordre) est dans [Déterminisme](determinisme.md) ; voici ce qui est propre aux calculs sur des données.

### Entraîner un modèle de façon rejouable

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Je change une variable d'entrée de mon modèle de prévision des ventes, et la précision passe de 81 % à 83 %. Si je relance l'entraînement sans rien changer et que j'obtiens 79 %, puis 82 %, je ne sais pas si mon changement a servi à quelque chose ou si c'est le hasard. Un entraînement tire au hasard à plusieurs endroits : le découpage entre entraînement et test, l'initialisation des poids, l'ordre des lots, le choix des algorithmes sur GPU.

``` { .python .ex-bad title="À éviter" }
# À éviter : aucune graine, le découpage et l'initialisation changent à chaque lancement
train, test = train_test_split(df)
model = RandomForestRegressor().fit(train[X], train[y])
```

``` { .python .ex-good title="Recommandé" }
# Bien : une graine passée explicitement à chaque étape qui tire au hasard, et notée avec le résultat
SEED = 20261126
train, test = train_test_split(df, random_state=SEED)
model = RandomForestRegressor(random_state=SEED).fit(train[X], train[y])
log_run(seed=SEED, data_version="sales@2026-11-25", score=model.score(test[X], test[y]))
```

Avec PyTorch, il faut en plus fixer `torch.manual_seed`, désactiver le choix automatique d'algorithme de cuDNN (`torch.backends.cudnn.benchmark = False`), demander `torch.use_deterministic_algorithms(True)` (une erreur signale chaque opération qui n'a pas de version déterministe), et donner une graine aux processus qui chargent les lots (`worker_init_fn` et `generator` du `DataLoader`). La documentation de PyTorch prévient que des résultats identiques ne sont garantis ni entre deux versions de PyTorch, ni entre CPU et GPU, ni entre deux plateformes.

Plutôt qu'un seul entraînement à graine fixe, je compare deux versions sur plusieurs graines (5 ou 10) et je regarde l'écart entre elles : un gain de 2 points qui tient sur toutes les graines est réel, un gain qui n'apparaît que sur une graine ne l'est pas.

**Quand.** Toute comparaison entre deux modèles, et tout modèle qu'un régulateur ou un auditeur peut demander de justifier. **Pourquoi.** La différence mesurée vient du changement, pas du hasard ; et un modèle en production peut être reconstruit à l'identique. **Risques.** Le mode déterministe ralentit l'entraînement sur GPU ; et la graine ne suffit pas si les données ont changé entre-temps : je note la version des données avec la graine (outil de versionnement de données ou date du lot).

:material-book-open-variant: Doc de référence : [PyTorch, Reproducibility](https://pytorch.org/docs/stable/notes/randomness.html) (consultée en novembre 2026)
{ .doc-ref }

### Calcul parallèle et sommes de flottants

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le même total de ventes, calculé sur 8 ou sur 64 cœurs, ne donne pas le même dernier chiffre. Ce n'est pas un bug du moteur : avec des nombres à virgule flottante, l'addition n'est pas associative. Additionner dans un autre ordre donne un autre arrondi, et le calcul parallèle découpe la somme différemment selon le nombre de machines.

``` { .python .ex-ref title="Référence · Python" }
# Exemple : la même liste, deux ordres d'addition, deux résultats
from functools import reduce
from operator import add

print(reduce(add, [1e16, 1.0, -1e16]))   # 0.0 : le 1.0 est absorbé par 1e16
print(reduce(add, [1e16, -1e16, 1.0]))   # 1.0
print(0.1 + 0.2 + 0.3 == 0.1 + (0.2 + 0.3))  # False
```

Ce qui change selon l'ordre de calcul : les sommes réparties dans Spark, les réductions MPI en calcul scientifique, les agrégats calculés sur GPU. Les parades, de la moins chère à la plus coûteuse :

- **comparer avec une tolérance** et non à l'égalité stricte, dans les tests comme dans les contrôles (`math.isclose`, `pytest.approx`) ;
- **fixer l'ordre** : trier avant de sommer, ou un découpage fixe qui ne dépend pas du nombre de machines ;
- **sommer plus précisément** : `math.fsum` donne la somme exacte arrondie une seule fois ; depuis Python 3.12, `sum()` utilise lui-même une sommation compensée sur les flottants ;
- **ne pas utiliser de flottants** pour ce qui doit être exact : les montants d'argent en décimaux ou en centimes entiers (voir [Calculs exacts et rapports rejouables](reporting-reglementaire.md#calculs-exacts-et-rapports-rejouables)).

**Quand.** Dès qu'un résultat flottant est comparé entre deux exécutions, deux environnements ou deux moteurs. **Pourquoi.** Un écart au quinzième chiffre n'est pas une erreur métier, mais un test d'égalité stricte en fait un faux rouge, et un contrôle de réconciliation une fausse alerte. **Risques.** Une tolérance trop large cache un vrai écart : je la fixe d'après la précision métier (un centime, un millième de degré), pas au hasard.

:material-book-open-variant: Doc de référence : [Python, math.fsum](https://docs.python.org/3/library/math.html#math.fsum) (consultée en novembre 2026) ; [David Goldberg, What Every Computer Scientist Should Know About Floating-Point Arithmetic](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html) (ACM Computing Surveys, 1991)
{ .doc-ref }

### Rejouer un pipeline de données

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le traitement des ventes du 25 novembre a planté à mi-chemin. Je le relance : si le traitement ajoute les lignes au lieu de remplacer celles du jour, le 25 novembre compte deux fois une partie des ventes. Et s'il calcule « hier » à partir de l'heure actuelle, relancer le 28 le traitement du 25 traite le 27. Un traitement rejouable produit le même résultat pour la même date logique, autant de fois que je le relance.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : la date vient de l'horloge, et une relance ajoute les lignes une deuxième fois
INSERT INTO sales_daily
SELECT CURRENT_DATE - 1 AS day, store_id, SUM(amount_cents)
FROM sales WHERE sold_at::date = CURRENT_DATE - 1
GROUP BY store_id;
```

``` { .sql .ex-good title="Recommandé" }
-- Bien : la date logique est un paramètre, et la partition du jour est remplacée en entier
BEGIN;
DELETE FROM sales_daily WHERE day = :run_date;
INSERT INTO sales_daily
SELECT :run_date AS day, store_id, SUM(amount_cents)
FROM sales WHERE sold_at::date = :run_date
GROUP BY store_id;
COMMIT;
```

Les orchestrateurs donnent cette date logique à chaque exécution (Airflow la fournit comme intervalle de données de l'exécution, un rattrapage passe donc les bonnes dates) ; les entrepôts offrent l'équivalent du remplacement de partition (`INSERT OVERWRITE`, `MERGE`). Les sources externes lues en direct (un taux de change « du jour ») cassent la rejouabilité : je copie la valeur utilisée avec le lot.

**Risques.** Remplacer la partition efface aussi les corrections faites à la main dans la table : toute correction passe par la source ou par une table de corrections rejouée avec le reste.

:material-book-open-variant: Doc de référence : [Maxime Beauchemin, Functional Data Engineering: a modern paradigm for batch data processing](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a) (2018) ; [Apache Airflow, Best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les graines des entraînements et les dates des lots sont notées à la main avec les résultats |
    | N2 | chaque entraînement enregistre graine, version des données et version du code ; chaque traitement prend une date logique en paramètre et remplace sa partition |
    | N3 | la CI relance un traitement deux fois sur la même date et vérifie que la table est identique ; les comparaisons de modèles se font sur plusieurs graines automatiquement |
    | N4 | l'équipe suit le nombre de relances qui ont changé un chiffre déjà publié, et vise zéro |

    **Je mesure** : la part des traitements dont deux exécutions sur la même date donnent une table identique, lue dans un test de CI ; le nombre de chiffres publiés modifiés par une relance, par trimestre.

## Coûts et économies

<a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

J'annonce « on a fait des économies sur le cloud », mais la facture a à peine bougé parce que le nombre de commandes a augmenté entre-temps. Une économie se prouve donc comme un gain de performance : par rapport à un **point de départ mesuré**, ramenée à une **unité** qui a du sens, comme le coût pour 1 000 commandes.

``` { .text .ex-illus title="Illustration" }
avant    3 200 € de cloud par mois pour 4 millions de commandes   0,80 € les 1 000 commandes
après    2 900 € de cloud par mois pour 5 millions de commandes   0,58 € les 1 000 commandes
la facture totale a peu baissé, mais le coût unitaire a baissé de 27 % (chiffres d'exemple)
```

Le <span class="term" data-term="finops">FinOps</span> organise cette démarche en trois phases : **informer** (savoir qui dépense quoi, grâce aux étiquettes sur les ressources), **optimiser** (supprimer, redimensionner, réserver), **opérer** (suivre en continu, avec des budgets et des alertes). Source : [FinOps Foundation, FinOps Framework](https://www.finops.org/framework/) (révisé régulièrement, à vérifier).

```mermaid
flowchart LR
    I["Informer<br/>étiquettes, coût par équipe"] --> O["Optimiser<br/>arrêter, redimensionner, réserver"]
    O --> P["Opérer<br/>budgets, alertes, revue mensuelle"]
    P --> I
```

Les trois phases sur un mois, avec la facture « après » de l'exemple du dessus (chiffres d'exemple) :

``` { .text .ex-illus title="Illustration" }
informer    étiquettes obligatoires sur chaque ressource :
            team=team-core  service=orders-service  env=prod

            rapport d'octobre par équipe
            team-core        1 450 €   (orders-service 1 100 €, my-api 350 €)
            team-payments      980 €
            sans étiquette     470 €   à attribuer avant le prochain rapport
            total            2 900 €

optimiser   les 6 machines de recette d'orders-service tournent 24 h sur 24 ;
            arrêt la nuit et le week-end (60 h de marche sur 168) :
            420 € par mois deviennent 150 €, soit 270 € économisés par mois

opérer      budget team-core à 1 500 € par mois, alerte à 80 % (1 200 €)
```

**Risques.** Couper trop vite une ressource « inutile » peut arrêter un service ou effacer des données : je retrouve le propriétaire grâce aux étiquettes et j'arrête avant de supprimer. Réserver des machines pour trois ans engage une dépense qui reste due si l'usage baisse : je ne réserve que la consommation stable mesurée sur plusieurs mois. Une économie peut dégrader le service, comme une base plus petite qui ralentit le paiement : je suis la latence en même temps que le coût.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | quelqu'un regarde la facture totale de temps en temps et coupe ce qui paraît cher |
    | N2 | chaque ressource porte des étiquettes obligatoires, et un rapport mensuel donne le coût par équipe et par service |
    | N3 | des budgets avec alertes et des règles automatiques (arrêt des machines de recette la nuit, refus de créer une ressource sans étiquette) agissent sans que personne le demande |
    | N4 | l'équipe suit un coût unitaire, comme le coût pour 1 000 commandes, et fixe ses objectifs d'économie sur ce chiffre, pas sur la facture totale |

    **Je mesure** : la part de la facture couverte par des étiquettes, lue dans le rapport de coûts du fournisseur cloud ; le coût pour 1 000 commandes, mois par mois.

## Mesurer le succès

Je sais que les solutions de cette page marchent quand les chiffres sur lesquels je décide sont justes, à l'heure, et changent vraiment des décisions. Avant de changer quelque chose (nouveau pipeline, tests de qualité, outil d'A/B test), je note une base sur quatre semaines : par exemple la part des jours où le tableau de bord du chiffre d'affaires était prêt avant 9 h, et le nombre de chiffres faux signalés par les utilisateurs. Je reprends la même mesure sur les quatre semaines suivantes. La métrique garde-fou est le coût : un gain de fraîcheur ou de qualité qui double le coût de la plateforme pour 1 000 commandes n'est pas une réussite.

| Solution ou situation | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| entraînement rejouable et pipeline rejouable ([Reproductibilité des calculs](#reproductibilite-des-calculs)) | part des traitements dont deux exécutions sur la même date donnent une table identique | 100 % des traitements publiés | sans objet : pas de contrat externe |
| rapport des ventes de la veille calculé par un batch nocturne | part des jours où les chiffres sont prêts avant 9 h | 99 % des jours ouvrés, soit au plus deux retards par trimestre | 97 % des jours, si ce rapport est fourni à des vendeurs partenaires, avec un avoir en cas de manque ; sinon sans objet : pas de contrat externe |
| alerte en flux sur le paiement (time to insight court) | délai entre le début d'une panne du paiement et l'alerte | 95 % des pannes détectées en moins de 5 minutes, parce que chaque minute perd des ventes | sans objet : pas de contrat externe (le SLA porte sur le paiement lui-même, pas sur sa détection) |
| blocage de fraude en temps réel | délai entre le paiement et la décision du flux | 99 % des décisions en moins de 2 secondes, parce qu'au-delà le client attend devant l'écran | 99 % en moins de 5 secondes, si un partenaire de paiement attend cette réponse |
| A/B testing | part des tests lus seulement après avoir atteint la taille d'échantillon prévue | 100 % des tests, puisqu'un test lu trop tôt ne prouve rien | sans objet : pas de contrat externe |
| contrat de données de `orders_paid` | fraîcheur de la table (âge de la ligne la plus récente) | moins de 15 minutes, 99,5 % du temps, comme dans le contrat de l'exemple | moins de 30 minutes, 99 % du temps, si la table est exposée à une autre société |
| tests de qualité des données | part des erreurs de données arrêtées par un test avant le tableau de bord | 90 % des erreurs, les autres signalées par des utilisateurs | sans objet : pas de contrat externe |
| contrôles d'une équipe de contrôle de la donnée | part des anomalies trouvées par nos contrôles plutôt que par un utilisateur ou un régulateur | au moins 95 %, avec moins de 10 % de faux positifs par contrôle | sans objet : pas de contrat externe |
| réconciliation quotidienne source contre rapport | part des jours où la réconciliation est terminée et lue avant 10 h | 99 % des jours ouvrés | sans objet : pas de contrat externe |
| modèle de résiliation | précision mensuelle sur les clients jugés « à risque » | au-dessus de 35 %, le seuil de réentraînement de l'exemple | sans objet : pas de contrat externe |
| FinOps | coût cloud pour 1 000 commandes | stable ou en baisse d'un trimestre à l'autre, à latence du paiement inchangée | sans objet : pas de contrat externe |

[À prendre avec précaution : ordres de grandeur d'exemple, à fixer avec le métier]

!!! noob "As noob"
    Le SLO, c'est l'heure à laquelle je me fixe d'arriver à un rendez-vous : 8 h 50 pour un rendez-vous à 9 h. Le SLA, c'est l'heure promise à l'autre, 9 h, avec un café offert si j'arrive en retard. Je vise plus tôt que ce que je promets, pour garder de la marge. La phrase à retenir : **le SLO est ma cible interne, le SLA ma promesse au client avec une pénalité, et je garde le SLO plus exigeant.**

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Chiffres d'abord, question ensuite** : j'ouvre le tableau de bord puis je trouve une histoire qui colle aux chiffres. | Je décide sur une coïncidence. | J'écris la question et la règle de décision avant de regarder ([Décider avec les données](#decider-avec-les-donnees)). |
| **Corrélation prise pour une cause** : je vois que les clients de l'application mobile achètent plus et je pousse l'application. | Ce sont peut-être les clients fidèles qui l'installent, donc je pousse l'application sans preuve qu'elle fasse acheter plus. | Je m'appuie sur une expérience contrôlée, seule capable de prouver un effet ([A/B testing](#ab-testing)). |
| **A/B test arrêté trop tôt** : j'arrête le test dès que la version B « a l'air bonne ». | Les faux positifs se multiplient et je garde une version qui ne fait pas mieux. | Je fixe avant l'indicateur, la durée et le nombre de visiteurs, et je laisse tourner au moins une semaine complète. |
| **Temps réel partout** : je monte du streaming pour un chiffre regardé une fois par mois. | Je paie une infrastructure et une astreinte pour rien. | Je réserve le temps réel aux décisions où chaque minute compte, comme un paiement cassé ([Time to insight](#time-to-insight)). |
| **Graphique trompeur** : je trace des barres dont l'axe ne part pas de zéro, ou un tableau de bord de 40 graphiques. | Un écart de 2 % paraît énorme, ou personne ne lit rien. | Je pars des 3 à 5 décisions que le tableau doit aider à prendre ([Visualiser les données](#visualiser-les-donnees)). |
| **Fuite de données dans le modèle** : je laisse le modèle voir pendant l'entraînement une information qu'il n'aura pas en vrai, comme la date de résiliation. | Ses résultats trop beaux s'effondrent en production. | J'évalue sur des données jamais vues et je retire ces informations ([Data science](#data-science-et-modeles-predictifs)). |
| **Pas de test de qualité des données** : je compte sur le pipeline pour signaler les erreurs. | Une donnée fausse ne le fait pas planter, elle donne un mauvais chiffre découvert des semaines plus tard. | Je teste à chaque passage de main, d'abord les colonnes dont dépend une décision ([Tester la qualité des données](#tester-la-qualite-des-donnees)). |
| **Réconcilier par une jointure interne** : je compare la source et le rapport avec un `INNER JOIN` ou un `merge` par défaut. | Les lignes manquantes, l'anomalie la plus grave, n'apparaissent jamais. | Une jointure externe et un statut par ligne ([Réconcilier deux sources](#reconcilier-deux-sources)). |
| **Corriger sans cause** : je corrige la ligne fausse dans le rapport et je passe à la suivante. | L'erreur revient le lendemain, et le stock grossit. | Je suis une ligne étape par étape jusqu'au maillon fautif ([Enquêter sur une anomalie](#enqueter-sur-une-anomalie-la-cause-racine)). |
| **Économie sans unité** : j'annonce une économie sur la facture totale. | La facture bouge à peine parce que le volume a augmenté. | Je pars d'un point de départ mesuré et je ramène le coût à une unité, comme le coût pour 1 000 commandes ([Coûts et économies](#couts-et-economies)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Comment t'assures-tu qu'un modèle est vraiment meilleur, ou qu'une relance du pipeline ne change pas les chiffres d'hier ? » Pour répondre : graine et version des données notées, comparaison sur plusieurs graines ; date logique en paramètre et partition remplacée ; tolérance fixée d'après la précision métier pour les flottants ([Reproductibilité des calculs](#reproductibilite-des-calculs)).
- « Comment décides-tu à partir de données sans te faire piéger ? », « Corrélation ou causalité, comment fais-tu la différence ? » Pour répondre : j'écris la question et la règle de décision avant de regarder, et je rappelle que seule une expérience contrôlée prouve un effet ([Décider avec les données](#decider-avec-les-donnees)).
- « Comment mènes-tu un A/B test, et quand peux-tu conclure ? », « Que veut dire p = 0,07 ? » Pour répondre : je calcule la taille d'échantillon avant, je refuse de m'arrêter au premier bon résultat, et je regarde si l'intervalle de confiance contient 0 ([A/B testing](#ab-testing)).
- « A/B test ou canary, quelle différence ? » Pour répondre : je distingue le canary, qui vérifie en quelques heures qu'une version ne casse rien, de l'A/B test, qui mesure en quelques semaines si elle fait mieux ([A/B testing](#ab-testing), [Déploiement progressif](livraison.md#deploiement-progressif) et [Tester un déploiement canary](qualite.md#tester-un-deploiement-canary)).
- « Entrepôt, lac ou lakehouse ? », « ETL ou ELT ? » Pour répondre : je pars du besoin (SQL sur des tables propres, données brutes ou non structurées, deux équipes sur les mêmes volumes) et je dis quand l'ETL reste utile, pour filtrer ou anonymiser avant l'arrivée ([Entrepôt, lac ou lakehouse](#entrepot-lac-ou-lakehouse), [ETL ou ELT](#integrer-les-donnees-etl-ou-elt)).
- « Comment testes-tu un pipeline de données ? » Pour répondre : je place des tests de contenu à chaque étape, avec une gravité `error` ou `warn`, en dbt ou avec Great Expectations, pour que le tableau de bord garde le dernier chiffre juste ([Tester la qualité des données](#tester-la-qualite-des-donnees)).
- « Quelles sont les dimensions de la qualité des données ? », « Comment conçois-tu un contrôle ? » Pour répondre : je cite les six dimensions avec un exemple chacune, puis la fiche d'un contrôle (règle, population, source qui fait foi, seuil, gravité, propriétaire) et sa période en parallèle ([Les dimensions de la qualité](#les-dimensions-de-la-qualite), [Concevoir un contrôle](#concevoir-un-controle), [Le cycle de vie d'un contrôle](#le-cycle-de-vie-dun-controle)).
- « Comment réconcilies-tu deux sources ? », « Un contrôle est en échec ce matin, que fais-tu ? » Pour répondre : totaux de contrôle puis jointure externe avec un statut par ligne ; pour l'enquête, délimiter, suivre une ligne, chercher ce qui a changé, demander pourquoi, vérifier par une prédiction ([Réconcilier deux sources](#reconcilier-deux-sources), [Enquêter sur une anomalie](#enqueter-sur-une-anomalie-la-cause-racine)).
- « Comment compares-tu deux fichiers en Python ? » Pour répondre : `dtype` explicites, `merge(how="outer", indicator=True, validate="one_to_one")`, une tolérance sur les montants, et pourquoi `NaN == NaN` est faux ([Analyser et automatiser avec pandas](#analyser-et-automatiser-avec-pandas)).
- « Comment sais-tu qu'un modèle en production se dégrade ? » Pour répondre : je décris la surveillance de la qualité des variables, de la dérive et de la précision réelle, et une enquête avant tout réentraînement ([MLOps](#mlops-du-notebook-a-la-production)).
- « Comment sais-tu que ta plateforme de données tient ses promesses ? », « SLO ou SLA, quelle différence ? » Pour répondre : je pars d'un indicateur mesuré (SLI), comme la part des jours où les chiffres sont prêts avant 9 h, d'une base avant et de la même mesure après, avec le coût comme garde-fou, et je rappelle que le SLA promis au client est plus lâche que le SLO interne ([Mesurer le succès](#mesurer-le-succes)).

Ce qui fait une bonne réponse : partir de la décision à prendre et de ce que coûte un chiffre faux, avant de citer un outil.

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [Staff Engineer](../entretiens/staff-engineer/questions.md), [QA Engineer](../entretiens/qa-engineer/questions.md), [Product Manager](../entretiens/product-manager/questions.md), [Data Analyst](../entretiens/data-analyst/questions.md).

## Quoi utiliser dans quelle situation

| Situation | J'utilise |
|---|---|
| je relance le traitement des ventes d'hier après une panne et les chiffres ne doivent pas bouger | date logique en paramètre, partition remplacée dans une transaction |
| je dois décider à partir de chiffres, comme lancer ou non le paiement en un clic | la question et la règle de décision écrites avant de regarder les chiffres |
| je veux savoir en quelques minutes qu'un parcours est cassé, comme le paiement par carte étrangère après une mise en production | métrique en flux + alerte (time to insight court) |
| la direction veut un rapport mensuel, comme le chiffre d'affaires du mois | batch nocturne |
| je veux prouver qu'une nouveauté fait mieux, comme un bouton « en 1 clic » censé apporter plus de commandes | A/B test, durée et taille fixées à l'avance |
| je veux vérifier qu'une nouvelle version ne casse rien avant de l'ouvrir à tout le monde | canary, pas A/B test |
| je veux montrer comment un chiffre évolue, ou qui arrive en tête | courbe ; un classement : barres triées |
| deux tableaux de bord affichent deux « chiffres d'affaires » différents, et personne ne sait lequel croire | gouvernance : un propriétaire, une définition, un contrat de données |
| je veux anticiper un comportement, comme les clients qui vont résilier le mois prochain | modèle prédictif évalué sur des données jamais vues |
| je veux produire du texte ou du code, comme l'email de relance d'un client | IA générative, avec relecture |
| les rapports des analystes ralentissent la base de production, donc l'application | un entrepôt de données (BigQuery, Snowflake), alimenté par CDC ou connecteurs |
| l'équipe data science et l'équipe d'analyse travaillent sur les mêmes gros volumes | un lakehouse (Databricks, tables Iceberg) |
| je veux que les transformations de données soient relues en merge request et testées comme du code | dbt dans l'entrepôt (ELT) |
| mes traitements dépendent les uns des autres, et le jour où le chargement prend du retard, la transformation tourne sur des données incomplètes | un orchestrateur (Airflow) |
| un chiffre faux est découvert des semaines après, alors que des décisions ont déjà été prises dessus | des tests de qualité des données (tests dbt, Great Expectations) |
| je dois prouver chaque jour que tout ce qui est dans la source se retrouve dans le rapport envoyé, avec les bons montants | une réconciliation par jointure externe, avec un statut par ligne |
| un contrôle est en échec et je dois trouver pourquoi avant de faire corriger | délimiter, suivre une ligne étape par étape, 5 pourquoi |
| je dois croiser un fichier reçu avec un export d'un autre système, sans base commune | pandas, avec types explicites et jointure externe |
| une équipe veut vite un outil interne sur des données ou un modèle, sans attendre une équipe front | une application Streamlit |
| personne ne sait quelle version du modèle tourne en production, ni s'il se trompe déjà | MLflow pour le suivi, une surveillance de la dérive et de la qualité des variables |
| je dois prouver une économie cloud alors que le trafic a changé entre-temps | coût unitaire comparé à un point de départ mesuré |

## Sources

- Ron Kohavi, Diane Tang et Ya Xu, « Trustworthy Online Controlled Experiments » (2020)
- Edward Tufte, « The Visual Display of Quantitative Information » (1983)
- Cole Nussbaumer Knaflic, « Storytelling with Data » (2015)
- DAMA International, « DAMA-DMBOK », 2e édition (2017)
- [FinOps Foundation, FinOps Framework (révisé régulièrement)](https://www.finops.org/framework/)
- [DORA, « Monitoring systems to inform business decisions » (consultée le 29/10/2026)](https://dora.dev/capabilities/monitoring-systems/)
- Michael Armbrust et al., « Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics », CIDR (2021)
- [Documentation de dbt, tests de données (date de publication non indiquée, à vérifier)](https://docs.getdbt.com/docs/build/data-tests)
- DAMA UK, « The Six Primary Dimensions for Data Quality Assessment » (2013)
- [Documentation de pandas, merge, join, concatenate and compare (pandas 2.x, consultée en novembre 2026)](https://pandas.pydata.org/docs/user_guide/merging.html)
- [Wes McKinney, « Python for Data Analysis », 3e édition (2022)](https://wesmckinney.com/book/)
- [Documentation de Great Expectations (date de publication non indiquée, à vérifier)](https://docs.greatexpectations.io/)
- [Documentation d'Apache Spark (date de publication non indiquée, à vérifier)](https://spark.apache.org/docs/latest/)
- [Documentation d'Apache NiFi (date de publication non indiquée, à vérifier)](https://nifi.apache.org/documentation/)
- [Documentation de Streamlit (date de publication non indiquée, à vérifier)](https://docs.streamlit.io/)
- [Documentation de MLflow (date de publication non indiquée, à vérifier)](https://mlflow.org/docs/latest/)
- D. Sculley et al., « Hidden Technical Debt in Machine Learning Systems », NeurIPS (2015)
- [PyTorch, Reproducibility (consultée en novembre 2026)](https://pytorch.org/docs/stable/notes/randomness.html)
- [David Goldberg, What Every Computer Scientist Should Know About Floating-Point Arithmetic (1991)](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html)
- [Maxime Beauchemin, Functional Data Engineering (2018)](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a)

