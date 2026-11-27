# Determinism

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: QA, SDET, back-end or front-end developer, tech lead, architect
    - **Uses**: I look for why a test passes on my machine and fails one time in ten in CI; I want to replay yesterday's failure exactly with the same seed; I test a "promo valid until December 31 at 11:59 pm" rule without waiting for December 31; I look for the page that covers the determinism specific to my domain, such as video games, embedded, data or finance; I prepare an interview question on flaky tests

!!! abstract "Scales"
    The colored badges under the headings say at which scale a notion applies:

    - <span class="pill pill-scope pill-scope-code">Code</span> the classes, functions and modules of one program;
    - <span class="pill pill-scope pill-scope-app">Application</span> one service or application and its internal split;
    - <span class="pill pill-scope pill-scope-system">System</span> several services talking to each other over the network;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> servers, network, zones and clusters, physical or virtual;
    - <span class="pill pill-scope pill-scope-enterprise">Enterprise</span> the whole information system and its organization.

    Details and ambiguous words: [map of scales](architecture.md#map-of-scales).

A test that fails one time in ten, a computation that does not give the same figure the next day, a replay that goes off the rails after three minutes: it is the same problem. Something varies from one run to the next without my deciding it. This page is the common core: the sources of that variation (randomness, the clock, ordering, the network, the environment), how to control them in code and in a test suite, then a map of the domains where determinism becomes a discipline of its own, each covered in its own page ([Determinism by domain](#determinism-by-domain)).

The general strategy for a flaky test (quarantine, measurement, retries) is in [Flaky tests and parallelisation](qualite.md#flaky-tests-and-parallelisation); here, I aim to remove the cause. Model temperature and the "deterministic wherever possible" rule are in [Determinism: where to put it](ia-capacites.md#determinism-where-to-put-it).

In the examples, `ada` and `grace` are fictitious users, and the numbers are examples.

:material-swap-horizontal: The tools mentioned on this page: which ones replace each other, which ones combine? See [Complementary or competing](outils.md#complementary-or-competing).
{ .doc-ref }

## Terminology

### Deterministic, reproducible, flaky

- **<span class="term" data-term="determinism">Deterministic</span>**: with the same inputs, the program always gives the same output and goes through the same states. A function `add(2, 3)` is deterministic; a function that reads the clock or draws a random number is not, unless the time and the randomness are part of its inputs.
- **Reproducible**: I can redo a specific run and get the same result, because I recorded everything that varied (the seed, the time, the player's inputs). A program can use randomness and stay reproducible.
- **<span class="term" data-term="flaky-test">Flaky test</span>**: a test that passes or fails on the same code with no change. It is the visible symptom of missing determinism.

``` { .text .ex-illus title="Illustration" }
same code, same command, 10 CI runs

deterministic      : green green green green green green green green green green
flaky              : green green red green green green green red green green
reproducible       : red on run 3, rerun with TEST_SEED=91827: red, every time
```

:material-book-open-variant: Reference docs: [Martin Fowler, Eradicating Non-Determinism in Tests](https://martinfowler.com/articles/nonDeterminism.html) (2011)
{ .doc-ref }

### Seed, pseudo-random generator, injected clock

- **<span class="term" data-term="prng">Pseudo-random number generator</span> (PRNG)**: an algorithm that produces numbers that look random but are fully computed from a starting number. Python `random`, NumPy `default_rng` and the browsers' `Math.random` are PRNGs.
- **<span class="term" data-term="random-seed">Seed</span>**: the generator's starting number. Same seed, same sequence of numbers, on the same version of the generator.
- **<span class="term" data-term="injected-clock">Injected clock</span>**: instead of reading the system time in the business code, I receive the time (or an object that gives it) as a parameter. In a test, I pass a fixed time.

``` { .python .ex-ref title="Reference · Python, random module" }
# Example: same seed, same sequence
import random

a = random.Random(42)
b = random.Random(42)
print([a.randint(1, 6) for _ in range(5)])  # [6, 1, 1, 6, 3]
print([b.randint(1, 6) for _ in range(5)])  # [6, 1, 1, 6, 3]
```

!!! noob "As noob"
    A seed is the number of a crossword grid in a puzzle book: with the same number, everyone gets exactly the same grid, even though it looks random. Limit: if the publisher switches to another book (a new version of the generator), the same number gives another grid. The takeaway: **pseudo-random means computed, so replayable if I keep the seed.**

:material-book-open-variant: Reference docs: [Python, random, Generate pseudo-random numbers](https://docs.python.org/3/library/random.html) (accessed November 2026)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)**: the indicator I actually measure, as a share of good events. Example: the share of CI pipelines that fail on a test that goes back to green with no code change, over 30 days.

**SLO (Service Level Objective)**: an internal numeric target on an <span class="term" data-term="sli">SLI</span>, over a time window, for example "under 1% of pipelines red because of a flaky test over 30 days".

**SLA (Service Level Agreement)**: the promise written in a customer's contract, with a penalty if it is broken. On this page, almost no practice has an external customer: the <span class="term" data-term="sla">SLA</span> is usually not applicable, and the internal <span class="term" data-term="slo">SLO</span> is enough.

:material-book-open-variant: Reference docs: [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Where non-determinism comes from

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

Before fixing, I name the source. A `sleep(2)` added at random hides an ordering problem, it does not solve it.

### The map of sources

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

| Source | Typical symptom | What I do |
|---|---|---|
| **randomness**: `random`, `uuid4`, `Math.random` | the raffle test fails one time in six | explicit seed and generator passed as a parameter ([Controlling randomness](#controlling-randomness)) |
| **time**: `datetime.now()`, `Date.now()` | the promo test breaks on January 1, or between 11 pm and midnight in CI | injected clock, frozen clock in tests ([Controlling time](#controlling-time)) |
| **time zone and locale** | "01/02/2026" read as February 1 on my machine and January 2 on the American runner | `TZ=UTC`, fixed locale, ISO 8601 dates |
| **order**: tests, `set`, `dict` built in parallel, `SELECT` without `ORDER BY` | the test passes alone and fails in the suite; the list comes out in another order in production | deliberately random order to flush out dependencies, explicit sort ([Controlling order](#controlling-order-and-concurrency)) |
| **concurrency**: threads, parallel requests, browser rendering | the click fires before the button is enabled; two orders take the last seat | wait for a state, never a duration; deterministic simulation |
| **network and external services** | the test weather API answers in 8 s on some days | fake service, recorded responses ([Isolating the outside world](#isolating-the-outside-world)) |
| **environment**: dependency versions, base image, variables | green locally, red in CI after a transitive dependency update | lockfile, image pinned by digest, reproducible build |
| **floating point** across machines | a game replay diverges on ARM and not on x64; a GPU training run does not give the same loss again | compiler options, fixed point, fixed summation order ([video games](determinisme-ia.md#floats-platforms-and-fixed-point), [parallel computing](donnees-decision.md#parallel-computing-and-floating-point-sums)) |
| **AI model** | the skill produces a different summary every time | checked properties, recorded responses, success rate ([Testing a skill](ia-capacites.md#testing-a-skill)) |

### Push non-determinism to the edges

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

The principle that settles most cases: the core of the code (business rules, a simulation) reads **nothing** from the outside world by itself. It receives the time, the seed, the inputs and the network responses as parameters. Only a thin layer at the edge, called once, fetches those values. The core becomes a <span class="term" data-term="pure-function">pure function</span> or close to one, testable without freezing anything.

```mermaid
flowchart LR
  subgraph edge["Edge: reads the world, little logic"]
    H["system clock"]
    R["seed drawn or read"]
    N["network, database"]
    I["player inputs"]
  end
  subgraph core["Core: deterministic"]
    C["business rules<br/>simulation"]
  end
  H --> C
  R --> C
  N --> C
  I --> C
  C --> S["output, new state"]
```

**When.** As soon as a rule depends on the time, randomness or a service. **Why.** Core tests become fast and stable without a global <span class="term" data-term="mock">mock</span>, and a bug replays by passing the same parameters again. **How.** I add a `now` or `rng` parameter to the function, with a default value provided at the edge only.

**Risks.** On legacy code, adding these parameters touches many signatures: I start with a <span class="term" data-term="seam">seam</span> (an optional parameter) on the function I have to change, not on the whole codebase. The edge stays untested by this method: I cover it with a few integration tests.

:material-book-open-variant: Reference docs: [Gary Bernhardt, Boundaries](https://www.destroyallsoftware.com/talks/boundaries) (2012, "functional core, imperative shell")
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | when a test is flaky, someone looks for the source by hand and writes it in the ticket |
    | N2 | every flaky test is classified by source (randomness, time, order, network, environment) in a shared table |
    | N3 | a lint rule or review blocks `datetime.now()`, `random.random()` and fixed `sleep` calls in business code and tests |
    | N4 | the team chooses where to invest (injected clock, fake services) from the measured split of flakiness sources |

    **I measure**: the share of flaky tests whose source is identified and classified (read in the quarantine tickets), and the number of direct calls to the clock or to randomness in business code (read by a lint rule).

## Controlling randomness

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a>

### An explicit seed, a generator passed as a parameter

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

My game gives a random item when the player opens a chest. If the function uses the global generator, I can neither test a specific draw nor replay a player's game: any other code that draws a number shifts the sequence.

Avoid: the draw goes through the global state of the `random` module, shared by the whole program.

``` { .python .ex-bad title="Avoid" }
# Avoid: global generator, the sequence depends on everything that drew before
import random

def open_chest() -> str:
    return random.choice(["sword", "shield", "potion"])
```

``` { .python .ex-good title="Recommended" }
# Good: the generator is a parameter, the caller chooses and keeps the seed
import random

def open_chest(rng: random.Random) -> str:
    return rng.choice(["sword", "shield", "potion"])

# Good: in a test, same seed, same item
def test_open_chest_is_reproducible():
    assert open_chest(random.Random(7)) == open_chest(random.Random(7))
```

In JavaScript, `Math.random()` takes no seed: I use a small seeded generator library (such as `seedrandom`, or a home-made mulberry32-style PRNG) and pass it as a parameter the same way. In NumPy, `np.random.default_rng(seed)` returns an independent generator, to prefer over `np.random.seed()`, which touches the global state.

**When.** Any logic that draws at random and whose result matters: games, sampling, test data generation, A/B split. **Why.** A test can target a specific draw, and a bug replays. **Risks.** The same seed does not give the same sequence if the generator's algorithm changes between two versions of the library: I pin the version (lockfile) and store the version with the seed when I need to replay in the long run. For security (tokens, passwords), never a seeded PRNG: `secrets` in Python, `crypto.getRandomValues` in JavaScript.

:material-book-open-variant: Reference docs: [NumPy, Random Generator](https://numpy.org/doc/stable/reference/random/generator.html) (accessed November 2026)
{ .doc-ref }

### Log the seed to replay a failure

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A seed fixed forever tests a single draw. A different seed on every run explores more cases, provided I **print it**: without it, the failure of run 3 is lost.

``` { .python .ex-good title="Recommended" }
# Good: seed read from the environment to replay, otherwise drawn and printed
import os
import random
import secrets

seed = int(os.environ.get("TEST_SEED", secrets.randbits(32)))
print(f"TEST_SEED={seed}")
rng = random.Random(seed)
```

*pytest-randomly: complements Hypothesis, pytest*
{ .tool-rel }

With pytest, the pytest-randomly plugin does this work for me: it shuffles the test order, resets `random.seed()` to a known value before each test (and Faker and NumPy too if they are installed), and prints the seed at the start of the run.

``` { .text .ex-ref title="Reference · pytest-randomly" }
$ pytest
Using --randomly-seed=1553614239
...
$ pytest --randomly-seed=1553614239   # replays the same order and the same draws
$ pytest --randomly-seed=last         # replays the last run
$ pytest -p no:randomly               # disables the plugin to compare
```

**Risks.** A seed printed in CI logs deleted after 7 days is useless for a bug reported three weeks later: I copy it into the flaky test's ticket.

:material-book-open-variant: Reference docs: [pytest-randomly](https://github.com/pytest-dev/pytest-randomly) (accessed November 2026)
{ .doc-ref }

### One generator per use

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

My game draws a boss's loot and, for the visual effect, the direction of a few confetti pieces. Both use the same generator. An artist adds ten confetti pieces to the victory animation: each piece consumes a number from the sequence, so the loot drawn right after changes. Replays recorded before the update no longer give the same item, and online, a player who turned visual effects off desyncs from the others.

``` { .python .ex-bad title="Avoid" }
# Avoid: one generator for both game logic and visual effects
class Game:
    def __init__(self, seed: int):
        self.rng = random.Random(seed)

    def on_boss_defeated(self):
        spawn_confetti(count=10, rng=self.rng)
        return roll_loot(self.rng)
```

``` { .python .ex-good title="Recommended" }
# Good: one generator per use, visual effects never touch the logic
class Game:
    def __init__(self, seed: int):
        self.loot_rng = random.Random(seed)
        self.fx_rng = random.Random()

    def on_boss_defeated(self):
        spawn_confetti(count=10, rng=self.fx_rng)
        return roll_loot(self.loot_rng)
```

The same principle applies outside games: in a test data generator, one generator for identifiers and another for amounts keeps a new field from shifting every value in the existing tests.

**Risks.** Too many independent generators badly initialized (two uses with the same seed) give identical, hence correlated, sequences: I derive each seed from the main seed (`seed * 31 + 1`, or `numpy.random.SeedSequence.spawn`).

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | tests that use randomness hard-code a seed |
    | N2 | the generator is passed as a parameter in business code, and the seed of each CI run is printed |
    | N3 | a plugin (pytest-randomly) shuffles the order and resets seeds for every test with no human action |
    | N4 | the seeds of failures are collected and replayed automatically to classify a failure as a real bug or a flaky test |

    **I measure**: the share of randomness-related CI failures replayed with their seed (read in the tickets), and the number of calls to the global generator in business code.

## Controlling time

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

### Injected clock

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

The shop shows "Promo running" until December 31 at 11:59 pm. If the rule reads the time itself, its test passes today and breaks on its own on January 1, with nobody touching the code.

``` { .python .ex-bad title="Avoid" }
# Avoid: the rule reads the system time, the test depends on the day it runs
from datetime import datetime, timezone

def is_promo_active(ends_at: datetime) -> bool:
    return datetime.now(timezone.utc) < ends_at
```

``` { .python .ex-good title="Recommended" }
# Good: the time comes in as a parameter, the rule is testable to the minute
from datetime import datetime, timezone

def is_promo_active(ends_at: datetime, now: datetime) -> bool:
    return now < ends_at

# Good: both sides of the boundary, without waiting for December 31
END = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)

def test_promo_ends_at_the_exact_minute():
    assert is_promo_active(END, now=datetime(2026, 12, 31, 23, 58, tzinfo=timezone.utc))
    assert not is_promo_active(END, now=END)
```

In Java, `java.time.Clock` exists for this: the service receives a `Clock`, production passes `Clock.systemUTC()`, the test `Clock.fixed(...)`. In TypeScript, I pass a `now: () => Date` function.

**When.** Any rule that compares a date: expiry, deadline, scheduling, monthly billing. **Why.** Boundary values (the minute before, the minute after, the switch to daylight saving time) become testable in one line. **Risks.** I store and compare in <span class="term" data-term="utc">UTC</span>; a clock injected in local time keeps the daylight saving bugs.

:material-book-open-variant: Reference docs: [Java, java.time.Clock](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/Clock.html) (Java 21, 2023)
{ .doc-ref }

### Freezing the clock in a test

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

When I cannot change the signature (legacy code, a library), I freeze the clock from the outside.

*time-machine: competes with freezegun*
{ .tool-rel }

``` { .python .ex-ref title="Reference · time-machine" }
# Example: banner() calls datetime.now() itself, the test freezes the clock
import time_machine
from datetime import datetime, timezone

@time_machine.travel(datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc), tick=False)
def test_banner_after_the_end():
    assert banner(END) == "Promo over"
```

*Playwright: competes with Cypress, Selenium; complements Checkly*
{ .tool-rel }

In the browser, Playwright replaces the page's `Date`, `setTimeout` and `setInterval` with a clock controlled from the test (the `page.clock` API, available since Playwright 1.45, 2024). I no longer wait two real minutes to see the session expire.

``` { .typescript .ex-ref title="Reference · Playwright, page.clock" }
// Example: the page clock is set before loading, then moved forward two minutes
test('the promo disappears at midnight', async ({ page }) => {
  await page.clock.install({ time: new Date('2026-12-31T23:58:00Z') });
  await page.goto('/promo');
  await expect(page.getByText('Promo running')).toBeVisible();
  await page.clock.fastForward('02:00');
  await expect(page.getByText('Promo over')).toBeVisible();
});
```

In Jest and Vitest, `jest.useFakeTimers()` and `vi.useFakeTimers()` do the same for code running in Node.

**Risks.** A clock frozen with `tick=False` also stops duration measurements: code that waits for "5 seconds elapsed" loops forever. I freeze as little time as possible, and prefer the injected clock when I own the code.

:material-book-open-variant: Reference docs: [Playwright, Clock](https://playwright.dev/docs/clock) (accessed November 2026); [time-machine](https://github.com/adamchainz/time-machine) (accessed November 2026)
{ .doc-ref }

### Time zone, locale and environment

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

The CI runner runs in UTC with an English locale, my machine in Paris time with a French locale. A test that formats "1 234,50 €" or computes "tomorrow" gives two results. I pin these values in one place for everyone:

``` { .typescript .ex-ref title="Reference · playwright.config.ts" }
// Example: what the browser must not choose on its own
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

On the Python side, I run CI with `TZ=UTC` and `LC_ALL=C.UTF-8`, and the tests that depend on a time zone say so in their name and set it themselves.

**Risks.** Pinning everything to a single time zone hides the bugs of the others: I keep one targeted test per risky time zone (a promo end date seen from Tokyo and from Los Angeles), rather than running the whole suite in every time zone.

:material-book-open-variant: Reference docs: [Playwright, Emulation](https://playwright.dev/docs/emulation) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | date tests are fixed by hand when they break at the turn of the year |
    | N2 | business code receives the time as a parameter, and time zone and locale are set in the test configuration |
    | N3 | a lint rule rejects `datetime.now()` and `Date.now()` outside the edge layer |
    | N4 | the team tracks the number of date-related failures around daylight saving changes and the turn of the year, and aims for zero |

    **I measure**: the number of red tests on January 1 and on daylight saving days (read in the CI history), and the number of direct clock calls in business code.

## Controlling order and concurrency

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a>

### Order of tests and collections

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

`test_delete_user` passes alone and fails in the full suite, because `test_create_user`, run before it, leaves a user in the database. It is an <span class="term" data-term="test-order-dependency">order dependency</span>: the test does not set up everything it needs by itself. Shuffling the order on purpose (pytest-randomly does it by default) reveals these dependencies early, and the seed replays the faulty order.

The same problem exists in code:

``` { .python .ex-bad title="Avoid" }
# Avoid: the order of a set of strings changes from one Python run to the next
tags = {"promo", "sales", "xmas"}
assert ", ".join(tags) == "promo, sales, xmas"
```

This test passes or fails depending on the run, because Python randomizes string hashing at every start (the `PYTHONHASHSEED` variable, random by default since Python 3.3): the iteration order of a `set` changes.

``` { .python .ex-good title="Recommended" }
# Good: the order is decided by the code, not by the data structure
tags = {"promo", "sales", "xmas"}
assert ", ".join(sorted(tags)) == "promo, sales, xmas"
```

In SQL, a `SELECT` without `ORDER BY` has no guaranteed order: the same query can come out in another order after a `VACUUM`, a plan change or a parallel read. I always sort on a unique key (`ORDER BY created_at, id`), otherwise two rows with the same date come out in any order.

**Risks.** Setting `PYTHONHASHSEED=0` to make the test pass hides the bug instead of fixing it: production code still runs with random hashing.

:material-book-open-variant: Reference docs: [Python, PYTHONHASHSEED](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONHASHSEED) (accessed November 2026)
{ .doc-ref }

### Wait for a state, not a duration

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

I click "Pay", then wait 2 seconds before checking the confirmation. On my machine the response arrives in 300 ms; on the busy runner, in 2.4 s, and the test fails. A fixed wait is a bet on the machine's speed.

``` { .typescript .ex-bad title="Avoid" }
// Avoid: a fixed duration, too long on my machine, too short on a busy runner
await page.getByRole('button', { name: 'Pay' }).click();
await page.waitForTimeout(2000);
expect(await page.getByTestId('status').textContent()).toBe('Paid');
```

``` { .typescript .ex-good title="Recommended" }
// Good: the assertion retries until the expected state arrives, with a ceiling
await page.getByRole('button', { name: 'Pay' }).click();
await expect(page.getByTestId('status')).toHaveText('Paid', { timeout: 10_000 });
```

For an API or an asynchronous job, `expect.poll` (Playwright) or a polling loop with a ceiling do the same. Details on <span class="term" data-term="auto-wait">auto-waiting</span> and asynchronous jobs are in [Quality and testing](qualite.md#flaky-tests-and-parallelisation).

**Risks.** A ceiling that is too wide (60 s) turns a real slowness bug into a slow but green test: I set the ceiling to what the user would accept.

:material-book-open-variant: Reference docs: [Playwright, Auto-waiting](https://playwright.dev/docs/actionability) (accessed November 2026)
{ .doc-ref }

When the concurrency problem spans several servers (replication, consensus), the answer is a deterministic simulation of the whole system: see [Deterministic simulation of distributed systems](architecture.md#deterministic-simulation-of-distributed-systems).

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | fixed `sleep` calls are removed when someone stumbles on them |
    | N2 | test order is shuffled on every run, every list query has an `ORDER BY`, no `waitForTimeout` in tests |
    | N3 | a lint rule blocks fixed waits; for a critical system, a deterministic simulation runs every night over thousands of seeds |
    | N4 | the team tracks concurrency bugs found in simulation against those found in production, and extends the simulated faults accordingly |

    **I measure**: the number of `sleep` and `waitForTimeout` calls in tests (read by a grep in CI), and the share of flaky tests caused by order or concurrency.

## Isolating the outside world

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#map-of-scales">Scale · Infrastructure</a>

### Network: fakes and cassettes

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

My service calls a test weather API that usually answers in 200 ms and in 8 s on some days, or returns a different temperature on every call. Two ways to take it out of the test:

- a hand-written **<span class="term" data-term="fake-object">fake service</span>** (WireMock, `page.route` in Playwright): I declare the response in the test;
- a **<span class="term" data-term="http-cassette">cassette</span>**: the first run calls the real API and records requests and responses in a file; the next runs replay the file without network.

*VCR.py: partly competes with WireMock; complements pytest-recording*
{ .tool-rel }

``` { .python .ex-ref title="Reference · pytest-recording (VCR.py)" }
# Example: recorded once in cassettes/test_forecast.yaml, then replayed without network
import pytest

@pytest.mark.vcr
def test_forecast_for_paris():
    assert get_forecast("Paris").city == "Paris"
```

``` { .typescript .ex-ref title="Reference · Playwright, page.route" }
// Example: the page always gets the same weather, whatever day the test runs
await page.route('**/api/forecast*', route =>
  route.fulfill({ json: { city: 'Paris', temperature: 12 } }));
```

**When.** A fake service when I want to test error cases (500, slowness); a cassette when the real response is long and I want to keep it faithful. **Risks.** A cassette ages: the API changes, the cassette keeps answering the old format, and the test stays green. I regenerate it on a fixed schedule and keep a contract test or a real nightly test. A cassette can also record an access token: I filter `Authorization` headers before committing it.

:material-book-open-variant: Reference docs: [VCR.py](https://vcrpy.readthedocs.io/) (accessed November 2026); [Playwright, Mock APIs](https://playwright.dev/docs/mock) (accessed November 2026)
{ .doc-ref }

### Pinned dependencies

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

On Monday CI is green; on Tuesday, with no commit, it is red: a transitive dependency published a minor version that changes a behavior. The same sources must give the same result:

- a committed <span class="term" data-term="lockfile">lockfile</span> (`uv.lock`, `package-lock.json`) and an install that respects it (`npm ci`, `uv sync --locked`);
- a base image pinned by digest (`python:3.12-slim@sha256:...`), not by a moving tag;
- a reproducible build, which gives a bit-for-bit identical artifact from the same sources: see [Reproducible builds](gestionnaires-paquets.md#reproducible-builds).

Lockfile details are in [Manifest and lockfile](gestionnaires-paquets.md#manifest-and-lockfile).

**Risks.** Pinning everything also freezes security flaws: I combine pinning with an update bot (Renovate, Dependabot) that proposes new versions as MRs, tested by the same CI.

:material-book-open-variant: Reference docs: [npm, npm ci](https://docs.npmjs.com/cli/commands/npm-ci) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | tests call the real test services, and the team reruns when they are slow |
    | N2 | external services are replaced by fakes or cassettes in MR tests, and the lockfile is committed |
    | N3 | CI rejects an install that does not respect the lockfile, and a real nightly test detects stale cassettes |
    | N4 | the team tracks CI failures with no code change and traces each one to an uncontrolled dependency or service |

    **I measure**: the share of CI failures caused by an external service or an unpinned dependency, over 30 days.

## Making a test suite deterministic

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

### The list of what I pin

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A <span class="term" data-term="deterministic-test">deterministic test</span> leaves nothing for the machine to choose. The list I go through on a new or flaky suite:

| What varies | Where I pin it | Example |
|---|---|---|
| test order | plugin that shuffles with a printed seed | pytest-randomly, `--randomly-seed=last` to replay |
| randomness in the code | generator passed as a parameter, seed per test | `random.Random(seed)`, `faker_seed` |
| time | injected or frozen clock | `now=` parameter, time-machine, `page.clock` |
| time zone, locale, screen size | shared test configuration | `TZ=UTC`, `timezoneId`, `locale`, `viewport` |
| animations and fonts | browser and screenshot configuration | `reducedMotion: 'reduce'`, `animations: 'disabled'` |
| data | each test creates its own data with a unique suffix | see [Test data](conception-tests.md#test-data-builder-object-mother-isolation) |
| external services | fake service or cassette | WireMock, `page.route`, pytest-recording |
| versions | lockfile, image pinned by digest | `npm ci`, `uv sync --locked` |

### Snapshots and golden masters without false reds

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A <span class="term" data-term="snapshot-test">snapshot test</span> compares a whole output (a JSON, a screenshot) to a recorded version. It is only worth something if the output is deterministic: a generated identifier or a creation date that differs on every run makes it red every time, and the team ends up regenerating the snapshot without reading it.

``` { .python .ex-bad title="Avoid" }
# Avoid: the identifier and the date change on every run, the snapshot is always red
def test_create_order_response(client, snapshot):
    assert client.post("/orders", json={"sku": "A1"}).json() == snapshot
```

``` { .python .ex-good title="Recommended" }
# Good: the fields that vary are replaced by stable markers before the comparison
VOLATILE = {"id": "<uuid>", "created_at": "<datetime>"}

def stable(payload: dict) -> dict:
    return {key: VOLATILE.get(key, value) for key, value in payload.items()}

def test_create_order_response(client, snapshot):
    assert stable(client.post("/orders", json={"sku": "A1"}).json()) == snapshot
```

For a screenshot, Playwright masks the moving areas and stops animations:

``` { .typescript .ex-ref title="Reference · Playwright, toHaveScreenshot" }
// Example: the displayed clock is masked, animations are stopped before the capture
await expect(page).toHaveScreenshot('dashboard.png', {
  animations: 'disabled',
  mask: [page.getByTestId('live-clock')],
});
```

**Risks.** Masking too many fields empties the test of its meaning: I mask the value, not the presence of the field, and test the format of the masked field elsewhere ("`id` is a UUID"). Screenshots also depend on the system's font rendering: I generate and compare them in the same Docker image.

:material-book-open-variant: Reference docs: [Playwright, Visual comparisons](https://playwright.dev/docs/test-snapshots) (accessed November 2026)
{ .doc-ref }

### Intentional randomness: reproducible properties and fuzzing

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Property-based testing and fuzzing use randomness **on purpose**, to find cases I would not have written. They stay reproducible:

- Hypothesis keeps the failing examples in a local database (`.hypothesis/`) and replays them first on the next run;
- in CI, the `derandomize=True` setting makes generation deterministic (the same sequence of examples on every run), and `--hypothesis-seed` replays a specific seed;
- a fuzzer or a bot that plays at random prints its seed at the start, like pytest-randomly.

**When.** A varying seed locally and at night, to explore; deterministic generation on MRs, so that a red comes from the code and not from a new draw. **Risks.** Deterministic generation on MRs explores nothing new: the nightly run must keep drawing new seeds, otherwise property-based testing turns into a fixed list of examples.

:material-book-open-variant: Reference docs: [Hypothesis, API Reference (settings, derandomize)](https://hypothesis.readthedocs.io/en/latest/reference/api.html) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | a flaky test is fixed case by case, by looking for what varies |
    | N2 | the list of what I pin is applied in the shared test configuration, and snapshots mask variable fields |
    | N3 | tests run in shuffled order with a printed seed, and every flaky test is replayed with its seed before being classified |
    | N4 | the flaky rate is tracked weekly, and every rise triggers an analysis of the dominant source |

    **I measure**: the <span class="term" data-term="flaky-rate">flaky rate</span> (tests that fail then pass on the same commit, read in the CI JUnit history), and the number of snapshots regenerated per month.

## Determinism by domain

<a class="pill pill-scope pill-scope-all" href="../architecture/#map-of-scales">All scales</a>

The previous sections apply everywhere. In some domains, determinism is no longer test hygiene but a condition for working at all: without it, the product does not work. Each domain has its own rule, explained in the page that already covers that domain.

### The map of domains

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

| Domain | Why it needs determinism | What breaks without it | Where it is explained |
|---|---|---|---|
| video games | the players' machines recompute the same game from the commands alone, and a replay is just a seed and a list of inputs | the game desyncs between two players, the replay shows something other than what happened | [Video games and AI](determinisme-ia.md#video-games-and-ai) |
| embedded and real-time systems | the brake or the airbag must react within a guaranteed delay, every time: it is determinism of **time**, not only of the result | the right answer arrives too late, which amounts to a wrong answer | [Embedded and real-time systems](temps-reel.md) |
| replication and consensus | every copy applies the same operations in the same order and must reach the same state | two replicas diverge with no visible error, and the failover shows other data | [State machine replication](architecture.md#state-machine-replication) |
| critical distributed systems | one seed drives the simulated clock, network and faults, to replay a rare bug | the bug that happens once a month is never reproduced | [Deterministic simulation](architecture.md#deterministic-simulation-of-distributed-systems) |
| durable workflows | the engine rebuilds a workflow's state by replaying its code from the history | the replay fails after a restart and the workflow stays stuck | [Durable workflows](architecture.md#durable-workflows) |
| event sourcing | the state is recomputed by replaying the events | a recomputed view does not give the same balances | [Replaying events without surprises](architecture.md#replaying-events-without-surprises) |
| blockchain | thousands of nodes run the same contract and must all find the same result | nodes no longer agree on the state, the chain splits | [Blockchain](architecture.md#blockchain-running-the-same-contract-everywhere) |
| machine learning | replaying a training run to compare two versions of a model | no way to know whether the model is better or randomness changed | [Training a model reproducibly](donnees-decision.md#training-a-model-reproducibly) |
| scientific and parallel computing | a sum of floats depends on the order of the additions, hence on the number of machines | the same computation on 8 or 64 machines gives two results | [Parallel computing and floating-point sums](donnees-decision.md#parallel-computing-and-floating-point-sums) |
| data pipelines | rerunning one day's processing gives the same result, with no duplicates | a rerun doubles the rows or changes yesterday's numbers | [Replaying a data pipeline](donnees-decision.md#replaying-a-data-pipeline) |
| finance and regulatory reporting | an amount is exact to the cent, and a past report is recomputed identically for an audit | a rounding difference gets the report rejected, the auditor cannot find the declared figure | [Exact computations and replayable reports](reporting-reglementaire.md#exact-computations-and-replayable-reports) |
| builds and supply chain | two builds of the same sources give the same binary, bit for bit | nobody can prove the published binary really comes from those sources | [Reproducible builds](gestionnaires-paquets.md#reproducible-builds) |
| front end with server rendering | the HTML rendered by the server and the browser's first render must be identical | hydration error, a page that flickers or loses its event handlers | [Deterministic rendering and hydration](front-end.md#deterministic-rendering-and-hydration) |
| generative AI, in every domain | the model never answers the same way twice, while tests, documentation, games and medical devices need stable results | flaky tests, contradictory answers to customers, results nobody can re-explain | [Determinism and AI](determinisme-ia.md) |
| writing and recording tests with AI | a test is a judge, it must say the same thing on every run | a self-healing test that passes on the wrong button, test data that changes on every run | [Writing and recording tests with AI](determinisme-ia.md#writing-and-recording-tests-with-ai) |
| information and documentation | two people asking the same question must get the same answer | the assistant gives two different refund periods | [Providing information and documentation](determinisme-ia.md#providing-information-and-documentation) |
| medicine and health | a validated result must be explainable and redoable identically | a model changed without validation, a past exam nobody can re-explain | [Medicine and health](determinisme-ia.md#medicine-and-health) |
| AI agents and skills | the model never answers the same way twice: I separate what can be tested deterministically from what is measured as a rate | a published skill triggers wrongly or breaks on a renamed script | [Testing a skill](ia-capacites.md#testing-a-skill) |

**How to read this map.** The core of this page (seed, clock, order, isolation) applies in every domain. The "Where it is explained" column adds what is specific to the domain: a game's fixed timestep, a real-time task's deadline, a workflow's replay, an amount's rounding.

**Risks.** Copying a recipe from one domain to another without its reason: the fixed point of games has nothing to do in a VAT computation, which needs decimals; the random test order has no equivalent in a durable workflow, where the order is part of the history.

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the team knows whether its domain requires determinism, and why |
    | N2 | the domain's own rule is written in the project conventions (no `now()` in a workflow, amounts as decimals, fixed timestep in the simulation) |
    | N3 | a lint rule, a test or CI enforces that rule with no human review |
    | N4 | the team tracks incidents caused by a lack of domain-specific determinism (desyncs, failed replays, rounding differences) and hardens the rule where they appear |

    **I measure**: the number of incidents per quarter whose cause is a domain-specific determinism break, read in the postmortems.

## Measuring success

I know a practice from this page works when a number has moved, not when it is in place. I record a baseline before (for example 6% of pipelines red because of a flaky test, and 4 tests that break at every turn of the year, example figures), I measure the same thing the same way afterwards, over a window long enough to smooth out noise (one month), and I keep a guard metric that must not degrade: a flaky rate that drops because tests were disabled does not count, so I also track the number of active tests.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| explicit seed and injected clock | share of pipelines red because of a test that passes again with no code change, over 30 days | under 1% | n/a: no external contract |
| logged seeds | share of randomness-related failures replayed with their seed | 100% | n/a: no external contract |
| fake services and lockfile | share of CI failures caused by an external service or a dependency | under 0.5% | n/a: no external contract |

[Take with caution: example values, to set according to the product and its history]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **The `sleep` that fixes it**: I add `sleep(2)` because the test sometimes failed. | The test is slower everywhere, and still fails on the busiest runner. | I wait for a state with a ceiling ([Wait for a state](#wait-for-a-state-not-a-duration)). |
| **The seed hard-coded forever**: I set `random.seed(42)` in every test. | A single draw is tested, and the cases randomness would have found never are. | A varying, printed, replayable seed ([Log the seed](#log-the-seed-to-replay-a-failure)). |
| **`datetime.now()` in the rule**: the promo rule reads the time itself. | The test breaks on its own on January 1, with no code change. | I inject the time ([Injected clock](#injected-clock)). |
| **`PYTHONHASHSEED=0` to make it pass**: I pin hashing instead of sorting. | The test is green, production keeps the random order and the bug. | I sort explicitly ([Order of tests and collections](#order-of-tests-and-collections)). |
| **One generator for everything**: loot and confetti draw from the same sequence. | Adding a visual effect changes the loot, breaks replays and desyncs players. | One generator per use ([One generator per use](#one-generator-per-use)). |
| **The snapshot regenerated without reading it**: it is red on every run because of a date. | The team accepts any change, and the test no longer protects anything. | I replace variable fields with markers ([Snapshots](#snapshots-and-golden-masters-without-false-reds)). |
| **The domain ignored**: I apply testing recipes to a durable workflow, a networked game or a regulatory computation. | The workflow replay breaks, the game desyncs, the recomputed report does not give the same total. | I read the domain's own rule ([Determinism by domain](#determinism-by-domain)). |

## What interviews ask

The typical questions:

- "A test passes locally and fails one time in ten in CI: what do you do?" To answer: I do not rerun in a loop; I name the source (randomness, time, order, concurrency, network, environment), replay with CI's seed and order, then remove the cause instead of adding a `sleep` ([The map of sources](#the-map-of-sources), [Log the seed](#log-the-seed-to-replay-a-failure)).
- "How do you test code that depends on the time or on randomness?" To answer: I pass them as parameters of the core of the code, and only freeze the clock from the outside for code I cannot change ([Push non-determinism to the edges](#push-non-determinism-to-the-edges), [Injected clock](#injected-clock)).
- "Where does determinism matter outside tests?" To answer: I name two or three domains with their concrete reason, such as a durable workflow's replay, a networked game's lockstep or recomputing a regulatory report, and point to each one's rule ([Determinism by domain](#determinism-by-domain)).

What makes a good answer: name the source of variation before the fix, and say the fix's limit (a fixed seed tests a single draw, a cassette ages, a wait ceiling that is too wide hides slowness).

The questions by role, with more detailed answers and worked exercises: [QA Engineer](../entretiens/qa-engineer/questions.md), [Software Engineer](../entretiens/software-engineer/questions.md).

## What to use in which situation

| Situation | I use |
|---|---|
| my raffle test fails one time in six, like an A/B split test | generator passed as a parameter, printed seed |
| my promo rule must stop at 11:59 pm on December 31 and I want to test it today | injected clock, time-machine or `page.clock` as a last resort |
| `test_delete_user` passes alone and fails in the suite | pytest-randomly to reveal the order, replay with `--randomly-seed` |
| my E2E test clicks before the page is ready, on the busy runner only | wait for a state with `expect(...).toHaveText`, never `waitForTimeout` |
| my service calls a slow or changing partner API | fake service (WireMock, `page.route`) or cassette (pytest-recording) |
| CI breaks on a Tuesday with no commit | lockfile, locked install, image pinned by digest |
| I want to replay exactly the game a player reported | [Video games and AI](determinisme-ia.md#video-games-and-ai) |
| my replicated system has a bug that happens once a month | [Deterministic simulation](architecture.md#deterministic-simulation-of-distributed-systems) |
| I want to test an agent skill before sharing it | [Testing a skill](ia-capacites.md#testing-a-skill) |

## Sources

- [Martin Fowler, Eradicating Non-Determinism in Tests (2011)](https://martinfowler.com/articles/nonDeterminism.html)
- [Gary Bernhardt, Boundaries (2012)](https://www.destroyallsoftware.com/talks/boundaries)
- [Python, random (accessed November 2026)](https://docs.python.org/3/library/random.html)
- [Python, Command line and environment, PYTHONHASHSEED (accessed November 2026)](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONHASHSEED)
- [NumPy, Random Generator (accessed November 2026)](https://numpy.org/doc/stable/reference/random/generator.html)
- [pytest-randomly (accessed November 2026)](https://github.com/pytest-dev/pytest-randomly)
- [time-machine (accessed November 2026)](https://github.com/adamchainz/time-machine)
- [freezegun (accessed November 2026)](https://github.com/spulec/freezegun)
- [Java, java.time.Clock (Java 21, 2023)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/Clock.html)
- [Playwright, Clock (accessed November 2026)](https://playwright.dev/docs/clock)
- [Playwright, Emulation (accessed November 2026)](https://playwright.dev/docs/emulation)
- [Playwright, Mock APIs (accessed November 2026)](https://playwright.dev/docs/mock)
- [Playwright, Visual comparisons (accessed November 2026)](https://playwright.dev/docs/test-snapshots)
- [Jest, Timer Mocks (accessed November 2026)](https://jestjs.io/docs/timer-mocks)
- [VCR.py (accessed November 2026)](https://vcrpy.readthedocs.io/)
- [npm, npm ci (accessed November 2026)](https://docs.npmjs.com/cli/commands/npm-ci)
- [pytest-recording (accessed November 2026)](https://github.com/kiwicom/pytest-recording)
- [Hypothesis, Documentation (accessed November 2026)](https://hypothesis.readthedocs.io/)
