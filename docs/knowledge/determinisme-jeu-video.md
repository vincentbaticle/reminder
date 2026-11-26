# Déterminisme dans le jeu vidéo

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : développeur de jeux vidéo, développeur de moteur ou de réseau de jeu, QA de jeu vidéo, développeur d'outils de jeu, tech lead
    - **Usages** : je veux rejouer exactement la partie qu'un joueur a signalée comme buguée ; je cherche pourquoi deux joueurs ne voient pas la même partie en ligne ; je choisis entre lockstep et rollback pour un jeu en réseau ; je veux qu'une carte générée par la graine 42 reste identique après une mise à jour ; je mets en place des tests qui détectent une désynchronisation avant les joueurs

!!! abstract "Les échelles"
    Les pastilles de couleur sous les titres disent à quelle échelle une notion s'applique :

    - <span class="pill pill-scope pill-scope-code">Code</span> les classes, fonctions et modules d'un programme ;
    - <span class="pill pill-scope pill-scope-app">Application</span> un service ou une application et son découpage interne ;
    - <span class="pill pill-scope pill-scope-system">Système</span> plusieurs services qui communiquent par le réseau ;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> les serveurs, le réseau, les zones et les clusters, physiques ou virtuels ;
    - <span class="pill pill-scope pill-scope-enterprise">Entreprise</span> le système d'information entier et son organisation.

    Détail et mots ambigus : [carte des échelles](architecture.md#carte-des-echelles).

Le jeu vidéo a fait du déterminisme une technique de base, parce qu'il lui permet trois choses que le reste du logiciel envie : envoyer très peu de données sur le réseau, rejouer n'importe quelle partie, et générer des mondes entiers à partir d'un nombre. Cette page suit le chemin d'une partie : la simulation qui calcule chaque tour, le réseau qui la partage, les mondes générés et les replays qui la rejouent, puis les tests qui gardent tout ça déterministe.

Le socle commun (graine, générateur passé en paramètre, un générateur par usage, horloge, ordre) est dans [Déterminisme](determinisme.md) ; l'exemple du butin et des confettis de [Un générateur par usage](determinisme.md#un-generateur-par-usage) vient de ce domaine.

Dans les exemples, `ada` et `grace` sont des joueuses fictives, et les chiffres sont des exemples.

:material-swap-horizontal: Les outils cités dans cette page : lesquels se remplacent, lesquels se combinent ? Voir [Complémentaires ou concurrents](outils.md#complementaires-ou-concurrents).
{ .doc-ref }

## Vocabulaire

### Tour, simulation, replay, désynchronisation

- **Tour (tick)** : un pas de la simulation. Le jeu calcule l'état du tour N+1 à partir de l'état du tour N et des entrées des joueurs.
- **Simulation** : la partie du jeu qui calcule ce qui se passe (physique, règles, ennemis), séparée de l'affichage, qui ne fait que montrer l'état.
- **<span class="term" data-term="desync">Désynchronisation</span> (desync)** : dans un jeu en réseau ou un replay, deux simulations censées être identiques divergent. Sur l'écran de `ada`, le tir touche ; sur celui de `grace`, il rate.
- **<span class="term" data-term="state-hash">Hash d'état</span>** : une empreinte courte (SHA-256 tronqué, par exemple) calculée sur tout l'état de la simulation. Deux simulations identiques ont le même hash ; le premier tour où les hash diffèrent est celui de la désynchronisation.

``` { .text .ex-illus title="Illustration" }
tour    machine de ada    machine de grace
3110    4e1a9c02          4e1a9c02
3111    77b0d3e5          77b0d3e5
3112    c2f81a6b          09de44f1   <- première divergence : désynchronisation au tour 3112
```

:material-book-open-variant: Doc de référence : [Glenn Fiedler, Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/) (2014)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)** : l'indicateur que je mesure vraiment, en part de bons événements. Exemple : la part des parties en ligne terminées sans désynchronisation.

**SLO (Service Level Objective)** : un objectif chiffré interne sur un <span class="term" data-term="sli">SLI</span>, par exemple « moins d'une désynchronisation par million de parties sur 30 jours ».

**SLA (Service Level Agreement)** : la promesse écrite dans un contrat, avec une pénalité. Un jeu grand public n'en a en général pas envers ses joueurs : le <span class="term" data-term="sla">SLA</span> est souvent sans objet, et le <span class="term" data-term="slo">SLO</span> interne suffit. Un serveur loué à un organisateur d'e-sport peut en avoir un.

:material-book-open-variant: Doc de référence : [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Pourquoi un jeu a besoin de déterminisme

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a>

### Ce que le déterminisme apporte à un jeu

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

| Besoin | Ce que le déterminisme permet | Exemple connu |
|---|---|---|
| jouer en réseau avec des centaines d'unités | n'envoyer que les commandes des joueurs, chaque machine recalcule la même partie | jeux de stratégie en temps réel (Age of Empires, d'après l'article de Bettner et Terrano, 2001) |
| rejouer une partie | un replay n'est qu'une graine et une liste d'entrées, quelques kilo-octets pour une heure de jeu | replays des jeux de stratégie et de combat |
| combattre en ligne sans latence ressentie | prédire l'entrée de l'adversaire, puis revenir en arrière et recalculer si la prédiction était fausse | jeux de combat avec rollback (GGPO) |
| générer un monde | la même graine donne la même carte à tous les joueurs, sans la stocker | mondes générés de type bac à sable, « seed » partagée entre joueurs |
| reproduire un bug signalé | le joueur envoie son replay, l'équipe voit exactement ce qu'il a vu | outils de QA internes des studios (à vérifier selon le studio) |

## La simulation

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a>

La simulation est la seule partie du jeu qui doit être déterministe. L'affichage, le son et les effets visuels peuvent varier d'une machine à l'autre sans rien casser, tant qu'ils ne modifient jamais l'état de la partie.

### Boucle à pas fixe

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La boucle d'un jeu avance la simulation, puis affiche. Si la physique avance du temps réel écoulé depuis l'image précédente (`dt`), une machine à 144 images par seconde fait 144 petits pas par seconde, une machine à 30 images en fait 30 grands. Les arrondis s'accumulent différemment : le saut d'un personnage n'atteint pas la même hauteur, et deux joueurs n'ont plus la même partie. La <span class="term" data-term="fixed-timestep">boucle à pas fixe</span> fait avancer la simulation par pas de durée constante, et l'affichage suit à son propre rythme.

``` { .python .ex-bad title="À éviter" }
# À éviter : la physique avance du temps réel écoulé, différent sur chaque machine
while running:
    dt = clock.tick() / 1000
    world.step(dt)
    render(world)
```

``` { .python .ex-good title="Recommandé" }
# Bien : la simulation avance par pas fixes de 1/60 s, l'affichage interpole entre deux états
STEP = 1 / 60
accumulator = 0.0
while running:
    accumulator += clock.tick() / 1000
    while accumulator >= STEP:
        world.step(STEP)
        accumulator -= STEP
    render(world, alpha=accumulator / STEP)
```

!!! noob "As noob"
    C'est la différence entre un métronome et un musicien qui suit son humeur : avec le métronome, deux orchestres dans deux villes jouent la même mesure au même moment, même si l'un a une meilleure acoustique. L'affichage, c'est l'acoustique : il peut être plus ou moins fluide sans changer la partition. La phrase à retenir : **la simulation compte en pas, pas en secondes réelles.**

**Quand.** Toute simulation qui doit être rejouée ou partagée : physique, IA des ennemis, logique de jeu. **Pourquoi.** Même suite de pas, même résultat, quelle que soit la machine. **Risques.** Si une image prend trop de temps, l'accumulateur grossit et la boucle enchaîne des dizaines de pas pour rattraper, ce qui ralentit encore : je plafonne le nombre de pas par image (la « spirale de la mort » décrite par Glenn Fiedler).

:material-book-open-variant: Doc de référence : [Glenn Fiedler, Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/) (2004)
{ .doc-ref }

### Flottants, plateformes et virgule fixe

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Sur PC et sur console ARM, la même partie diverge au bout de trois minutes. La cause classique : le calcul en virgule flottante. Le résultat d'une opération simple (addition, multiplication) est défini au bit près par la norme IEEE 754, mais plusieurs choses le font varier entre machines :

- **l'option « fast-math »** du compilateur réordonne les calculs pour aller plus vite, donc change les arrondis ;
- **l'instruction FMA** (multiplication et addition fusionnées, un seul arrondi au lieu de deux) est utilisée par certains compilateurs et processeurs et pas par d'autres ;
- **les fonctions mathématiques** (`sin`, `cos`, `exp`) de la bibliothèque C ne sont pas les mêmes d'un système à l'autre ;
- **le multithreading** : si des threads ajoutent leurs résultats dans une liste dans l'ordre où ils finissent, l'ordre change d'une exécution à l'autre, et une somme de flottants dans un autre ordre donne un autre arrondi.

Erin Catto, auteur du moteur physique Box2D, décrit en 2024 comment la version 3 obtient un résultat identique sur x64 et ARM, avec MSVC, GCC et Clang : pas de fast-math, FMA désactivé (`-ffp-contract=off` sur GCC et Clang), ses propres fonctions trigonométriques, et un ordre de résultats qui ne dépend pas de la vitesse des threads. Un test en CI simule une scène et compare deux nombres à chaque modification : le nombre de pas avant que tout s'arrête et un hash des positions finales.

L'autre voie, historique, est la <span class="term" data-term="fixed-point-arithmetic">virgule fixe</span> : je stocke les positions en entiers (en millièmes de pixel, par exemple), et les calculs entiers sont identiques partout. C'est plus lent à écrire et limite la précision, mais ne dépend d'aucun compilateur.

**Quand.** Dès qu'un jeu en lockstep, en rollback ou avec des replays tourne sur plusieurs plateformes. **Risques.** Le déterminisme flottant se casse sans bruit à une mise à jour du compilateur : sans test automatique qui compare un hash sur chaque plateforme, je l'apprends par les joueurs.

:material-book-open-variant: Doc de référence : [Erin Catto, Determinism](https://box2d.org/posts/2024/08/determinism/) (août 2024) ; [Glenn Fiedler, Floating Point Determinism](https://gafferongames.com/post/floating_point_determinism/) (2010)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la simulation tourne à pas fixe, séparée de l'affichage |
    | N2 | les options de compilation qui cassent le déterminisme (fast-math, FMA) sont interdites dans la configuration du projet, et la simulation n'utilise que son propre générateur |
    | N3 | un test de CI compare un hash d'état sur chaque plateforme cible à chaque modification, comme le fait Box2D |
    | N4 | l'équipe suit les désynchronisations par plateforme et par version de compilateur, et adapte ses options ou passe en virgule fixe là où elles apparaissent |

    **Je mesure** : le nombre de plateformes cibles couvertes par la comparaison de hash en CI, et les désynchronisations remontées par plateforme.

## Le réseau

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a>

### Lockstep et rollback : le réseau des jeux

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Dans un jeu de stratégie avec 1 500 unités, envoyer la position de chaque unité vingt fois par seconde sature la connexion. Le <span class="term" data-term="lockstep">lockstep déterministe</span> n'envoie que les **commandes** des joueurs (« ces 12 unités vont là »). Chaque machine attend les commandes de tous pour le tour N, puis applique la même simulation : comme elle est déterministe, toutes les machines arrivent au même état.

```mermaid
sequenceDiagram
  participant A as Machine de ada
  participant B as Machine de grace
  A->>B: commandes du tour 42 : unités 1 à 12 vers (80, 40)
  B->>A: commandes du tour 42 : aucune
  Note over A,B: chacun simule le tour 42 avec les mêmes commandes
  A->>B: hash d'état du tour 42 : 88c752e4
  B->>A: hash d'état du tour 42 : 88c752e4
  Note over A,B: hash égaux, pas de désynchronisation
```

Le défaut du lockstep : tout le monde attend le joueur le plus lent. Les jeux de combat, où 50 ms se sentent, utilisent le <span class="term" data-term="rollback-netcode">rollback</span> : chaque machine avance tout de suite en **prédisant** que l'adversaire répète sa dernière entrée ; quand l'entrée réelle arrive et diffère, elle revient à l'état sauvegardé de cette image, réapplique la bonne entrée et recalcule jusqu'à maintenant, le tout en une seule image. Ça n'est possible que si la simulation est déterministe et sait sauvegarder et recharger son état très vite.

*GGPO : bibliothèque de rollback ouverte ; GGRS en est un portage en Rust (à vérifier)*
{ .tool-rel }

**Quand.** Lockstep pour beaucoup d'objets et peu de joueurs (stratégie) ; rollback pour peu d'objets et une latence critique (combat). **Pourquoi.** Très peu de bande passante, et un état identique partout sans serveur qui fait autorité. **Risques.** Une seule différence de calcul entre deux machines (un flottant, un ordre de parcours) et la partie diverge pour toujours : je compare un hash d'état tous les N tours pour détecter la désynchronisation au plus tôt et l'enregistrer avec le replay. Le lockstep ne cache rien au client, donc un tricheur peut lire tout l'état (le « maphack ») : c'est un choix de conception à assumer.

:material-book-open-variant: Doc de référence : [Paul Bettner et Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond) (2001) ; [Glenn Fiedler, Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/) (2014) ; [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode](https://words.infil.net/w02-netcode.html) (2019)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | le modèle réseau (lockstep, rollback ou serveur qui fait autorité) est choisi et écrit |
    | N2 | chaque machine envoie un hash d'état tous les N tours, et une désynchronisation est enregistrée avec le replay de la partie |
    | N3 | une désynchronisation détectée en ligne crée automatiquement un ticket avec le replay et le premier tour divergent |
    | N4 | l'équipe suit le taux de désynchronisation et la latence ressentie par version, et règle la fréquence des hash ou la fenêtre de rollback d'après ces mesures |

    **Je mesure** : le nombre de désynchronisations par million de parties en ligne, lu dans la télémétrie du jeu qui compare les hash.

## Mondes générés et replays

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a>

### Génération procédurale par graine

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La <span class="term" data-term="procedural-generation">génération procédurale</span> fabrique un contenu (carte, donjon, galaxie) par un algorithme plutôt qu'à la main. Avec une graine, le jeu n'a pas besoin de stocker le monde : il le recalcule. Deux joueurs qui partagent la graine 42 explorent la même île.

Le piège classique : je corrige un bug dans le générateur de rivières, et toutes les cartes générées avec les anciennes graines changent. Les sauvegardes des joueurs pointent vers des coffres qui n'existent plus.

``` { .python .ex-good title="Recommandé" }
# Bien : la version du générateur fait partie de la graine, un monde ancien reste identique
def generate_world(seed: int, generator_version: int) -> World:
    if generator_version == 1:
        return generate_v1(random.Random(seed))
    return generate_v2(random.Random(seed))

# Bien : un test golden par version, qui casse si quelqu'un modifie un générateur publié
def test_world_v1_seed_42_never_changes():
    assert generate_world(42, generator_version=1).state_hash() == "3f9a0c1e7b22"
```

**Risques.** Garder toutes les versions du générateur coûte en code : je ne garde que celles qui ont des sauvegardes de joueurs en circulation, et je migre les autres.

### Enregistrer les entrées, rejouer la partie

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Si la simulation est déterministe, un <span class="term" data-term="input-replay">replay</span> n'a besoin que de trois choses : la version du jeu, la graine, et les entrées de chaque tour. Voici une simulation minimale qui respecte toutes les règles précédentes : positions en entiers, générateur à graine propre à la simulation, pas fixe, et hash d'état à chaque tour.

``` { .python .ex-illus title="Illustration · game.py" }
# Exemple : une simulation minimale, déterministe et rejouable
import hashlib
import json
import random
from dataclasses import dataclass, field

SPEED = 3

@dataclass
class World:
    seed: int
    tick: int = 0
    x: int = 0
    gold: int = 0
    rng: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.rng = random.Random(self.seed)

    def step(self, inputs: frozenset[str]) -> None:
        if "right" in inputs:
            self.x += SPEED
        if "left" in inputs:
            self.x -= SPEED
        if "open_chest" in inputs:
            self.gold += self.rng.randint(1, 100)
        self.tick += 1

    def state_hash(self) -> str:
        state = {"tick": self.tick, "x": self.x, "gold": self.gold}
        data = json.dumps(state, sort_keys=True).encode()
        return hashlib.sha256(data).hexdigest()[:12]

# Exemple : joue une partie et renvoie le hash de chaque tour
def play(seed: int, inputs: list[frozenset[str]]) -> list[str]:
    world = World(seed)
    hashes = []
    for tick_inputs in inputs:
        world.step(tick_inputs)
        hashes.append(world.state_hash())
    return hashes

# Exemple : le premier tour où deux parties divergent, ou None
def first_desync(a: list[str], b: list[str]) -> int | None:
    return next((tick for tick, (ha, hb) in enumerate(zip(a, b)) if ha != hb), None)
```

Le replay enregistré quand le joueur signale un bug :

``` { .json .ex-illus title="Illustration · replays/boss_fight.json" }
{"game_version": "1.4.0", "seed": 1234,
 "inputs": [["right"], ["right"], [], ["open_chest"], ["left", "open_chest"]],
 "final_hash": "88c752e4f7d5"}
```

**Risques.** Un replay n'est valable que pour la version du jeu qui l'a produit : une correction d'équilibrage change la suite. J'enregistre la version, et je garde une poignée de replays de référence que je régénère volontairement, en revue, à chaque changement de logique.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un replay contient la version du jeu, la graine et les entrées, et se rejoue à la main |
    | N2 | chaque version de générateur publiée a un test golden, et les bugs signalés arrivent avec leur replay |
    | N3 | un changement qui modifie un monde déjà publié ou un replay de référence est bloqué en CI tant qu'une revue ne l'accepte pas |
    | N4 | l'équipe suit la part des bugs signalés avec un replay rejouable et la part des sauvegardes cassées par une mise à jour, et vise zéro sauvegarde cassée |

    **Je mesure** : la part des bugs signalés qui arrivent avec un replay rejouable, lue dans l'outil de tickets.

## Tester un jeu déterministe

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

### Replays de référence, propriétés et bots

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Avec cette base, trois sortes de tests deviennent possibles, et les trois tournent sans écran ni joueur :

1. **le replay de référence** (un <span class="term" data-term="golden-master">golden master</span>) : je rejoue une partie enregistrée et je compare le hash final. Un changement involontaire de la logique casse le test ;
2. **la propriété de déterminisme** : la même graine et les mêmes entrées donnent la même partie, pour des milliers de graines et de suites d'entrées générées par <span class="term" data-term="property-based-testing">test par propriétés</span> ;
3. **le bot d'endurance** : un bot joue au hasard (avec une graine affichée) pendant 100 000 tours et vérifie des invariants (l'or n'est jamais négatif, le personnage ne sort jamais de la carte). Un échec donne la graine, donc la partie exacte à rejouer.

*Hypothesis : complémentaire de pytest, Schemathesis*
{ .tool-rel }

``` { .python .ex-good title="Recommandé · test_game.py" }
# Bien : le replay enregistré redonne le même état final
import json
from pathlib import Path

from hypothesis import given, strategies as st

from game import first_desync, play

ACTIONS = st.sampled_from(["left", "right", "open_chest"])
INPUTS = st.lists(st.frozensets(ACTIONS), max_size=300)

def test_boss_fight_replay_matches_recorded_hash():
    replay = json.loads(Path("replays/boss_fight.json").read_text())
    inputs = [frozenset(tick) for tick in replay["inputs"]]
    assert play(replay["seed"], inputs)[-1] == replay["final_hash"]

# Bien : pour toute graine et toute suite d'entrées, deux parties ne divergent jamais
@given(seed=st.integers(0, 2**32 - 1), inputs=INPUTS)
def test_same_seed_same_inputs_same_game(seed, inputs):
    assert first_desync(play(seed, inputs), play(seed, inputs)) is None
```

Deux parties dans le **même** processus ne détectent pas une différence entre plateformes. Pour ça, la CI lance le même replay sur chaque plateforme cible et compare les hash, comme le fait Box2D :

``` { .text .ex-illus title="Illustration · matrice de CI" }
replay boss_fight.json, game 1.4.0

linux-x64-gcc      tour 5000 : 88c752e4f7d5
windows-x64-msvc   tour 5000 : 88c752e4f7d5
macos-arm64-clang  tour 5000 : 1b07d93a40ce   <- désynchronisation
premier tour divergent : 3112 (first_desync sur les hash des trois runs)
```

**Quand.** Dès qu'un jeu a du réseau en lockstep ou en rollback, des replays, ou plusieurs plateformes. **Pourquoi.** Une régression de déterminisme est trouvée par la CI le jour du commit, au tour près, au lieu d'être signalée par des joueurs des semaines plus tard. **Risques.** Un replay de référence qu'on régénère à chaque échec sans regarder pourquoi ne protège plus rien : la régénération passe en revue, avec la raison écrite dans le commit.

:material-book-open-variant: Doc de référence : [Hypothesis, Documentation](https://hypothesis.readthedocs.io/) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la simulation tourne à pas fixe, et un replay peut être rejoué à la main pour reproduire un bug |
    | N2 | des replays de référence et un test de propriété de déterminisme tournent à chaque MR |
    | N3 | la CI compare les hash d'état sur chaque plateforme cible et bloque la fusion au premier écart ; les replays de bugs signalés deviennent des tests |
    | N4 | l'équipe suit le nombre de désynchronisations remontées par les joueurs par version, et ajoute des scénarios de bots là où elles apparaissent |

    **Je mesure** : le nombre de désynchronisations par million de parties en ligne (lu dans la télémétrie du jeu, qui compare les hash), et la part des bugs signalés avec un replay rejouable.

## Mesurer le succès

Je sais qu'une pratique de cette page marche quand un chiffre a bougé, pas quand elle est en place. Je relève une référence avant (par exemple 3 désynchronisations signalées par semaine et 20 % des bugs signalés avec un replay, chiffres d'exemple), je mesure la même chose de la même façon après, sur une fenêtre assez longue pour lisser le bruit (un mois), et je garde une métrique garde-fou qui ne doit pas se dégrader : la latence ressentie par les joueurs ne doit pas monter parce que j'ai ajouté des vérifications de hash trop fréquentes.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| boucle à pas fixe et options de compilation maîtrisées | part des replays de référence qui redonnent le même hash sur toutes les plateformes | 100 % | sans objet : pas de contrat externe |
| lockstep ou rollback avec hash d'état | désynchronisations par million de parties en ligne | moins de 1 | sans objet pour le grand public ; un contrat de serveur d'e-sport peut fixer une disponibilité |
| générateur versionné | sauvegardes de joueurs cassées par une mise à jour | 0 | sans objet : pas de contrat externe |
| replays joints aux bugs | part des bugs signalés rejouables en interne | au moins 80 % | sans objet : pas de contrat externe |
| tests de déterminisme en CI | régressions de déterminisme trouvées par les joueurs plutôt que par la CI, par trimestre | 0 | sans objet : pas de contrat externe |

[À prendre avec précaution : valeurs d'exemple, à fixer selon le jeu et son historique]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **La physique au temps réel** : la simulation avance d'un `dt` variable. | Deux machines n'ont pas la même partie, le replay diverge. | Boucle à pas fixe ([Boucle à pas fixe](#boucle-a-pas-fixe)). |
| **Un générateur pour tout** : le butin et les confettis tirent dans la même suite. | Ajouter un effet visuel change le butin et casse les replays. | Un générateur par usage ([socle](determinisme.md#un-generateur-par-usage)). |
| **fast-math « pour la performance »** : j'active l'option dans le moteur. | Les arrondis changent selon le compilateur, la partie diverge entre PC et console. | Pas de fast-math, FMA désactivé, hash comparé par plateforme ([Flottants](#flottants-plateformes-et-virgule-fixe)). |
| **Pas de hash d'état** : je découvre la désynchronisation quand un joueur s'en plaint. | Impossible de savoir à quel tour la partie a divergé. | Hash échangé tous les N tours, enregistré avec le replay ([Lockstep et rollback](#lockstep-et-rollback-le-reseau-des-jeux)). |
| **Le générateur corrigé en place** : je corrige le générateur de rivières publié. | Les mondes des anciennes sauvegardes changent. | Version du générateur dans la graine, test golden par version ([Génération procédurale](#generation-procedurale-par-graine)). |
| **Le replay régénéré sans lire** : le replay de référence est rouge, je le régénère. | Le test accepte n'importe quel changement de logique. | Régénération en revue, avec la raison écrite ([Tester un jeu déterministe](#tester-un-jeu-deterministe)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Comment un jeu en réseau garde-t-il la même partie chez tous les joueurs ? » Pour répondre : simulation déterministe à pas fixe, seules les commandes circulent (lockstep) ou l'entrée est prédite puis corrigée (rollback), et un hash d'état compare les machines ([Lockstep et rollback](#lockstep-et-rollback-le-reseau-des-jeux), [Boucle à pas fixe](#boucle-a-pas-fixe)).
- « Lockstep ou rollback : comment choisis-tu ? » Pour répondre : beaucoup d'objets et une latence tolérable, lockstep ; peu d'objets et une latence critique comme dans un jeu de combat, rollback ; et je dis le coût de chacun ([Lockstep et rollback](#lockstep-et-rollback-le-reseau-des-jeux)).
- « Pourquoi la même partie diverge-t-elle entre PC et console ? » Pour répondre : fast-math, FMA, fonctions mathématiques de la bibliothèque C, ordre des threads ; je cite la démarche de Box2D et la virgule fixe ([Flottants](#flottants-plateformes-et-virgule-fixe)).
- « Comment testerais-tu le déterminisme d'un moteur de jeu ? » Pour répondre : replays de référence, propriété « même graine, même partie », bots d'endurance à graine affichée, et comparaison des hash sur chaque plateforme en CI ([Tester un jeu déterministe](#tester-un-jeu-deterministe)).

Ce qui fait une bonne réponse : séparer simulation et affichage, et dire ce que chaque technique ne couvre pas (deux parties dans le même processus ne voient pas un écart entre plateformes).

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [Software Engineer](../entretiens/software-engineer/questions.md), [QA Engineer](../entretiens/qa-engineer/questions.md).

## Quoi utiliser dans quelle situation

| Situation | J'utilise |
|---|---|
| ma physique ne donne pas le même saut à 30 et à 144 images par seconde | boucle à pas fixe, affichage interpolé |
| mon jeu de stratégie doit faire bouger 1 500 unités en ligne sans saturer la connexion | lockstep déterministe |
| mon jeu de combat en ligne doit répondre comme en local | rollback (GGPO ou équivalent) |
| ma partie diverge entre PC et console ARM | pas de fast-math, FMA désactivé, fonctions mathématiques maison, ou virgule fixe |
| les joueurs partagent la graine d'un monde et le monde doit rester le même après les mises à jour | génération procédurale avec version du générateur |
| un joueur signale un bug que l'équipe ne reproduit pas | replay : version, graine, entrées |
| je veux savoir avant les joueurs qu'une modification casse le déterminisme | replays de référence, test par propriétés, hash comparés par plateforme en CI |

## Sources

- [Glenn Fiedler, Fix Your Timestep! (2004)](https://gafferongames.com/post/fix_your_timestep/)
- [Glenn Fiedler, Floating Point Determinism (2010)](https://gafferongames.com/post/floating_point_determinism/)
- [Glenn Fiedler, Deterministic Lockstep (2014)](https://gafferongames.com/post/deterministic_lockstep/)
- [Paul Bettner et Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond (2001)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode (2019)](https://words.infil.net/w02-netcode.html)
- [GGPO (consultée en novembre 2026)](https://github.com/pond3r/ggpo)
- [Erin Catto, Determinism (août 2024)](https://box2d.org/posts/2024/08/determinism/)
- [Hypothesis, Documentation (consultée en novembre 2026)](https://hypothesis.readthedocs.io/)
- [Google SRE Book, Service Level Objectives (2016)](https://sre.google/sre-book/service-level-objectives/)
