# DevX Engineer interview: the exercises

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: DevX engineer, platform engineer, DevOps engineer or SRE, tech lead in charge of tooling.
    - **Uses**: I practise a live exercise where I am asked to speed up a CI pipeline; I want a reference answer for a `doctor` script or a DORA query; I prepare an oral case study, like rolling out an AI coding assistant; I check with the final checklist that my answer forgets neither the measure nor the adoption.

This page gathers practical exercises with detailed worked answers. It complements [DevX Engineer interview: the questions](questions.md). There is no single right answer: what I have here are **concrete reference answers** (CI configuration, scripts, measurement queries, adoption plans) and an oral phrasing.

Each exercise starts with an **In plain words** part: the situation told simply, the words to know before reading the statement, an everyday picture, and what the interviewer is really looking for. If the topic is new to me, I read that part first.

The role aims at improving the daily work of many developers: inner loop, CI/CD, environments, templates, documentation, measurement and adoption. The exercises therefore mix configuration and code with case studies where the hard part is convincing people and measuring.

## How to use these exercises

In a live interview, the interviewer mostly watches **how** I search, not only what I find. For each exercise:

1. I read the statement without looking at the answer.
2. **I ask two or three questions before answering**: "how many developers?", "how many pipelines a day?", "what is already in place?". This shows I start from the users, not from a trendy tool.
3. **I measure before proposing**: I ask for or estimate the starting number (duration, delay, rate). A DevX improvement without a <span class="term" data-term="baseline">baseline</span> cannot be demonstrated.
4. **I think out loud**: I explain what I check and why, even while I write YAML or code.
5. I give a simple solution, then its limits, its maintenance cost and how teams will adopt it.
6. **I end with a lived example**: "in my current job, I cut CI from...". The answers are theoretical; my own experience with numbers is what makes the difference.

The examples are deliberately small to fit in an interview. They are in Python, YAML (GitLab CI, <span class="term" data-term="docker-compose">Docker Compose</span>), SQL (PostgreSQL) and Dockerfile. The tool versions quoted are examples, to check and adapt to the real repository.

## Exercise 1. Halve the duration of a CI pipeline

### In plain words

**The situation.** On every code change, a series of automatic checks starts: that is the pipeline. Here it lasts 28 minutes, so developers wait, switch to something else and lose their train of thought. I must make it twice as short, without making it less reliable, and say how much each step gains.

**Words to know.**

- **CI pipeline**: the series of steps GitLab runs on its own on every push: install, check the style, test, build the image.
- **Job**: one step of the pipeline, run on a separate machine. For example the `lint` job.
- **Runner**: the machine that runs a job. If none is free, the job waits.
- **Critical path**: the longest chain of steps that must happen one after the other. It sets the total duration.
- **Cache**: files kept from one pipeline to the next, so nothing is downloaded again. For example the Python dependencies.
- **Shard**: a slice of the test suite. With 4 shards, 4 machines each run a quarter of the tests at the same time.

!!! noob "As noob"
    It is a kitchen where a single cook peels, then cooks, then plates, then does the dishes, one task after the other. I put several cooks in parallel on what can happen at the same time, I keep yesterday's peeled vegetables, and I split the biggest task in four. Limit of the picture: adding cooks is useless without enough worktops, like runners. **The total time is the longest line of tasks waiting for each other, not the sum of everything.**

**What the interviewer looks at.** That I measure before touching anything, that I reason about the critical path, and that I name the risks (order-dependent tests, not enough runners).

### Statement

The `my-api` pipeline (Python, about 1,500 tests) takes 28 minutes. Everything is sequential: dependency install (3 min), lint (4 min), tests (15 min), Docker image build (6 min). Developers often rerun the pipeline.

**What I am asked for**, in 30 minutes:

1. The new `.gitlab-ci.yml` file, in GitLab CI.
2. The expected gain of each setting, and the new duration of the critical path.
3. The risks of the change, and how I watch them.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Where do the reruns come from: successive pushes or random failures?" (Mostly successive pushes on the same MR, plus a few tests that fail at random.)
- "Are the given durations measured job by job?" (They are rough averages, nothing is tracked at p95.)
- "How many runners are available, and is Docker-in-Docker allowed?" (At least four shared runners are free most of the time, and Docker-in-Docker is allowed.)
- "Are the dependencies pinned in a lockfile?" (Yes: the project already uses uv, with a committed `uv.lock`.)
- "Can I add a pytest plugin, and when is the image used?" (Yes for the plugin, declared in the development dependencies. The image is pushed to the GitLab registry, and an MR that only touches the documentation does not need it.)

### Expected answer

#### Step 1: measure before changing

Over two weeks, I collect:

- the duration of each <span class="term" data-term="ci-job">job</span>, at p50 and <span class="term" data-term="p95">p95</span>;
- the wait before a <span class="term" data-term="runner">runner</span> picks up the job;
- the failure rate per job, and the rerun rate with no code change;
- the number of pipelines per day, to put a number on the total gain.

These numbers serve as a comparison point, and they keep me from optimizing a job that is not on the <span class="term" data-term="critical-path">critical path</span>.

#### Step 2: the new configuration

The starting configuration, in series: each stage waits for the previous one, so the 28 minutes add up.

``` { .yaml .ex-bad title="Avoid · .gitlab-ci.before.yml" }
--8<-- "devx-engineer/01-ci-pipeline/en/.gitlab-ci.before.yml"
```

The version that parallelizes, caches and splits the tests:

``` { .yaml .ex-good title="Recommended · .gitlab-ci.yml" }
--8<-- "devx-engineer/01-ci-pipeline/en/.gitlab-ci.yml"
```

#### uv and the lockfile

<span class="term" data-term="uv">uv</span> is a Python package and environment manager (written in Rust, by Astral). On its own it replaces `pip`, `venv` and `pip-tools`. It records in the `uv.lock` file the exact version of every dependency, indirect ones included, meaning the libraries my libraries need.

`uv sync --frozen` installs exactly what `uv.lock` says, without ever recomputing it. If `pyproject.toml` and the lockfile no longer match (for example, someone added a dependency without updating the lockfile), the command fails. Without `--frozen`, it would pick new versions without warning, and CI would no longer test the same code as my workstation.

| | `pip install -r requirements.txt` | `uv sync --frozen` |
|---|---|---|
| Installed versions | those of the file; unpinned indirect dependencies are resolved at install time | exactly those of `uv.lock`, indirect ones included |
| Virtual environment | to create yourself (`python -m venv`) | created or updated in `.venv` |
| Extra package in the environment | stays installed | removed, the environment follows the lockfile |
| Speed | sequential downloads and install | global cache and parallel install, much faster [Take with caution: numbers from the vendor Astral, to check on my project] |

#### What each setting brings

| Setting | Effect | Estimated gain (example) |
|---|---|---|
| `needs: []` | lint, tests and image start together, without waiting for a previous stage | the 4 min of lint and 6 min of image leave the critical path |
| cache keyed on `uv.lock` | dependencies are downloaded again only when the <span class="term" data-term="lockfile">lockfile</span> changes | from 3 min to about 30 s |
| `parallel: 4` and pytest-split | tests are spread over 4 <span class="term" data-term="test-shard">shards</span> of similar duration | from 15 min to about 4 min |
| `rules: changes` | the image is built only when code or dependencies change | a documentation MR builds no image |
| `interruptible: true` | a new push cancels the old pipeline | fewer runners busy for nothing |
| `--cache-from` | unchanged Docker layers are reused | from 6 min to 2 or 3 min |

Expected critical path: install from cache, then the longest test shard, about 5 minutes, plus runner wait. Example numbers, to measure.

pytest-split needs to know how long each test takes to make four batches of similar duration. It reads this from a `.test_durations` file, generated by `pytest --store-durations`. If this file is not refreshed now and then, new tests or tests that got slower are badly spread. One shard then finishes well after the others, and it sets the duration of the pipeline.

The YAML is illustrative: image versions, Docker cache options and keywords are to check for the GitLab version in use.

#### Pitfalls to point out

