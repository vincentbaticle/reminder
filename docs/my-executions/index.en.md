# My executions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: anyone preparing a technical interview with the exercises of this site, developer, QA engineer, AI engineer, data analyst, architect.
    - **Uses**: I read the worked answer of an exercise and I want to see its tests pass without installing anything; I change a worked answer on my machine and I want to know whether I broke it; I want to run all the exercises of a role at once before an interview; an exercise needs a real database or a real browser and I want to know how to run it.

The code of the exercises on this site is not only there to be read: it runs. Each runnable exercise has its own folder, with the code of the worked answer and its tests, and the exercise pages show these files as they are. I can run them in two ways: **in the browser**, with a button under the exercise, without installing anything; or **locally**, after cloning the repository, which is required for the exercises that need <span class="term" data-term="docker">Docker</span>.

The rule is simple: everything that can run in the browser runs there. An exercise that needs a real service (a Postgres database, a browser driven by Playwright, a load tool like k6, PHP) is marked "Local, Docker": I clone the repository and run it on my machine.

## Terminology

**<span class="term" data-term="webassembly">WebAssembly</span>**: a program format that browsers run almost as fast as native code. It lets a web page run a program written for a computer, such as the Python interpreter.

**<span class="term" data-term="pyodide">Pyodide</span>**: the official Python interpreter compiled to WebAssembly, with part of its ecosystem (pytest, Pydantic, pandas, DuckDB). It runs the exercises in the browser, on my machine: the code is sent to no server.

**<span class="term" data-term="duckdb">DuckDB</span>**: an SQL database that fits in a library, with no server, and whose SQL is close to PostgreSQL's. The SQL exercises that do not need a real Postgres run on it, in the browser as well as locally.

**Local run**: I <span class="term" data-term="git-clone">clone</span> the repository and run the exercises on my machine with <span class="term" data-term="mise">mise</span>. The exercises marked "Local, Docker" start their services in <span class="term" data-term="container">containers</span>.

