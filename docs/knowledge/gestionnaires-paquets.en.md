# Package managers

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: back-end developer, front-end developer, QA engineer, DevOps or platform engineer, security engineer
    - **Uses**: I understand why `npm install` and `npm ci` do not give the same result in CI; I choose between uv, Poetry and pip for a new Python project; I review a merge request that changes a 3,000-line lockfile; I protect dependency installation against a booby-trapped package; I speed up the install step of a pipeline

!!! abstract "Scales"
    The colored badges under the headings say at which scale a notion applies:

    - <span class="pill pill-scope pill-scope-code">Code</span> the classes, functions and modules of one program;
    - <span class="pill pill-scope pill-scope-app">Application</span> one service or application and its internal split;
    - <span class="pill pill-scope pill-scope-system">System</span> several services talking to each other over the network;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> servers, network, zones and clusters, physical or virtual;
    - <span class="pill pill-scope pill-scope-enterprise">Enterprise</span> the whole information system and its organization.

    Details and ambiguous words: [map of scales](architecture.md#map-of-scales).

This page gathers what all package managers have in common (manifest, lockfile, versions, resolution, registries, install security), then compares the tools by language. Other pages cover them from another angle, without repeating what is here:

| Angle | Where to read it |
|---|---|
| pin the project's Python or Node version with mise, and how uv, ruff and yarn fit together | [Developer tooling](outils.md#developer-tooling-mise-uv-ruff-yarn) |
| choose a library (license, maintenance, OpenSSF Scorecard) and scan its known vulnerabilities | [Choosing a dependency](securite.md#choosing-a-dependency), [Example: a dependency scan](securite.md#example-a-dependency-scan) |
| install dependencies in a Docker image without reinstalling everything on each build | [Multi-stage image](kubernetes.md#multi-stage-image-fast-to-rebuild-light-in-production) |
| get hundreds of dependency updates from Renovate accepted | [Large-scale migrations](devx.md#large-scale-migrations) |
| how an attacker compromises the supply chain (xz-utils, dependency confusion) | [Cybersecurity and ethical hacking](cybersecurite.md#supply-chain-attacks) |

:material-swap-horizontal: The tools mentioned on this page: which ones replace each other, which ones combine? See [Complementary or competing](outils.md#complementary-or-competing).
{ .doc-ref }

## Terminology

**Package**: reusable code published with a name and a version number. Example: `requests` 2.32.3 in Python, `react` 18.3.1 in JavaScript.

**<span class="term" data-term="package-registry">Registry</span>**: the server where packages are published and downloaded. Example: PyPI for Python, the npm registry for JavaScript, Packagist for PHP, Maven Central for Java, crates.io for Rust.

**Package manager**: the tool that reads the list of wanted packages, picks the versions, downloads them from the registry and installs them. Example: `npm`, `uv`, `composer`.

**<span class="term" data-term="package-manifest">Manifest</span>**: the hand-written file listing the direct dependencies and the accepted versions. Example: `package.json`, `pyproject.toml`, `composer.json`.

**<span class="term" data-term="lockfile">Lockfile</span>**: the generated file that pins the exact version of every installed package, dependencies of dependencies included. Example: `package-lock.json`, `uv.lock`, `composer.lock`.

**<span class="term" data-term="transitive-dependency">Transitive dependency</span>**: a dependency of my dependency. I did not choose it, but it ships to production with my code.

**<span class="term" data-term="semantic-versioning">Semantic versioning (SemVer)</span>**: the `MAJOR.MINOR.PATCH` convention. Major changes when compatibility breaks, minor when a feature is added, patch for a fix.

**<span class="term" data-term="version-range">Version range</span>**: the manifest rule saying which versions are accepted. Example: `^1.4.0` accepts 1.4.0 and any newer 1.x, not 2.0.0.

**<span class="term" data-term="virtual-environment">Virtual environment</span>**: an isolated folder holding the interpreter and packages of a single project, so two projects do not overwrite each other's versions. Example: the `.venv` folder in Python.

**<span class="term" data-term="sli">SLI</span>**: the indicator I measure. Example: the duration of the install step in CI.

**<span class="term" data-term="slo">SLO</span>**: the team's internal target on that SLI. Example: install takes less than 60 seconds in 95% of pipelines.

**<span class="term" data-term="sla">SLA</span>**: the promise made to a customer by contract, with a penalty, usually looser than the SLO. Internal tooling often has none.

:material-book-open-variant: Reference docs: [Semantic Versioning 2.0.0](https://semver.org/) (version 2.0.0, 2013)
{ .doc-ref }

## The three families of managers

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#map-of-scales">Scale · Infrastructure</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

"Package manager" names three kinds of tools that do different jobs. I often mix them up as a beginner: `brew install node`, `mise use node@22` and `npm install react` all install "something", but on three different floors.

| Family | What it installs | For whom | Examples |
|---|---|---|---|
| system package manager | programs and libraries for the whole machine | the machine, the Docker image | `apt` (Debian, Ubuntu), `dnf` (Fedora, RHEL), `apk` (Alpine), Homebrew (macOS), winget (Windows) |
| tool version manager | a precise version of a language or tool, per project | the project, on every laptop and in CI | mise, asdf, nvm, pyenv |
| language package manager | the libraries my code needs | the project | npm, pnpm, yarn, uv, pip, Poetry, Composer, Maven, Gradle, Cargo, Go modules |

```mermaid
flowchart TB
  S["System: apt, apk, Homebrew<br/>curl, git, libpq, certificates"] --> T["Tool versions: mise, asdf<br/>Python 3.12, Node 22"]
  T --> L["Language: uv, npm, Composer<br/>requests, react, symfony/http-client"]
  L --> C["My code"]
```

!!! noob "As noob"
    In a kitchen, the system manager installs the appliances (oven, fridge), the version manager picks which oven model for each recipe, and the language manager buys the ingredients for one specific dish. **Three floors, three tools: I do not ask the oven to do the shopping.**

**When**: I ask myself the question as soon as a `README` says "install X". **Why**: installing Node with `apt` on one laptop and with `mise` on another gives two different versions, so bugs that exist only for one person. **How**: the system provides only what the language cannot install (C libraries, certificates), tool versions are pinned in `mise.toml`, libraries in the language manifest.

**Risks.** Installing a language library with the system manager (`apt install python3-requests`, `sudo pip install`) mixes it with the one the OS needs: a project update can break a system tool. Since PEP 668 (2021), several distributions refuse `pip install` outside a virtual environment with the `externally-managed-environment` error: I create a `.venv` instead of forcing it with `--break-system-packages`.

:material-book-open-variant: Reference docs: [PEP 668, Marking Python base environments as "externally managed"](https://peps.python.org/pep-0668/) (2021)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | everyone installs languages and tools their own way, through the system, an installer or a version manager |
    | N2 | tool versions are pinned in a file of the repository (`mise.toml`, `.nvmrc`), and all libraries go through the language manager |
    | N3 | CI reads the same version file as the laptops, and a mismatch fails the pipeline |
    | N4 | the team tracks a newcomer's setup time and removes the manual steps that lengthen it |

    **I measure**: the number of manual `README` steps before the first passing test; the number of "works on my machine" tickets per quarter.

## Manifest and lockfile

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

I write in the manifest **what I accept**, the manager writes in the lockfile **what it picked**. Without a lockfile, two installs a week apart give different versions: a transitive dependency publishes a broken release on Tuesday, and Wednesday's pipeline fails although nobody touched the code.

``` { .json .ex-ref title="Reference" }
{
  "name": "orders-front",
  "dependencies": {
    "react": "^18.3.1",
    "date-fns": "~3.6.0"
  }
}
```

The matching lockfile pins the exact version, the download address and a hash of the file (`integrity`), excerpt from `package-lock.json`:

``` { .json .ex-ref title="Reference" }
"node_modules/date-fns": {
  "version": "3.6.0",
  "resolved": "https://registry.npmjs.org/date-fns/-/date-fns-3.6.0.tgz",
  "integrity": "sha512-fRHTG8g/Gif+kSh50gaGEdToemgfj74aRX3swtiouboip5JDLAyDE9F11nHMIcvOaXeOC6D7SpNhi7uFyB7Uww=="
}
```

The hash (illustrative value) lets the manager reject a file that was changed in the meantime on the registry or in transit.

The same pair exists everywhere:

| Language | Manifest | Lockfile | Install exactly the lockfile (CI) |
|---|---|---|---|
| JavaScript (npm) | `package.json` | `package-lock.json` | `npm ci` |
| JavaScript (pnpm) | `package.json` | `pnpm-lock.yaml` | `pnpm install --frozen-lockfile` |
| JavaScript (yarn 4) | `package.json` | `yarn.lock` | `yarn install --immutable` |
| Python (uv) | `pyproject.toml` | `uv.lock` | `uv sync --locked` |
| Python (Poetry) | `pyproject.toml` | `poetry.lock` | `poetry install` then `poetry check --lock` |
| Python (pip) | `requirements.in` | `requirements.txt` generated by `pip-compile` or `uv pip compile` | `pip install --require-hashes -r requirements.txt` |
| PHP | `composer.json` | `composer.lock` | `composer install` |
| Java (Gradle) | `build.gradle.kts` | `gradle.lockfile` (optional) | `--write-locks` then a normal build |
| Java (Maven) | `pom.xml` | no native lockfile: exact versions in `pom.xml` | `mvn dependency:tree` to check |
| Rust | `Cargo.toml` | `Cargo.lock` | `cargo build --locked` |
| Go | `go.mod` | `go.sum` (hashes) | `go mod download` then `go build` |

Options to check on the installed version: their names change from one major version to the next.

``` { .yaml .ex-bad title="Avoid" }
# Avoid: npm install in CI can rewrite the lockfile and install another version than the one tested on the laptop
install:
  script:
    - npm install
```

``` { .yaml .ex-good title="Recommended" }
# Good: npm ci installs exactly the lockfile, and fails if it no longer matches package.json
install:
  script:
    - npm ci
```

**When**: always for an application (service, website, CLI). For a published **library**, I also commit the lockfile for my CI, but projects that install it do not read it: only my manifest counts for them, so its ranges must stay wide. **Why**: the same versions on the laptop, in CI and in production, and a merge request that shows exactly which dependency moved. **How**: I commit the lockfile, CI installs in frozen mode, and only the manager changes it, never a hand edit.

**Risks.** A Git conflict in a lockfile resolved by hand produces an inconsistent file that installs anything: I take the target branch's version and rerun the install to regenerate it. A lockfile committed but never updated also freezes vulnerabilities: an update bot is needed (see [Updating dependencies](#updating-dependencies)).

:material-book-open-variant: Reference docs: [npm Docs, npm ci](https://docs.npmjs.com/cli/commands/npm-ci) (accessed November 2026); [uv, Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | some repositories have a lockfile, CI runs `npm install` or `pip install` without respecting it |
    | N2 | every application commits its lockfile and CI installs in frozen mode |
    | N3 | CI fails on its own when the lockfile no longer matches the manifest, and a lockfile conflict is settled by regeneration |
    | N4 | the team tracks the number of pipeline failures caused by a dependency that moved without a code change, and aims for zero |

    **I measure**: the number of red pipelines with no code or lockfile change, read in the CI history; the share of repositories that install in frozen mode.

## Versions and ranges

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Each ecosystem has its own syntax for "this version or a compatible one". The same symbols do not mean the same thing everywhere, hence surprises when I switch languages.

| I write | npm, Composer, Cargo | Python (PEP 440) | Accepts |
|---|---|---|---|
| exact version | `1.4.2` | `==1.4.2` | only 1.4.2 |
| SemVer compatible | `^1.4.2` | `>=1.4.2,<2` | 1.4.2 up to 1.x, not 2.0.0 |
| patches only | `~1.4.2` | `~=1.4.2` | 1.4.2 up to 1.4.x, not 1.5.0 |
| anything | `*` | (nothing) | any version, to avoid |

Known trap: before 1.0.0, `^0.4.2` only accepts 0.4.x, because SemVer considers that a 0.x can break everything at each minor. And `~=1.4` in Python (two numbers) accepts up to 1.x, not only 1.4.x.

!!! noob "As noob"
    The range is the instruction given to someone doing the shopping: "semi-skimmed milk, any brand" (`^`), "this brand, any size" (`~`), or "exactly this bottle" (`==`). The lockfile is the receipt: it says what was actually bought. **The instruction leaves room, the receipt leaves none.**

**When**: each time I add a dependency. **Why**: a range too wide lets in a major version that breaks the API; an exact version everywhere, in a library, keeps its users from getting fixes and creates conflicts. **How**: in an application, the manager's default range (`^`) is enough, since the lockfile pins the rest; in a library, the widest range my tests cover.

**Risks.** SemVer is a human promise, not a guarantee: a maintainer can break compatibility in a patch. [Hyrum's law](lois-et-principes.md#hyrums-law) says it another way: with enough users, every observable behavior ends up used by someone. My protection remains CI running the tests on each update.

:material-book-open-variant: Reference docs: [PEP 440, Version Identification and Dependency Specification](https://peps.python.org/pep-0440/) (2013); [node-semver, Ranges](https://github.com/npm/node-semver#ranges) (accessed November 2026)
{ .doc-ref }

## Resolution and conflicts

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

**Resolution** is the computation the manager does to find one version of each package that satisfies all ranges at once. The classic case is the **diamond**: two of my dependencies want the same third one, in incompatible versions.

```mermaid
flowchart TB
  APP["my-api"] --> A["pdf-lib ^2.0"]
  APP --> B["mail-lib ^5.1"]
  A --> C1["http-core ^1.0"]
  B --> C2["http-core ^2.0"]
```

Depending on the ecosystem, the answer changes:

| Ecosystem | What happens? | Consequence |
|---|---|---|
| npm, pnpm, yarn | both versions of `http-core` are installed, each under the dependency that asks for it | it works, but the package exists twice: bigger bundle, and two instances of a stateful library (React) step on each other |
| Python, PHP, Ruby | a single version per environment: the resolver fails | `ResolutionImpossible` (pip), `Your requirements could not be resolved` (Composer): I must change one of the two dependencies |
| Maven | the version nearest to the root of the tree wins, with no error | a call to a missing method crashes only at run time (`NoSuchMethodError`) |
| Gradle | the highest version wins | same risk if the higher version removed a method |
| Go | minimal version selection that satisfies everyone (MVS) | predictable, but a fix only arrives if someone asks for it |

Typical Python output, with uv:

``` { .text .ex-ref title="Reference" }
$ uv add pdf-lib mail-lib
  × No solution found when resolving dependencies:
  ╰─ Because pdf-lib==2.3.0 depends on http-core>=1,<2 and mail-lib==5.1.0
      depends on http-core>=2, we can conclude that pdf-lib==2.3.0 and
      mail-lib==5.1.0 are incompatible.
```

Illustrative output, fictitious packages. To force a version of a transitive dependency (until a maintainer fixes it), each tool has a release valve: `overrides` in `package.json` (npm), `resolutions` (yarn), `pnpm.overrides`, `override-dependencies` (uv), `dependencyManagement` (Maven), `constraints` (Gradle).

``` { .json .ex-ref title="Reference" }
{
  "overrides": {
    "http-core": "2.1.4"
  }
}
```

This block forces `http-core` 2.1.4 everywhere, even under `pdf-lib` which never tested it: I add an issue or a link to the expected fix, and remove it as soon as the fix is published.

**Peer dependency**: a plugin that only works with a given version of its host, without installing it itself. Example: a React component declares `"peerDependencies": { "react": "^18" }`. If my project is on React 17, npm 7+ refuses the install (`ERESOLVE`): I upgrade React or pick another version of the component, rather than `--legacy-peer-deps` which hides the problem until run time.

**Risks.** A forgotten `override` freezes a version and keeps the next fix from arriving. I list mine in the merge request description and review them at each major update.

:material-book-open-variant: Reference docs: [npm Docs, package.json overrides](https://docs.npmjs.com/cli/configuring-npm/package-json#overrides) (accessed November 2026); [Russ Cox, Minimal Version Selection](https://research.swtch.com/vgo-mvs) (February 2018)
{ .doc-ref }

## Tools by language

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

!!! info "Section written in November 2026"
    Package managers often ship major versions that change their options and performance. The comparisons below are orders of magnitude to check again.

### JavaScript and TypeScript: npm, pnpm, yarn, Bun
<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*npm: competes with pnpm, yarn, Bun*<br>
*pnpm: competes with npm, yarn, Bun*<br>
*yarn: competes with npm, pnpm, Bun*<br>
*Bun: competes with npm, pnpm, yarn; partly competes with Node.js*
{ .tool-rel }

| | npm | pnpm | yarn (4, "Berry") | Bun |
|---|---|---|---|---|
| shipped with | Node.js | to install (Corepack or mise) | to install (Corepack) | Bun (full runtime) |
| package layout | flat `node_modules` | shared global store, links in `node_modules` | `node_modules` or Plug'n'Play (no `node_modules`) | flat `node_modules` |
| disk for 10 projects sharing React | 10 copies | 1 copy, 10 links | depends on the mode | 10 copies (global cache) |
| access to an undeclared package | possible, by accident | refused | refused in Plug'n'Play | possible |
| workspaces (monorepo) | yes | yes, the most used | yes | yes |
| dependency install scripts | run by default | blocked by default since pnpm 10 (2025, to check) | run by default | blocked except an allowlist |

The "undeclared package" is a real trap: with npm, `import debug from "debug"` works in my code although `debug` is not in my `package.json`, because one of my dependencies installed it flat in `node_modules`. The day that dependency no longer needs it, my build breaks. pnpm refuses it from the start.

``` { .text .ex-ref title="Reference" }
$ npm ls debug
orders-front@1.0.0
└─┬ express@4.21.1
  └── debug@2.6.9
```

Illustrative output: `debug` only comes through `express`, so my code should not import it directly.

**Corepack**, shipped with Node.js from 16.9 to 24, reads the `"packageManager": "pnpm@9.12.0"` field of `package.json` and installs the right version of pnpm or yarn. It is no longer included from Node.js 25 (to check): mise can pin the pnpm version instead.

**Risks.** Bun is fast, but its compatibility with the whole Node ecosystem is not complete: I test it on the full CI before adopting it. Switching managers (npm to pnpm) changes the installed tree: implicit imports break, which is good news, but to be planned.

:material-book-open-variant: Reference docs: [pnpm, Motivation](https://pnpm.io/motivation) (accessed November 2026); [Yarn, Plug'n'Play](https://yarnpkg.com/features/pnp) (accessed November 2026)
{ .doc-ref }

### Python: pip, uv, Poetry, PDM, conda
<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*pip: competes with uv, Poetry, PDM*<br>
*uv: competes with pip, Poetry, PDM; replaces pip-tools, pipx, pyenv, virtualenv*<br>
*conda: partly competes with uv, pip; complements pip*
{ .tool-rel }

| | pip | uv | Poetry | PDM | conda |
|---|---|---|---|---|---|
| installs packages | yes | yes | yes | yes | yes, non-Python too (CUDA, GDAL) |
| lockfile | no (through `pip-compile`) | `uv.lock` | `poetry.lock` | `pdm.lock` | `conda-lock` (separate) |
| creates the virtual environment | no (`python -m venv`) | yes | yes | yes | yes (conda environment) |
| installs Python itself | no | yes | no | no | yes |
| registry | PyPI | PyPI | PyPI | PyPI | conda-forge, Anaconda |
| speed | baseline | advertised as 10 to 100 times faster than pip | close to pip | close to pip | slow to resolve |

[Take with caution: uv speed advertised by the vendor, Astral ([uv README](https://github.com/astral-sh/uv), accessed November 2026)]

The manifest format is standard: `pyproject.toml` (PEP 621, 2020) is read by uv, PDM and Poetry 2. Since PEP 751 (2025), a common lockfile format, `pylock.toml`, also exists (adoption to check).

``` { .toml .ex-ref title="Reference" }
# Example: pyproject.toml read by uv, production and development dependencies kept apart
[project]
name = "orders-api"
version = "1.3.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115",
    "httpx>=0.27",
]

[dependency-groups]
dev = ["pytest>=8", "ruff>=0.7"]
```

``` { .text .ex-ref title="Reference" }
$ uv add "sqlalchemy>=2"
$ uv sync --locked
$ uv run pytest
```

**Risks.** conda and pip in the same environment step on each other (each ignores what the other installed): I install everything I can with conda first, then pip, never the reverse. The name on PyPI is not always the imported name (`pip install beautifulsoup4`, then `import bs4`): a similar name published by a stranger can be a trap (see [Securing installation](#securing-installation)).

:material-book-open-variant: Reference docs: [Python Packaging User Guide](https://packaging.python.org/) (accessed November 2026); [PEP 751, A file format to record Python dependencies](https://peps.python.org/pep-0751/) (2025)
{ .doc-ref }

### PHP, Java and the others
<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*Composer: complements Packagist*<br>
*Maven: competes with Gradle*<br>
*Gradle: competes with Maven*
{ .tool-rel }

| Language | Tool | Registry | What to know |
|---|---|---|---|
| PHP | Composer | Packagist | `composer install` reads the lock, `composer update` rewrites it: in CI and production, never `update` |
| Java, Kotlin | Maven | Maven Central | build and dependencies in a single `pom.xml`; no range by default, exact versions; BOM to align a family of libraries |
| Java, Kotlin | Gradle | Maven Central | build written as code (Kotlin or Groovy), faster thanks to the build cache, locking to enable |
| Rust | Cargo | crates.io | build, tests, lockfile and publishing in a single tool, often cited as the model |
| Go | Go modules | proxy.golang.org | no central registry strictly speaking: a module is a repository URL; `go.sum` checked against a public hash database |
| .NET | NuGet | nuget.org | `packages.lock.json` to enable (`RestorePackagesWithLockFile`) |
| Ruby | Bundler | RubyGems | `Gemfile` and `Gemfile.lock`, the origin of the manifest and lockfile pair |

``` { .bash .ex-bad title="Avoid" }
# Avoid: composer update in production installs versions that were never tested
composer update --no-dev
```

``` { .bash .ex-good title="Recommended" }
# Good: composer install respects composer.lock and refuses an out-of-sync lock
composer install --no-dev --prefer-dist --classmap-authoritative
```

:material-book-open-variant: Reference docs: [Composer, Basic usage](https://getcomposer.org/doc/01-basic-usage.md) (accessed November 2026); [Maven, Introduction to the Dependency Mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | each repository uses the manager chosen by whoever created it, sometimes two in the same repository |
    | N2 | one manager per language is chosen for the team, with its version pinned, and a single lockfile per repository |
    | N3 | CI refuses a second lockfile (a `yarn.lock` next to a `pnpm-lock.yaml`) and a manager version other than the pinned one |
    | N4 | the team compares install time and the size of `node_modules` or `.venv` before and after a tool change, and decides on those numbers |

    **I measure**: install time in CI per repository; the number of repositories with two lockfiles.

## Monorepo and workspaces

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

In a <span class="term" data-term="monorepo">monorepo</span>, I have several packages in a single repository, for example a front end, an API and a shared component library. A **workspace** tells the manager: "these folders are my own packages, link them together instead of downloading them". A change to the library is visible immediately in the front end, without publishing a version.

``` { .text .ex-illus title="Illustration" }
shop/
├── pnpm-workspace.yaml      packages: ["apps/*", "packages/*"]
├── pnpm-lock.yaml           a single lockfile for the whole repository
├── apps/
│   ├── web/package.json     "@shop/ui": "workspace:*"
│   └── admin/package.json   "@shop/ui": "workspace:*"
└── packages/
    └── ui/package.json      "name": "@shop/ui"
```

``` { .text .ex-ref title="Reference" }
$ pnpm --filter web add zod
$ pnpm --filter "...@shop/ui" test
```

The second command runs the tests of `@shop/ui` and of everything that depends on it, so `web` and `admin`: useful in CI to avoid testing everything on each merge request. Python has the same notion with uv workspaces (`[tool.uv.workspace]`), PHP with Composer `path` repositories.

**When**: several packages that often change together. Not for unrelated projects I would put in the same repository only out of habit. **Why**: a single merge request to change the library and its users, a single lockfile, a single version of each dependency. **How**: the manager's workspaces, then a build tool that knows what changed (Turborepo, Nx) when CI gets slow.

**Risks.** A single lockfile for the whole repository means a React update touches every application at once: I group those updates and test them on all affected packages. Without filtering, CI rebuilds everything on each merge request and becomes the whole team's queue.

:material-book-open-variant: Reference docs: [pnpm, Workspace](https://pnpm.io/workspaces) (accessed November 2026); [uv, Workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/) (accessed November 2026)
{ .doc-ref }

### Monorepo or several repositories: how to decide

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*Turborepo: competes with Nx; complements pnpm*<br>
*Nx: competes with Turborepo, partly competes with Bazel; complements pnpm*<br>
*Bazel: competes with Pants, partly competes with Nx*<br>
*Pants: competes with Bazel*
{ .tool-rel }

My organization has 40 JavaScript repositories, including a component library used by ten applications. Each fix to the library means publishing a version, then opening a merge request in each of the ten applications: a fixed button takes a week to reach production. Another team has three Python services that share almost nothing, and sees none of these problems. So the "monorepo or several repositories" question (a **polyrepo**: one repository per project or per service) is not settled on principle: I compare the cost of coordinating across repositories with the tooling cost of a monorepo.

| I want... | I choose... |
|---|---|
| I want my services, like `orders-service` and `billing-service`, to evolve at their own pace, and a merge request almost never touches both at once | several repositories: simple, autonomous, no special tooling |
| my component library and the JavaScript applications that use it change together, and each fix takes ten merge requests | a monorepo with pnpm workspaces, then Nx or Turborepo when CI gets slow |
| I have several languages (Java, Python, Go), hundreds of developers and builds longer than an hour | a monorepo with Bazel or Pants, and a team to maintain them |
| part of the code must be readable by only a few people, like a payment module under audit, or code under another license | separate repositories, because a forge sets read access per repository |

**Who reviews what.** In a monorepo, every team writes to the same repository, and I need to know who must review a merge request. A <span class="term" data-term="codeowners">CODEOWNERS</span> file maps each folder to an owning team: the forge automatically requests its review when a merge request touches that folder. If a single team owns everything, it reviews every merge request in the repository and becomes the queue of the whole organization.

``` { .text .ex-bad title="Avoid" }
# Avoid: a single line for the whole repository, team-core must review every merge request, even the back office ones
*    @team-core
```

``` { .text .ex-good title="Recommended · .gitlab/CODEOWNERS" }
# Good: each folder has its owning team, the last matching line wins
*                 @team-devx
/packages/ui/     @team-design-system
/apps/web/        @team-core
/apps/admin/      @team-ops
```

A merge request that changes `packages/ui/` therefore requests a review from `@team-design-system`, and from it alone. For that review to block the merge, the protected branch must require code owner approval (a GitLab setting, depending on the edition: to check; GitHub has the same branch rule).

**Rebuilding only what changed.** A monorepo build tool computes the <span class="term" data-term="build-graph">project graph</span> (who depends on whom), then runs only the tasks of the touched projects and of those that depend on them. It adds a <span class="term" data-term="remote-build-cache">remote build cache</span>: the result of each task is stored under a fingerprint of its inputs (sources, lockfile, tool versions), and a machine that finds the same fingerprint downloads the result instead of redoing the work.

``` { .text .ex-illus title="Illustration" }
merge request from ada, which only touches apps/admin
  packages/ui   build  fingerprint 7f3a already in the remote cache: result downloaded, 2 s
  apps/web      test   does not depend on apps/admin: not run
  apps/admin    build  new fingerprint: run, 40 s, result sent to the cache
  apps/admin    test   run, 90 s
duration: a little over 2 min, instead of 14 min when everything is rebuilt (example figures)
```

``` { .text .ex-ref title="Reference" }
$ turbo run test --filter="...[origin/main]"
```

This command runs the tests of the packages changed since `main` and of everything that depends on them (syntax to check in the documentation of the version in use). Nx does the same with `nx affected -t test`.

This cache is only safe if the build is **hermetic**: a <span class="term" data-term="hermetic-build">hermetic build</span> depends only on its declared inputs, never on what is installed on the machine. Otherwise, a result built on a laptop with Node 18 is reused in CI, which runs Node 22, and the bug only shows up in production. Bazel and Pants enforce this discipline: each folder declares its sources, dependencies and tools in a `BUILD` file, and the build refuses anything undeclared. Nx and Turborepo are more lenient: they hash the files and variables I point them to, and it is up to me not to forget any.

**When**: a monorepo as soon as changes that cross several projects are frequent; Bazel or Pants only with several languages, large volumes and people to maintain them. No monorepo for unrelated projects, nor to separate read access. **Why**: a cross-cutting change goes through a single merge request tested in one go, and each library exists in only one version; the price is serious tooling. **How**: I do not move 40 repositories at once. I first group the library and two pilot applications, keeping the Git history, I write the `CODEOWNERS` on day one, then I add filtering and the remote cache when CI gets slow. I measure the delay between a library change and its arrival in production, and the CI duration, before and after.

**Risks.** Bazel and Pants are expensive to keep up: `BUILD` files to write and keep right in every folder, weaker editor integration, a cache server to host, and often a small dedicated team for a few hundred developers (order of magnitude, to check against published accounts). Without that team, the tool degrades and everyone works around it. A remote cache open for writing to every laptop can also receive a wrong result, built on a misconfigured or compromised machine, then serve it to the whole CI: I let only CI write to the cache, laptops only read. Finally, a monorepo without `CODEOWNERS` dilutes responsibility: nobody feels they own the folder that breaks.

:material-book-open-variant: Reference docs: [Bazel, Hermeticity](https://bazel.build/basics/hermeticity) (accessed November 2026); [GitLab, Code Owners](https://docs.gitlab.com/user/project/codeowners/) (accessed November 2026); [Rachel Potvin and Josh Levenberg, "Why Google Stores Billions of Lines of Code in a Single Repository"](https://research.google/pubs/why-google-stores-billions-of-lines-of-code-in-a-single-repository/) (Communications of the ACM, 2016)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | packages in the repository reference each other through relative paths or published versions, and each folder has its own lockfile |
    | N2 | a declared workspace, a single lockfile, internal packages linked with `workspace:*`, and a `CODEOWNERS` that gives each folder an owning team |
    | N3 | CI tests only the touched packages and those that depend on them, computed by the tool, with a remote cache fed by CI only |
    | N4 | the team tracks the median CI duration of a merge request and the number of packages rebuilt per merge request, and adjusts the split accordingly |

    **I measure**: the median merge request pipeline duration; the average number of packages tested per merge request.

## Private registries, mirrors and cache

<a class="pill pill-scope pill-scope-infra" href="../architecture/#map-of-scales">Scale · Infrastructure</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#map-of-scales">Scale · Enterprise</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*Artifactory: competes with Nexus, GitLab Package Registry*<br>
*Nexus: competes with Artifactory*<br>
*Verdaccio: partly competes with Artifactory, Nexus*
{ .tool-rel }

My team publishes internal libraries (an in-house HTTP client, UI components) that must not be public. It also wants CI to keep running the day the public registry is slow or down. A **private registry** hosts the internal packages; a **mirror** (or proxy) keeps a copy of the public packages already downloaded.

```mermaid
flowchart LR
  DEV["Laptops and CI"] --> PROXY["Company registry<br/>Artifactory, Nexus,<br/>GitLab Package Registry"]
  PROXY -->|"@shop/*: internal packages"| PRIV["private repository"]
  PROXY -->|"the rest, cached"| PUB["npmjs.org, PyPI"]
```

``` { .ini .ex-good title="Recommended" }
# .npmrc
# Good: the @shop scope always goes to the internal registry, the rest goes through the company mirror
@shop:registry=https://registry.example.com/npm/internal/
registry=https://registry.example.com/npm/proxy/
```

For CI, a **cache** of the download folder (`~/.npm`, `~/.cache/uv`, `~/.composer/cache`), keyed on the lockfile hash, avoids downloading the same packages on every pipeline:

``` { .yaml .ex-ref title="Reference" }
# Example: GitLab CI cache of uv downloads, invalidated when uv.lock changes
test:
  variables:
    UV_CACHE_DIR: .uv-cache
  cache:
    key:
      files: [uv.lock]
    paths: [.uv-cache]
  script:
    - uv sync --locked
    - uv run pytest
```

**When**: as soon as an internal library exists, or CI depends on a public registry to ship. **Why**: protected internal packages, faster installs, and an outage of a public registry that no longer blocks releases. **How**: a company registry in front of everything, internal packages under a reserved scope (`@shop/`) or prefix, the configuration committed in the repository (`.npmrc`, `uv.toml`), the access token provided by CI, never committed.

**Risks.** Misconfigured, a private registry opens the door to **dependency confusion**: if the manager also looks for an internal name on the public registry, an attacker publishes the same name there with a higher version, and theirs gets installed (see [Securing installation](#securing-installation)). A CI cache keyed on something other than the lockfile serves stale packages.

:material-book-open-variant: Reference docs: [npm Docs, Scopes](https://docs.npmjs.com/cli/using-npm/scope) (accessed November 2026); [GitLab, Package Registry](https://docs.gitlab.com/user/packages/package_registry/) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | internal packages are copied from repository to repository or installed from a Git branch |
    | N2 | a private registry hosts internal packages under a reserved scope, and CI caches downloads |
    | N3 | all laptops and CI go through the company registry, which refuses internal names coming from outside |
    | N4 | the team tracks the cache hit rate and install time, and the share of pipelines blocked by a public registry outage |

    **I measure**: install time in CI before and after the cache; the number of pipelines failed because of a public registry, over a quarter.

## Securing installation

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#map-of-scales">Scale · Infrastructure</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

<a class="pill pill-dora" href="https://dora.dev/capabilities/pervasive-security/">DORA · Pervasive security</a>

Installing a package means running someone else's code, sometimes **during installation**, on my laptop and in my CI, where my tokens and SSH keys live. This section gathers the manager settings that reduce this risk. Choosing a library and scanning known vulnerabilities are in [Security](securite.md#choosing-a-dependency); the big real attacks are told in [Cybersecurity and ethical hacking](cybersecurite.md#supply-chain-attacks).

| Threat | What happens | Setting that protects |
|---|---|---|
| <span class="term" data-term="typosquatting">typosquatting</span> | I install `reqeusts` instead of `requests`, published by an attacker | copy the name from the official docs, review every manifest addition in the merge request |
| malicious <span class="term" data-term="install-script">install script</span> | a `postinstall` reads `~/.npmrc` and `~/.aws` then sends them to a server | scripts blocked by default, allowlist of the packages that really need them |
| <span class="term" data-term="dependency-confusion">dependency confusion</span> | my internal package `shop-auth` also exists on the public registry, in version 99.0.0 | reserved scope or prefix, a single index per name, never `--extra-index-url` |
| stolen maintainer account | a real popular library publishes a booby-trapped version for a few hours | frozen lockfile, minimum delay before accepting a new version |
| file changed on the registry or in transit | the downloaded package is no longer the one that was locked | hashes in the lockfile, checked at install |

``` { .bash .ex-bad title="Avoid" }
# Avoid: --extra-index-url makes pip look for shop-auth on PyPI too, and it takes the higher version of the two
pip install --extra-index-url https://pypi.example.com/simple shop-auth
```

``` { .bash .ex-good title="Recommended" }
# Good: a single index, the company registry, which mirrors PyPI and serves internal packages
pip install --index-url https://pypi.example.com/simple --require-hashes -r requirements.txt
```

``` { .yaml .ex-good title="Recommended" }
# pnpm-workspace.yaml
# Good: a version published less than a day ago is refused, and only esbuild may run an install script
minimumReleaseAge: 1440
onlyBuiltDependencies:
  - esbuild
```

`minimumReleaseAge` counts in minutes (a recent pnpm setting, to check on the installed version). With pnpm 10, dependency scripts are blocked by default, and `onlyBuiltDependencies` allows those that really need one, like `esbuild`, which downloads its binary at install time. With npm, `ignore-scripts=true` in `.npmrc` blocks all scripts; uv has `exclude-newer` to ignore versions published after a date, and Renovate has `minimumReleaseAge` on the update side.

**Provenance and SBOM.** **<span class="term" data-term="package-provenance">Provenance</span>** proves that a package was built by a given CI workflow, from a given commit, and not on someone's laptop: `npm publish --provenance` and PyPI attestations (PEP 740, 2024) publish it, signed with Sigstore. An **<span class="term" data-term="sbom">SBOM</span>** (Software Bill of Materials) is the list of everything my software contains, transitive dependencies included, in a standard format (CycloneDX, SPDX). It answers "am I affected by the vulnerability published this morning?" in one minute.

``` { .text .ex-ref title="Reference" }
$ npm audit signatures
audited 412 packages in 2s
412 packages have verified registry signatures
38 packages have verified attestations
```

Illustrative output. The SBOM is generated from the lockfile or the image (`syft`, `cdxgen`, `trivy sbom`), then stored with the delivered artifact.

!!! noob "As noob"
    Installing a package is accepting a parcel delivered at home. The lockfile with its hashes checks that it is the parcel I ordered and that nobody opened it. Blocking install scripts means not letting the delivery person into the house "to assemble the furniture". Provenance is the factory's signed delivery note. **I check the parcel, I keep the delivery person outside, and I know where the furniture comes from.**

**When**: on all laptops and all CI, from day one; blocked scripts and the minimum delay cost almost nothing. **Why**: booby-trapped package attacks target developer and CI tokens, which then open production. **How**: single registry, frozen lockfile with hashes, scripts blocked with an allowlist, minimum delay, then provenance and SBOM for what I publish.

**Risks.** Blocking all scripts breaks packages that compile or download a binary at install time (`sharp`, `esbuild`, `bcrypt`): I add them one by one to the allowlist, with the reason in the merge request. A minimum delay also holds back urgent security fixes: I plan a documented manual exception. A verified signature proves where a package comes from, not that it is safe: a legitimate maintainer can publish malicious code.

:material-book-open-variant: Reference docs: [OpenSSF, Package Manager Best Practices](https://github.com/ossf/package-manager-best-practices) (accessed November 2026); [npm Docs, Generating provenance statements](https://docs.npmjs.com/generating-provenance-statements) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | dependencies install with default settings, scripts included, from several indexes |
    | N2 | frozen lockfile with hashes, a single registry, scripts blocked with an allowlist reviewed in merge requests |
    | N3 | CI refuses a new package published less than N days ago, a secondary index, or a dependency without a hash; an SBOM is produced for each release |
    | N4 | the team tracks the time to answer "are we affected?" after a public alert, and the number of packages on the allowlist |

    **I measure**: the time between a public alert on a package and the "affected or not" answer for all services, read in the SBOMs; the size of the script allowlist.

## Reproducible builds

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#map-of-scales">Scale · Infrastructure</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A lockfile guarantees that I install the same dependencies. It does not guarantee that the **binary** I publish is the same from one build to the next. A <span class="term" data-term="reproducible-build">reproducible build</span> gives a bit-for-bit identical artifact from the same sources, whatever the machine or the build time. That is what lets someone else rebuild my package and check that the published binary really comes from these sources, and not from a compromised build machine.

I build the same archive twice, one minute apart, and the hashes differ:

``` { .text .ex-illus title="Illustration" }
build 1  sha256 3b1f...e07   my-api-1.4.0.tar.gz
build 2  sha256 9ac2...41d   my-api-1.4.0.tar.gz

diffoscope my-api-1.4.0.tar.gz (build 1) my-api-1.4.0.tar.gz (build 2)
  file list order : build/b.js, build/a.js   |   build/a.js, build/b.js
  mtime           : 2026-11-26 10:41:07      |   2026-11-26 10:42:13
  gzip header     : timestamp 1795689667     |   timestamp 1795689733
```

The classic sources of difference: the build time written into the archive or the binary, the file order returned by the filesystem, the build folder path, the user, the locale, and a random identifier generated during the build.

``` { .bash .ex-bad title="Avoid" }
# Avoid: the archive keeps each file's time, the disk order and the compression time
tar -czf my-api-1.4.0.tar.gz build
```

``` { .bash .ex-good title="Recommended" }
# Good: the time comes from the last commit, files are sorted, owner and gzip header are neutral
export SOURCE_DATE_EPOCH="$(git log -1 --format=%ct)"
tar --sort=name --mtime="@${SOURCE_DATE_EPOCH}" --owner=0 --group=0 --numeric-owner \
    -cf my-api-1.4.0.tar build
gzip -n my-api-1.4.0.tar
```

The `SOURCE_DATE_EPOCH` variable is a convention read by many tools (compilers, documentation generators, BuildKit for Docker images): they use it instead of the current time. GNU Tar sorts names with `--sort=name` since version 1.28, and `gzip -n` writes neither name nor time into the header.

Going further, two tools build in a **hermetic** environment (no access to the network or to the machine's tools): Nix, where each package is described by the hash of all its inputs, and Bazel, which isolates each build step. To check, `diffoscope` shows the exact difference between two artifacts, and `reprotest` builds twice while varying the environment (time, locale, path) to find what leaks.

**When.** Packages and images that others install: public libraries, base images, tools distributed internally; it is also a requirement of the higher SLSA levels. **Why.** A compromised build server shows up, since the independent rebuild does not give the same hash; and an identical artifact avoids needless redeployments. **Risks.** Reproducibility breaks silently when a tool is updated: without a CI job that builds twice and compares, I do not see it. It says nothing about the safety of the source code: a reproducible build of malicious code stays malicious.

:material-book-open-variant: Reference docs: [Reproducible Builds, SOURCE_DATE_EPOCH](https://reproducible-builds.org/docs/source-date-epoch/) (accessed November 2026); [Reproducible Builds, Archive metadata](https://reproducible-builds.org/docs/archives/) (accessed November 2026); [Docker, Reproducible builds with GitHub Actions](https://docs.docker.com/build/ci/github-actions/reproducible-builds/) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the team knows whether two builds of the same sources give the same artifact, for at least one package |
    | N2 | `SOURCE_DATE_EPOCH` is set in CI, archives are sorted, and the base image is pinned by digest |
    | N3 | a CI job builds twice and blocks publication if the hashes differ |
    | N4 | an independent rebuild (another machine, another team) checks the published artifacts, and every difference is treated as a security incident |

    **I measure**: the share of published artifacts whose two builds give the same hash, read in the CI comparison job.

## Updating dependencies

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*Renovate: competes with Dependabot*
{ .tool-rel }

A frozen lockfile does not age on its own, it has to be moved forward. I first look at what is behind:

``` { .text .ex-ref title="Reference" }
$ npm outdated
Package    Current  Wanted  Latest  Location
react       18.2.0  18.3.1  19.1.0  node_modules/react
date-fns     3.6.0   3.6.0   4.1.0  node_modules/date-fns

$ uv tree --outdated --depth 1
orders-api v1.3.0
├── fastapi v0.115.0 (latest: v0.121.0)
└── httpx v0.27.2
```

Illustrative outputs. `Wanted` respects the manifest range, `Latest` is the last published version: going from 18 to 19 requires changing the range, so a decision.

| Command | What it does |
|---|---|
| `npm update`, `pnpm update`, `uv lock --upgrade` | raises versions within the current ranges and rewrites the lockfile |
| `uv lock --upgrade-package httpx`, `composer update vendor/pkg` | raises a single package |
| `npm install react@19`, `uv add "fastapi>=0.121"` | changes the range, so a possible major version |

Day to day, I let a <span class="term" data-term="dependency-update-bot">dependency update bot</span> (Renovate or Dependabot) open the merge requests, one per package or per group, with the release notes. The configuration (automerge of tested patches, human review of majors) is detailed in [Large-scale migrations](devx.md#large-scale-migrations); the tool itself in [CI/CD and code quality](outils.md#cicd-and-code-quality-gitlab-ci-sonarqube-renovate).

**When**: continuously, in small updates, rather than one big one a year. **Why**: jumping three major versions at once turns half a day into a multi-week project. **How**: bot, CI testing each merge request, automerge of green patches, planned majors.

**Risks.** Automerging without good tests silently lets in regressions. Merging nothing drowns the team under dozens of merge requests it ends up ignoring: I group minor updates by family and set a fixed day for majors.

:material-book-open-variant: Reference docs: [Renovate, Docs](https://docs.renovatebot.com/) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | dependencies are updated when a problem forces it |
    | N2 | a bot opens update merge requests, tested by CI |
    | N3 | patches with green CI are merged without human intervention |
    | N4 | the team tracks the average age of its dependencies (libyears) and the number of majors behind, and plans accordingly |

    **I measure**: the number of dependencies at least one major version behind; the average delay between opening and merging a bot merge request.

## Measuring success

I know my dependency management works when installs are fast, identical everywhere, and I can answer a security alert quickly. Before changing a tool or a setting, I record a baseline over a month: for example the median install time in CI, the number of red pipelines without a code change and the number of dependencies one major behind. I take the same measures the next month. The guard metric is friction: if merge requests wait longer to merge because of the added checks, or developers work around the script allowlist, the setting is too strict.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| reproducible build ([Reproducible builds](#reproducible-builds)) | share of published artifacts whose two builds give the same hash | 100% of public packages | n/a: no external contract |
| frozen lockfile in CI | share of red pipelines without a code or lockfile change | under 1% per month | not applicable: no external contract |
| download cache in CI | duration of the install step | under 60 s in 95% of pipelines | not applicable: no external contract |
| company registry as a mirror | share of pipelines blocked by a public registry outage | 0 per quarter | not applicable: no external contract |
| update bot | dependencies one major version behind | fewer than 5 per service | not applicable: no external contract |
| SBOM for each release | time to know whether a service is affected by a public alert | under 1 h | the fix delay for critical vulnerabilities promised to enterprise customers, for example 30 days, to which this delay contributes |

[Take with caution: example values, to set with the team]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **`npm install` or `composer update` in CI**: I run these commands in the pipeline and install something other than what was tested. | A pipeline breaks on a Wednesday with no code change. | I use `npm ci`, `composer install`, `uv sync --locked` ([Manifest and lockfile](#manifest-and-lockfile)). |
| **Resolving a lockfile conflict by hand**: I merge both versions line by line. | The file becomes inconsistent. | I take the target branch's file and rerun the install to regenerate it. |
| **Two managers in the same repository**: I let a `package-lock.json` and a `yarn.lock` live side by side. | The two lockfiles diverge, and each laptop installs a different tree. | I keep one, delete the other lockfile, and pin the manager in `packageManager` or `mise.toml`. |
| **Importing an undeclared package**: my code uses `debug` because a dependency installed it flat. | It disappears in an update and the build breaks. | I declare everything I import, and pnpm reminds me ([JavaScript](#javascript-and-typescript-npm-pnpm-yarn-bun)). |
| **`--extra-index-url` for an internal package**: I add a second index with `--extra-index-url` to install a company package. | pip also looks for the name on PyPI and takes the higher version, an attacker's. | I use a single index, the company registry ([Securing installation](#securing-installation)). |
| **`sudo pip install` or `--break-system-packages`**: I install a package straight into the system Python. | I overwrite a library the OS needs. | I work in a `.venv` ([the three families](#the-three-families-of-managers)). |
| **An `override` nobody remembers**: I force a version of a transitive dependency to unblock a merge request. | It stays frozen for two years. | I write down why and when to remove it ([Resolution and conflicts](#resolution-and-conflicts)). |
| **`--legacy-peer-deps` by reflex**: I add this flag as soon as a version conflict blocks the install. | The install passes, but a plugin runs with a host version it does not support, and the error shows up at run time. | I fix the version conflict. |

## What interviews ask

Typical questions:

- "Is a lockfile enough for two builds to give the same binary?" How to answer: no, it pins dependencies, not the time, file order or path written into the artifact; I set `SOURCE_DATE_EPOCH`, sort archives and compare two builds in CI ([Reproducible builds](#reproducible-builds)).
- "What is a lockfile for? Should it be committed?" How to answer: the manifest says what I accept, the lockfile what was picked; yes for an application, yes also for a library's CI, knowing its users do not read it ([Manifest and lockfile](#manifest-and-lockfile)).
- "What is the difference between `npm install` and `npm ci`?" How to answer: `install` can rewrite the lockfile, `ci` installs it exactly and fails if it no longer matches ([Manifest and lockfile](#manifest-and-lockfile)).
- "What do `^` and `~` mean? And SemVer?" How to answer: major, minor, patch, then the ranges, with the 0.x trap ([Versions and ranges](#versions-and-ranges)).
- "Two dependencies want two incompatible versions of the same library: what happens?" How to answer: the diamond, the different answers of npm, pip and Maven, and `overrides` as a temporary valve ([Resolution and conflicts](#resolution-and-conflicts)).
- "Why pnpm rather than npm?", "Why uv?" How to answer: disk, speed, and for pnpm the refusal of undeclared imports; for uv, a single tool for Python, the environment and the lockfile ([Tools by language](#tools-by-language)).
- "Monorepo or several repositories? With which build tool?" How to answer: I start from the cost of coordinating across repositories (a library fix that takes ten merge requests), give the decision table, then the tooling it requires: `CODEOWNERS`, CI limited to touched projects, a remote cache fed by CI only, and Bazel or Pants only with a team to keep them up ([Monorepo or several repositories](#monorepo-or-several-repositories-how-to-decide)).
- "How do you protect your CI against a booby-trapped package?", "What is dependency confusion?" How to answer: single registry, lockfile with hashes, blocked scripts, minimum delay, provenance and SBOM ([Securing installation](#securing-installation)).
- "How do you keep dependencies up to date without spending your life on it?" How to answer: bot, CI, automerge of green patches, planned majors, and the majors-behind indicator ([Updating dependencies](#updating-dependencies)).

What makes a good answer: linking each setting to the incident it prevents ("`npm ci`, because a pipeline must not break without a code change").

The questions by role, with more detailed answers and worked exercises: [Staff Engineer](../entretiens/staff-engineer/questions.md), [DevX Engineer](../entretiens/devx-engineer/questions.md), [Software Engineer](../entretiens/software-engineer/questions.md).

## What to use in which situation

| Situation | I use |
|---|---|
| I publish a library or an image others install, and want them to be able to check it really comes from my sources | reproducible build, `SOURCE_DATE_EPOCH`, double build compared in CI |
| I start a Python project and want a lockfile, a virtual environment and the right Python version without three tools | uv |
| my Python project needs non-Python libraries, like CUDA for a model or GDAL for maps | conda (or pixi), then pip or uv for the rest |
| I start a JavaScript project alone, with no particular constraint | npm, already shipped with Node |
| I have a JavaScript monorepo with several applications and libraries, and disk or install time matters | pnpm and its workspaces |
| I want my code to refuse importing a package I did not declare | pnpm, or yarn in Plug'n'Play |
| CI must install exactly what was tested on my laptop | `npm ci`, `pnpm install --frozen-lockfile`, `uv sync --locked`, `composer install` |
| my team publishes internal libraries, like an HTTP client shared between services | a private registry under a reserved scope (`@shop/`) |
| CI fails every time the public registry is slow | a company registry as a mirror, and a download cache in CI |
| I must know within an hour whether my services contain the library whose vulnerability was published this morning | an SBOM per release, generated from the lockfile or the image |
| two dependencies require incompatible versions of a third one, and the fix is not published yet | a temporary `override`, documented in the merge request |
| my project's dependencies age because nobody thinks of updating them | Renovate or Dependabot |

## Further reading

- [Semantic Versioning 2.0.0 (2013)](https://semver.org/)
- [PEP 621: project metadata in pyproject.toml (2020)](https://peps.python.org/pep-0621/)
- [PEP 668: externally managed environments (2021)](https://peps.python.org/pep-0668/)
- [PEP 751: Python lockfile format (2025)](https://peps.python.org/pep-0751/)
- [Russ Cox, Minimal Version Selection (February 2018)](https://research.swtch.com/vgo-mvs)
- [pnpm, Motivation (publication date not stated)](https://pnpm.io/motivation)
- [OpenSSF, Package Manager Best Practices (publication date not stated)](https://github.com/ossf/package-manager-best-practices)
- [Alex Birsan, Dependency Confusion (February 2021)](https://medium.com/@alex.birsan/dependency-confusion-4a5d60fec610)
- [CycloneDX, SBOM specification (publication date not stated)](https://cyclonedx.org/specification/overview/)
- [SLSA, build chain security levels (version 1.0, April 2023)](https://slsa.dev/spec/v1.0/)
- [Reproducible Builds, SOURCE_DATE_EPOCH (accessed November 2026)](https://reproducible-builds.org/docs/source-date-epoch/)
- [Reproducible Builds, Archive metadata (accessed November 2026)](https://reproducible-builds.org/docs/archives/)
- [diffoscope (accessed November 2026)](https://diffoscope.org/)

