# Determinism in video games

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: game developer, engine or game networking developer, game QA, game tools developer, tech lead
    - **Uses**: I want to replay exactly the game a player reported as buggy; I look for why two players do not see the same game online; I choose between lockstep and rollback for a networked game; I want a map generated from seed 42 to stay identical after an update; I set up tests that detect a desync before the players do

!!! abstract "Scales"
    The colored badges under the headings say at which scale a notion applies:

    - <span class="pill pill-scope pill-scope-code">Code</span> the classes, functions and modules of one program;
    - <span class="pill pill-scope pill-scope-app">Application</span> one service or application and its internal split;
    - <span class="pill pill-scope pill-scope-system">System</span> several services talking to each other over the network;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> servers, network, zones and clusters, physical or virtual;
    - <span class="pill pill-scope pill-scope-enterprise">Enterprise</span> the whole information system and its organization.

    Details and ambiguous words: [map of scales](architecture.md#map-of-scales).

Video games made determinism a basic technique, because it gives them three things the rest of the software world envies: sending very little data over the network, replaying any game, and generating whole worlds from one number. This page follows the path of a game: the simulation that computes each turn, the network that shares it, the generated worlds and the replays that replay it, then the tests that keep all of it deterministic.

The common core (seed, generator passed as a parameter, one generator per use, clock, order) is in [Determinism](determinisme.md); the loot and confetti example of [One generator per use](determinisme.md#one-generator-per-use) comes from this domain.

In the examples, `ada` and `grace` are fictitious players, and the numbers are examples.

:material-swap-horizontal: The tools mentioned on this page: which ones replace each other, which ones combine? See [Complementary or competing](outils.md#complementary-or-competing).
{ .doc-ref }

## Terminology

### Turn, simulation, replay, desync

- **Turn (tick)**: one step of the simulation. The game computes the state of turn N+1 from the state of turn N and the players' inputs.
- **Simulation**: the part of the game that computes what happens (physics, rules, enemies), separate from rendering, which only shows the state.
- **<span class="term" data-term="desync">Desync</span>**: in a networked game or a replay, two simulations that should be identical diverge. On `ada`'s screen the shot hits; on `grace`'s, it misses.
- **<span class="term" data-term="state-hash">State hash</span>**: a short fingerprint (a truncated SHA-256, for example) computed over the whole simulation state. Two identical simulations have the same hash; the first turn where the hashes differ is the desync turn.

``` { .text .ex-illus title="Illustration" }
turn    ada's machine     grace's machine
3110    4e1a9c02          4e1a9c02
3111    77b0d3e5          77b0d3e5
3112    c2f81a6b          09de44f1   <- first divergence: desync at turn 3112
```

:material-book-open-variant: Reference docs: [Glenn Fiedler, Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/) (2014)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)**: the indicator I actually measure, as a share of good events. Example: the share of online games finished without a desync.

**SLO (Service Level Objective)**: an internal numeric target on an <span class="term" data-term="sli">SLI</span>, for example "under one desync per million games over 30 days".

**SLA (Service Level Agreement)**: the promise written in a contract, with a penalty. A consumer game usually has none towards its players: the <span class="term" data-term="sla">SLA</span> is often not applicable, and the internal <span class="term" data-term="slo">SLO</span> is enough. A server rented to an e-sports organizer can have one.

:material-book-open-variant: Reference docs: [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Why a game needs determinism

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a>

### What determinism gives a game

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

| Need | What determinism allows | Known example |
|---|---|---|
| playing online with hundreds of units | send only the players' commands, each machine recomputes the same game | real-time strategy games (Age of Empires, according to the Bettner and Terrano article, 2001) |
| replaying a game | a replay is just a seed and a list of inputs, a few kilobytes for an hour of play | strategy and fighting game replays |
| fighting online with no felt latency | predict the opponent's input, then go back and recompute if the prediction was wrong | fighting games with rollback (GGPO) |
| generating a world | the same seed gives the same map to every player, without storing it | sandbox-style generated worlds, a "seed" shared between players |
| reproducing a reported bug | the player sends their replay, the team sees exactly what they saw | studios' internal QA tools (to check, depends on the studio) |

## The simulation

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a>

The simulation is the only part of the game that must be deterministic. Rendering, sound and visual effects can vary from one machine to another without breaking anything, as long as they never change the game state.

### Fixed timestep

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A game loop advances the simulation, then renders. If physics advances by the real time elapsed since the previous frame (`dt`), a machine at 144 frames per second takes 144 small steps per second, a machine at 30 frames takes 30 big ones. Rounding accumulates differently: a character's jump does not reach the same height, and two players no longer have the same game. A <span class="term" data-term="fixed-timestep">fixed timestep</span> advances the simulation in steps of constant length, and rendering follows at its own pace.

``` { .python .ex-bad title="Avoid" }
# Avoid: physics advances by real elapsed time, different on every machine
while running:
    dt = clock.tick() / 1000
    world.step(dt)
    render(world)
```

``` { .python .ex-good title="Recommended" }
# Good: the simulation advances in fixed 1/60 s steps, rendering interpolates between two states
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
    It is the difference between a metronome and a musician following their mood: with the metronome, two orchestras in two cities play the same bar at the same moment, even if one has better acoustics. Rendering is the acoustics: it can be more or less smooth without changing the score. The takeaway: **the simulation counts in steps, not in real seconds.**

**When.** Any simulation that must be replayed or shared: physics, enemy AI, game logic. **Why.** Same sequence of steps, same result, whatever the machine. **Risks.** If a frame takes too long, the accumulator grows and the loop runs dozens of steps to catch up, which slows it down further: I cap the number of steps per frame (the "spiral of death" Glenn Fiedler describes).

:material-book-open-variant: Reference docs: [Glenn Fiedler, Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/) (2004)
{ .doc-ref }

### Floats, platforms and fixed point

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

On PC and on an ARM console, the same game diverges after three minutes. The classic cause: floating point. The result of a simple operation (addition, multiplication) is defined to the bit by the IEEE 754 standard, but several things make it vary across machines:

- **the "fast-math" option** of the compiler reorders computations to go faster, so changes the rounding;
- **the FMA instruction** (fused multiply-add, one rounding instead of two) is used by some compilers and processors and not by others;
- **math functions** (`sin`, `cos`, `exp`) from the C library are not the same from one system to another;
- **multithreading**: if threads add their results to a list in the order they finish, the order changes from run to run, and a sum of floats in another order gives another rounding.

Erin Catto, author of the Box2D physics engine, describes in 2024 how version 3 gets an identical result on x64 and ARM, with MSVC, GCC and Clang: no fast-math, FMA disabled (`-ffp-contract=off` on GCC and Clang), his own trigonometric functions, and a result order that does not depend on thread speed. A CI test simulates a scene and compares two numbers on every change: the number of steps before everything sleeps and a hash of the final positions.

The other, historical, path is <span class="term" data-term="fixed-point-arithmetic">fixed-point arithmetic</span>: I store positions as integers (in thousandths of a pixel, for example), and integer computations are identical everywhere. It is slower to write and limits precision, but depends on no compiler.

**When.** As soon as a lockstep, rollback or replay-based game runs on several platforms. **Risks.** Floating-point determinism breaks silently on a compiler update: without an automatic test comparing a hash on each platform, I learn it from the players.

:material-book-open-variant: Reference docs: [Erin Catto, Determinism](https://box2d.org/posts/2024/08/determinism/) (August 2024); [Glenn Fiedler, Floating Point Determinism](https://gafferongames.com/post/floating_point_determinism/) (2010)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the simulation runs on a fixed timestep, separate from rendering |
    | N2 | compiler options that break determinism (fast-math, FMA) are banned in the project configuration, and the simulation only uses its own generator |
    | N3 | a CI test compares a state hash on every target platform on every change, as Box2D does |
    | N4 | the team tracks desyncs per platform and compiler version, and adjusts its options or moves to fixed point where they appear |

    **I measure**: the number of target platforms covered by hash comparison in CI, and desyncs reported per platform.

## The network

<a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a>

### Lockstep and rollback: game networking

<a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

In a strategy game with 1,500 units, sending each unit's position twenty times a second saturates the connection. <span class="term" data-term="lockstep">Deterministic lockstep</span> only sends the players' **commands** ("these 12 units go there"). Each machine waits for everyone's commands for turn N, then applies the same simulation: since it is deterministic, every machine reaches the same state.

```mermaid
sequenceDiagram
  participant A as ada's machine
  participant B as grace's machine
  A->>B: turn 42 commands: units 1 to 12 to (80, 40)
  B->>A: turn 42 commands: none
  Note over A,B: each simulates turn 42 with the same commands
  A->>B: turn 42 state hash: 88c752e4
  B->>A: turn 42 state hash: 88c752e4
  Note over A,B: equal hashes, no desync
```

The drawback of lockstep: everyone waits for the slowest player. Fighting games, where 50 ms is felt, use <span class="term" data-term="rollback-netcode">rollback</span>: each machine moves on immediately by **predicting** that the opponent repeats their last input; when the real input arrives and differs, it goes back to the saved state of that frame, applies the right input and recomputes up to now, all within a single frame. This is only possible if the simulation is deterministic and can save and load its state very fast.

*GGPO: open rollback library; GGRS is a Rust port of it (to check)*
{ .tool-rel }

**When.** Lockstep for many objects and few players (strategy); rollback for few objects and critical latency (fighting). **Why.** Very little bandwidth, and an identical state everywhere with no authoritative server. **Risks.** A single computation difference between two machines (a float, an iteration order) and the game diverges forever: I compare a state hash every N turns to detect the desync as early as possible and record it with the replay. Lockstep hides nothing from the client, so a cheater can read the whole state (the "maphack"): it is a design choice to own.

:material-book-open-variant: Reference docs: [Paul Bettner and Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond) (2001); [Glenn Fiedler, Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/) (2014); [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode](https://words.infil.net/w02-netcode.html) (2019)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the network model (lockstep, rollback or authoritative server) is chosen and written down |
    | N2 | each machine sends a state hash every N turns, and a desync is recorded with the game's replay |
    | N3 | a desync detected online automatically creates a ticket with the replay and the first diverging turn |
    | N4 | the team tracks the desync rate and the felt latency per version, and tunes the hash frequency or the rollback window from these measurements |

    **I measure**: the number of desyncs per million online games, read in the game telemetry that compares hashes.

## Generated worlds and replays

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a>

### Seeded procedural generation

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

<span class="term" data-term="procedural-generation">Procedural generation</span> builds content (map, dungeon, galaxy) with an algorithm rather than by hand. With a seed, the game does not need to store the world: it recomputes it. Two players who share seed 42 explore the same island.

The classic trap: I fix a bug in the river generator, and every map generated with the old seeds changes. Players' saves point to chests that no longer exist.

``` { .python .ex-good title="Recommended" }
# Good: the generator version is part of the seed, an old world stays identical
def generate_world(seed: int, generator_version: int) -> World:
    if generator_version == 1:
        return generate_v1(random.Random(seed))
    return generate_v2(random.Random(seed))

# Good: one golden test per version, which breaks if someone changes a published generator
def test_world_v1_seed_42_never_changes():
    assert generate_world(42, generator_version=1).state_hash() == "3f9a0c1e7b22"
```

**Risks.** Keeping every generator version costs code: I only keep those with player saves in circulation, and migrate the others.

### Record the inputs, replay the game

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

If the simulation is deterministic, an <span class="term" data-term="input-replay">input replay</span> needs only three things: the game version, the seed, and the inputs of each turn. Here is a minimal simulation that follows all the previous rules: integer positions, a seeded generator owned by the simulation, fixed steps, and a state hash every turn.

``` { .python .ex-illus title="Illustration · game.py" }
# Example: a minimal, deterministic and replayable simulation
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

# Example: plays a game and returns the hash of every turn
def play(seed: int, inputs: list[frozenset[str]]) -> list[str]:
    world = World(seed)
    hashes = []
    for tick_inputs in inputs:
        world.step(tick_inputs)
        hashes.append(world.state_hash())
    return hashes

# Example: the first turn where two games diverge, or None
def first_desync(a: list[str], b: list[str]) -> int | None:
    return next((tick for tick, (ha, hb) in enumerate(zip(a, b)) if ha != hb), None)
```

The replay recorded when the player reports a bug:

``` { .json .ex-illus title="Illustration · replays/boss_fight.json" }
{"game_version": "1.4.0", "seed": 1234,
 "inputs": [["right"], ["right"], [], ["open_chest"], ["left", "open_chest"]],
 "final_hash": "88c752e4f7d5"}
```

**Risks.** A replay is only valid for the game version that produced it: a balance fix changes the sequence. I record the version, and keep a handful of reference replays that I regenerate on purpose, in review, on every logic change.

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | a replay holds the game version, the seed and the inputs, and replays by hand |
    | N2 | every published generator version has a golden test, and reported bugs arrive with their replay |
    | N3 | a change that alters an already published world or a reference replay is blocked in CI until a review accepts it |
    | N4 | the team tracks the share of reported bugs with a replayable replay and the share of saves broken by an update, and aims for zero broken saves |

    **I measure**: the share of reported bugs that arrive with a replayable replay, read in the ticketing tool.

## Testing a deterministic game

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

### Reference replays, properties and bots

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

On this basis, three kinds of tests become possible, and all three run with no screen and no player:

1. **the reference replay** (a <span class="term" data-term="golden-master">golden master</span>): I replay a recorded game and compare the final hash. An unintended change in the logic breaks the test;
2. **the determinism property**: the same seed and the same inputs give the same game, for thousands of seeds and input sequences generated by <span class="term" data-term="property-based-testing">property-based testing</span>;
3. **the soak bot**: a bot plays at random (with a printed seed) for 100,000 turns and checks invariants (gold is never negative, the character never leaves the map). A failure gives the seed, hence the exact game to replay.

*Hypothesis: complements pytest, Schemathesis*
{ .tool-rel }

``` { .python .ex-good title="Recommended · test_game.py" }
# Good: the recorded replay gives the same final state again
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

# Good: for any seed and any input sequence, two games never diverge
@given(seed=st.integers(0, 2**32 - 1), inputs=INPUTS)
def test_same_seed_same_inputs_same_game(seed, inputs):
    assert first_desync(play(seed, inputs), play(seed, inputs)) is None
```

Two games in the **same** process do not detect a difference between platforms. For that, CI runs the same replay on each target platform and compares the hashes, as Box2D does:

``` { .text .ex-illus title="Illustration · CI matrix" }
replay boss_fight.json, game 1.4.0

linux-x64-gcc      turn 5000: 88c752e4f7d5
windows-x64-msvc   turn 5000: 88c752e4f7d5
macos-arm64-clang  turn 5000: 1b07d93a40ce   <- desync
first diverging turn: 3112 (first_desync over the hashes of the three runs)
```

**When.** As soon as a game has lockstep or rollback networking, replays, or several platforms. **Why.** A determinism regression is found by CI on the day of the commit, to the turn, instead of being reported by players weeks later. **Risks.** A reference replay regenerated on every failure without looking at why no longer protects anything: regeneration goes through review, with the reason written in the commit.

:material-book-open-variant: Reference docs: [Hypothesis, Documentation](https://hypothesis.readthedocs.io/) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the simulation runs on a fixed timestep, and a replay can be replayed by hand to reproduce a bug |
    | N2 | reference replays and a determinism property test run on every MR |
    | N3 | CI compares state hashes on every target platform and blocks the merge at the first difference; replays of reported bugs become tests |
    | N4 | the team tracks the number of desyncs reported by players per version, and adds bot scenarios where they appear |

    **I measure**: the number of desyncs per million online games (read in the game telemetry, which compares hashes), and the share of reported bugs that come with a replayable replay.

## Measuring success

I know a practice from this page works when a number has moved, not when it is in place. I record a baseline before (for example 3 desyncs reported per week and 20% of reported bugs with a replay, example figures), I measure the same thing the same way afterwards, over a window long enough to smooth out noise (one month), and I keep a guard metric that must not degrade: the latency players feel must not rise because I added hash checks that are too frequent.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| fixed timestep and controlled compiler options | share of reference replays that give the same hash on every platform | 100% | n/a: no external contract |
| lockstep or rollback with state hash | desyncs per million online games | under 1 | n/a for consumers; an e-sports server contract can set an availability |
| versioned generator | player saves broken by an update | 0 | n/a: no external contract |
| replays attached to bugs | share of reported bugs replayable internally | at least 80% | n/a: no external contract |
| determinism tests in CI | determinism regressions found by players rather than by CI, per quarter | 0 | n/a: no external contract |

[Take with caution: example values, to set according to the game and its history]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Physics on real time**: the simulation advances by a variable `dt`. | Two machines do not have the same game, the replay diverges. | Fixed timestep ([Fixed timestep](#fixed-timestep)). |
| **One generator for everything**: loot and confetti draw from the same sequence. | Adding a visual effect changes the loot and breaks replays. | One generator per use ([core page](determinisme.md#one-generator-per-use)). |
| **fast-math "for performance"**: I turn the option on in the engine. | Rounding changes with the compiler, the game diverges between PC and console. | No fast-math, FMA disabled, hash compared per platform ([Floats](#floats-platforms-and-fixed-point)). |
| **No state hash**: I find out about the desync when a player complains. | No way to know at which turn the game diverged. | Hash exchanged every N turns, recorded with the replay ([Lockstep and rollback](#lockstep-and-rollback-game-networking)). |
| **The generator fixed in place**: I fix the published river generator. | The worlds of old saves change. | Generator version in the seed, one golden test per version ([Procedural generation](#seeded-procedural-generation)). |
| **The replay regenerated without reading**: the reference replay is red, I regenerate it. | The test accepts any logic change. | Regeneration in review, with the reason written down ([Testing a deterministic game](#testing-a-deterministic-game)). |

## What interviews ask

The typical questions:

- "How does an online game keep the same game for every player?" To answer: a deterministic fixed-timestep simulation, only commands travel (lockstep) or the input is predicted then corrected (rollback), and a state hash compares the machines ([Lockstep and rollback](#lockstep-and-rollback-game-networking), [Fixed timestep](#fixed-timestep)).
- "Lockstep or rollback: how do you choose?" To answer: many objects and tolerable latency, lockstep; few objects and critical latency as in a fighting game, rollback; and I state the cost of each ([Lockstep and rollback](#lockstep-and-rollback-game-networking)).
- "Why does the same game diverge between PC and console?" To answer: fast-math, FMA, C library math functions, thread order; I cite Box2D's approach and fixed point ([Floats](#floats-platforms-and-fixed-point)).
- "How would you test a game engine's determinism?" To answer: reference replays, the "same seed, same game" property, soak bots with a printed seed, and hash comparison on every platform in CI ([Testing a deterministic game](#testing-a-deterministic-game)).

What makes a good answer: separating simulation and rendering, and saying what each technique does not cover (two games in the same process do not see a difference between platforms).

The questions by role, with more detailed answers and worked exercises: [Software Engineer](../entretiens/software-engineer/questions.md), [QA Engineer](../entretiens/qa-engineer/questions.md).

## What to use in which situation

| Situation | I use |
|---|---|
| my physics does not give the same jump at 30 and at 144 frames per second | fixed timestep, interpolated rendering |
| my strategy game must move 1,500 units online without saturating the connection | deterministic lockstep |
| my online fighting game must respond as if it were local | rollback (GGPO or equivalent) |
| my game diverges between PC and an ARM console | no fast-math, FMA disabled, home-made math functions, or fixed point |
| players share a world's seed and the world must stay the same after updates | procedural generation with a generator version |
| a player reports a bug the team cannot reproduce | replay: version, seed, inputs |
| I want to know before the players that a change breaks determinism | reference replays, property-based test, hashes compared per platform in CI |

## Sources

- [Glenn Fiedler, Fix Your Timestep! (2004)](https://gafferongames.com/post/fix_your_timestep/)
- [Glenn Fiedler, Floating Point Determinism (2010)](https://gafferongames.com/post/floating_point_determinism/)
- [Glenn Fiedler, Deterministic Lockstep (2014)](https://gafferongames.com/post/deterministic_lockstep/)
- [Paul Bettner and Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond (2001)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode (2019)](https://words.infil.net/w02-netcode.html)
- [GGPO (accessed November 2026)](https://github.com/pond3r/ggpo)
- [Erin Catto, Determinism (August 2024)](https://box2d.org/posts/2024/08/determinism/)
- [Hypothesis, Documentation (accessed November 2026)](https://hypothesis.readthedocs.io/)
- [Google SRE Book, Service Level Objectives (2016)](https://sre.google/sre-book/service-level-objectives/)