- **Order-dependent tests**: splitting into shards reveals tests that only passed because another test ran before them. I watch the failure rate for two weeks.
- **Cache too wide**: if I keep the whole virtual environment (`.venv`) from one pipeline to the next, a package installed by hand one day stays in it. The tests pass thanks to it, although it is missing from the lockfile, and the error only shows up in production or on a fresh workstation. So I keep only uv's download cache (the files already downloaded), and `.venv` is rebuilt from the lockfile every time.
- **Parallelism without runners**: four shards only help if four runners are free. Otherwise I add waiting.

#### What a DevX Engineer adds

- I turn this pipeline into a **shared CI component**, so other Python repositories get the same gain without copying the file.
- I publish the **before and after**: p95 duration, number of reruns, hours recovered per day for the organization.
- I add a dashboard of CI duration per repository, to spot the next slow ones.

#### Possible oral answer

> "First I measure each job's duration and the runner wait, to find the critical path. Here everything is in series, so I start with `needs` to parallelize lint, tests and image. Then a cache keyed on the lockfile, and I split the tests into four shards. We should go from about 28 to 5 minutes of critical path. I watch order-dependent tests for two weeks, and I turn it into a shared component for the other repositories."

<div class="exec-run" data-exercise="devx-engineer/01-ci-pipeline"></div>

