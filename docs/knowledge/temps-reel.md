# Systèmes embarqués et temps réel

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : développeur embarqué, développeur de systèmes critiques (automobile, aéronautique, médical, industriel), QA ou ingénieur de validation embarqué, architecte système, développeur Linux bas niveau
    - **Usages** : je dois garantir que le calcul de freinage se termine en moins de 10 ms à chaque cycle ; je cherche pourquoi une tâche prioritaire rate son échéance une fois par jour ; je vérifie qu'un ensemble de tâches tient sur un processeur avant d'en ajouter une ; je mesure la latence d'un Linux temps réel ; je prépare un entretien pour un poste embarqué

!!! abstract "Les échelles"
    Les pastilles de couleur sous les titres disent à quelle échelle une notion s'applique :

    - <span class="pill pill-scope pill-scope-code">Code</span> les classes, fonctions et modules d'un programme ;
    - <span class="pill pill-scope pill-scope-app">Application</span> un service ou une application et son découpage interne ;
    - <span class="pill pill-scope pill-scope-system">Système</span> plusieurs services qui communiquent par le réseau ;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> les serveurs, le réseau, les zones et les clusters, physiques ou virtuels ;
    - <span class="pill pill-scope pill-scope-enterprise">Entreprise</span> le système d'information entier et son organisation.

    Détail et mots ambigus : [carte des échelles](architecture.md#carte-des-echelles).

Dans la plupart des logiciels, le déterminisme porte sur le **résultat** : les mêmes entrées donnent la même sortie (voir [Déterminisme](determinisme.md)). Dans un système temps réel, il porte aussi sur le **temps** : la bonne réponse doit arriver avant une échéance, à chaque fois, y compris dans le pire cas. Un airbag qui se déclenche correctement mais 40 ms trop tard a échoué. Cette page explique comment on garantit ce délai : connaître le pire temps d'exécution, ordonnancer les tâches pour tenir les échéances, éviter les pièges comme l'inversion de priorité, puis mesurer et tester.

Dans les exemples, les tâches, les durées et les processeurs sont fictifs, et les chiffres sont des exemples.

:material-swap-horizontal: Les outils cités dans cette page : lesquels se remplacent, lesquels se combinent ? Voir [Complémentaires ou concurrents](outils.md#complementaires-ou-concurrents).
{ .doc-ref }

## Vocabulaire

### Temps réel, échéance, pire cas

- **<span class="term" data-term="hard-real-time">Temps réel dur</span>** : rater une échéance est une défaillance du système, comme un frein ABS qui recalcule la pression trop tard. **Temps réel souple** : un retard dégrade la qualité sans être une panne, comme une image vidéo affichée en retard. Entre les deux, **ferme** : un résultat en retard ne sert plus à rien, mais un retard rare est toléré.
- **Échéance** : le moment avant lequel une tâche doit avoir fini. Souvent égale à sa **période** : une tâche lancée toutes les 10 ms doit finir avant le lancement suivant.
- **<span class="term" data-term="wcet">WCET</span> (Worst-Case Execution Time)** : le temps d'exécution le plus long possible d'une tâche sur un processeur donné, toutes entrées et tous états confondus. Ce n'est ni la moyenne, ni le maximum observé en test.
- **<span class="term" data-term="timing-jitter">Gigue</span> (jitter)** : la variation du moment où une tâche démarre ou finit d'un cycle à l'autre.
- **<span class="term" data-term="rtos">RTOS</span>** : un système d'exploitation temps réel (FreeRTOS, Zephyr, VxWorks...) dont l'ordonnanceur garantit qu'une tâche prête de priorité plus haute prend le processeur dans un délai borné.

``` { .text .ex-illus title="Illustration" }
tâche frein, période 10 ms, échéance 10 ms

cycle   début    fin      durée   échéance tenue
1       0,00     2,10     2,10    oui
2       10,02    12,30    2,28    oui
3       20,00    29,40    9,40    oui, de justesse   <- pire cas : cache vidé par une interruption
4       30,05    41,20    11,15   NON                <- le frein recalcule trop tard
```

!!! noob "As noob"
    Un train de banlieue qui arrive à l'heure en moyenne ne suffit pas à un voyageur qui a une correspondance de 3 minutes : ce qui compte, c'est le retard maximum. Le temps réel dur raisonne pareil, sur le pire cas et pas sur la moyenne. La phrase à retenir : **en temps réel, une bonne réponse en retard est une mauvaise réponse.**

:material-book-open-variant: Doc de référence : [FreeRTOS, What is an RTOS?](https://www.freertos.org/Documentation/01-FreeRTOS-quick-start/01-Beginners-guide/01-RTOS-fundamentals) (consultée en novembre 2026)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)** : l'indicateur que je mesure vraiment, en part de bons événements. Exemple : la part des cycles de la tâche frein terminés avant l'échéance.

**SLO (Service Level Objective)** : un objectif chiffré interne sur un <span class="term" data-term="sli">SLI</span>. En temps réel dur, l'objectif est 100 % par construction, et il se démontre par analyse, pas seulement par mesure.

**SLA (Service Level Agreement)** : la promesse écrite dans un contrat avec une pénalité. Dans l'embarqué, l'engagement contractuel prend souvent la forme d'une exigence de spécification entre constructeur et fournisseur, et d'une certification (ISO 26262, DO-178C) plutôt que d'un <span class="term" data-term="sla">SLA</span> au sens des services en ligne ; le <span class="term" data-term="slo">SLO</span> interne se mesure quand même en test.

:material-book-open-variant: Doc de référence : [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Le déterminisme du temps

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

### Connaître le pire cas (WCET)

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Je dois garantir que la tâche frein finit en moins de 10 ms. Je la lance un million de fois en test, le maximum observé est 4,2 ms : ce n'est pas une garantie, parce que le pire cas peut demander une combinaison d'entrées, d'état du cache et d'interruptions que le test n'a jamais rencontrée. Deux façons d'estimer le WCET :

| Méthode | Comment | Ce qu'elle donne | Limite |
|---|---|---|---|
| mesure | lancer la tâche sur la cible avec des entrées variées, garder le maximum, ajouter une marge | un ordre de grandeur réaliste, rapide à obtenir | ne prouve rien sur les cas non rencontrés |
| analyse statique | un outil (comme aiT d'AbsInt) calcule une borne sûre à partir du binaire et d'un modèle du processeur | une borne garantie, exigée pour les niveaux de criticité élevés | pessimiste sur les processeurs avec caches et pipelines complexes, demande des boucles bornées |

L'analyse n'est possible que si le code est **analysable** : chaque boucle a un nombre maximum d'itérations connu, pas d'allocation mémoire dynamique, pas de récursion. Les règles de codage comme MISRA C interdisent pour ça les fonctions d'allocation de `<stdlib.h>` (règle 21.3 de MISRA C:2012).

``` { .c .ex-bad title="À éviter" }
/* À éviter : allocation dans la boucle de contrôle et boucle sans borne connue, le pire cas n'est pas calculable */
void brake_task(const sensor_t *s) {
    sample_t *buf = malloc(s->count * sizeof(sample_t));
    size_t i = 0;
    while (read_sample(s, &buf[i])) { i++; }
    apply_pressure(compute_pressure(buf, i));
    free(buf);
}
```

``` { .c .ex-good title="Recommandé" }
/* Bien : mémoire réservée une fois, boucle bornée par une constante, le pire cas se calcule */
#define MAX_SAMPLES 64
static sample_t buf[MAX_SAMPLES];

void brake_task(const sensor_t *s) {
    size_t n = 0;
    for (size_t i = 0; i < MAX_SAMPLES && read_sample(s, &buf[i]); i++) { n++; }
    apply_pressure(compute_pressure(buf, n));
}
```

`malloc` peut prendre un temps très variable selon l'état du tas, et échouer ; la boucle `while` dépend d'un capteur qui peut, en panne, renvoyer des échantillons sans fin. La version bornée a un pire cas qui se calcule et se teste.

**Quand.** Toute tâche dont l'échéance est une exigence de sécurité ou de fonctionnement. **Pourquoi.** Sans WCET, aucune analyse d'ordonnancement n'a de sens : on ne peut pas garantir une somme dont on ne connaît pas les termes. **Risques.** Un WCET mesuré sans marge, ou mesuré sur une carte de développement différente de la cible (autre fréquence, autre cache), donne une fausse garantie.

:material-book-open-variant: Doc de référence : [AbsInt, aiT WCET Analyzers](https://www.absint.com/ait/) (consultée en novembre 2026) ; [MISRA](https://misra.org.uk/) (MISRA C:2012, consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | chaque tâche critique a un temps d'exécution maximum mesuré sur la cible, avec une marge |
    | N2 | le code des tâches critiques suit des règles qui le rendent analysable (pas d'allocation dynamique, boucles bornées), vérifiées par un outil d'analyse statique |
    | N3 | le WCET est recalculé à chaque build et une hausse au-delà du budget de la tâche bloque l'intégration |
    | N4 | l'équipe compare WCET calculé et maximum mesuré sur le terrain, et ajuste ses marges et son modèle de processeur d'après l'écart |

    **Je mesure** : la marge entre WCET et échéance pour chaque tâche critique, lue dans le rapport d'analyse du build.

## Ordonnancer pour tenir les échéances

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

### Priorités fixes et rate monotonic

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Plusieurs tâches partagent un processeur. Avec un ordonnancement préemptif à priorités fixes, la règle classique est le <span class="term" data-term="rate-monotonic">rate monotonic</span> (Liu et Layland, 1973) : plus la période est courte, plus la priorité est haute. Leur résultat donne un test simple : si l'utilisation totale du processeur (la somme des WCET divisés par les périodes) reste sous `n × (2^(1/n) - 1)` pour n tâches, toutes les échéances sont tenues. Cette borne vaut environ 78 % pour 3 tâches et tend vers 69 % quand le nombre de tâches grandit.

``` { .text .ex-illus title="Illustration" }
tâche     période   WCET    utilisation
frein     10 ms     3 ms    0,30
capteur   20 ms     4 ms    0,20
journal   50 ms     10 ms   0,20
total                       0,70   <  borne pour 3 tâches 0,78 : échéances garanties

j'ajoute « télémétrie », période 100 ms, WCET 15 ms : total 0,85  >  borne pour 4 tâches 0,76
le test simple ne conclut plus : je passe à l'analyse du temps de réponse
  temps de réponse au pire : frein 3 ms, capteur 7 ms, journal 20 ms, télémétrie 75 ms
  chaque temps est sous la période : échéances tenues, avec 25 ms de marge pour la télémétrie
```

L'**analyse du temps de réponse** calcule, pour chaque tâche, son temps de fin au pire en ajoutant toutes les interruptions possibles par les tâches plus prioritaires. Elle est exacte là où la borne de Liu et Layland est seulement suffisante.

**Quand.** Dès qu'un processeur exécute plusieurs tâches périodiques avec des échéances. **Pourquoi.** L'ordonnancement se prouve sur papier avant d'être testé. **Risques.** Le calcul suppose des tâches indépendantes : dès que deux tâches partagent une ressource protégée par un verrou, le temps d'attente du verrou entre dans le calcul, et l'inversion de priorité peut tout casser.

:material-book-open-variant: Doc de référence : C. L. Liu et James W. Layland, « Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment », Journal of the ACM (1973)
{ .doc-ref }

### Inversion de priorité

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

En 1997, l'atterrisseur Mars Pathfinder redémarrait de lui-même à intervalles irréguliers. La cause, décrite ensuite par l'équipe du JPL : une tâche de basse priorité (collecte météo) tenait un verrou sur le bus de données ; la tâche de haute priorité qui gérait le bus l'attendait ; et une tâche de priorité moyenne (communications), qui n'avait pas besoin du verrou, empêchait la tâche basse de tourner, donc de rendre le verrou. La tâche haute ratait son échéance, et le chien de garde redémarrait le système. C'est l'<span class="term" data-term="priority-inversion">inversion de priorité</span> : une tâche haute attend, indirectement, une tâche moyenne.

```mermaid
sequenceDiagram
  participant B as tâche basse (météo)
  participant M as tâche moyenne (communications)
  participant H as tâche haute (bus)
  B->>B: prend le verrou du bus
  H->>H: veut le verrou, se bloque
  M->>M: devient prête, préempte la tâche basse
  Note over B,H: la tâche basse ne tourne plus, ne rend pas le verrou
  Note over H: la tâche haute rate son échéance, le chien de garde redémarre
```

La parade est l'**héritage de priorité** : tant qu'une tâche basse tient un verrou qu'une tâche haute attend, elle hérite de la priorité haute, et la tâche moyenne ne peut plus la préempter. Sur Pathfinder, le verrou VxWorks avait une option d'héritage de priorité, désactivée ; l'équipe l'a activée à distance.

``` { .c .ex-bad title="À éviter" }
/* À éviter : un sémaphore binaire comme verrou, FreeRTOS n'y applique pas l'héritage de priorité */
SemaphoreHandle_t bus_lock;
bus_lock = xSemaphoreCreateBinary();
xSemaphoreGive(bus_lock);
```

``` { .c .ex-good title="Recommandé" }
/* Bien : un mutex, qui applique l'héritage de priorité tant qu'il est tenu */
SemaphoreHandle_t bus_lock;
bus_lock = xSemaphoreCreateMutex();
```

Dans FreeRTOS, les mutex ont un mécanisme d'héritage de priorité, les sémaphores binaires non : le sémaphore binaire sert à signaler un événement d'une tâche à une autre, le mutex à protéger une ressource.

**Risques.** L'héritage de priorité limite l'attente sans la supprimer : je garde les sections protégées courtes et je compte leur durée maximale dans l'analyse du temps de réponse. Une erreur de conception (deux verrous pris dans des ordres différents) peut encore bloquer le système : un ordre global de prise des verrous l'évite.

:material-book-open-variant: Doc de référence : [Mike Jones, What really happened on Mars Rover Pathfinder](https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html) (décembre 1997, d'après le récit de Glenn Reeves, JPL) ; [FreeRTOS, Mutexes](https://www.freertos.org/Real-time-embedded-RTOS-mutexes.html) (consultée en novembre 2026)
{ .doc-ref }

### Architectures déclenchées par le temps

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Une autre façon d'obtenir un comportement temporel déterministe est de ne pas laisser l'ordonnanceur décider au fil de l'eau. Dans un **exécutif cyclique**, un tableau fixe, calculé avant la mise en service, dit quelle tâche tourne à quel moment de chaque cycle ; aucune préemption, aucun verrou entre tâches. Dans l'aéronautique, ARINC 653 découpe le processeur en **partitions** qui reçoivent chacune des fenêtres de temps fixes et une zone mémoire séparée : une application qui dérape ne peut pas voler le temps d'une autre.

``` { .text .ex-illus title="Illustration" }
cycle majeur de 20 ms, découpé en fenêtres fixes

0 ms        5 ms        10 ms       15 ms       20 ms
| frein     | capteur   | frein     | journal   |
```

**Quand.** Systèmes certifiés où le comportement doit être démontrable et identique à chaque cycle. **Pourquoi.** Le temps est garanti par construction, et une tâche défaillante ne déborde pas sur les autres. **Risques.** Peu flexible : ajouter une tâche demande de recalculer tout le tableau, et le temps réservé mais non utilisé est perdu.

:material-book-open-variant: Doc de référence : Hermann Kopetz, « Real-Time Systems: Design Principles for Distributed Embedded Applications », 2e édition (Springer, 2011)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les priorités des tâches sont choisies et écrites, et les verrous partagés sont des mutex avec héritage de priorité |
    | N2 | une analyse d'ordonnancement (utilisation, temps de réponse) est faite à chaque ajout de tâche, avec les WCET et la durée des sections protégées |
    | N3 | l'analyse est refaite automatiquement à chaque build à partir des WCET calculés, et une échéance non garantie bloque l'intégration |
    | N4 | l'équipe compare temps de réponse calculés et mesurés sur cible, et ajuste priorités, périodes ou découpage d'après l'écart |

    **Je mesure** : la marge entre temps de réponse au pire et échéance pour chaque tâche, lue dans le rapport d'analyse d'ordonnancement.

## Mesurer et tester le temps

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a>

### Linux temps réel et mesure de la latence

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Mon robot industriel tourne sous Linux, et sa boucle de commande doit se réveiller toutes les millisecondes. Un Linux classique peut retarder ce réveil de plusieurs millisecondes quand le noyau est occupé ailleurs. Les correctifs **PREEMPT_RT** rendent presque tout le noyau préemptible et bornent ce retard ; ils ont été intégrés au noyau principal pour la version 6.12, publiée fin 2024, après une vingtaine d'années de développement hors de l'arbre principal.

*cyclictest : complémentaire de PREEMPT_RT, stress-ng*
{ .tool-rel }

L'outil de référence pour mesurer cette latence est `cyclictest` (paquet rt-tests) : un thread de haute priorité demande à être réveillé à intervalles fixes et note l'écart entre l'heure prévue et l'heure réelle. Je le lance **pendant** que la machine est chargée (`stress-ng`, réseau, disque), parce que la latence au repos ne dit rien du pire cas.

``` { .text .ex-ref title="Référence · cyclictest" }
$ sudo cyclictest --mlockall --priority=90 --interval=1000 --loops=1000000
T: 0 ( 4182) P:90 I:1000 C:1000000 Min:      2 Act:    4 Avg:    3 Max:      47
```

Les valeurs sont en microsecondes : ici, sur un million de réveils, le pire retard observé est 47 µs (chiffres d'exemple). C'est une mesure, pas une preuve : je la fais durer des heures, sous charge, et je la refais à chaque changement de noyau ou de configuration matérielle.

**Risques.** Une seule option mal réglée (gestion d'énergie du processeur, interruptions mal réparties entre cœurs) fait remonter le pire cas : je documente la configuration mesurée avec le résultat.

:material-book-open-variant: Doc de référence : [LWN, The realtime preemption pull request](https://lwn.net/Articles/990985/) (septembre 2024) ; [Linux Foundation, cyclictest](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/cyclictest/start) (consultée en novembre 2026)
{ .doc-ref }

### Tester sur cible, en simulation et sur banc

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le comportement temporel dépend du vrai processeur : un test sur mon PC prouve la logique, pas le temps. On empile donc plusieurs niveaux de test :

| Niveau | Ce qui tourne | Ce qu'il prouve |
|---|---|---|
| tests unitaires sur PC | la logique, compilée pour le PC | les calculs, avec des entrées fixes ; le socle de [Déterminisme](determinisme.md) s'applique (horloge injectée, pas de hasard caché) |
| SIL (software in the loop) | le logiciel complet contre un modèle simulé du véhicule ou de la machine | les scénarios de fonctionnement, rejoués à l'identique |
| tests sur cible | le binaire final sur le vrai processeur | les temps d'exécution, la gigue, les interruptions |
| <span class="term" data-term="hil-testing">HIL</span> (hardware in the loop) | le calculateur réel branché à un banc qui simule capteurs et actionneurs en temps réel | le comportement complet, échéances comprises, y compris les pannes de capteur |

Les normes de sécurité fixent ce qu'il faut prouver selon la criticité : ISO 26262 dans l'automobile (2e édition, 2018), DO-178C dans l'aéronautique (2011), IEC 61508 pour l'industrie (2e édition, 2010). Pour le logiciel du niveau le plus critique, DO-178C exige une couverture <span class="term" data-term="mc-dc">MC/DC</span> : chaque condition d'une décision doit avoir montré, dans un test, qu'elle change à elle seule le résultat.

``` { .text .ex-illus title="Illustration" }
décision : freiner = (pédale_appuyée ET vitesse > 5) OU urgence

test   pédale   vitesse>5   urgence   freiner   ce qu'il montre
1      V        V           F         V         référence
2      F        V           F         F         pédale seule change le résultat (1 contre 2)
3      V        F           F         F         vitesse seule change le résultat (1 contre 3)
4      F        V           V         V         urgence seule change le résultat (2 contre 4)
```

**Risques.** Un banc HIL dont le modèle de capteur est trop idéal (pas de bruit, pas de retard) valide un système qui échoue sur la route. Je rejoue sur le banc des enregistrements réels de capteurs, y compris ceux des pannes connues.

:material-book-open-variant: Doc de référence : [RTCA, DO-178C](https://www.rtca.org/do-178/) (2011, consultée en novembre 2026) ; ISO 26262, Road vehicles, Functional safety, 2e édition (2018)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la logique a des tests unitaires, et les temps sont mesurés à la main sur cible avant une livraison |
    | N2 | les scénarios tournent en SIL à chaque MR, la latence et les temps d'exécution sont mesurés sur cible à chaque build de livraison |
    | N3 | un banc HIL rejoue chaque nuit les scénarios et les enregistrements de pannes, et une échéance ratée bloque la livraison |
    | N4 | les échéances ratées et les latences observées sur le terrain sont remontées et comparées aux mesures du banc, qui est corrigé quand il est trop optimiste |

    **Je mesure** : le nombre d'échéances ratées par million de cycles sur le banc HIL, et l'écart entre la latence maximale du banc et celle du terrain.

## Mesurer le succès

Je sais qu'une pratique de cette page marche quand un chiffre a bougé, pas quand elle est en place. Je relève une référence avant (par exemple 3 échéances ratées par million de cycles sur le banc et un WCET inconnu pour la moitié des tâches, chiffres d'exemple), je mesure la même chose de la même façon après, sur une campagne assez longue (plusieurs nuits de banc), et je garde une métrique garde-fou qui ne doit pas se dégrader : la marge processeur ne doit pas fondre parce que j'ai ajouté des tâches de mesure.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| WCET calculé et code analysable | part des tâches critiques avec un WCET calculé sous leur budget | 100 % | sans objet : l'engagement passe par la spécification du constructeur et la certification |
| analyse d'ordonnancement | part des tâches dont le temps de réponse au pire est sous l'échéance | 100 % | sans objet : exigence de spécification, pas de contrat de service |
| mutex avec héritage de priorité | échéances ratées par une tâche haute en attente d'un verrou, sur le banc | 0 | sans objet : pas de contrat externe |
| Linux PREEMPT_RT | latence maximale de `cyclictest` sous charge, sur 24 h | sous 100 µs (exemple, selon le matériel) | sans objet : pas de contrat externe |
| banc HIL | échéances ratées par million de cycles | 0 | sans objet : l'engagement passe par la certification |

[À prendre avec précaution : valeurs d'exemple, à fixer selon le produit, le matériel et le niveau de criticité]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Le maximum observé pris pour le pire cas** : j'ai lancé la tâche un million de fois, le maximum est 4,2 ms, donc le WCET est 4,2 ms. | Une combinaison jamais testée (cache vidé, interruption) dépasse l'échéance sur le terrain. | WCET par analyse, ou mesure sur cible avec marge et conditions défavorables ([Connaître le pire cas](#connaitre-le-pire-cas-wcet)). |
| **`malloc` dans la boucle de contrôle** : j'alloue un tampon à chaque cycle. | Le temps d'allocation varie avec l'état du tas, et l'allocation peut échouer après des heures. | Mémoire réservée au démarrage, boucles bornées ([Connaître le pire cas](#connaitre-le-pire-cas-wcet)). |
| **Un sémaphore binaire comme verrou** : je protège le bus avec `xSemaphoreCreateBinary`. | Pas d'héritage de priorité : une tâche moyenne bloque indirectement la tâche haute. | Un mutex, sections protégées courtes ([Inversion de priorité](#inversion-de-priorite)). |
| **La latence mesurée au repos** : `cyclictest` sur une machine qui ne fait rien. | Le pire cas réel, sous charge réseau et disque, est dix fois plus haut. | Mesure longue, sous charge ([Linux temps réel](#linux-temps-reel-et-mesure-de-la-latence)). |
| **Le temps testé sur PC** : les tests passent sur mon poste, je conclus que les échéances tiennent. | Le processeur cible est plus lent et a un autre cache. | Tests sur cible et banc HIL pour tout ce qui touche au temps ([Tester sur cible](#tester-sur-cible-en-simulation-et-sur-banc)). |
| **Une tâche ajoutée sans refaire l'analyse** : la nouvelle télémétrie « ne prend que 15 % ». | L'utilisation dépasse la borne et une tâche existante rate son échéance. | Analyse d'ordonnancement à chaque ajout ([Priorités fixes et rate monotonic](#priorites-fixes-et-rate-monotonic)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Quelle différence entre temps réel dur et souple ? » Pour répondre : dur, rater l'échéance est une défaillance ; souple, une dégradation ; je donne un exemple de chaque et je dis que le temps réel parle du pire cas, pas de la vitesse moyenne ([Temps réel, échéance, pire cas](#temps-reel-echeance-pire-cas)).
- « Comment garantis-tu qu'une tâche tient son échéance ? » Pour répondre : WCET par analyse ou mesure avec marge, code analysable, puis analyse d'ordonnancement (rate monotonic, temps de réponse) ([Connaître le pire cas](#connaitre-le-pire-cas-wcet), [Priorités fixes et rate monotonic](#priorites-fixes-et-rate-monotonic)).
- « Qu'est-ce que l'inversion de priorité ? » Pour répondre : je raconte Mars Pathfinder, puis l'héritage de priorité et la différence entre mutex et sémaphore binaire ([Inversion de priorité](#inversion-de-priorite)).
- « Comment testes-tu un système embarqué temps réel ? » Pour répondre : unitaires sur PC pour la logique, SIL pour les scénarios, tests sur cible pour le temps, banc HIL pour le tout, et la couverture exigée par la norme du domaine ([Tester sur cible](#tester-sur-cible-en-simulation-et-sur-banc)).

Ce qui fait une bonne réponse : raisonner en pire cas et en marges, et dire ce que la mesure ne prouve pas.

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [Software Engineer](../entretiens/software-engineer/questions.md), [QA Engineer](../entretiens/qa-engineer/questions.md).

## Quoi utiliser dans quelle situation

| Situation | J'utilise |
|---|---|
| ma tâche de freinage doit finir en moins de 10 ms à chaque cycle, et je dois le prouver | WCET par analyse statique, code analysable |
| j'ajoute une tâche sur un processeur qui en a déjà trois | analyse d'utilisation puis du temps de réponse |
| une tâche prioritaire rate son échéance de temps en temps alors qu'elle est courte | recherche d'inversion de priorité, mutex avec héritage |
| mon système certifié doit avoir un comportement identique à chaque cycle | exécutif cyclique ou partitions ARINC 653 |
| ma boucle de commande tourne sous Linux et doit se réveiller toutes les millisecondes | noyau PREEMPT_RT, `cyclictest` sous charge |
| je dois valider le calculateur complet avec des pannes de capteur | banc HIL avec enregistrements réels |

## Sources

- C. L. Liu et James W. Layland, « Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment », Journal of the ACM (1973)
- Hermann Kopetz, « Real-Time Systems: Design Principles for Distributed Embedded Applications », 2e édition (2011)
- [Mike Jones, What really happened on Mars Rover Pathfinder (1997)](https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html)
- [FreeRTOS, What is an RTOS? (consultée en novembre 2026)](https://www.freertos.org/Documentation/01-FreeRTOS-quick-start/01-Beginners-guide/01-RTOS-fundamentals)
- [FreeRTOS, Mutexes (consultée en novembre 2026)](https://www.freertos.org/Real-time-embedded-RTOS-mutexes.html)
- [AbsInt, aiT WCET Analyzers (consultée en novembre 2026)](https://www.absint.com/ait/)
- [MISRA (consultée en novembre 2026)](https://misra.org.uk/)
- [LWN, The realtime preemption pull request (septembre 2024)](https://lwn.net/Articles/990985/)
- [Linux Foundation, cyclictest (consultée en novembre 2026)](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/cyclictest/start)
- [RTCA, DO-178C (2011)](https://www.rtca.org/do-178/)
- ISO 26262, Road vehicles, Functional safety, 2e édition (2018)
- IEC 61508, Functional safety of electrical/electronic/programmable electronic safety-related systems, 2e édition (2010)
- [Google SRE Book, Service Level Objectives (2016)](https://sre.google/sre-book/service-level-objectives/)