**<span class="term" data-term="sli">SLI</span>**, **<span class="term" data-term="slo">SLO</span>**, **<span class="term" data-term="sla">SLA</span>**: the indicator I measure, the target I set, the promise made to a customer; used in [Measuring success](#measuring-success).

## Two ways to run

| | In the browser | Locally |
|---|---|---|
| What I need | a recent browser | Git, [mise](https://mise.jdx.dev/), and Docker for the exercises marked "Local, Docker" |
| What runs | the exercises marked "Browser": Python, pytest, Pydantic, pandas, PyYAML, SQL on DuckDB or SQLite | every exercise |
| Where the code runs | on my machine, in the tab; nothing is sent to a server | on my machine |
| First run | a few seconds and several MB to download (Pyodide), then cached | installing the libraries, once |
| When I use it | I read a worked answer and want to see its tests pass | I change a worked answer, I want to rerun everything, or the exercise needs Docker |

```mermaid
flowchart LR
  F["docs/my-executions/role/exercise<br/>exercise.toml, fr/, en/"] --> P["Exercise page<br/>the code shown is included from these files"]
  F --> C["catalog.json<br/>written when the site is built"]
  C --> B["Button in the page<br/>Pyodide in the browser"]
  F --> L["mise run executions<br/>locally, Docker when needed"]
  F --> CI["GitHub Actions CI<br/>the site is published only if everything passes"]
```

## In the browser

Under each runnable exercise, a box offers **Run in the browser**. On the first click, the page loads <span class="term" data-term="pyodide">Pyodide</span> 0.27.7 from the jsDelivr <span class="term" data-term="cdn">CDN</span>, then the files of the exercise, and runs each step: the tests with <span class="term" data-term="pytest">pytest</span>, then, when there is one, the script whose output is shown in the page, compared with the expected file.

- The code runs in the tab, on my machine. No exercise calls a real AI model or a real API: the AI exercises replay recorded answers.
- The files loaded are those of the page's language: comments and messages are in English here, in French on the French site.
- The library versions used locally are the same as in Pyodide 0.27.7 (`requirements-executions.txt`), so a test that is green here is green there.

## Locally

``` { .bash .ex-ref title="Reference · run the exercises on my machine" }
# Example: clone once, then run all or part of the exercises
git clone https://github.com/vincentbaticle/reminder.git
cd reminder
mise trust
mise run executions                                # every exercise, in French and in English
mise run executions -- ai-engineer                 # one role
mise run executions -- ai-engineer/03 --lang en    # one exercise, one language
mise run executions -- --runtime docker            # only those that need Docker
```

``` { .text .ex-ref title="Reference · output" }
PASS ai-engineer/03-eval-stats [en] pytest
PASS ai-engineer/03-eval-stats [en] python eval_stats.py
...
22 passed, 0 failed, 0 skipped
```

An exercise marked "Local, Docker" is skipped, with a message, when the `docker` command is not found. Docker Desktop, Rancher Desktop, OrbStack or Colima all work; its steps start their own containers.

## The catalog

<div id="exec-catalog" markdown>
The table of exercises appears here when JavaScript is on. Without JavaScript, the list is available locally with `python tools/my_executions.py list`.
</div>

## Adding an exercise

Each exercise is a folder, and the exercise page includes its files instead of copying them: the code shown is therefore always the code that was tested.

``` { .text .ex-ref title="Reference · tree of an exercise" }
docs/my-executions/
└── ai-engineer/
    └── 03-eval-stats/
        ├── exercise.toml        the manifest: title, page, environment, steps
        ├── fr/                  the code with its comments in French
        │   ├── eval_stats.py
        │   ├── test_eval_stats.py
        │   └── output.txt       the expected output of the script, shown in the page
        └── en/                  the same code, comments in English
```

``` { .toml .ex-ref title="Reference · exercise.toml" }
# Example: the manifest of exercise 3 of the AI Engineer role
title.fr = "Comparer deux prompts avec une eval"
title.en = "Compare two prompts with an eval"
page = "entretiens/ai-engineer/exercices"
anchor.fr = "exercice-3-comparer-deux-prompts-avec-une-eval"
anchor.en = "exercise-3-compare-two-prompts-with-an-eval"
runtime = "browser"        # browser, or docker when a real service is needed
packages = []              # Pyodide packages on top of pytest, like "pydantic" or "duckdb"

[[steps]]
run = "pytest"

[[steps]]
run = "python eval_stats.py"
expect = "output.txt"
```

In the exercise page, the code block includes the file, and a box places the button:

```` { .markdown .ex-ref title="Reference · in exercices.en.md" }
``` { .python .ex-good title="Recommended · eval_stats.py" }
;--8<-- "ai-engineer/03-eval-stats/en/eval_stats.py"
```

<div class="exec-run" data-exercise="ai-engineer/03-eval-stats"></div>
````

A `docker` exercise describes its services in a `compose.yaml` in its folder, and its steps are shell commands, such as `docker compose run --rm tests`.

## Measuring success

I know this space is useful when the code of the pages stays right over time. My baseline: before this space, the code of the exercises was copied by hand into the pages, and nothing said whether it still ran. After: every runnable exercise is run by the CI on each push, in French and in English. The guard metric is the CI duration: if it goes above about ten minutes, I move the Docker exercises to a separate job.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| include the code from the tested files | share of the code blocks of runnable exercises included from `docs/my-executions` | 100% of the runnable exercises | n/a: no external contract |
| run the exercises in CI | share of the pushes where every exercise passes | 100%, since the site is not published otherwise | n/a: no external contract |
| run in the browser | share of the runnable exercises that run in the browser | at least 8 out of 10 [Take with caution: example value, depends on the exercises that need a real service] | n/a: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Copying the code into the page**: I paste the worked answer instead of including it. | The page and the tested code drift apart at the first change. | I include the file with `--8<--` ([Adding an exercise](#adding-an-exercise)). |
| **Forgetting a language**: I fix `fr/` and not `en/`. | The English site shows code that no longer matches. | The runner runs both languages by default ([Locally](#locally)). |
| **Calling a real service in a browser exercise**: a test calls an API or a model. | The test fails offline, costs money, or exposes a key. | Recorded answers in the browser; a real service only in a `docker` exercise. |
| **Drifting from Pyodide**: I install a newer version of a library locally. | A test that is green locally fails in the browser. | I keep `requirements-executions.txt` aligned with Pyodide 0.27.7. |
| **Starting a subprocess**: a test starts `python` with `subprocess`. | The browser cannot start processes, the test fails. | I test the function directly, with `monkeypatch` and `capsys`. |

## What interviews ask

- "How do you know the code in your documentation still works?" How I answer: the code shown is included from files tested in CI, never copied ([Adding an exercise](#adding-an-exercise)).
- "How do you run a coding exercise without installing anything?" How I answer: Python compiled to WebAssembly (Pyodide) in the browser, and Docker locally for what needs a real service ([Two ways to run](#two-ways-to-run)).