**Read next**: [A fast and reliable CI](../../knowledge/devx.md#a-fast-and-reliable-ci), [Shared, versioned CI component](../../knowledge/devx.md#shared-versioned-ci-component), [Parallelizing without breaking](../../knowledge/qualite.md#parallelising-without-breaking-things), [Python: pip, uv](../../knowledge/gestionnaires-paquets.md#python-pip-uv-poetry-pdm-conda), [Theory of constraints](../../knowledge/culture-entreprise.md#theory-of-constraints)

## Exercise 2. Make a Dockerfile quick to rebuild

### In plain words

**The situation.** A Docker image is the package that holds the application and everything needed to run it. Here, changing a single line of code forces a full reinstall, and the package weighs 1.1 GB. I rewrite the recipe of the image (the Dockerfile) so that it rebuilds fast and gives a lighter image, for the workstation as well as for production.

**Words to know.**

- **Dockerfile**: the recipe of the image, one instruction per line (`FROM`, `COPY`, `RUN`).
- **Layer**: each Dockerfile instruction produces a layer, one floor of the image that Docker keeps in memory.
- **Layer cache**: if an instruction and what it receives have not changed, Docker reuses the layer already built instead of redoing it.
- **Multi-stage build**: a Dockerfile in several named stages, from which I get several images. For example a `dev` target and a `prod` target.
- **`.dockerignore`**: the list of files Docker must not send to the build, like `.git` or `.venv`.
- **Root**: the user with every right. A program running as root can break everything if it is attacked.

!!! noob "As noob"
    The Dockerfile is a stack of filled pancakes: each instruction adds a pancake. If I change one pancake, I must redo all those above it, but not those below. So I put at the bottom what rarely changes (the dependencies), and at the top what changes all the time (my code). **The order of the instructions decides what Docker can reuse.**

**What the interviewer looks at.** That I find the order of the layers as the main cause, then that I also think of size, security (no root) and use in development.

### Statement

Here is the `my-api` Dockerfile. Every one-line code change reinstalls all the dependencies, and the image weighs 1.1 GB. I propose a better version, usable both in development and in production.

``` { .dockerfile .ex-bad title="Avoid" }
# Avoid: all the code is copied before the install, the cache never helps
FROM python:3.12
WORKDIR /app
COPY . .
RUN pip install uv && uv sync
CMD ["uv", "run", "uvicorn", "my_api.main:app", "--host", "0.0.0.0"]
```

The repository holds `pyproject.toml` and `uv.lock` (the test and lint tools are in the development group), the code in `src/my_api/` and the tests in `tests/`. In development, Docker Compose mounts the code into the container.

**What I am asked for**, in 25 minutes:

1. The fixed Dockerfile, with a development target and a production target.
2. The `.dockerignore` file.
3. The problems of the current file, and why my version rebuilds faster.

### Expected answer

#### Problems to point out

- **`COPY . .` before the install**: Docker reuses a layer only if nothing it receives has changed. Here, the `COPY . .` layer receives the whole repository, so the smallest changed line makes it stale. All the layers above it are then redone, the dependency install included. So Docker's layer cache never helps.
- **Full `python:3.12` image**: it contains compilers and tools useless in production. Hence the size.
- **No frozen lockfile**: `uv sync` without `--frozen` may resolve different versions from one build to the next.
- **Development tools in production**: test and lint dependencies end up in the image.
- **Running as root**: the process runs with all rights inside the container.
- **No `.dockerignore`**: `.git`, `.venv` or local files go into the build context.

#### Proposal

``` { .dockerfile .ex-good title="Recommended · Dockerfile" }
--8<-- "devx-engineer/02-dockerfile/en/Dockerfile"
```

And a `.dockerignore`:

``` { .text .ex-good title="Recommended · .dockerignore" }
--8<-- "devx-engineer/02-dockerfile/en/.dockerignore"
```

#### Why it is faster

| Change | Before | After |
|---|---|---|
| One line of code in `src/` | full reinstall of the dependencies | only the last layer is rebuilt |
| Adding a dependency | full reinstall | reinstall, but the `--mount=type=cache` cache avoids downloading everything again |
| Local development | rebuild on every try | `dev` target, code mounted as a volume, automatic reload |

The <span class="term" data-term="multi-stage-build">multi-stage build</span> gives two <span class="term" data-term="docker-image">images</span> from a single file:

- `docker build --target dev` for the workstation, with the test and lint tools;
- `docker build --target prod` for CI and production, without these tools, so lighter.

Both images start from the same dependency layer. Docker builds it only once and reuses it for the other thanks to the <span class="term" data-term="docker-layer-cache">layer cache</span>.

uv options and uv image version to check in their documentation at the time of use.

#### What a DevX Engineer adds

- I provide this Dockerfile in the **service template**, so new services start directly from the right version.
- I add a **Dockerfile linter** (hadolint) to the common CI component, which flags for instance a missing `USER`.
- I measure build time and image size before and after, and publish the result.

#### Possible oral answer

> "The main problem is the layer order: all the code is copied before installing the dependencies, so the cache never helps. I copy the lockfile first, install, then copy the code. I separate a development target and a production target, with a slim image and a non-root user. A code change now rebuilds only the last layer. Then I put this Dockerfile in the template so every new service benefits."

<div class="exec-run" data-exercise="devx-engineer/02-dockerfile"></div>

**Read next**: [Multi-stage image](../../knowledge/kubernetes.md#multi-stage-image-fast-to-rebuild-light-in-production), [Docker: the image](../../knowledge/kubernetes.md#docker-the-image), [Docker Compose and code mounted through a volume](../../knowledge/devx.md#docker-compose-and-code-mounted-through-a-volume), [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates)

## Exercise 3. Write a workstation diagnostic script (doctor)

### In plain words

**The situation.** Newcomers lose hours because their computer is not ready: Docker off, wrong Python version, missing setting. I write a small program, the "doctor", that checks everything at once and says, for each problem, how to fix it. Then I write its tests.

**Words to know.**

- **Doctor**: a diagnostic script that checks the workstation, like `brew doctor` or `flutter doctor`.
- **mise**: a tool that installs, for each repository, the right versions of Python, uv or Node, described in a `mise.toml` file.
- **Environment variable**: a setting the program reads when it starts, like `DATABASE_URL`, the address of the database.
- **Port**: the "door" number on which the API waits for requests, here 8000. Only one program at a time can hold it.
- **Exit code**: the number a program returns when it ends: 0 if all is well, something else if a problem was found. CI uses it to know whether the step succeeded.

!!! noob "As noob"
    It is a pilot's checklist before take-off: fuel, flaps, radio. It repairs nothing, it says what is missing and how to set it, and it goes to the end instead of stopping at the first problem. **The doctor diagnoses and explains, it installs nothing on its own.**

**What the interviewer looks at.** A fix message for each error, tests that do not depend on my machine, and a script that works on a still-empty workstation.

### Statement

Newcomers on `orders-service` spend hours on install errors: Docker not started, wrong Python version, missing environment variable, port already in use. The repository already has a `mise.toml` that pins Python 3.12 and uv, and loads `DATABASE_URL`. Working on it also takes `docker` and `git`, and the API listens on port 8000.

**What I am asked for**, in 30 minutes, in Python:

1. A `doctor.py` script that checks the workstation and says how to fix each problem.
2. Its tests, without depending on the workstation that runs them.
3. The choices I explain: the script's dependencies, automatic install or not.

### Expected answer

#### What the script must do

1. Run a series of independent checks.
2. For each check, print the result **and the fix**.
3. Never stop at the first error: show everything at once.
4. Return a non-zero <span class="term" data-term="exit-code">exit code</span> if a check fails, so it can be used in CI.

#### The role of mise

<span class="term" data-term="mise">mise</span> is a command-line tool that installs, repository by repository, the right tool versions (Python, uv, Node), loads the project's environment variables and runs its tasks, all described in a versioned `mise.toml` file. The doctor relies on it: when a check fails, the suggested fix is often `mise install`.

``` { .toml .ex-ref title="Reference · mise.toml" }
# Example: tool versions pinned for the whole repository
[tools]
python = "3.12"
uv = "0.4.30"

# Example: variables loaded for every command run in the repository
[env]
DATABASE_URL = "postgresql://localhost:5432/orders"

# Example: a task run by mise run setup
[tasks.setup]
run = "uv sync --frozen"
```

With this file, `mise install` installs Python 3.12 and uv 0.4.30, every command run in the repository gets `DATABASE_URL`, and `mise run setup` installs the dependencies.

#### Proposal

``` { .python .ex-good title="Recommended · doctor.py" }
--8<-- "devx-engineer/03-doctor/en/doctor.py"
```

Sample output:

``` { .text .ex-illus title="Illustration · doctor.py output" }
[OK ] Python >= 3.12
[OK ] command `docker`
[OK ] command `uv`
[OK ] command `git`
[KO ] Docker running
       fix: start Docker
[OK ] variable DATABASE_URL
[OK ] port 8000 free

6/7 checks OK
```

#### Tests

``` { .python .ex-good title="Recommended · test_doctor.py" }
--8<-- "devx-engineer/03-doctor/en/test_doctor.py"
```

#### Choices to explain

- **One fix per error**: a "Docker KO" message without a solution sends the newcomer to a colleague.
- **No automatic install in the doctor**: it diagnoses, `mise install` and `mise run setup` install. Keeping the two apart makes the script safe to run at any time.
- **Standard library only**: the script must work before the project's dependencies are even installed.
- **Port 8000 must be free before starting the API**: run while the API is up, the check fails, which is expected.

#### What a DevX Engineer adds

- I run `setup`, then `doctor`, then the tests in a **weekly CI job on a blank image**, to catch a broken setup before the next newcomer.
- I add each new error a newcomer hits as a new check: the script becomes the memory of the problems.
- I turn it into a common template, with checks specific to each repository in a small configuration file.

#### Possible oral answer

> "The doctor runs independent checks, prints everything at once, and gives a fix for each failure. It depends only on the standard library, because it must work on an empty machine. It returns 1 on failure so it can be used in CI. And I run it every week on a blank image, so the setup does not break silently."

<div class="exec-run" data-exercise="devx-engineer/03-doctor"></div>

**Read next**: [Setting up a project in one command](../../knowledge/devx.md#setting-up-a-project-in-one-command), [Development tools: mise, uv](../../knowledge/outils.md#developer-tooling-mise-uv-ruff-yarn), [Onboarding](../../knowledge/devx.md#onboarding)

## Exercise 4. Detect and quarantine flaky tests

### In plain words

**The situation.** Some tests fail at random: I rerun the pipeline and they pass. As a result, one pipeline in five is rerun "just to see", and nobody trusts the tests any more. I must find these tests reliably, then set them aside without hiding them, while their team fixes them.

**Words to know.**

- **Flaky test**: a test that fails then passes without the code having changed.
- **Commit**: a precise version of the code, with a unique identifier. Same commit means same code.
- **JUnit XML**: a standard file format for test results, which pytest can produce.
- **Quarantine**: the test keeps running, but its failure no longer blocks the MR.
- **CODEOWNERS**: a file that says which team is responsible for which folder of the repository.

!!! noob "As noob"
    It is a fire alarm that sometimes rings without smoke. If I unplug it, I will not know when there is a real fire. I keep it on, I log every false alarm, and I stop evacuating the building for it until a technician repairs it. **I set the test aside, but I keep watching it.**

**What the interviewer looks at.** A precise definition ("fails and passes on the same commit"), and a mechanism that does not hide the problem, with an owner and a deadline.

### Statement

In the organization, about one pipeline out of five gets rerun "just to see". The <span class="term" data-term="junit-xml">JUnit XML</span> test reports of every pipeline are available as artifacts. I propose a way to find the flaky tests, then a quarantine mechanism.

**What I am asked for**, in 45 minutes:

1. My definition of a flaky test.
2. A Python collector that reads the JUnit reports, and the SQL query that ranks the flaky tests.
3. A quarantine mechanism for pytest, and the rules around it.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Where can I store the results?" (A PostgreSQL database of the DevX team is available, nothing is collected in it today.)
- "Which test tool do the repositories use?" (pytest everywhere, run with `--junitxml`.)
- "Do we know which team owns each test?" (Yes, every repository has a `CODEOWNERS` file.)
- "Are failed tests rerun automatically?" (No, developers rerun the whole pipeline by hand.)

### Expected answer

#### 1. Define what we look for

A <span class="term" data-term="flaky-test">flaky test</span> is a test that failed **and** passed on the **same commit**. It is the only definition that does not mistake flakiness for a real regression: a regression fails every time on the faulty commit.

#### 2. Collect the results

A small collector reads the JUnit report at the end of each pipeline and writes one row per test into a `test_runs` table. A JUnit XML report is the result format produced by pytest (`--junitxml=report.xml`) and most test tools: one `<testcase>` tag per test, with a `<failure>` tag inside when it fails.

``` { .xml .ex-ref title="Reference · report.xml" }
--8<-- "devx-engineer/04-flaky-tests/en/report.xml"
```

``` { .python .ex-good title="Recommended · collector.py" }
--8<-- "devx-engineer/04-flaky-tests/en/collector.py"
```

Why `defusedxml` and not `xml.etree`, the standard module? The report comes from a pipeline, so from a file I do not fully control. And `xml.etree` is not protected against booby-trapped XML files: a file of a few lines can define a word as ten times another word, itself defined as ten times another, and so on (this is an entity attack). When read, it grows until it fills the memory. `defusedxml` rejects these files, and security scanners like bandit flag `xml.etree` in this case.

#### 3. Rank the flaky tests

``` { .sql .ex-good title="Recommended · flaky_tests.sql" }
--8<-- "devx-engineer/04-flaky-tests/en/flaky_tests.sql"
```

The `owner_team` column comes from a code ownership file (<span class="term" data-term="codeowners">CODEOWNERS</span>) or from the service catalogue. Without an owner, the flaky test will never be fixed. `CODEOWNERS` maps a path to a team, line by line:

``` { .text .ex-ref title="Reference · CODEOWNERS" }
# Example: everything under tests/payments/ belongs to team-core
/tests/payments/  @team-core
```

A test whose file is under `tests/payments/` is therefore assigned to `team-core`.

#### 4. The quarantine mechanism

A `quarantine.txt` file at the root of the repository lists the quarantined tests, one per line, with the related ticket:

``` { .text .ex-illus title="Illustration · quarantine.txt" }
--8<-- "devx-engineer/04-flaky-tests/en/demo_repo/quarantine.txt"
```

The reflex to avoid: skipping the test. It disappears from the report, and nobody sees any more whether it got fixed or hides a real bug.

``` { .python .ex-bad title="Avoid" }
import pytest


# Avoid: skip hides the test, its result shows up nowhere
@pytest.mark.skip(reason="flaky")
def test_cancel_after_payment():
    ...
```

A pytest hook in `conftest.py` instead marks the listed tests as non-blocking:

``` { .python .ex-good title="Recommended · conftest.py" }
--8<-- "devx-engineer/04-flaky-tests/en/demo_repo/tests/conftest.py"
```

The test keeps running, its result stays visible in the report, but it no longer blocks the MR. That is the difference with a `skip`, which hides the problem.

#### Organization rules

| Rule | Why |
|---|---|
| A test in <span class="term" data-term="test-quarantine">quarantine</span> has a ticket and a deadline | otherwise quarantine becomes a graveyard |
| Quarantine is capped, for example 10 tests per repository | to keep the pressure to fix |
| No silent automatic retry as a lasting fix | it hides the flakiness and costs CI time |
| Published indicator: pipelines failed because of a flaky test | to follow the effect over time |

#### What a DevX Engineer adds

- I build the reading of `quarantine.txt` into the **common CI component**, so every repository gets the mechanism for free.
- I publish a ranking per team every week, and highlight the teams that fix tests, not only those that have flaky ones.
- I classify the causes found (order, clock, network, shared data) to write a guide that prevents the next ones.

#### Possible oral answer

> "I define a flaky test as a test that fails and passes on the same commit. I collect the JUnit reports of all pipelines into a table, and a query gives me the ranking. The worst ones go to quarantine: they still run but no longer block, with a ticket and a deadline for the owning team. I put the mechanism in the common CI template and follow the rerun rate every week."

<div class="exec-run" data-exercise="devx-engineer/04-flaky-tests"></div>

**Read next**: [Flaky test](../../knowledge/qualite.md#flaky-test), [Strategy for a flaky test](../../knowledge/qualite.md#strategy-for-a-flaky-test), [Causes of flakiness](../../knowledge/qualite.md#causes-of-flakiness-that-are-not-test-bugs), [Keeping the history](../../knowledge/qualite.md#keeping-the-history), [A fast and reliable CI](../../knowledge/devx.md#a-fast-and-reliable-ci), [Quarantining without blocking](../../knowledge/qualite.md#quarantining-without-blocking)

## Exercise 5. Compute the DORA metrics from the data

### In plain words

**The situation.** Management wants to know whether teams deliver fast and without breakage. Four recognised measures exist for that, the DORA metrics. I write the SQL queries that compute them from the deployment, commit and incident tables, and I say what can skew the numbers.

**Words to know.**

- **DORA metrics**: four delivery measures: how often I deploy, how long a change takes to reach production, what share of deployments causes an incident, and how fast I repair.
- **Lead time**: the time between a commit and its release to production.
- **Incident**: an outage or problem in production, opened then resolved.
- **Rollback**: I put back the previous version because the new one causes a problem.
- **Median**: the middle value when I sort all the numbers. Unlike the average, a few extreme values do not pull it.

!!! noob "As noob"
    It is a car dashboard: speed alone says nothing if the engine warning light is on. The four metrics are read together, two for speed, two for breakage. And a badly wired gauge shows a wrong number without warning. **I compute the four together, and I say where the data can lie.**

**What the interviewer looks at.** Correct queries, but above all the limits I point out: commits grouped in one deployment, unlinked incidents, unfair comparison between teams.

### Statement

I have three PostgreSQL tables fed by the deployment tool and the incident tool. I write the queries that give the four <span class="term" data-term="dora-metrics">DORA metrics</span> per service, over the last 90 days.

``` { .sql .ex-illus title="Illustration · schema.sql" }
--8<-- "devx-engineer/05-dora-metrics/en/schema.sql"
```

In `deployments`, `environment` is `staging` or `production`, and `status` is `success` or `failed`: a rollback is recorded as a new successful deployment. In `incidents`, `deployment_id` stays empty when nobody linked the incident to a deployment, and `resolved_at` stays empty while the incident is open.

**What I am asked for**, in 30 minutes, in SQL (PostgreSQL):

1. One query per metric, with one result per service.
2. The limits of each query, and what can skew the dashboard.

### Expected answer

#### 1. Deployment frequency

``` { .sql .ex-good title="Recommended · deployment_frequency.sql" }
--8<-- "devx-engineer/05-dora-metrics/en/deployment_frequency.sql"
```

#### 2. Lead time for changes

The lead time goes from the commit to its deployment in production. I take the median, not the mean, so a few commits left for weeks on a branch do not skew it.

``` { .sql .ex-good title="Recommended · lead_time.sql" }
--8<-- "devx-engineer/05-dora-metrics/en/lead_time.sql"
```

Limit of this version: a deployment often contains several commits, and the query measures only the last one. Example: a commit written on Monday and another written on Thursday go to production together on Friday. The query sees a one-day lead time (Thursday to Friday), although Monday's commit waited four days. The number shown is therefore too good. To be exact, I link each commit to the first deployment that contains it, by following the Git history. I point this out in the interview: it is exactly the kind of detail that skews a dashboard.

#### 3. Change failure rate

``` { .sql .ex-good title="Recommended · change_failure_rate.sql" }
--8<-- "devx-engineer/05-dora-metrics/en/change_failure_rate.sql"
```

#### 4. Time to restore

``` { .sql .ex-good title="Recommended · time_to_restore.sql" }
--8<-- "devx-engineer/05-dora-metrics/en/time_to_restore.sql"
```

#### Pitfalls to explain

| Pitfall | Consequence | Fix |
|---|---|---|
| Incidents not linked to a deployment | failure rate underestimated | ask for the link in the incident tool, or estimate it by time window |
| Rollbacks counted as successful deployments | inflated frequency | mark <span class="term" data-term="rollback">rollbacks</span> with a dedicated status |
| Comparing teams | unfair ranking, gamed numbers | compare each service with itself over time |
| Mean instead of median | extreme values crush the rest | median, and p90 if needed |
| Manual entry | wrong or missing data | automatic computation from the tools |

#### What a DevX Engineer adds

- I show the four metrics **together**, so nobody pushes speed at the expense of stability.
- I split the <span class="term" data-term="lead-time">lead time</span> into steps (review, CI, wait for deployment) to know where to act.
- I cross-check with the developer survey: a short lead time felt as stressful is not a success.

#### Possible oral answer

> "I compute the four metrics automatically from deployments, commits and incidents, as medians over 90 days. I point out the limits: a deployment contains several commits, and incidents must be linked to deployments. I show the four together, per service, compared with themselves over time, and I split the lead time to know which step to work on."

<div class="exec-run" data-exercise="devx-engineer/05-dora-metrics"></div>

**Read next**: [Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Accelerate](../../knowledge/textes-fondateurs.md#forsgren-humble-and-kim-accelerate-2018)

## Exercise 6. Analyse a developer survey without exposing anyone

### In plain words

**The situation.** Every quarter, developers answer a survey about their daily work (CI, documentation, getting started). I write the script that sums up the answers by team and by question, and shows the trend. The absolute rule: nobody must be able to guess who answered what.

**Words to know.**

- **Favourable share**: the percentage of answers at 4 or 5 out of 5. Example: "62% are satisfied".
- **Anonymity threshold**: below a number of respondents (here 5), I do not show a team's result on its own.
- **Cross-tabulation**: combining several criteria (team, seniority, location). Too many criteria together end up pointing at a single person.
- **Pseudonym**: an identifier that replaces the name, like `r-042`. It hides the name, but not necessarily the person.
- **Change in points**: the gap between two percentages. From 29% to 41% is +12 points.

!!! noob "As noob"
    It is the secret ballot of a club. If a polling station has only two voters, publishing its result reveals their votes. So I count those ballots in the overall total, without showing the station on its own. **A published result must never let anyone point a finger at someone.**

**What the interviewer looks at.** That I set the anonymity rules before writing code, that I test them, and that the report leads to actions.

### Statement

The quarterly survey has just closed: 180 answers, 12 questions scored from 1 to 5, a team column. I write a script that produces, for each team and each question, the share of favourable answers and the change since the previous quarter, without ever making it possible to recognize a person.

**What I am asked for**, in 40 minutes, in Python:

1. The script that computes the favourable share per team and per question, and the change.
2. The tests of the anonymity rule.
3. An example of the report for the organization.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "What shape are the answers in?" (One line per person and per question: a pseudonymous `respondent_id`, the team, the question and the score.)
- "Is there other information about the respondents?" (Yes: seniority, location, and a free-text question at the end.)
- "How big are the teams?" (From 3 to 20 people, and several teams have fewer than 5 respondents.)
- "Do I have the previous quarter's results?" (Yes, already aggregated per team and per question. One question is new this quarter, and the DevX team sped up the CI during the quarter.)
- "Who will see the results?" (The whole organization. The raw answers stay with the DevX team.)

### Expected answer

#### Rules to set before writing code

- **Favourable share rather than mean**: the share of 4s and 5s reads more easily ("62% are satisfied") and does not hide a team split in two.
- **<span class="term" data-term="anonymity-threshold">Anonymity threshold</span>**: a team with fewer than 5 respondents is not shown on its own. Its answers count in the organization total.
- **No fine cross-tabulation**: team, seniority and location together let someone find a person. I show only one criterion at a time.
- **Raw answers do not leave the DevX team**, and free-text answers are reviewed to remove identifying details.

#### Proposal

``` { .python .ex-good title="Recommended · survey.py" }
--8<-- "devx-engineer/06-survey/en/survey.py"
```

#### Tests

``` { .python .ex-good title="Recommended · test_survey.py" }
--8<-- "devx-engineer/06-survey/en/test_survey.py"
```

#### Sample report

Example numbers. Each percentage is the share of favourable answers (4 or 5 out of 5). Change: gap with the previous survey, in points. Last column: number of teams with fewer than 5 respondents, hidden to protect anonymity.

| Question | Organization | Change | team-core | team-web | Hidden teams (fewer than 5) |
|---|---|---|---|---|---|
| CI is fast enough for me to stay focused | 41% | +12 pts | 55% | 30% | 2 |
| I find the documentation I need | 48% | +3 pts | 50% | 44% | 2 |
| I can start an unknown project in under an hour | 35% | new | 40% | 22% | 2 |

Reading: CI improves clearly after the quarter's project, setup is the weakest point and becomes the next project.

#### What a DevX Engineer adds

- I publish the summary **within two weeks**, with three actions and their owners, and I say what we do not address.
- I cross each question with a **system measure** (CI duration, setup time) to check that perception and data point the same way.
- I keep **the same questions** from one quarter to the next, otherwise the changes mean nothing.

#### Possible oral answer

> "I compute the share of favourable answers per team and per question, and the change since the previous quarter. A team with fewer than five respondents is never shown on its own, but it counts in the total. I publish the summary within two weeks with three actions, and I cross each question with a system measure."

<div class="exec-run" data-exercise="devx-engineer/06-survey"></div>

**Read next**: [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [SPACE and DevEx](../../knowledge/livraison.md#measuring-developer-experience-space-and-devex), [Anonymization or pseudonymization](../../knowledge/ia-entreprise.md#why-anonymous-mode-is-actually-pseudonymisation)

## Exercise 7. Test a service template and track its drift

### In plain words

**The situation.** The DevX team provides a project model (a template) from which every new service starts. A change to this model produced broken projects, and nobody knows which services have an old version. I set up tests that generate a real project, then a report that lists the services lagging behind.

**Words to know.**

- **Template**: a model project with blanks to fill in (service name, team, Python version).
- **Copier**: the Python tool that fills these blanks and generates the project. It can also apply the template's later changes (`copier update`).
- **Drift**: the gap between a service's template version and the latest published version.
- **SemVer**: a way of numbering versions, `major.minor.patch`, like `4.2.0`. The major changes when something breaks.
- **Matrix** (`parallel: matrix`): GitLab runs the same job several times, once per combination of settings.
- **Renovate**: a bot that opens MRs on its own to update dependencies.

!!! noob "As noob"
    The template is a developer's standard house plan, reused for every house. To know whether the plan is good, I do not reread it: I build a show house and check that the doors close. And I keep the list of houses built from an old plan, to offer them the improvements. Limit of the picture: software, unlike a house, can be updated afterwards. **I test the template by what it produces, and I measure who stayed behind.**

**What the interviewer looks at.** That I treat the template as a tested product, and that I reduce drift at the source instead of only measuring it.

### Statement

The DevX team maintains a <span class="term" data-term="copier">Copier</span> template `python-service-template`, used by 35 services. Two problems: a recent template change generated projects whose tests did not pass, and nobody knows which services use an old version. I propose the template's CI and a drift report.

**What I am asked for**, in 40 minutes:

1. The template's CI, in GitLab CI, that proves a generated project works.
2. A Python script that lists the services lagging behind.
3. How I reduce the drift afterwards.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which questions does the template ask?" (Three: the service name, the owner team and the Python version, 3.11 or 3.12. Only the Python version changes the generated files.)
- "How is the template versioned?" (With SemVer tags `vX.Y.Z`. The latest published version is 4.2.0.)
- "Do I have access to every service repository?" (Yes, they are cloned in `~/src/all-repos`, and each one keeps the `.copier-answers.yml` file written by Copier.)
- "Does a dependency update bot already run?" (Yes, Renovate, on every repository.)

### Expected answer

#### 1. Test the template by generating a real project

Copier is a Python tool that generates a project from a template repository and the answers to a few questions (service name, team, Python version). It can also replay later template changes into an already generated project (`copier update`).

The only proof a template works is a generated project whose CI passes. The job generates a project with default answers, then runs its checks.

``` { .yaml .ex-good title="Recommended · template .gitlab-ci.yml" }
--8<-- "devx-engineer/07-template-drift/en/template/.gitlab-ci.yml"
```

With `parallel: matrix`, GitLab runs the same job once per listed value: here once with Python 3.11 and once with Python 3.12. I only list the answers that change the generated files. The service name only changes some text, so one value is enough. If later the template offers an option that adds files (a database, a worker), it must also get its line in the matrix, otherwise those files are never tested.

#### 2. Measure the drift

Copier writes into each project a `.copier-answers.yml` file, which contains `_commit`, the template version used. A script reads this file in each repository and compares it with the latest published version.

``` { .yaml .ex-ref title="Reference · .copier-answers.yml" }
--8<-- "devx-engineer/07-template-drift/en/repos/orders-service/.copier-answers.yml"
```

``` { .python .ex-good title="Recommended · drift_report.py" }
--8<-- "devx-engineer/07-template-drift/en/drift_report.py"
```

Usage on a folder where all repositories are cloned:

``` { .bash .ex-illus title="Illustration" }
# Example: drift report against version 4.2.0 of the template
python drift_report.py ~/src/all-repos 4.2.0
```

#### 3. Reduce the drift

| Lever | Effect |
|---|---|
| Move out of the template what changes often (CI, logging) into versioned building blocks | updates arrive through <span class="term" data-term="dependency-update-bot">Renovate</span>, without `copier update` |
| One automatic `copier update` MR per service at each major version | the team reviews and merges, instead of redoing the work |
| Show the template version in the service catalogue | the drift becomes visible to everyone |
| Keep a changelog of the template | the team knows what it receives |

#### What a DevX Engineer adds

- I set a simple goal: **90% of services less than one major version** behind the template, tracked every month.
- I treat <span class="term" data-term="template-drift">drift</span> as a signal: a service that always refuses updates may have a need the template ignores.
- I limit <span class="term" data-term="scaffolding">scaffolding</span> to what really cannot be shared.

#### Possible oral answer

> "I test the template like a product: CI generates a project for each important combination of answers and runs its tests. For the drift, I read the template version recorded in each repository and compare it with the latest one. Then I reduce the drift by moving out of the template what changes often, and by opening automatic update MRs."

<div class="exec-run" data-exercise="devx-engineer/07-template-drift"></div>

**Read next**: [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Shared, versioned CI component](../../knowledge/devx.md#shared-versioned-ci-component), [Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies), [Developer portal and catalogue](../../knowledge/devx.md#developer-portal-and-catalogue)

## Exercise 8. Prepare the removal of an internal library

### In plain words

**The situation.** An old internal library has nobody left to maintain it, and it prevents the move to Python 3.12. It must be removed from every service that uses it. I first count precisely who uses it and how, then I prepare the schedule and the message to the teams.

**Words to know.**

- **Internal library**: shared code, written by the company, that services import (`import legacy_config`).
- **Syntax tree** (AST): the structure of the code as Python understands it: this is an import, this is a function call. More reliable than a text search.
- **Codemod**: a script that changes code automatically in many repositories, for example to replace an import.
- **Deprecation**: announcing that a tool will disappear, with a date, before removing it.
- **Lint rule**: an automatic check of the code, here a ruff rule that rejects the new import.
- **Hyrum's law**: when enough people use a tool, someone ends up depending on each of its details, even those never meant for it.

!!! noob "As noob"
    It is closing an old road. I first count the cars that take it and where they come from, I announce the closing date, I put up a sign that forbids new access, and I personally guide the last residents to the new road. **I do not just remove a tool: I lead its users to the next one.**

**What the interviewer looks at.** A reliable inventory (not a plain `grep`), a realistic schedule, and the fact that the team removing the tool carries most of the work.

### Statement

The internal library `legacy_config` has no maintainer left and blocks the move to Python 3.12. It is said to be used by "about sixty services". All repositories are cloned in one folder. I write an inventory script, then propose the removal plan.

**What I am asked for**, in 45 minutes:

1. A Python script that inventories the usages of `legacy_config`, function by function.
2. The removal plan, with its timeline.
3. The announcement message to the teams.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Does the replacement already exist?" (Yes. `load` and `get_secret` have a direct equivalent in the new library, the other functions do not.)
- "What is the deadline?" (We are in early October. The move to Python 3.12 is planned for May, so `legacy_config` must be gone by April 30 at the latest.)
- "Who does the migration work?" (The DevX team, `team-devx`, which can open MRs in every repository.)
- "Do all repositories use ruff?" (Yes, with a shared ruff configuration.)

### Expected answer

#### 1. Inventory with the syntax tree, not with a regex

A text search on `legacy_config` also finds comments and strings, and misses `import legacy_config as cfg` followed by `cfg.load()`.

``` { .bash .ex-bad title="Avoid" }
# Avoid: counts comments and misses cfg.load() after an aliased import
grep -rn "legacy_config\." ~/src/all-repos --include="*.py"
```

Python's `ast` module reads the real structure of the code.

``` { .python .ex-good title="Recommended · inventory.py" }
--8<-- "devx-engineer/08-library-removal/en/inventory.py"
```

Sample output (example numbers):

``` { .text .ex-illus title="Illustration · inventory.py output" }
57 repositories use legacy_config
  load                 212 usages
  get_secret           97 usages
  reload               6 usages
  _parse_env           3 usages
```

The last line illustrates <span class="term" data-term="hyrum-law">Hyrum's law</span>. `_parse_env` starts with an underscore: in Python, that is the convention for "internal function, do not use it outside the library". Three repositories use it anyway. Nobody would have thought of planning a replacement for it, so without the inventory, these three services would have broken on removal day.

#### 2. The removal plan

| Step | When | Action | Measure |
|---|---|---|---|
| Announcement | month 0 | migration page, end date, `DeprecationWarning` on import | announcement read by each owning team |
| Automatic migration | month 1 | <span class="term" data-term="codemod">codemod</span> for `load` and `get_secret`, one MR per repository | MRs open, CI green |
| Freeze | month 2 | <span class="term" data-term="lint-rule">lint rule</span> that rejects any new import | zero new usage |
| Support | months 3 to 5 | pairing with the remaining teams, `reload` and `_parse_env` cases | remaining repositories |
| Shutdown | month 6 | repository archived, package removed from the internal registry | zero remaining repository |

The freeze is written with ruff's `banned-api` rule (code `TID251`), in each repository's `pyproject.toml` or in the shared ruff configuration:

``` { .toml .ex-good title="Recommended · pyproject.toml" }
--8<-- "devx-engineer/08-library-removal/en/pyproject.toml"
```

A new import then fails CI:

``` { .text .ex-ref title="Reference · ruff output" }
$ ruff check --output-format=concise .
src/my_api/settings.py:3:8: TID251 `legacy_config` is banned: removed on April 30, see the migration guide
```

One problem: the rule also rejects the imports already there, so all 57 repositories would fail at once. I run `ruff check --add-noqa .` once, which adds the comment `# noqa: TID251` ("ignore this rule here") at the end of each existing line. Old usages pass, and only new ones block CI. Exact message format to check for the ruff version.

#### 3. The announcement message

``` { .markdown .ex-illus title="Illustration · announcement" }
**legacy_config will be removed on April 30**

Why: no maintainer left, and it blocks Python 3.12.

What changes for each team:
- A service that only uses `load` and `get_secret` (50 services out of 57)
  receives an automatic MR in November. Reviewing it is enough.
- For the other services, team-devx contacts the team to migrate together.

Migration guide: https://docs.example.com/migrate-config
List of affected services: https://dashboard.example.com/legacy-config
Questions: #devx channel
```

#### What a DevX Engineer adds

- **I bear the migration cost**: the team retiring the tool writes the codemod and opens the MRs, not each team on its own.
- I keep a **public board** of the remaining repositories, updated automatically by the inventory script.
- I draw the lessons: the new library has an owner, a clear public interface and a written <span class="term" data-term="deprecation">deprecation</span> policy.

#### Possible oral answer

> "I start with a reliable inventory using the syntax tree, not a regex, to know which repositories use which functions. That tells me what a codemod can migrate automatically and what needs support. I announce a five-step schedule, I open the MRs myself, I freeze new usages with a lint rule, and I help the last teams directly."

<div class="exec-run" data-exercise="devx-engineer/08-library-removal"></div>

**Read next**: [Large-scale migrations](../../knowledge/devx.md#large-scale-migrations), [Codemod example](../../knowledge/devx.md#codemod-example-changing-an-import-in-48-repositories), [SemVer and deprecation](../../knowledge/devx.md#semver-the-contract-of-an-internal-library-cli-or-component), [Hyrum's law](../../knowledge/lois-et-principes.md#hyrums-law), [Freezing new usages of a deprecated module](../../knowledge/devx.md#freezing-new-usages-of-a-deprecated-module)

## Exercise 9. Measure the usage of an internal CLI without monitoring developers

### In plain words

**The situation.** The DevX team provides a command-line tool, `devx`, and does not know which commands are used, which are slow or crash. I want the tool to send a little information on each use. But developers must not feel watched, and the tool must never become slower or crash because of this measure.

**Words to know.**

- **CLI**: a program used by typing commands in a terminal, like `devx env-create`.
- **Usage telemetry**: the information a tool sends about how it is used: which command, how long, success or failure.
- **Personal data**: any information that leads back to a person: name, email, machine name.
- **Opt-out**: collection is on by default, but anyone can switch it off simply.
- **p95**: the duration under which 95% of the runs finish. It shows the slow cases the average hides.

!!! noob "As noob"
    It is a footfall counter at the entrance of a park: it counts how many visitors take each path and how long they stay, without taking a picture of anyone. And the gate must never jam because the counter is broken. **I measure the tool, not the people, and the measure never gets in the user's way.**

**What the interviewer looks at.** Collection rules set before the code, and a send that can neither fail nor slow down the command.

### Statement

The DevX team maintains an internal CLI `devx` (create an environment, run the tests, open a service's dashboard). We want to know which commands are used, how long they take and which ones fail. I propose a <span class="term" data-term="usage-telemetry">usage telemetry</span> acceptable to developers, and its code.

**What I am asked for**, in 40 minutes:

1. The collection rules: what is sent, and what is never sent.
2. The Python code that measures each CLI command.
3. An SQL query on the collected data, and the decisions it supports.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which language is the CLI written in?" (Python. The current version is 1.8.0.)
- "Is there a service to receive the events?" (Yes, an internal API `https://telemetry.example.com/v1/events` that stores each event in a PostgreSQL table `cli_events`, with its reception date `received_at`.)
- "Does the CLI know the person's team?" (Yes, the team is in the CLI configuration file.)
- "Who must approve the collection?" (The security and data protection teams want to be consulted. They do not require each developer's prior consent if no personal data is sent.)

### Expected answer

#### Rules before the code

| Rule | Why |
|---|---|
| No personal data: no name, no email, no machine name | we measure the tool, not the people |
| No arguments or paths | they may contain project names, secrets |
| Team only, read from the configuration | enough to prioritize, not enough to identify |
| Simple, documented <span class="term" data-term="opt-out">opt-out</span> | trust matters more than completeness |
| Telemetry never makes the command fail or slow down | otherwise it degrades the experience it wants to measure |
| Data published to developers | they see what is collected and what for |

#### Proposal

``` { .python .ex-good title="Recommended · telemetry.py" }
--8<-- "devx-engineer/09-cli-telemetry/en/telemetry.py"
```

Usage:

``` { .python .ex-illus title="Illustration" }
# Example: a CLI command followed by the telemetry
@tracked("env-create", team=config.team)
def env_create(service: str) -> int:
    """Create a preview environment for a service."""
    ...
    return 0
```

A limit of this version: sending waits at most 0.5 seconds for the server's answer. If the server is slow, each command therefore takes half a second more, and that is noticeable. A sturdier version does not make the user wait: it writes the event to a local file and sends it on the next run, or it hands the sending to a separate process running in the background.

#### What we get out of it

Sample query on the collected events:

``` { .sql .ex-good title="Recommended · command_usage.sql" }
--8<-- "devx-engineer/09-cli-telemetry/en/command_usage.sql"
```

| Command | Runs | Teams | p95 | Failures | Decision (example) |
|---|---|---|---|---|---|
| `test` | 9,400 | 18 | 42 s | 3% | nothing to do |
| `env-create` | 610 | 7 | 6 min | 21% | priority project: slow and fragile |
| `dashboard` | 35 | 2 | 1 s | 0% | candidate for removal |

Over the last 30 days. Runs: number of times the command was launched. Teams: number of teams that launched it. p95: duration under which 95% of runs finish. Failures: share of runs that ended in error.

#### What a DevX Engineer adds

- I write the **"what the CLI collects" page** before the first event is sent, with the exact example of an event.
- I validate the setup with the security and data protection teams, even without personal data: it is easier before than after.
- I use this data to **remove** commands, not only to add them.

#### Possible oral answer

> "I collect the bare minimum to improve the tool: command, duration, exit code, version, system, team. Never a name, nor arguments. Sending can neither fail nor block the command, and an opt-out is documented. With this data, I see that `env-create` is slow and fails one time in five: that is the next project."

<div class="exec-run" data-exercise="devx-engineer/09-cli-telemetry"></div>

**Read next**: [Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Measuring an AI assistant's usage in a team](../../knowledge/ia-entreprise.md#measuring-ai-assistant-usage-in-a-team), [Leaving the choice to each person](../../knowledge/ia-entreprise.md#letting-each-person-choose), [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Usage telemetry for an internal tool or CLI](../../knowledge/devx.md#usage-telemetry-for-an-internal-tool-or-cli)

## Exercise 10. Case study: rolling out an AI coding assistant

!!! info "Exercise written in November 2026"
    The studies quoted and the compatible tools change fast: numbers and names to check at the time of reading.

### In plain words

**The situation.** Management wants to buy an AI coding assistant for 200 developers, and the vendor promises 55% more productivity. I must propose a one-quarter trial, say how I will measure whether it really helps, and set in advance what will lead to rolling it out, adjusting or stopping.

**Words to know.**

- **AI coding assistant**: a tool that suggests code while I type, or writes and changes code when I ask.
- **Agent mode**: the assistant does not just suggest, it runs commands itself (tests, file changes).
- **Pilot**: a trial on a few teams before deciding for everyone.
- **Comparison group**: similar teams without the tool, to see what would have changed anyway.
- **Usage policy**: a page of rules: what is never sent to the tool, who reviews the code it produces, what an agent is allowed to do.

!!! noob "As noob"
    It is testing a new fertiliser. If I only put it on the best fields, and do not look at the neighbouring fields without fertiliser, I cannot tell whether the harvest comes from the fertiliser or the weather. The number printed on the bag is worth less than my own trial. **I compare teams with and without the tool, and I decide on my numbers, not the vendor's.**

**What the interviewer looks at.** The frame set first (data, contract, agent rights), measures that do not stop at speed, and a critical reading of the vendor's number.

### Statement

Management wants to equip the 200 developers with an <span class="term" data-term="ai-coding-assistant">AI coding assistant</span> and asks the DevX team for a one-quarter rollout plan, with a final recommendation: generalize, adjust or stop. The vendor claims "55% more productivity".

The rollout runs from January to March 2027. Among the teams: `team-core` (back end), `team-web` (front end), `team-data` and `team-legacy` (an old application). The forge data is exported every night into a PostgreSQL table `merge_requests` (team, open and merge dates, lines added and deleted), incidents are tracked in a dedicated tool, and a developer survey runs every quarter.

**What I am asked for**, in 45 minutes, orally, with a one-page handout:

1. The one-quarter plan, with the choice of pilot teams.
2. The measures that will tell whether the tool helps, and an example query.
3. My reading of the vendor's figure, and the grid that leads to the final recommendation.

### Expected answer

#### 1. Questions to ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Which data does the vendor keep, and is it used for training? Does the contract say so? (The enterprise contract excludes training on our code. The retention period is still to be confirmed with the legal team during the framing.)
- Which repositories are excluded (code under client contract, historical secrets)? (The repositories under client contract, and those that had secrets in their history.)
- Does the tool offer an agent mode that runs commands? With which rights? (Yes, this mode exists and can be turned off. It is up to me to propose its rights.)
- What budget, and which decision does management want to make at the end of the quarter? (The budget covers the 200 licences for one year. At the end of March, management wants to decide whether to generalize, adjust or stop.)

#### 2. The plan over a quarter

```mermaid
gantt
    title Rolling out the AI assistant
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Frame
    Contract, data, usage policy          :a1, 2027-01-04, 14d
    section Pilot
    Baseline of the pilot teams           :a2, 2027-01-04, 14d
    Pilot with 4 varied teams             :a3, after a1, 42d
    Practice sessions per language        :a4, after a1, 42d
    section Decision
    Analysis and recommendation           :a5, after a3, 14d
```

Choice of pilot teams: a back-end team, a front-end team, a data team and a team on old code. A pilot limited to the most enthusiastic volunteers always overestimates the gain.

#### 3. The measures

| Indicator | Source | Why |
|---|---|---|
| Median lead time | forge and deployments | effect on the real flow |
| Change failure rate | incident tool | speed must not degrade stability |
| Median MR size, review time | forge | generated code that is barely reviewed inflates MRs |
| Perception (3 questions out of 5) | survey | adoption and comfort |
| Weekly usage per team | vendor statistics | adoption, not productivity |

Comparison: each pilot team with its own previous quarter, and with similar teams without the tool, the <span class="term" data-term="comparison-group">comparison group</span>.

Sample query for MR size:

``` { .sql .ex-good title="Recommended · mr_size.sql" }
--8<-- "devx-engineer/10-ai-assistant/en/mr_size.sql"
```

#### 4. Reading the vendor's number

Two studies give opposite results:

- **The vendor's number, 55%**, comes from a controlled experiment on a short task: writing an HTTP server in JavaScript. It was released as a preprint in 2023 by researchers linked to the vendor [Take with caution: a single task, authors linked to the vendor, not peer-reviewed at the time of publication]. A short, isolated task looks little like real work in a large existing repository.
- **A METR study (July 2025)** followed 16 experienced open source developers, in their own repositories. It measured a 19% slowdown, while the participants thought they had saved time [Take with caution: small sample, early-2025 tools]. So the feeling alone is not enough either.

Conclusion: no external number replaces a measure on our own flow.

#### 5. The decision grid

| Result after the pilot | Recommendation |
|---|---|
| Lead time down, failure rate stable, positive perception | generalize, with the training and the <span class="term" data-term="ai-usage-policy">usage policy</span> |
| Lead time down, failure rate or MR size up | adjust: review rules, MR size, training, then a new measure |
| No measurable effect, positive perception | generalize only if the cost is low, presenting it as a comfort tool |
| No effect and neutral or negative perception | stop or change tools |

#### What a DevX Engineer adds

- A **one-page usage policy**, ready before the pilot: forbidden data, mandatory human review, limited rights for agents. Four headings are enough:
    1. **Data**: what must never be pasted or sent (secrets, personal data, code under client contract).
    2. **Tools and rights**: allowed tools, what an agent may run, on which repositories.
    3. **Review and accountability**: all generated code goes through human review, the MR author stays accountable for it.
    4. **Reporting a problem**: who to contact in case of a leak or unexpected behaviour.
- **Instruction files in the repositories** (test commands, conventions), useful to the assistant as well as to newcomers. An `AGENTS.md` file at the root, read by several assistants (list of compatible tools to check):

    ``` { .markdown .ex-illus title="Illustration · AGENTS.md" }
    # orders-service
    ## Commands
    - Tests: `uv run pytest`
    - Lint: `uv run ruff check . && uv run ruff format --check .`
    ## Conventions
    - No raw SQL outside `src/orders/repository.py`.
    ```

- An honest report, even if the result is disappointing: that is what makes the next recommendation credible.

#### Possible oral answer

> "First I set the frame: data, contract, agent rights. Then a six-week pilot with four varied teams, baselines, and a comparison group. I measure lead time, failure rate, MR size and perception, not the suggestion acceptance rate. The 55% figure comes from an isolated task: I do not use it to decide. At the end, a grid says in advance what leads to generalizing, adjusting or stopping."

<div class="exec-run" data-exercise="devx-engineer/10-ai-assistant"></div>

**Read next**: [AI coding assistants](../../knowledge/devx.md#ai-coding-assistants), [Writing an effective instructions file](../../knowledge/ia-agents.md#writing-an-effective-instructions-file), [What the AI Act changes for a dev team](../../knowledge/ia-entreprise.md#what-it-changes-for-a-dev-and-qa-team), [Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data), [Proving a tool's value with a pilot](../../knowledge/devx.md#proving-a-tools-value-with-a-pilot)

## Preparation checklist for a live exercise

Before wrapping up an answer, I check that I covered:

- [ ] **Users**: did I say which developers are affected, and how many?
- [ ] **Baseline**: did I ask for or estimate the current number?
- [ ] **Minimal solution**: did I propose a concrete approach, the lightest one that is enough?
- [ ] **Risks**: did I talk about security, personal data, reliability or cost when relevant?
- [ ] **Tests**: did I explain how to check that the tool or configuration works, and keeps working?
- [ ] **Adoption**: did I say how teams will discover, try and migrate, without needless mandates?
- [ ] **Measuring the result**: did I define how to prove the gain?
- [ ] **Maintenance**: did I say who maintains the solution, and how it avoids ageing?

### If I get stuck during the interview

I can say out loud:

> "I will start by clarifying who is affected and what the starting number is, then propose the simplest solution. Then I will look at the risks, the adoption and how to measure the result."

That beats a rushed answer. For a DevX Engineer, the ability to start from the users, to measure and to get a solution adopted counts as much as the technical solution itself.

### Revision priority if I am short of time

1. Speeding up a CI pipeline ([exercise 1](#exercise-1-halve-the-duration-of-a-ci-pipeline)).
2. Measuring: DORA metrics and developer survey ([exercises 5](#exercise-5-compute-the-dora-metrics-from-the-data) and [6](#exercise-6-analyse-a-developer-survey-without-exposing-anyone)).
3. Flaky tests and quarantine ([exercise 4](#exercise-4-detect-and-quarantine-flaky-tests)).
4. Setup and Dockerfile ([exercises 2](#exercise-2-make-a-dockerfile-quick-to-rebuild) and [3](#exercise-3-write-a-workstation-diagnostic-script-doctor)).
5. Rolling out an AI coding assistant ([exercise 10](#exercise-10-case-study-rolling-out-an-ai-coding-assistant)).
6. Retiring a tool and running a migration ([exercise 8](#exercise-8-prepare-the-removal-of-an-internal-library)).
7. Templates and drift ([exercise 7](#exercise-7-test-a-service-template-and-track-its-drift)).
8. Usage telemetry of an internal tool ([exercise 9](#exercise-9-measure-the-usage-of-an-internal-cli-without-monitoring-developers)).

I do not recite these answers word for word. I use them as structures, then tie them to my own experience: a pipeline I sped up, a tool I got adopted, a migration I led, with my numbers.

## Measuring success

I know my practice works when I solve an exercise against the clock without forgetting the measure or the adoption, not when I have read every answer. Before starting, I write down a **baseline**: I do three exercises cold, timed, and count the checklist boxes I covered. I take **the same measure** a week later on three other exercises. The **guard metric** is the share of my answers that rest on a lived story: if it drops while my speed goes up, I am reciting the answers.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| timed exercise, out loud | minutes to reach a complete, explained solution | 20 minutes at most for a configuration exercise [Take with caution: example duration, depends on the interview format] | n/a: no external contract |
| checklist reread at the end of the answer | checklist boxes covered, out of 8 | at least 7 out of 8, three exercises out of three [Take with caution: example threshold] | n/a: no external contract |
| questions asked before answering | number of clarifying questions asked at the start | at least two in every exercise | n/a: no external contract |
| lived story to conclude | share of exercises concluded with a lived example with numbers | 100% of the exercises in the first five priorities | n/a: no external contract |
| code written without the answer in sight | share of scripts that run first time on the statement's example | three out of four [Take with caution: example value] | n/a: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Coding right away**: I write the YAML as soon as the statement ends. | I may optimize a job off the critical path, and I do not show that I start from the users. | I ask two or three questions and measure first ([How to use these exercises](#how-to-use-these-exercises)). |
| **Caching `.venv`**: I put the whole virtual environment in the CI cache. | A dependency missing from the lockfile goes unnoticed until production. | I cache the download cache, keyed on the lockfile ([Exercise 1](#exercise-1-halve-the-duration-of-a-ci-pipeline)). |
| **Skipping a flaky test**: I mark it `skip` to unblock the MR. | It vanishes from the report and may hide a real concurrency bug. | Non-blocking quarantine, with a ticket and a deadline ([Exercise 4](#exercise-4-detect-and-quarantine-flaky-tests)). |
| **Mean instead of median**: I compute the lead time as a mean. | A few forgotten branches crush the number. | Median, and I point out that a deployment contains several commits ([Exercise 5](#exercise-5-compute-the-dora-metrics-from-the-data)). |
| **Showing a small team**: I publish the results of a three-person team. | Everyone guesses who answered what, and the response rate collapses. | Anonymity threshold, no fine cross-tabulation ([Exercise 6](#exercise-6-analyse-a-developer-survey-without-exposing-anyone)). |
| **Inventorying with a regex**: I look for a library's usages with a text search. | I count comments and miss aliases, so the codemod forgets repositories. | I use the syntax tree ([Exercise 8](#exercise-8-prepare-the-removal-of-an-internal-library)). |
| **Chatty telemetry**: I send the command's arguments and the machine name. | I collect secrets and personal data, and developers switch everything off. | The bare minimum, opt-out, a send that never blocks ([Exercise 9](#exercise-9-measure-the-usage-of-an-internal-cli-without-monitoring-developers)). |
