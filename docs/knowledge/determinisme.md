# Déterminisme

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : QA, SDET, développeur back-end ou front-end, tech lead, architecte
    - **Usages** : je cherche pourquoi un test passe sur mon poste et échoue une fois sur dix en CI ; je veux rejouer exactement l'échec d'hier avec la même graine ; je teste une règle « promo valable jusqu'au 31 décembre 23 h 59 » sans attendre le 31 décembre ; je cherche quelle page traite le déterminisme propre à mon domaine, comme le jeu vidéo, l'embarqué, les données ou la finance ; je prépare une question d'entretien sur les tests instables

!!! abstract "Les échelles"
    Les pastilles de couleur sous les titres disent à quelle échelle une notion s'applique :

    - <span class="pill pill-scope pill-scope-code">Code</span> les classes, fonctions et modules d'un programme ;
    - <span class="pill pill-scope pill-scope-app">Application</span> un service ou une application et son découpage interne ;
    - <span class="pill pill-scope pill-scope-system">Système</span> plusieurs services qui communiquent par le réseau ;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> les serveurs, le réseau, les zones et les clusters, physiques ou virtuels ;
    - <span class="pill pill-scope pill-scope-enterprise">Entreprise</span> le système d'information entier et son organisation.

    Détail et mots ambigus : [carte des échelles](architecture.md#carte-des-echelles).

Un test qui échoue une fois sur dix, un calcul qui ne redonne pas le même chiffre le lendemain, un replay qui part en vrille au bout de trois minutes : c'est le même problème. Quelque chose varie d'une exécution à l'autre sans que je l'aie décidé. Cette page est le socle commun : les sources de cette variation (le hasard, l'horloge, l'ordre, le réseau, l'environnement), comment les maîtriser dans le code et dans une suite de tests, puis une carte des domaines où le déterminisme devient une discipline à part entière, chacun traité dans sa propre page ([Le déterminisme par domaine](#le-determinisme-par-domaine)).

La stratégie générale face à un test instable (quarantaine, mesure, relances) est dans [Tests instables et parallélisation](qualite.md#tests-instables-et-parallelisation) ; ici, je cherche à supprimer la cause. La température des modèles et la règle « déterministe partout où c'est possible » sont dans [Le déterminisme : où le mettre](ia-capacites.md#le-determinisme-ou-le-mettre).

Dans les exemples, `ada` et `grace` sont des utilisateurs fictifs, et les chiffres sont des exemples.

:material-swap-horizontal: Les outils cités dans cette page : lesquels se remplacent, lesquels se combinent ? Voir [Complémentaires ou concurrents](outils.md#complementaires-ou-concurrents).
{ .doc-ref }

## Vocabulaire

### Déterministe, reproductible, instable

- **<span class="term" data-term="determinism">Déterministe</span>** : avec les mêmes entrées, le programme donne toujours la même sortie et passe par les mêmes états. Une fonction `add(2, 3)` est déterministe ; une fonction qui lit l'heure ou tire un nombre au hasard ne l'est pas, sauf si l'heure et le hasard font partie de ses entrées.
- **Reproductible** : je peux refaire une exécution précise et retrouver le même résultat, parce que j'ai noté tout ce qui variait (la graine, l'heure, les entrées du joueur). Un programme peut utiliser du hasard et rester reproductible.
- **<span class="term" data-term="flaky-test">Test instable</span> (flaky)** : un test qui passe ou échoue sur le même code sans changement. C'est le symptôme visible d'un déterminisme manquant.

``` { .text .ex-illus title="Illustration" }
même code, même commande, 10 lancements de la CI

déterministe       : vert vert vert vert vert vert vert vert vert vert
instable (flaky)   : vert vert rouge vert vert vert vert rouge vert vert
reproductible      : rouge au lancement 3, relancé avec TEST_SEED=91827 : rouge, à chaque fois
```

:material-book-open-variant: Doc de référence : [Martin Fowler, Eradicating Non-Determinism in Tests](https://martinfowler.com/articles/nonDeterminism.html) (2011)
{ .doc-ref }

### Graine, générateur pseudo-aléatoire, horloge injectée

- **<span class="term" data-term="prng">Générateur pseudo-aléatoire</span> (PRNG)** : un algorithme qui produit une suite de nombres qui ont l'air aléatoires, mais qui est entièrement calculée à partir d'un nombre de départ. Python `random`, NumPy `default_rng` et le `Math.random` des navigateurs en sont.
- **<span class="term" data-term="random-seed">Graine</span> (seed)** : le nombre de départ du générateur. Même graine, même suite de nombres, sur la même version du générateur.
- **<span class="term" data-term="injected-clock">Horloge injectée</span>** : au lieu de lire l'heure du système dans le code métier, je reçois l'heure (ou un objet qui la donne) en paramètre. En test, je passe une heure fixe.

``` { .python .ex-ref title="Référence · Python, module random" }
# Exemple : même graine, même suite
import random

a = random.Random(42)
b = random.Random(42)
print([a.randint(1, 6) for _ in range(5)])  # [6, 1, 1, 6, 3]
print([b.randint(1, 6) for _ in range(5)])  # [6, 1, 1, 6, 3]
```

!!! noob "As noob"
    Une graine, c'est le numéro d'une grille de mots croisés dans un recueil : avec le même numéro, tout le monde a exactement la même grille, même si elle a l'air tirée au hasard. Limite : si l'éditeur change de recueil (une nouvelle version du générateur), le même numéro donne une autre grille. La phrase à retenir : **pseudo-aléatoire veut dire calculé, donc rejouable si je garde la graine.**

:material-book-open-variant: Doc de référence : [Python, random, Generate pseudo-random numbers](https://docs.python.org/3/library/random.html) (consultée en novembre 2026)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)** : l'indicateur que je mesure vraiment, en part de bons événements. Exemple : la part des pipelines de CI qui échouent sur un test qui repasse au vert sans changement de code, sur 30 jours.

**SLO (Service Level Objective)** : un objectif chiffré interne sur un <span class="term" data-term="sli">SLI</span>, sur une fenêtre de temps, par exemple « moins de 1 % de pipelines rouges à cause d'un test instable sur 30 jours ».

**SLA (Service Level Agreement)** : la promesse écrite dans le contrat d'un client, avec une pénalité si elle n'est pas tenue. Sur cette page, presque aucune pratique n'a de client externe : le <span class="term" data-term="sla">SLA</span> est le plus souvent sans objet, et le <span class="term" data-term="slo">SLO</span> interne suffit.

:material-book-open-variant: Doc de référence : [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## D'où vient le non-déterminisme

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

Avant de corriger, je nomme la source. Un `sleep(2)` ajouté au hasard cache un problème d'ordre, il ne le règle pas.

### La carte des sources

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

| Source | Symptôme typique | Ce que je fais |
|---|---|---|
| **hasard** : `random`, `uuid4`, `Math.random` | le test du tirage au sort échoue une fois sur six | graine explicite et générateur passé en paramètre ([Maîtriser le hasard](#maitriser-le-hasard)) |
| **heure** : `datetime.now()`, `Date.now()` | le test de la promo casse le 1er janvier, ou entre 23 h et minuit en CI | horloge injectée, horloge figée en test ([Maîtriser le temps](#maitriser-le-temps)) |
| **fuseau horaire et locale** | « 01/02/2026 » lu comme le 1er février sur mon poste et le 2 janvier sur le runner américain | `TZ=UTC`, locale fixée, dates en ISO 8601 |
| **ordre** : tests, `set`, `dict` construit en parallèle, `SELECT` sans `ORDER BY` | le test passe seul et échoue dans la suite ; la liste sort dans un autre ordre en production | ordre aléatoire volontaire pour débusquer les dépendances, tri explicite ([Maîtriser l'ordre](#maitriser-lordre-et-la-concurrence)) |
| **concurrence** : threads, requêtes en parallèle, rendu du navigateur | le clic part avant que le bouton soit actif ; deux commandes prennent la dernière place | attendre un état, jamais une durée ; simulation déterministe |
| **réseau et services externes** | l'API météo de test répond en 8 s certains jours | faux service, réponses enregistrées ([Isoler le monde extérieur](#isoler-le-monde-exterieur)) |
| **environnement** : versions de dépendances, image de base, variables | vert en local, rouge en CI après une mise à jour d'une dépendance transitive | lockfile, image épinglée par digest, build reproductible |
| **calcul flottant** entre machines | le replay d'un jeu diverge sur ARM et pas sur x64 ; un entraînement sur GPU ne redonne pas la même perte | options de compilation, virgule fixe, ordre de sommation fixé ([jeu vidéo](determinisme-ia.md#flottants-plateformes-et-virgule-fixe), [calcul parallèle](donnees-decision.md#calcul-parallele-et-sommes-de-flottants)) |
| **modèle d'IA** | la skill produit un résumé différent à chaque fois | propriétés vérifiées, réponses enregistrées, taux de réussite ([Tester une skill](ia-capacites.md#tester-une-skill)) |

### Pousser le non-déterminisme aux bords

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le principe qui règle la plupart des cas : le cœur du code (les règles métier, une simulation) ne lit **rien** de lui-même dans le monde extérieur. Il reçoit l'heure, la graine, les entrées et les réponses réseau en paramètres. Seule une fine couche au bord, appelée une fois, va chercher ces valeurs. Le cœur devient une <span class="term" data-term="pure-function">fonction pure</span> ou presque, testable sans rien figer.

```mermaid
flowchart LR
  subgraph bord["Bord : lit le monde, peu de logique"]
    H["horloge système"]
    R["graine tirée ou lue"]
    N["réseau, base"]
    I["entrées du joueur"]
  end
  subgraph coeur["Cœur : déterministe"]
    C["règles métier<br/>simulation"]
  end
  H --> C
  R --> C
  N --> C
  I --> C
  C --> S["sortie, nouvel état"]
```

**Quand.** Dès qu'une règle dépend de l'heure, du hasard ou d'un service. **Pourquoi.** Les tests du cœur deviennent rapides et stables sans <span class="term" data-term="mock">mock</span> global, et un bug se rejoue en redonnant les mêmes paramètres. **Comment.** J'ajoute un paramètre `now` ou `rng` à la fonction, avec une valeur par défaut fournie au bord seulement.

**Risques.** Sur un code legacy, ajouter ces paramètres touche beaucoup de signatures : je commence par une <span class="term" data-term="seam">couture</span> (un paramètre optionnel) sur la fonction que je dois modifier, pas par tout le code. Le bord reste non testé par cette méthode : je le couvre par quelques tests d'intégration.

:material-book-open-variant: Doc de référence : [Gary Bernhardt, Boundaries](https://www.destroyallsoftware.com/talks/boundaries) (2012, « functional core, imperative shell »)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | quand un test est instable, quelqu'un cherche la source à la main et la note dans le ticket |
    | N2 | chaque test instable est classé par source (hasard, heure, ordre, réseau, environnement) dans un tableau partagé |
    | N3 | un lint ou une revue bloque `datetime.now()`, `random.random()` et les `sleep` fixes dans le code métier et les tests |
    | N4 | l'équipe choisit où investir (horloge injectée, faux services) d'après la répartition mesurée des sources d'instabilité |

    **Je mesure** : la part des tests instables dont la source est identifiée et classée (lue dans les tickets de quarantaine), et le nombre d'appels directs à l'horloge ou au hasard dans le code métier (lu par un lint).

## Maîtriser le hasard

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a>

### Une graine explicite, un générateur passé en paramètre

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Mon jeu donne un objet au hasard quand le joueur ouvre un coffre. Si la fonction utilise le générateur global, je ne peux ni tester un tirage précis, ni rejouer la partie d'un joueur : n'importe quel autre code qui tire un nombre décale la suite.

À éviter : le tirage passe par l'état global du module `random`, partagé par tout le programme.

``` { .python .ex-bad title="À éviter" }
# À éviter : générateur global, la suite dépend de tout ce qui a tiré avant
import random

def open_chest() -> str:
    return random.choice(["épée", "bouclier", "potion"])
```

``` { .python .ex-good title="Recommandé" }
# Bien : le générateur est un paramètre, l'appelant choisit et garde la graine
import random

def open_chest(rng: random.Random) -> str:
    return rng.choice(["épée", "bouclier", "potion"])

# Bien : en test, même graine, même objet
def test_open_chest_is_reproducible():
    assert open_chest(random.Random(7)) == open_chest(random.Random(7))
```

En JavaScript, `Math.random()` n'accepte pas de graine : j'utilise une petite bibliothèque de générateur à graine (comme `seedrandom` ou un PRNG maison de type mulberry32) et je la passe en paramètre de la même façon. En NumPy, `np.random.default_rng(seed)` renvoie un générateur indépendant, à préférer à `np.random.seed()` qui touche l'état global.

**Quand.** Toute logique qui tire au hasard et dont le résultat compte : jeu, échantillonnage, génération de données de test, répartition A/B. **Pourquoi.** Un test peut viser un tirage précis, et un bug se rejoue. **Risques.** Une même graine ne donne pas la même suite si l'algorithme du générateur change entre deux versions de la bibliothèque : je fige la version (lockfile) et je stocke la version avec la graine quand je dois rejouer sur le long terme. Pour la sécurité (jetons, mots de passe), jamais de PRNG à graine : `secrets` en Python, `crypto.getRandomValues` en JavaScript.

:material-book-open-variant: Doc de référence : [NumPy, Random Generator](https://numpy.org/doc/stable/reference/random/generator.html) (consultée en novembre 2026)
{ .doc-ref }

### Journaliser la graine pour rejouer un échec

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Une graine fixe pour toujours ne teste qu'un seul tirage. Une graine différente à chaque lancement explore plus de cas, à condition de **l'afficher** : sans elle, l'échec du lancement 3 est perdu.

``` { .python .ex-good title="Recommandé" }
# Bien : graine lue dans l'environnement pour rejouer, sinon tirée et affichée
import os
import random
import secrets

seed = int(os.environ.get("TEST_SEED", secrets.randbits(32)))
print(f"TEST_SEED={seed}")
rng = random.Random(seed)
```

*pytest-randomly : complémentaire de Hypothesis, pytest*
{ .tool-rel }

Avec pytest, le plugin pytest-randomly fait ce travail pour moi : il mélange l'ordre des tests, remet `random.seed()` à une valeur connue avant chaque test (ainsi que Faker et NumPy s'ils sont installés) et affiche la graine au début du lancement.

``` { .text .ex-ref title="Référence · pytest-randomly" }
$ pytest
Using --randomly-seed=1553614239
...
$ pytest --randomly-seed=1553614239   # rejoue le même ordre et les mêmes tirages
$ pytest --randomly-seed=last         # rejoue le dernier lancement
$ pytest -p no:randomly               # désactive le plugin pour comparer
```

**Risques.** Une graine affichée dans des journaux de CI supprimés après 7 jours ne sert à rien pour un bug signalé trois semaines plus tard : je la recopie dans le ticket du test instable.

:material-book-open-variant: Doc de référence : [pytest-randomly](https://github.com/pytest-dev/pytest-randomly) (consultée en novembre 2026)
{ .doc-ref }

### Un générateur par usage

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Mon jeu tire au sort le butin d'un boss et, pour l'effet visuel, la direction de quelques confettis. Les deux utilisent le même générateur. Un graphiste ajoute dix confettis à l'animation de victoire : chaque confetti consomme un nombre de la suite, donc le butin tiré juste après change. Les replays enregistrés avant la mise à jour ne donnent plus le même objet, et en réseau, un joueur qui a désactivé les effets visuels se désynchronise des autres.

``` { .python .ex-bad title="À éviter" }
# À éviter : un seul générateur pour la logique du jeu et pour les effets visuels
class Game:
    def __init__(self, seed: int):
        self.rng = random.Random(seed)

    def on_boss_defeated(self):
        spawn_confetti(count=10, rng=self.rng)
        return roll_loot(self.rng)
```

``` { .python .ex-good title="Recommandé" }
# Bien : un générateur par usage, les effets visuels ne touchent jamais la logique
class Game:
    def __init__(self, seed: int):
        self.loot_rng = random.Random(seed)
        self.fx_rng = random.Random()

    def on_boss_defeated(self):
        spawn_confetti(count=10, rng=self.fx_rng)
        return roll_loot(self.loot_rng)
```

Le même principe vaut hors jeu vidéo : dans un générateur de données de test, un générateur pour les identifiants et un autre pour les montants évite qu'ajouter un champ décale toutes les valeurs des tests existants.

**Risques.** Trop de générateurs indépendants mal initialisés (deux usages avec la même graine) donnent des suites identiques, donc corrélées : je dérive chaque graine de la graine principale (`seed * 31 + 1`, ou `numpy.random.SeedSequence.spawn`).

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les tests qui utilisent le hasard fixent une graine en dur |
    | N2 | le générateur est passé en paramètre dans le code métier, et la graine de chaque lancement de CI est affichée |
    | N3 | un plugin (pytest-randomly) mélange l'ordre et réinitialise les graines à chaque test sans action humaine |
    | N4 | les graines des échecs sont collectées et rejouées automatiquement pour classer un échec en vrai bug ou en test instable |

    **Je mesure** : la part des échecs de CI liés au hasard qui ont été rejoués avec leur graine (lue dans les tickets), et le nombre d'appels au générateur global dans le code métier.

## Maîtriser le temps

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

### Horloge injectée

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La boutique affiche « Promo en cours » jusqu'au 31 décembre à 23 h 59. Si la règle lit l'heure elle-même, son test passe aujourd'hui et casse tout seul le 1er janvier, sans que personne ait touché au code.

``` { .python .ex-bad title="À éviter" }
# À éviter : la règle lit l'heure du système, le test dépend du jour où il tourne
from datetime import datetime, timezone

def is_promo_active(ends_at: datetime) -> bool:
    return datetime.now(timezone.utc) < ends_at
```

``` { .python .ex-good title="Recommandé" }
# Bien : l'heure arrive en paramètre, la règle se teste à la minute près
from datetime import datetime, timezone

def is_promo_active(ends_at: datetime, now: datetime) -> bool:
    return now < ends_at

# Bien : les deux côtés de la limite, sans attendre le 31 décembre
END = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)

def test_promo_ends_at_the_exact_minute():
    assert is_promo_active(END, now=datetime(2026, 12, 31, 23, 58, tzinfo=timezone.utc))
    assert not is_promo_active(END, now=END)
```

En Java, `java.time.Clock` existe pour ça : le service reçoit un `Clock`, la production passe `Clock.systemUTC()`, le test `Clock.fixed(...)`. En TypeScript, je passe une fonction `now: () => Date`.

**Quand.** Toute règle qui compare une date : expiration, délai, planification, facturation au mois. **Pourquoi.** Les valeurs limites (la minute d'avant, la minute d'après, le passage à l'heure d'été) deviennent testables en une ligne. **Risques.** Je stocke et compare en <span class="term" data-term="utc">UTC</span> ; une horloge injectée en heure locale garde les bugs de changement d'heure.

:material-book-open-variant: Doc de référence : [Java, java.time.Clock](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/Clock.html) (Java 21, 2023)
{ .doc-ref }

### Figer l'horloge dans un test

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Quand je ne peux pas modifier la signature (code legacy, bibliothèque), je fige l'horloge de l'extérieur.

*time-machine : concurrent de freezegun*
{ .tool-rel }

``` { .python .ex-ref title="Référence · time-machine" }
# Exemple : banner() appelle datetime.now() lui-même, le test fige l'horloge
import time_machine
from datetime import datetime, timezone

@time_machine.travel(datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc), tick=False)
def test_banner_after_the_end():
    assert banner(END) == "Promo terminée"
```

*Playwright : concurrent de Cypress, Selenium ; complémentaire de Checkly*
{ .tool-rel }

Dans le navigateur, Playwright remplace `Date`, `setTimeout` et `setInterval` de la page par une horloge contrôlée depuis le test (API `page.clock`, disponible depuis Playwright 1.45, 2024). Je n'attends plus deux minutes réelles pour voir la session expirer.

``` { .typescript .ex-ref title="Référence · Playwright, page.clock" }
// Exemple : l'horloge de la page est posée avant le chargement, puis avancée de deux minutes
test('la promo disparaît à minuit', async ({ page }) => {
  await page.clock.install({ time: new Date('2026-12-31T23:58:00Z') });
  await page.goto('/promo');
  await expect(page.getByText('Promo en cours')).toBeVisible();
  await page.clock.fastForward('02:00');
  await expect(page.getByText('Promo terminée')).toBeVisible();
});
```

En Jest et Vitest, `jest.useFakeTimers()` et `vi.useFakeTimers()` font la même chose pour du code exécuté dans Node.

**Risques.** Une horloge figée avec `tick=False` arrête aussi les mesures de durée : un code qui attend « 5 secondes écoulées » boucle pour toujours. Je fige le moins de temps possible, et je préfère l'horloge injectée quand j'ai la main sur le code.

:material-book-open-variant: Doc de référence : [Playwright, Clock](https://playwright.dev/docs/clock) (consultée en novembre 2026) ; [time-machine](https://github.com/adamchainz/time-machine) (consultée en novembre 2026)
{ .doc-ref }

### Fuseau horaire, locale et environnement

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le runner de CI tourne en UTC avec une locale anglaise, mon poste en heure de Paris avec une locale française. Un test qui formate « 1 234,50 € » ou qui calcule « demain » donne deux résultats. Je fixe ces valeurs au même endroit pour tous :

``` { .typescript .ex-ref title="Référence · playwright.config.ts" }
// Exemple : ce que le navigateur ne doit pas choisir tout seul
export default defineConfig({
  use: {
    timezoneId: 'Europe/Paris',
    locale: 'fr-FR',
    colorScheme: 'light',
    viewport: { width: 1280, height: 720 },
    contextOptions: { reducedMotion: 'reduce' },
  },
});
```

Côté Python, je lance la CI avec `TZ=UTC` et `LC_ALL=C.UTF-8`, et les tests qui dépendent d'un fuseau le disent dans leur nom et le fixent eux-mêmes.

**Risques.** Tout fixer sur un seul fuseau cache les bugs des autres : je garde un test ciblé par fuseau à risque (une date de fin de promo vue depuis Tokyo et depuis Los Angeles), plutôt que de lancer toute la suite dans chaque fuseau.

:material-book-open-variant: Doc de référence : [Playwright, Emulation](https://playwright.dev/docs/emulation) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les tests de dates sont corrigés à la main quand ils cassent au changement d'année |
    | N2 | le code métier reçoit l'heure en paramètre, et fuseau et locale sont fixés dans la configuration des tests |
    | N3 | un lint refuse `datetime.now()` et `Date.now()` hors de la couche de bord |
    | N4 | l'équipe suit le nombre d'échecs liés aux dates autour des passages à l'heure d'été et du changement d'année, et vise zéro |

    **Je mesure** : le nombre de tests rouges les 1er janvier et les jours de changement d'heure (lu dans l'historique de CI), et le nombre d'appels directs à l'horloge dans le code métier.

## Maîtriser l'ordre et la concurrence

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a>

### Ordre des tests et des collections

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

`test_delete_user` passe seul et échoue dans la suite complète, parce que `test_create_user`, lancé avant, laisse un utilisateur en base. C'est une <span class="term" data-term="test-order-dependency">dépendance d'ordre</span> : le test ne prépare pas lui-même tout ce dont il a besoin. Mélanger l'ordre exprès (pytest-randomly le fait par défaut) révèle ces dépendances tôt, et la graine permet de rejouer l'ordre fautif.

Le même problème existe dans le code :

``` { .python .ex-bad title="À éviter" }
# À éviter : l'ordre d'un set de chaînes change d'un lancement de Python à l'autre
tags = {"promo", "soldes", "noel"}
assert ", ".join(tags) == "promo, soldes, noel"
```

Ce test passe ou échoue selon le lancement, parce que Python mélange le hachage des chaînes à chaque démarrage (variable `PYTHONHASHSEED`, aléatoire par défaut depuis Python 3.3) : l'ordre de parcours d'un `set` change.

``` { .python .ex-good title="Recommandé" }
# Bien : l'ordre est décidé par le code, pas par la structure de données
tags = {"promo", "soldes", "noel"}
assert ", ".join(sorted(tags)) == "noel, promo, soldes"
```

En SQL, un `SELECT` sans `ORDER BY` n'a pas d'ordre garanti : la même requête peut sortir dans un autre ordre après un `VACUUM`, un changement de plan ou en lecture parallèle. Je trie toujours sur une clé unique (`ORDER BY created_at, id`), sinon deux lignes à la même date sortent dans un ordre quelconque.

**Risques.** Fixer `PYTHONHASHSEED=0` pour faire passer le test cache le bug au lieu de le corriger : le code de production, lui, tourne avec un hachage aléatoire.

:material-book-open-variant: Doc de référence : [Python, PYTHONHASHSEED](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONHASHSEED) (consultée en novembre 2026)
{ .doc-ref }

### Attendre un état, pas une durée

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Je clique sur « Payer », puis j'attends 2 secondes avant de vérifier la confirmation. Sur mon poste, la réponse arrive en 300 ms ; sur le runner chargé, en 2,4 s, et le test échoue. Une attente fixe est un pari sur la vitesse de la machine.

``` { .typescript .ex-bad title="À éviter" }
// À éviter : une durée fixe, trop longue sur mon poste, trop courte sur un runner chargé
await page.getByRole('button', { name: 'Payer' }).click();
await page.waitForTimeout(2000);
expect(await page.getByTestId('status').textContent()).toBe('Payée');
```

``` { .typescript .ex-good title="Recommandé" }
// Bien : l'assertion réessaie jusqu'à ce que l'état attendu arrive, avec un plafond
await page.getByRole('button', { name: 'Payer' }).click();
await expect(page.getByTestId('status')).toHaveText('Payée', { timeout: 10_000 });
```

Côté API ou traitement asynchrone, `expect.poll` (Playwright) ou une boucle de sondage avec un plafond font la même chose. Le détail de l'<span class="term" data-term="auto-wait">attente automatique</span> et des traitements asynchrones est dans [Qualité et tests](qualite.md#tests-instables-et-parallelisation).

**Risques.** Un plafond trop large (60 s) transforme un vrai bug de lenteur en test lent mais vert : je règle le plafond sur ce que l'utilisateur accepterait.

:material-book-open-variant: Doc de référence : [Playwright, Auto-waiting](https://playwright.dev/docs/actionability) (consultée en novembre 2026)
{ .doc-ref }

Quand le problème de concurrence touche plusieurs serveurs (réplication, consensus), la réponse est la simulation déterministe de tout le système : voir [Simulation déterministe des systèmes distribués](architecture.md#simulation-deterministe-des-systemes-distribues).

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les `sleep` fixes sont retirés quand quelqu'un tombe dessus |
    | N2 | l'ordre des tests est mélangé à chaque lancement, toute requête de liste a un `ORDER BY`, aucun `waitForTimeout` dans les tests |
    | N3 | un lint bloque les attentes fixes ; pour un système critique, une simulation déterministe tourne chaque nuit sur des milliers de graines |
    | N4 | l'équipe suit le nombre de bugs de concurrence trouvés en simulation contre ceux trouvés en production, et étend les pannes simulées en conséquence |

    **Je mesure** : le nombre de `sleep` et `waitForTimeout` dans les tests (lu par un grep en CI), et la part des tests instables dus à l'ordre ou à la concurrence.

## Isoler le monde extérieur

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a>

### Réseau : faux services et cassettes

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Mon service appelle une API météo de test qui répond en 200 ms d'habitude et en 8 s certains jours, ou renvoie une température différente à chaque appel. Deux façons de la sortir du test :

- un **<span class="term" data-term="fake-object">faux service</span>** écrit à la main (WireMock, `page.route` dans Playwright) : je déclare la réponse dans le test ;
- une **<span class="term" data-term="http-cassette">cassette</span>** : le premier lancement appelle la vraie API et enregistre requêtes et réponses dans un fichier ; les lancements suivants rejouent le fichier sans réseau.

*VCR.py : concurrent en partie de WireMock ; complémentaire de pytest-recording*
{ .tool-rel }

``` { .python .ex-ref title="Référence · pytest-recording (VCR.py)" }
# Exemple : enregistré une fois dans cassettes/test_forecast.yaml, rejoué ensuite sans réseau
import pytest

@pytest.mark.vcr
def test_forecast_for_paris():
    assert get_forecast("Paris").city == "Paris"
```

``` { .typescript .ex-ref title="Référence · Playwright, page.route" }
// Exemple : la page reçoit toujours la même météo, quel que soit le jour du test
await page.route('**/api/forecast*', route =>
  route.fulfill({ json: { city: 'Paris', temperature: 12 } }));
```

**Quand.** Faux service quand je veux tester les cas d'erreur (500, lenteur) ; cassette quand la réponse réelle est longue et que je veux la garder fidèle. **Risques.** Une cassette vieillit : l'API change, la cassette continue de répondre l'ancien format, et le test reste vert. Je la régénère à date fixe et je garde un test de contrat ou un test réel de nuit. Une cassette peut aussi enregistrer un jeton d'accès : je filtre les en-têtes `Authorization` avant de la committer.

:material-book-open-variant: Doc de référence : [VCR.py](https://vcrpy.readthedocs.io/) (consultée en novembre 2026) ; [Playwright, Mock APIs](https://playwright.dev/docs/mock) (consultée en novembre 2026)
{ .doc-ref }

### Dépendances épinglées

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Lundi, la CI est verte ; mardi, sans aucun commit, elle est rouge : une dépendance transitive a publié une version mineure qui change un comportement. Les mêmes sources doivent donner le même résultat :

- un <span class="term" data-term="lockfile">lockfile</span> committé (`uv.lock`, `package-lock.json`) et une installation qui le respecte (`npm ci`, `uv sync --locked`) ;
- une image de base épinglée par digest (`python:3.12-slim@sha256:...`), pas par une étiquette qui bouge ;
- un build reproductible, qui donne un artefact identique au bit près à partir des mêmes sources : voir [Builds reproductibles](gestionnaires-paquets.md#builds-reproductibles).

Le détail des lockfiles est dans [Manifeste et lockfile](gestionnaires-paquets.md#manifeste-et-lockfile).

**Risques.** Tout épingler fige aussi les failles de sécurité : je combine l'épinglage avec un robot de mise à jour (Renovate, Dependabot) qui propose les nouvelles versions en MR, testées par la même CI.

:material-book-open-variant: Doc de référence : [npm, npm ci](https://docs.npmjs.com/cli/commands/npm-ci) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les tests appellent les vrais services de test, et l'équipe relance quand ils sont lents |
    | N2 | les services externes sont remplacés par des faux ou des cassettes dans les tests de la MR, et le lockfile est committé |
    | N3 | la CI refuse une installation qui ne respecte pas le lockfile, et un test réel de nuit détecte les cassettes périmées |
    | N4 | l'équipe suit les échecs de CI sans changement de code et remonte chacun à une dépendance ou un service non maîtrisé |

    **Je mesure** : la part des échecs de CI dus à un service externe ou à une dépendance non épinglée, sur 30 jours.

## Rendre une suite de tests déterministe

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

### La liste de ce que je fixe

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="deterministic-test">test déterministe</span> ne laisse rien choisir à la machine. La liste que je passe en revue sur une suite nouvelle ou instable :

| Ce qui varie | Où je le fixe | Exemple |
|---|---|---|
| ordre des tests | plugin qui mélange avec une graine affichée | pytest-randomly, `--randomly-seed=last` pour rejouer |
| hasard du code | générateur passé en paramètre, graine par test | `random.Random(seed)`, `faker_seed` |
| heure | horloge injectée ou figée | `now=` en paramètre, time-machine, `page.clock` |
| fuseau, locale, taille d'écran | configuration commune des tests | `TZ=UTC`, `timezoneId`, `locale`, `viewport` |
| animations et polices | configuration du navigateur et des captures | `reducedMotion: 'reduce'`, `animations: 'disabled'` |
| données | chaque test crée ses données avec un suffixe unique | voir [Données de test](conception-tests.md#donnees-de-test-builder-object-mother-isolation) |
| services externes | faux service ou cassette | WireMock, `page.route`, pytest-recording |
| versions | lockfile, image épinglée par digest | `npm ci`, `uv sync --locked` |

### Snapshots et golden master sans faux rouges

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="snapshot-test">test par snapshot</span> compare une sortie entière (un JSON, une capture d'écran) à une version enregistrée. Il n'a de valeur que si la sortie est déterministe : un identifiant généré ou une date de création différente à chaque lancement le rend rouge à chaque fois, et l'équipe finit par régénérer le snapshot sans le lire.

``` { .python .ex-bad title="À éviter" }
# À éviter : l'identifiant et la date changent à chaque lancement, le snapshot est toujours rouge
def test_create_order_response(client, snapshot):
    assert client.post("/orders", json={"sku": "A1"}).json() == snapshot
```

``` { .python .ex-good title="Recommandé" }
# Bien : les champs qui varient sont remplacés par des marqueurs stables avant la comparaison
VOLATILE = {"id": "<uuid>", "created_at": "<datetime>"}

def stable(payload: dict) -> dict:
    return {key: VOLATILE.get(key, value) for key, value in payload.items()}

def test_create_order_response(client, snapshot):
    assert stable(client.post("/orders", json={"sku": "A1"}).json()) == snapshot
```

Pour une capture d'écran, Playwright masque les zones qui bougent et coupe les animations :

``` { .typescript .ex-ref title="Référence · Playwright, toHaveScreenshot" }
// Exemple : l'horloge affichée est masquée, les animations sont arrêtées avant la capture
await expect(page).toHaveScreenshot('tableau-de-bord.png', {
  animations: 'disabled',
  mask: [page.getByTestId('live-clock')],
});
```

**Risques.** Masquer trop de champs vide le test de son sens : je masque la valeur, pas la présence du champ, et je teste le format du champ masqué ailleurs (« `id` est un UUID »). Les captures d'écran dépendent aussi du rendu des polices du système : je les génère et les compare dans la même image Docker.

:material-book-open-variant: Doc de référence : [Playwright, Visual comparisons](https://playwright.dev/docs/test-snapshots) (consultée en novembre 2026)
{ .doc-ref }

### Aléatoire voulu : propriétés et fuzzing reproductibles

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le test par propriétés et le fuzzing utilisent le hasard **exprès**, pour trouver des cas que je n'aurais pas écrits. Ils restent reproductibles :

- Hypothesis garde les exemples qui ont échoué dans une base locale (`.hypothesis/`) et les rejoue en premier au lancement suivant ;
- en CI, le réglage `derandomize=True` rend la génération déterministe (même suite d'exemples à chaque lancement), et `--hypothesis-seed` rejoue une graine précise ;
- un fuzzer ou un bot qui joue au hasard affiche sa graine au départ, comme pytest-randomly.

**Quand.** Graine variable en local et la nuit, pour explorer ; génération déterministe sur les MR, pour qu'un rouge vienne du code et non d'un nouveau tirage. **Risques.** Une génération déterministe sur les MR n'explore plus rien de neuf : la nuit doit continuer de tirer de nouvelles graines, sinon le test par propriétés devient une liste fixe d'exemples.

:material-book-open-variant: Doc de référence : [Hypothesis, API Reference (settings, derandomize)](https://hypothesis.readthedocs.io/en/latest/reference/api.html) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un test instable est corrigé au cas par cas, en cherchant ce qui varie |
    | N2 | la liste de ce que je fixe est appliquée dans la configuration commune des tests, et les snapshots masquent les champs variables |
    | N3 | les tests tournent en ordre mélangé avec graine affichée, et chaque test instable est rejoué avec sa graine avant d'être classé |
    | N4 | le taux de tests instables est suivi par semaine, et chaque hausse déclenche une analyse de la source dominante |

    **Je mesure** : le <span class="term" data-term="flaky-rate">taux d'instabilité</span> (tests qui échouent puis passent sur le même commit, lu dans l'historique JUnit de la CI), et le nombre de snapshots régénérés par mois.

## Le déterminisme par domaine

<a class="pill pill-scope pill-scope-all" href="../architecture/#carte-des-echelles">Toutes les échelles</a>

Les sections précédentes valent partout. Dans certains domaines, le déterminisme n'est plus une hygiène de test mais une condition de fonctionnement : sans lui, le produit ne marche pas du tout. Chaque domaine a sa règle propre, expliquée dans la page qui traite déjà de ce domaine.

### La carte des domaines

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

| Domaine | Pourquoi il a besoin de déterminisme | Ce qui casse sans lui | Où c'est expliqué |
|---|---|---|---|
| jeu vidéo | les machines des joueurs recalculent la même partie à partir des seules commandes, et un replay n'est qu'une graine et une liste d'entrées | la partie se désynchronise entre deux joueurs, le replay montre autre chose que ce qui s'est passé | [Jeu vidéo et IA](determinisme-ia.md#jeu-video-et-ia) |
| systèmes embarqués et temps réel | le frein ou l'airbag doit réagir dans un délai garanti, à chaque fois : c'est le déterminisme du **temps**, pas seulement du résultat | la bonne réponse arrive trop tard, ce qui revient à une mauvaise réponse | [Systèmes embarqués et temps réel](temps-reel.md) |
| réplication et consensus | chaque copie applique les mêmes opérations dans le même ordre et doit arriver au même état | deux réplicas divergent sans erreur visible, et la bascule montre d'autres données | [Réplication par machine à états](architecture.md#replication-par-machine-a-etats) |
| systèmes distribués critiques | une seule graine pilote horloge, réseau et pannes simulés, pour rejouer un bug rare | le bug qui arrive une fois par mois n'est jamais reproduit | [Simulation déterministe](architecture.md#simulation-deterministe-des-systemes-distribues) |
| workflows durables | le moteur reconstruit l'état d'un workflow en rejouant son code depuis l'historique | le rejeu échoue après un redémarrage et le workflow reste bloqué | [Workflows durables](architecture.md#workflows-durables) |
| event sourcing | l'état se recalcule en rejouant les événements | une vue recalculée ne redonne pas les mêmes soldes | [Rejouer des événements sans surprise](architecture.md#rejouer-des-evenements-sans-surprise) |
| blockchain | des milliers de nœuds exécutent le même contrat et doivent tous trouver le même résultat | les nœuds ne s'accordent plus sur l'état, la chaîne se divise | [Blockchain](architecture.md#blockchain-executer-le-meme-contrat-partout) |
| apprentissage automatique | rejouer un entraînement pour comparer deux versions d'un modèle | impossible de savoir si le modèle est meilleur ou si le hasard a changé | [Entraîner un modèle de façon rejouable](donnees-decision.md#entrainer-un-modele-de-facon-rejouable) |
| calcul scientifique et parallèle | une somme de flottants dépend de l'ordre des additions, donc du nombre de machines | le même calcul sur 8 ou 64 machines donne deux résultats | [Calcul parallèle et sommes de flottants](donnees-decision.md#calcul-parallele-et-sommes-de-flottants) |
| pipelines de données | relancer le traitement d'un jour donne le même résultat, sans doublon | une relance double les lignes ou change les chiffres d'hier | [Rejouer un pipeline de données](donnees-decision.md#rejouer-un-pipeline-de-donnees) |
| finance et reporting réglementaire | un montant est exact au centime, et un rapport passé se recalcule à l'identique pour un audit | un écart d'arrondi fait rejeter le rapport, l'auditeur ne retrouve pas le chiffre déclaré | [Calculs exacts et rapports rejouables](reporting-reglementaire.md#calculs-exacts-et-rapports-rejouables) |
| builds et chaîne d'approvisionnement | deux builds des mêmes sources donnent le même binaire au bit près | personne ne peut prouver que le binaire publié vient bien de ces sources | [Builds reproductibles](gestionnaires-paquets.md#builds-reproductibles) |
| front-end avec rendu serveur | le HTML rendu par le serveur et le premier rendu du navigateur doivent être identiques | erreur d'hydratation, page qui clignote ou perd ses gestionnaires d'événements | [Rendu déterministe et hydratation](front-end.md#rendu-deterministe-et-hydratation) |
| IA générative, dans tous les domaines | le modèle ne répond jamais deux fois pareil, alors que tests, documentation, jeux et dispositifs médicaux ont besoin de résultats stables | tests instables, réponses contradictoires aux clients, résultats qu'on ne sait pas réexpliquer | [Déterminisme et IA](determinisme-ia.md) |
| écriture et enregistrement de tests avec l'IA | un test est un juge, il doit dire la même chose à chaque lancement | test auto-réparant qui passe sur le mauvais bouton, données de test qui changent à chaque lancement | [Écrire et enregistrer des tests avec l'IA](determinisme-ia.md#ecrire-et-enregistrer-des-tests-avec-lia) |
| information et documentation | deux personnes qui posent la même question doivent recevoir la même réponse | l'assistant donne deux délais de remboursement différents | [Fournir de l'information et de la documentation](determinisme-ia.md#fournir-de-linformation-et-de-la-documentation) |
| médical et santé | un résultat validé doit pouvoir être expliqué et refait à l'identique | un modèle modifié sans validation, un examen passé qu'on ne peut plus réexpliquer | [Médical et santé](determinisme-ia.md#medical-et-sante) |
| agents d'IA et skills | le modèle ne répond jamais deux fois pareil : je sépare ce qui se teste de façon déterministe de ce qui se mesure en taux | une skill publiée se déclenche à tort ou casse sur un script renommé | [Tester une skill](ia-capacites.md#tester-une-skill) |

**Comment lire cette carte.** Le socle de cette page (graine, horloge, ordre, isolation) s'applique dans chaque domaine. La colonne « Où c'est expliqué » ajoute ce que le domaine a de propre : le pas fixe d'un jeu, l'échéance d'une tâche temps réel, le rejeu d'un workflow, l'arrondi d'un montant.

**Risques.** Recopier une recette d'un domaine à l'autre sans sa raison : la virgule fixe des jeux n'a rien à faire dans un calcul de TVA, où il faut des décimaux ; l'ordre aléatoire des tests n'a pas d'équivalent dans un workflow durable, où l'ordre fait partie de l'historique.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | l'équipe sait si son domaine exige du déterminisme, et pourquoi |
    | N2 | la règle propre au domaine est écrite dans les conventions du projet (pas de `now()` dans un workflow, montants en décimaux, pas fixe dans la simulation) |
    | N3 | un lint, un test ou la CI fait respecter cette règle sans relecture humaine |
    | N4 | l'équipe suit les incidents dus à un manque de déterminisme propre au domaine (désynchronisations, rejeux en échec, écarts d'arrondi) et durcit la règle là où ils apparaissent |

    **Je mesure** : le nombre d'incidents par trimestre dont la cause est une rupture de déterminisme propre au domaine, lu dans les postmortems.

## Mesurer le succès

Je sais qu'une pratique de cette page marche quand un chiffre a bougé, pas quand elle est en place. Je relève une référence avant (par exemple 6 % de pipelines rouges à cause d'un test instable, et 4 tests qui cassent à chaque changement d'année, chiffres d'exemple), je mesure la même chose de la même façon après, sur une fenêtre assez longue pour lisser le bruit (un mois), et je garde une métrique garde-fou qui ne doit pas se dégrader : un taux d'instabilité qui baisse parce que des tests ont été désactivés ne compte pas, donc je suis aussi le nombre de tests actifs.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| graine explicite et horloge injectée | part des pipelines rouges à cause d'un test qui repasse sans changement de code, sur 30 jours | moins de 1 % | sans objet : pas de contrat externe |
| graines journalisées | part des échecs liés au hasard rejoués avec leur graine | 100 % | sans objet : pas de contrat externe |
| faux services et lockfile | part des échecs de CI dus à un service externe ou à une dépendance | moins de 0,5 % | sans objet : pas de contrat externe |

[À prendre avec précaution : valeurs d'exemple, à fixer selon le produit et son historique]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Le `sleep` qui corrige** : j'ajoute `sleep(2)` parce que le test échouait parfois. | Le test est plus lent partout, et échoue encore sur le runner le plus chargé. | J'attends un état avec un plafond ([Attendre un état](#attendre-un-etat-pas-une-duree)). |
| **La graine en dur pour toujours** : je fixe `random.seed(42)` dans tous les tests. | Un seul tirage est testé, et les cas que le hasard aurait trouvés ne le sont jamais. | Graine variable et affichée, rejouable ([Journaliser la graine](#journaliser-la-graine-pour-rejouer-un-echec)). |
| **`datetime.now()` dans la règle** : la règle de promo lit l'heure elle-même. | Le test casse tout seul le 1er janvier, sans changement de code. | J'injecte l'heure ([Horloge injectée](#horloge-injectee)). |
| **`PYTHONHASHSEED=0` pour faire passer** : je fixe le hachage au lieu de trier. | Le test est vert, la production garde l'ordre aléatoire et le bug. | Je trie explicitement ([Ordre des tests et des collections](#ordre-des-tests-et-des-collections)). |
| **Un générateur pour tout** : le butin et les confettis tirent dans la même suite. | Ajouter un effet visuel change le butin, casse les replays et désynchronise les joueurs. | Un générateur par usage ([Un générateur par usage](#un-generateur-par-usage)). |
| **Le snapshot régénéré sans le lire** : il est rouge à chaque lancement à cause d'une date. | L'équipe accepte n'importe quel changement, et le test ne protège plus rien. | Je remplace les champs variables par des marqueurs ([Snapshots](#snapshots-et-golden-master-sans-faux-rouges)). |
| **Le domaine ignoré** : j'applique les recettes des tests à un workflow durable, un jeu en réseau ou un calcul réglementaire. | Le rejeu du workflow casse, la partie se désynchronise, le rapport recalculé ne redonne pas le même total. | Je lis la règle propre au domaine ([Le déterminisme par domaine](#le-determinisme-par-domaine)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Un test passe en local et échoue une fois sur dix en CI : comment fais-tu ? » Pour répondre : je ne relance pas en boucle ; je nomme la source (hasard, heure, ordre, concurrence, réseau, environnement), je rejoue avec la graine et l'ordre de la CI, puis je supprime la cause au lieu d'ajouter un `sleep` ([La carte des sources](#la-carte-des-sources), [Journaliser la graine](#journaliser-la-graine-pour-rejouer-un-echec)).
- « Comment testes-tu un code qui dépend de l'heure ou du hasard ? » Pour répondre : je les passe en paramètres du cœur du code, et je ne fige l'horloge de l'extérieur que pour le code que je ne peux pas modifier ([Pousser le non-déterminisme aux bords](#pousser-le-non-determinisme-aux-bords), [Horloge injectée](#horloge-injectee)).
- « Où le déterminisme compte-t-il en dehors des tests ? » Pour répondre : je cite deux ou trois domaines avec leur raison concrète, comme le rejeu d'un workflow durable, le lockstep d'un jeu en réseau ou le recalcul d'un rapport réglementaire, et je renvoie à la règle de chacun ([Le déterminisme par domaine](#le-determinisme-par-domaine)).

Ce qui fait une bonne réponse : nommer la source de variation avant la correction, et dire la limite de la correction (une graine fixe teste un seul tirage, une cassette vieillit, un plafond d'attente trop large cache une lenteur).

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [QA Engineer](../entretiens/qa-engineer/questions.md), [Software Engineer](../entretiens/software-engineer/questions.md).

## Quoi utiliser dans quelle situation

| Situation | J'utilise |
|---|---|
| mon test de tirage au sort échoue une fois sur six, comme un test de répartition A/B | générateur passé en paramètre, graine affichée |
| ma règle de promo doit s'arrêter à 23 h 59 le 31 décembre et je veux le tester aujourd'hui | horloge injectée, time-machine ou `page.clock` en dernier recours |
| `test_delete_user` passe seul et échoue dans la suite | pytest-randomly pour révéler l'ordre, rejeu avec `--randomly-seed` |
| mon test E2E clique avant que la page soit prête, sur le runner chargé seulement | attente d'un état avec `expect(...).toHaveText`, jamais `waitForTimeout` |
| mon service appelle une API partenaire lente ou changeante | faux service (WireMock, `page.route`) ou cassette (pytest-recording) |
| la CI casse un mardi sans aucun commit | lockfile, installation verrouillée, image épinglée par digest |
| je veux rejouer exactement la partie qu'un joueur a signalée | [Jeu vidéo et IA](determinisme-ia.md#jeu-video-et-ia) |
| mon système répliqué a un bug qui arrive une fois par mois | [Simulation déterministe](architecture.md#simulation-deterministe-des-systemes-distribues) |
| je veux tester une skill d'agent avant de la partager | [Tester une skill](ia-capacites.md#tester-une-skill) |

## Sources

- [Martin Fowler, Eradicating Non-Determinism in Tests (2011)](https://martinfowler.com/articles/nonDeterminism.html)
- [Gary Bernhardt, Boundaries (2012)](https://www.destroyallsoftware.com/talks/boundaries)
- [Python, random (consultée en novembre 2026)](https://docs.python.org/3/library/random.html)
- [Python, Command line and environment, PYTHONHASHSEED (consultée en novembre 2026)](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONHASHSEED)
- [NumPy, Random Generator (consultée en novembre 2026)](https://numpy.org/doc/stable/reference/random/generator.html)
- [pytest-randomly (consultée en novembre 2026)](https://github.com/pytest-dev/pytest-randomly)
- [time-machine (consultée en novembre 2026)](https://github.com/adamchainz/time-machine)
- [freezegun (consultée en novembre 2026)](https://github.com/spulec/freezegun)
- [Java, java.time.Clock (Java 21, 2023)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/Clock.html)
- [Playwright, Clock (consultée en novembre 2026)](https://playwright.dev/docs/clock)
- [Playwright, Emulation (consultée en novembre 2026)](https://playwright.dev/docs/emulation)
- [Playwright, Mock APIs (consultée en novembre 2026)](https://playwright.dev/docs/mock)
- [Playwright, Visual comparisons (consultée en novembre 2026)](https://playwright.dev/docs/test-snapshots)
- [Jest, Timer Mocks (consultée en novembre 2026)](https://jestjs.io/docs/timer-mocks)
- [VCR.py (consultée en novembre 2026)](https://vcrpy.readthedocs.io/)
- [npm, npm ci (consultée en novembre 2026)](https://docs.npmjs.com/cli/commands/npm-ci)
- [pytest-recording (consultée en novembre 2026)](https://github.com/kiwicom/pytest-recording)
- [Hypothesis, Documentation (consultée en novembre 2026)](https://hypothesis.readthedocs.io/)
