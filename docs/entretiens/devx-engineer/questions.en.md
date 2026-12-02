# DevX Engineer interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: DevX engineer, platform engineer, DevOps engineer or SRE aiming at a DevX role, tech lead in charge of tooling, QA engineer moving towards team tooling.
    - **Uses**: I prepare a DevX interview next week and I want the list of questions with an answer outline; the day before the interview, I reread a single theme, like CI; I look for the Knowledge page that explains a notion I want to quote, like the DORA metrics; I prepare one lived story per theme, like a CI I sped up.

This page lists, theme by theme, the questions a DevX Engineer gets asked, worded the way the interviewer says them. For each question, I read the answer outline (a few lines, in the first person), then I open the linked Knowledge section, which holds the full explanation, the examples and the pitfalls. The outline is not something to recite: it structures **a lived story**, with my own numbers (CI minutes saved, setup time, adoption rate). When I have not lived a case, I present it as a scenario and explain my reasoning.

Many DevX questions really mean "tell me about a time you improved developers' daily work": the interviewer expects "I did", not "I would". The live exercises, with corrected configurations, scripts and queries, are in [DevX Engineer interview: the exercises](exercices.md).

## The role and the platform as a product

### "What is Developer Experience, and how does a DevX Engineer differ from a DevOps engineer or an SRE?"

**In plain words.** ada, a developer at acme.example, loses an hour every day: she waits for CI (the tests that run automatically on every change), searches for docs, reruns a test that fails at random. No server is down, but the company is losing time. The DevX Engineer looks after that lost hour, while the SRE looks after production.

- I define <span class="term" data-term="developer-experience">Developer Experience</span> by its effects: everything between a developer's idea and their code in production (install, understand, test, wait for CI, deploy, find the docs).
- My customer is the developer, not the production server: the SRE protects reliability, the DevOps engineer tools delivery, the <span class="term" data-term="platform-team">platform team</span> provides self-service infrastructure.
- My starting question is different: where do developers lose time or energy, and what would change their day the most?
- I quote the <span class="term" data-term="devex-framework">DevEx framework</span> (Noda, Storey, Forsgren and Greiler, ACM Queue, 2023): feedback loop, cognitive load, flow state.
- Example: first month in a newly created role in a 150-developer organization, I observe, measure and publish three frictions with numbers.

**The answer to avoid**: "DevX is just DevOps with another name." The interviewer hears that I do not see the difference in customer: I may tune servers while developers keep losing their day.

**My 30-second answer**:

> "For me, Developer Experience is everything between a developer's idea and their code in production: installing, understanding, testing, waiting for CI, deploying, finding the docs. The SRE protects production reliability, the DevOps engineer tools delivery, the platform team provides self-service infrastructure. My customer is the developer, and my question is: where do they lose time or energy? I lean on the 2023 DevEx framework, which looks at three things: the feedback loop, mental load and focus. For example, in a newly created role in a 150-developer organization, my first month is for observing, measuring and publishing three frictions with numbers."

**Read next**: [Inner loop and outer loop](../../knowledge/devx.md#inner-loop-and-outer-loop), [Platform engineering](../../knowledge/devx.md#platform-engineering-the-platform-as-a-product), [SPACE and DevEx](../../knowledge/livraison.md#measuring-developer-experience-space-and-devex), [Team Topologies](../../knowledge/culture-entreprise.md#team-topologies)

### "How do you treat an internal platform as a product?", "When do you create a platform team?"

**In plain words.** The team-core team gets the same tickets every week: "create a database", "create a repository". Instead of answering by hand, we build a tool developers use themselves, and we treat it as a product: users, a roadmap, a usage measure. A platform nobody uses willingly is a failure, even if it never goes down.

- I start from the users (developers) and their frequent tasks: create a service, deploy it, read its logs.
- I first ship the smallest useful platform, one that solves a task end to end (Thinnest Viable Platform, "Team Topologies", 2019), rather than ten half-finished features.
- I publish a roadmap and a feedback channel, and I measure voluntary <span class="term" data-term="adoption">adoption</span>, not only availability.
- If a team works around the platform, it is a product signal, not a lack of discipline: I go and see what their scripts do that the tool does not.
- I create a platform team when the infrastructure team gets the same tickets every week ("create a database", "create a repository").

**The answer to avoid**: "We build the full platform, then ask teams to use it." I spend months on ten half-finished features, and teams keep their scripts because nothing solves their real problem.

**My 30-second answer**:

> "I start from the developers and their frequent tasks: creating a service, deploying it, reading its logs. I first ship the smallest useful platform, one that solves a task end to end, what the book Team Topologies calls the Thinnest Viable Platform. I publish a roadmap and a feedback channel, and I measure voluntary adoption, not only availability. If a team works around the platform, I go and see what their scripts do that my tool does not: it is a product signal. I create a platform team when infrastructure gets the same tickets every week; with three teams and few repeated requests, it would be too early."

**Read next**: [Platform engineering](../../knowledge/devx.md#platform-engineering-the-platform-as-a-product), [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done), [CNCF Platforms White Paper](../../knowledge/textes-fondateurs.md#cncf-platforms-white-paper-2023)

### "How do you find developers' real friction points?", "Our team delivers slowly, how do you find out why?"

**In plain words.** A change by grace takes five days to reach production. Everyone blames CI, but when we follow the change step by step, CI takes ten minutes and the rest is waiting: a review, a weekly deployment. A friction is whatever slows people down or annoys them daily, and many have become invisible through habit.

- I cross three sources: what developers say (interviews, short survey), what I observe while doing a real task with them, and what the tools measure (CI duration, review wait).
- I observe because many <span class="term" data-term="process-friction">frictions</span> have become invisible: a `.env` copied by hand "is normal".
- I draw a <span class="term" data-term="value-stream-mapping">value stream map</span> (Rother and Shook, "Learning to See", 1999) of a typical change, with work time and wait time.
- I look for the constraint (Goldratt, "The Goal", 1984): often 4 days of waiting out of 5, and CI weighs only a few minutes.
- I put a number on each friction (frequency, duration, people affected) and have the map validated by the teams.

**The answer to avoid**: "I send a survey and fix what people mention most." I miss the frictions that became normal, like the config file copied by hand, and I may speed up a step that weighs almost nothing.

**My 30-second answer**:

> "I cross three sources: what developers say in interviews or a short survey, what I observe while doing a real task with them, and what the tools measure, like CI duration or review wait. I observe because many frictions have become invisible: a .env file copied by hand is just normal to them. Then I draw the journey of a typical change, with work time and wait time, which is called a value stream map. Often, out of five days, four are waiting and CI weighs only a few minutes, these are example numbers. I put a number on each friction and have the map validated by the teams before choosing what to fix."

**Read next**: [Value stream mapping](../../knowledge/culture-entreprise.md#value-stream-mapping), [Theory of constraints](../../knowledge/culture-entreprise.md#theory-of-constraints), [Little's law and WIP limits](../../knowledge/culture-entreprise.md#littles-law-and-wip-limits), [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Finding frictions by observation](../../knowledge/devx.md#finding-frictions-by-observation)

## Measuring experience and productivity

### "How do you measure developer experience without monitoring individuals?"

**In plain words.** A manager at acme.example wants a board with each developer's number of commits. The day that number judges someone, people split their commits to inflate it, and the number means nothing anymore: that is Goodhart's law. So I measure teams and tools, never people.

- I measure teams and systems, never people: as soon as a number judges someone, it gets gamed, that is <span class="term" data-term="goodhart-law">Goodhart's law</span> (1975).
- I cross <span class="term" data-term="perceptual-measure">perceptual measures</span> (survey) and system measures (CI duration, review delay), as the <span class="term" data-term="space-framework">SPACE framework</span> recommends (Forsgren et al., ACM Queue, 2021).
- Few indicators, each tied to a possible decision.
- A public charter: what we measure, what for, what we forbid ourselves (commits or lines per person).
- Example: a per-team board in three blocks, delivery flow, feedback loop, perception, shown to the teams before management.

**The answer to avoid**: "I look at commits and lines of code per developer." I lose the teams' trust, the numbers get gamed, and the person who helps others looks like the least productive one.

**My 30-second answer**:

> "I measure teams and systems, never people, because a number that judges someone ends up gamed. I cross two kinds of measures, as the SPACE framework recommends: what people feel, through a survey, and what the tools measure, like CI duration or review delay. I keep few indicators, each tied to a possible decision. I write a public charter that says what we measure, what for, and what we forbid ourselves, like commits per person. For example, a per-team board in three blocks, delivery, feedback loop, perception, that I show to the teams before I show it to management."

**Read next**: [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [SPACE and DevEx](../../knowledge/livraison.md#measuring-developer-experience-space-and-devex), [Goodhart's law](../../knowledge/lois-et-principes.md#goodharts-law), [Avoiding the Goodhart trap](../../knowledge/culture-entreprise.md#avoiding-the-goodhart-trap)

### "What are the DORA metrics, and how do you use them in a DevX approach?"

**In plain words.** The team running my-api, an acme.example service, takes six days between a ready change and its release to production. The DORA metrics are four standard numbers that say whether a team delivers fast without breaking things: how many deployments, how long they take, how many fail, and how long it takes to recover. They say where things are stuck, not why.

- The four <span class="term" data-term="dora-metrics">DORA metrics</span> ("Accelerate", 2018, and the State of DevOps reports since 2014): deployment frequency, change <span class="term" data-term="lead-time">lead time</span>, change failure rate, time to restore; recent editions redefine some of them, to check.
- I compute them automatically from the Git forge, the deployment tool and the incident tool, never by manual entry.
- It is a thermometer: it says where things are stuck, not why. I split the lead time into steps (review, CI, wait for deployment).
- I compare a team with itself over time, and I read speed and stability together.
- Example: 6 days of lead time on my-api, 3.7 of them waiting for the weekly deployment [example numbers].

**The answer to avoid**: "We aim for the elite category of the DORA report, and we compare teams with each other." Teams game the numbers to win the ranking, and I still do not know which step is slow.

**My 30-second answer**:

> "The DORA metrics, made popular by the book Accelerate in 2018, are four: deployment frequency, change lead time, change failure rate and time to restore after an incident. I compute them automatically from the Git forge, the deployment tool and the incident tool, never by manual entry. It is a thermometer: it says where things are stuck, not why, so I split the lead time into steps, review, CI, wait for deployment. For example, on my-api, six days of lead time with 3.7 of them waiting for the weekly deployment, these are example numbers: there, speeding up CI would barely help. I compare a team with itself over time, never with another team, and I read speed and stability together."

**Read next**: [Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Accelerate](../../knowledge/textes-fondateurs.md#forsgren-humble-and-kim-accelerate-2018), [Exercise 5: compute the DORA metrics](exercices.md#exercise-5-compute-the-dora-metrics-from-the-data)

### "How do you design a useful developer survey?"

**In plain words.** acme.example sent a 60-question survey, only a quarter of developers answered, and nobody ever saw a result. The next time, even fewer people answered. A useful survey is short, comes back regularly with the same questions, and leads to visible actions.

- A short <span class="term" data-term="developer-survey">survey</span> (under ten minutes), repeated every quarter or half-year with the same questions, to follow a trend.
- Each question maps to a lever (CI, documentation, local environment, interruptions), on a Likert scale (1932) from 1 to 5, plus one or two open questions.
- An <span class="term" data-term="anonymity-threshold">anonymity threshold</span>: no group with fewer than 5 answers is shown.
- A summary published within two weeks, with three actions: a survey without follow-up makes the <span class="term" data-term="survey-response-rate">response rate</span> of the next one drop.
- Example: a 60-question survey with 25% answers becomes 15 questions, relayed by the team leads.

**The answer to avoid**: "I send a big questionnaire to cover every topic at once." People give up halfway, I get no trend from one survey to the next, and the response rate collapses next time.

**My 30-second answer**:

> "I run a short survey, under ten minutes, repeated every quarter or half-year with the same questions to follow a trend. Each question maps to a lever I can pull, like CI, documentation or the local environment, with a score from 1 to 5 and one or two open questions. I show no group with fewer than five answers, so nobody can be recognized. I publish a summary within two weeks with three actions, because a survey without follow-up makes the next response rate drop. For example, a 60-question survey with 25% answers becomes 15 questions relayed by the team leads, these are example numbers."

**Read next**: [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Exercise 6: analyse a survey](exercices.md#exercise-6-analyse-a-developer-survey-without-exposing-anyone)

### "How do you put a number on the return on investment of a DevX project?", "How do you know your DevX project was useful?"

**In plain words.** I want to spend four months speeding up team-core's CI. Management asks: what do we get back? Without a baseline, a measure taken before, I cannot prove anything; with one, I compute the time recovered and compare it with the project cost.

- Without a <span class="term" data-term="baseline">baseline</span>, no gain can be shown: I measure before.
- I compute the time recovered (frequency, people, minutes saved), with written assumptions and a caution factor, because not everyone waits in front of the screen.
- Example of a calculation out loud: 120 developers, 4 pipelines a day, 15 minutes saved, so 120 hours a day, about 7 full-time equivalents after caution, for a 4 person-month project [example numbers].
- I compare with the <span class="term" data-term="opportunity-cost">opportunity cost</span> and quote the cost of delay (Reinertsen, 2009) to rank projects.
- Afterwards: the same measure, a guard metric (change failure rate), and the same survey question to check the gain is felt.

**The answer to avoid**: "Developers will be happier, you can tell." Management hears a project with no number, which loses against any project that has one.

**My 30-second answer**:

> "First, I measure before starting, otherwise no gain can be shown. Then I compute the time recovered out loud, with written assumptions: for example 120 developers, 4 pipelines a day, 15 minutes saved, so 120 hours a day, these are example numbers. I apply a caution factor, because nobody really waits in front of the screen during CI, and I land on about 7 full-time equivalents, for a 4 person-month project. I compare with the opportunity cost, meaning what the team will not do in that time. Afterwards, I take the same measure again, check that a guard metric like the change failure rate did not get worse, and ask the same survey question to see whether the gain is felt."

**Read next**: [Return on investment](../../knowledge/culture-entreprise.md#return-on-investment), [Cost of delay](../../knowledge/culture-entreprise.md#cost-of-delay), [Measuring success (DevX)](../../knowledge/devx.md#measuring-success), [Proving a tool's value with a pilot](../../knowledge/devx.md#proving-a-tools-value-with-a-pilot)

## The inner loop: workstation and local environment

### "A newcomer needs two days to run the tests, what do you do?", "How do you bring project setup down to a single command?"

**In plain words.** grace joins acme.example on Monday and spends two days installing the right Python version, asking for a config file and starting a database. All that knowledge was in her colleagues' heads. I put it in the repository so that one command is enough.

- I time the <span class="term" data-term="project-setup">project setup</span> on a fresh machine, noting every blocker.
- I put in the repository what was in people's heads: tool versions read by a <span class="term" data-term="tool-version-manager">version manager</span> like mise, dependencies pinned by a <span class="term" data-term="lockfile">lockfile</span>, local services in Docker Compose.
- I provide `setup` and `doctor`, which says exactly what is missing and how to fix it ("Scripts to Rule Them All", GitHub, 2015).
- A weekly CI job replays the setup on a blank image, so it does not break silently.
- Measurable goal: under 30 minutes from clone to first green test, checked with the next newcomer.

**The answer to avoid**: "I write a wiki page with all the steps." The page is out of date the following week, and the next newcomer still loses two days, this time following wrong instructions.

**My 30-second answer**:

> "I start by timing the project setup myself on a fresh machine, noting every blocker. Then I put in the repository what was in people's heads: tool versions read by a version manager like mise, dependencies pinned in a lockfile, meaning a file that fixes the exact version of each package, and local services in Docker Compose. I provide a setup command and a doctor command, which says exactly what is missing and how to fix it. A weekly CI job replays the setup on a blank machine, so it does not break silently. My measurable goal: under 30 minutes from clone to first green test, checked with the next newcomer."

**Read next**: [Setting up a project in one command](../../knowledge/devx.md#setting-up-a-project-in-one-command), [Development tools: mise, uv](../../knowledge/outils.md#developer-tooling-mise-uv-ruff-yarn), [Manifest and lockfile](../../knowledge/gestionnaires-paquets.md#manifest-and-lockfile), [Exercise 3: doctor script](exercices.md#exercise-3-write-a-workstation-diagnostic-script-doctor)

### "How do you speed up the inner loop (edit, build, test)?"

**In plain words.** ada changes one line in my-api and waits two minutes for the image to rebuild before seeing the result. She does this thirty times a day, and after a few seconds of waiting she goes off to read her messages. The inner loop is that edit, run, check cycle on her own machine, and every second in it counts.

- The <span class="term" data-term="inner-loop">inner loop</span> repeats dozens of times an hour: beyond a few seconds, the developer switches windows (Nielsen, "Response Time Limits", 1993).
- I measure a typical round, then three principles: run only what is touched, keep what is ready (<span class="term" data-term="hot-reload">hot reload</span>, cache, database left running), leave the long checks to the <span class="term" data-term="outer-loop">outer loop</span>.
- Example: my-api rebuilds an image on every try, 2 minutes; with the code mounted as a volume and `uvicorn --reload`, one second; `pytest --lf` reruns only the failing test.
- I document this mode as the default one in `mise run dev`.

**The answer to avoid**: "I buy developers more powerful machines." I spend money without touching the cause, which is rebuilding everything on every try.

**My 30-second answer**:

> "The inner loop is edit, run, check, dozens of times an hour; beyond a few seconds, the developer switches windows and loses the thread. I measure a typical round, then apply three principles: run only what is touched, keep ready what can be kept ready, and leave the long checks to CI. For example, my-api rebuilt an image on every try, two minutes; with the code mounted into the container and uvicorn in reload mode, it drops to one second. For tests, pytest --lf reruns only the failing tests. And I make this fast mode the default in mise run dev, so nobody has to discover it alone."

**Read next**: [Speeding up the inner loop](../../knowledge/devx.md#speeding-up-the-inner-loop), [Docker Compose and code mounted through a volume](../../knowledge/devx.md#docker-compose-and-code-mounted-through-a-volume)

### "How do you make the local environment close to production without making it heavy?"

**In plain words.** The acme.example online shop team tests locally with SQLite, a small database in a file, while production runs on PostgreSQL. Two bugs reach production because the two databases do not behave the same. I do not copy all of production, I only align what has already caused bugs.

- I do not copy production: I look for <span class="term" data-term="dev-prod-parity">parity</span> where gaps already caused bugs (same database engine and version, same language, same migrations), factor X of The Twelve-Factor App (2011).
- Example: SQLite locally, PostgreSQL in production, two bugs in production; I switch to a real PostgreSQL with <span class="term" data-term="testcontainers">Testcontainers</span>, version written in a single place.
- For an external provider, a <span class="term" data-term="service-double">service double</span> checked by <span class="term" data-term="contract-test">contract tests</span>.
- For what does not fit on a laptop, an <span class="term" data-term="ephemeral-environment">ephemeral environment</span> in the cluster.

**The answer to avoid**: "I run a full copy of production on every laptop." Laptops crawl, setup explodes, and developers end up unplugging everything.

**My 30-second answer**:

> "I do not copy production: I look for parity where gaps have already caused bugs, same database engine and version, same language, same migrations. For example, a team had SQLite locally and PostgreSQL in production, with two bugs in production; I switch to a real PostgreSQL started by Testcontainers, a library that runs the database in a container during tests, with the version written in a single place. For an external provider, like a payment service, I use a service double, a fake service checked by contract tests. For what does not fit on a laptop, I use an ephemeral environment in the cluster. I do not add parity where no gap has ever caused trouble, because each addition makes the machine heavier."

**Read next**: [Local or remote environment](../../knowledge/devx.md#local-or-remote-environment), [Integration tests with Testcontainers](../../knowledge/qualite.md#integration-tests-with-testcontainers), [Contract tests and API mocks](../../knowledge/qualite.md#contract-tests-and-api-mocks), [The Twelve-Factor App](../../knowledge/textes-fondateurs.md#wiggins-the-twelve-factor-app-2011), [Which environment for which test](../../knowledge/devx.md#which-environment-for-which-test), [Simulating a third party that fails or is slow](../../knowledge/qualite.md#simulating-a-third-party-that-fails-or-is-slow)

### "My image is 1 GB and takes four minutes to rebuild on every change, what do you do?"

**In plain words.** Every time she changes a line of code, grace waits four minutes for Docker to reinstall all the dependencies. The cause is almost always the order of steps in the Dockerfile: Docker caches each step, or layer, but as soon as one layer changes, all the following ones are redone. If the code is copied before the install, every change reruns the install.

- The main problem is the layer order: `COPY . .` before the install invalidates the <span class="term" data-term="docker-layer-cache">layer cache</span> on every change.
- I copy the lockfile first, install, then copy the code; I add a BuildKit cache mount and a `.dockerignore`.
- A <span class="term" data-term="multi-stage-build">multi-stage build</span> gives a `dev` target and a `prod` target, slim, without test tools, with a non-root user.
- I measure build time and size before and after, then I put this Dockerfile in the service template.

**The answer to avoid**: "I switch to a lighter base image." The image shrinks a little, but it still takes four minutes to rebuild, because the layer order has not changed.

**My 30-second answer**:

> "The main problem is the layer order: a COPY of all the code before the install invalidates the cache on every change. I copy the lockfile first, install the dependencies, then copy the code, and I add a BuildKit cache mount and a .dockerignore file. Then I use a multi-stage build, with a dev target and a slim prod target, without test tools, running as a non-root user. I measure build time and size before and after. Then I put this Dockerfile in the service template, so new services get it by default."

**Read next**: [Multi-stage image](../../knowledge/kubernetes.md#multi-stage-image-fast-to-rebuild-light-in-production), [Exercise 2: Dockerfile](exercices.md#exercise-2-make-a-dockerfile-quick-to-rebuild)

## The outer loop: CI/CD

### "Our CI takes 30 minutes, where do you start?", "How do you halve the duration of a CI?"

**In plain words.** team-core's CI runs all its jobs one after the other and takes 28 minutes. The critical path is the longest chain of jobs that must wait for each other: it alone sets the total duration. I measure first, I shorten that path, and only then do I optimize a job.

- I measure first: each job's duration at p50 and <span class="term" data-term="p95">p95</span>, runner wait, <span class="term" data-term="critical-path">critical path</span>, rerun rate.
- Only the critical path sets the duration (theory of constraints, Goldratt, 1984): I remove waiting before optimizing a job.
- Then `needs` to parallelize, a cache keyed on the lockfile, test <span class="term" data-term="test-shard">shards</span>, and `rules: changes` to run only what is needed.
- Example: 28 minutes in series become about 5 minutes of critical path [example numbers].
- I watch order-dependent tests for two weeks, then turn this CI into a shared component; Fowler ("Continuous Integration", 2000, revised in 2024) quotes a target of about ten minutes.

**The answer to avoid**: "I add more runners." If the jobs run in series, more machines shorten nothing, and I pay more for the same wait.

**My 30-second answer**:

> "I measure first: each job's duration, at the median and at p95, meaning the value 95% of runs stay under, the wait for a free machine, the critical path and the rerun rate. Only the critical path sets the duration, so I remove waiting before optimizing a job. Then I parallelize with needs, add a cache keyed on the lockfile, split tests into chunks that run in parallel, and run only what the change touches. For example, 28 minutes in series become about 5 minutes of critical path, these are example numbers. I watch order-dependent tests for two weeks, then share this setup as a common component for the other repositories."

**Read next**: [A fast and reliable CI](../../knowledge/devx.md#a-fast-and-reliable-ci), [Parallelizing without breaking](../../knowledge/qualite.md#parallelising-without-breaking-things), [Theory of constraints](../../knowledge/culture-entreprise.md#theory-of-constraints), [Exercise 1: CI pipeline](exercices.md#exercise-1-halve-the-duration-of-a-ci-pipeline)

### "What do you do with a flaky test?", "How do you handle flaky tests at organization scale?"

**In plain words.** The shop's payment test fails one time in ten, without any code change. Developers rerun until green, then end up ignoring every red, real bugs included. A flaky test is a test that fails and then passes on the same code.

- A <span class="term" data-term="flaky-test">flaky test</span> costs twice: reruns, and teams that learn to ignore red.
- I define it as a test that fails and passes on the same commit, and I detect it automatically from stored JUnit reports.
- I put it in <span class="term" data-term="test-quarantine">quarantine</span>: it still runs but no longer blocks, with a ticket, an owning team and a deadline (Micco, Google Testing Blog, 2016).
- No silent automatic retry as a lasting fix.
- I publish an indicator (pipelines failed because of a flaky test) and I praise the teams that fix theirs.

**The answer to avoid**: "I configure CI to automatically rerun failing tests." The red disappears, but the problem stays hidden, and a real intermittent bug ends up in production.

**My 30-second answer**:

> "A flaky test costs twice: in reruns, and in teams that learn to ignore red. I define it precisely, a test that fails and passes on the same commit, and I detect it automatically from stored test reports. I put it in quarantine: it still runs but no longer blocks the merge, with a ticket, an owning team and a deadline. I do not use silent automatic retries as a lasting fix. I publish the share of pipelines failed because of a flaky test, and I publicly thank the teams that fix theirs."

**Read next**: [Flaky test](../../knowledge/qualite.md#flaky-test), [Strategy for a flaky test](../../knowledge/qualite.md#strategy-for-a-flaky-test), [Keeping the history](../../knowledge/qualite.md#keeping-the-history), [Exercise 4: flaky tests](exercices.md#exercise-4-detect-and-quarantine-flaky-tests), [Quarantining without blocking](../../knowledge/qualite.md#quarantining-without-blocking)

### "How do you provide reusable CI templates without blocking teams?"

**In plain words.** acme.example has 40 copies of the same CI file, each changed a little differently. A flaw in the base image means fixing 40 files. A shared, versioned template is fixed once, and each team chooses when to move to the new major version.

- A template that covers the common case with no configuration: a Python repository includes it in three lines and gets lint, tests, security scan and image.
- I publish it as a <span class="term" data-term="versioned-component">versioned component</span>, with <span class="term" data-term="semantic-versioning">SemVer</span> (specification 2.0.0, 2013): each team chooses when to move to the next major.
- Parameters for frequent variations, so nobody needs to copy the template.
- Example: 40 diverging copies of a `.gitlab-ci.yml` become one component, migrated on 5 pilot repositories, then through automatic MRs with Renovate.
- A flaw in the base image is then fixed once, for everyone.

**The answer to avoid**: "I enforce a single CI file that nobody is allowed to change." Teams with a slightly different need copy the file and change it anyway, and I am back to 40 copies.

**My 30-second answer**:

> "I build a template that covers the common case with no configuration: a Python repository includes it in three lines and gets lint, tests, security scan and image. I publish it as a versioned component with SemVer, where a major version signals a breaking change: each team chooses when to move to the next major. I add parameters for frequent variations, so nobody needs to copy the template. For example, 40 diverging copies become one component, migrated first on 5 pilot repositories, then through automatic MRs opened by Renovate. After that, a flaw in the base image is fixed once, for everyone."

**Read next**: [Shared, versioned CI component](../../knowledge/devx.md#shared-versioned-ci-component), [SemVer](../../knowledge/devx.md#semver-the-contract-of-an-internal-library-cli-or-component), [CI/CD: GitLab CI, Renovate](../../knowledge/outils.md#cicd-and-code-quality-gitlab-ci-sonarqube-renovate)

### "How do you keep dependencies up to date without spending your life on it?"

**In plain words.** The acme.example orders service has not updated its libraries for two years, and moving to the latest version now takes three weeks. Updating a little every week costs almost nothing; doing it all at once costs a lot. A bot opens the update requests, CI checks them.

- A <span class="term" data-term="dependency-update-bot">dependency update bot</span> (Renovate) opens the MRs, CI checks them.
- Automatic merge of green patches, planned majors, and an indicator of majors lagging behind.
- The lockfile is committed, and CI installs exactly what it says (`uv sync --frozen`, `npm ci`).
- On the security side: a single registry, hashes in the lockfile, a minimum delay before adopting a brand-new version.

**The answer to avoid**: "Once a year, we block a week to update everything." The version gaps are huge, everything breaks at the same time, and a known vulnerability stays open for months.

**My 30-second answer**:

> "I let a dependency update bot like Renovate open the MRs, and CI checks them. Patches with green CI are merged automatically, major versions are planned, and I follow an indicator of majors lagging behind. The lockfile is committed, and CI installs exactly what it says, with uv sync --frozen or npm ci. On the security side, I keep a single registry, package hashes in the lockfile, and a minimum delay before adopting a brand-new version. I do not turn on automatic merge for a repository with weak tests, because green CI proves nothing there."

**Read next**: [Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies), [Manifest and lockfile](../../knowledge/gestionnaires-paquets.md#manifest-and-lockfile), [Securing the install](../../knowledge/gestionnaires-paquets.md#securing-installation)

### "The product owner waits for staging to validate screens, what do you propose?"

**In plain words.** The shop's product owner waits a week for changes to reach staging, the shared test environment, to validate the screens. If they find a problem, the developer has already moved on. A preview environment is a temporary copy of the application created for each MR, with a link to click.

- I first check who uses these environments, and what for.
- One <span class="term" data-term="preview-environment">preview environment</span> per MR, created by CI, its address posted in the MR, destroyed on merge or after five days without a commit.
- At first, the front end only, plugged into the APIs of the <span class="term" data-term="integration-env">integration environment</span>, without duplicating the whole system.
- The real difficulties: fake seed data, test secrets separate from production, a cost cap.
- I measure the product owner's late feedback, and extend to the most requested back ends if the need is confirmed.

**The answer to avoid**: "I create a full environment, every service, for each MR." The cost explodes, creations often fail, and nobody checked whether a front end alone was enough.

**My 30-second answer**:

> "I first check who uses these environments, and what for. Then I propose one preview environment per MR, created by CI, with its address posted in the MR, and destroyed on merge or after five days without a commit. At first, I deploy only the front end, plugged into the APIs of the integration environment, without duplicating the whole system. The real difficulties are fake seed data, test secrets separate from production and a cost cap. I measure the product owner's late feedback, and I extend to back ends only if the need is confirmed."

**Read next**: [Preview environment per merge request](../../knowledge/devx.md#preview-environment-per-merge-request), [Environments](../../knowledge/kubernetes.md#environments), [Which environment for which test](../../knowledge/devx.md#which-environment-for-which-test)

## Golden paths, scaffolding and self-service

### "What is a golden path, and how do you build one?", "Golden path or enforced rule?"

**In plain words.** At acme.example, creating a new service takes three weeks: picking a framework, writing CI, asking for a database, setting up alerts. A golden path, or paved road, is the ready-made answer to "how do we create a service here?". It is easier than the other options, but not mandatory.

- A <span class="term" data-term="golden-path">golden path</span> (Spotify Engineering, 2020) is the tooled answer to "how do we do ... here".
- I build it for the most common case (a Python HTTP service with PostgreSQL), end to end: template, ready CI, deployment, dashboards and basic alerts.
- I make it easier than the alternatives, without enforcing it: a team can leave it by taking on the cost of its difference (paved road).
- I give it an owner: an unmaintained paved road becomes a trap.
- Example: creating a service goes from three weeks to a deployment in integration the same day.

**The answer to avoid**: "The golden path is the mandatory standard, everyone must use it." Teams with a real different need work around it in secret, and I lose the signal that would have helped me improve it.

**My 30-second answer**:

> "A golden path is the tooled answer to the question: how do we do this here? I build it for the most common case, for example a Python HTTP service with PostgreSQL, end to end: template, ready CI, deployment, dashboards and basic alerts. I make it easier than the alternatives, without enforcing it: a team can leave it, but then it takes on the cost of its difference. I give it an owner, because an unmaintained paved road becomes a trap. For example, creating a service goes from three weeks to a deployment in integration the same day."

**Read next**: [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Platform engineering](../../knowledge/devx.md#platform-engineering-the-platform-as-a-product)

### "How do you keep a service template from ageing the day it is created?"

**In plain words.** team-core generated ten services from a template a year ago. Since then, the template was fixed, but the ten services kept the old version, with its bugs. To avoid this, I put as little as possible in the template and as much as possible in shared building blocks that update through a simple version bump.

- I put the minimum in the template and the maximum in shared, versioned building blocks (CI component, base image, logging library): updates arrive through a version bump.
- For the generated part, a <span class="term" data-term="scaffolding">scaffolding</span> tool that can update, like Copier (`copier update`) or cruft for cookiecutter.
- The template's CI generates a project and runs its tests on every change.
- I measure the <span class="term" data-term="template-drift">drift</span>: the share of services up to date, shown in the catalogue.

**The answer to avoid**: "We fix the template, new services will benefit." Services already created stay on the old version, and the gap grows with every fix.

**My 30-second answer**:

> "I put the minimum in the template and the maximum in shared, versioned building blocks: the CI component, the base image, the logging library. That way, updates reach existing services through a version bump. For the truly generated part, I use a tool that can update an already created project, like copier update. The template's CI generates a project and runs its tests on every change, so it never breaks silently. And I measure the drift, meaning the share of services that are up to date, shown in the catalogue."

**Read next**: [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Exercise 7: template and drift](exercices.md#exercise-7-test-a-service-template-and-track-its-drift)

### "How do you offer self-service infrastructure without losing control?"

**In plain words.** To get a database, the acme.example orders team opens a ticket and waits eight days for an admin to create it and check the backups. With self-service, they create it themselves in minutes, and automatic rules, guardrails, reject anything dangerous, like a database without backups.

- I start from the tickets: which requests come back, how long they wait.
- For the most frequent ones (database, bucket, secret), a standard <span class="term" data-term="infrastructure-as-code">infrastructure as code</span> module with the right defaults (encryption, backups, cost labels).
- Human approvals become automatic <span class="term" data-term="guardrail">guardrails</span> in <span class="term" data-term="policy-as-code">policy as code</span> (Open Policy Agent, graduated at the CNCF in 2021): a database without backups is rejected by CI.
- Each resource has an owning team and a visible cost.
- Example: getting a database goes from eight days to under an hour [example numbers].

**The answer to avoid**: "I give every team cloud admin rights." Databases get created without encryption or backups, nobody knows who owns them, and the bill climbs.

**My 30-second answer**:

> "I start from the tickets: which requests come back, and how long they wait. For the most frequent ones, database, bucket, secret, I provide a standard infrastructure as code module, meaning infrastructure described in code, with good defaults: encryption, backups, cost labels. Human approvals become automatic rules written as code, with a tool like Open Policy Agent: a database without backups is rejected by CI. Each resource has an owning team and a visible cost. For example, getting a database goes from eight days to under an hour, these are example numbers."

**Read next**: [Platform engineering](../../knowledge/devx.md#platform-engineering-the-platform-as-a-product), [Terraform and OpenTofu](../../knowledge/outils.md#terraform-and-opentofu-the-declarative-standard), [Crossplane](../../knowledge/outils.md#crossplane-infrastructure-driven-by-kubernetes)

### "How do you evolve an internal library, SDK or CLI without breaking its users?"

**In plain words.** The acme.example internal devctl CLI, a command-line tool, is used by 30 teams. If I rename an option, scripts I do not even know about break. A breaking change is expensive, so I evolve the tool without breaking the people already using it.

- Every <span class="term" data-term="breaking-change">breaking change</span> is expensive, because I have users I do not all know (Hyrum's law).
- The <span class="term" data-term="open-closed">open/closed</span> principle becomes an <span class="term" data-term="extension-point">extension point</span>: a team writes a plugin instead of changing the core.
- Small, focused modules, injectable dependencies, <span class="term" data-term="sensible-default">sensible defaults</span> and the principle of <span class="term" data-term="least-astonishment">least astonishment</span>.
- SemVer as a contract, an `--output json` treated as an API, and a <span class="term" data-term="deprecation">deprecation policy</span>: a warning for two minors, removal in a major.
- Example: a `devctl` CLI with 80 options and one request a week moves to a plugin system.

**The answer to avoid**: "I publish the new version, teams will adapt their code." Thirty teams break on the same morning, and they lose trust in all my tools.

**My 30-second answer**:

> "Every breaking change is expensive, because I have users I do not all know: Hyrum's law says any observable behavior ends up being relied on by someone. I plan extension points, for example plugins, so a team can add its need without changing the core. I keep modules small, defaults sensible and behavior unsurprising. I use SemVer as a contract, I treat an --output json output as an API, and I have a deprecation policy: a warning for two minor versions, then removal in a major. For example, a devctl CLI with 80 options, which got one request a week, moves to a plugin system."

**Read next**: [SemVer](../../knowledge/devx.md#semver-the-contract-of-an-internal-library-cli-or-component), [O: open/closed](../../knowledge/principes-conception.md#o-openclosed), [Component principles](../../knowledge/principes-conception.md#component-principles), [Principle of least astonishment](../../knowledge/principes-conception.md#principle-of-least-astonishment), [Hyrum's law](../../knowledge/lois-et-principes.md#hyrums-law), [Extension points through plugins](../../knowledge/principes-conception.md#extension-points-through-plugins)

### "What do you do when a team wants to leave the golden path?"

**In plain words.** The acme.example payments team wants to write a service in Go, while the golden path is in Python, because it must handle 5,000 messages per second. Its request teaches me something about the limits of the path. I accept it, but the team bears the cost of its difference, and the security rules stay the same.

- I start by understanding: a request to deviate is often a <span class="term" data-term="product-signal">product signal</span>.
- I separate the non-negotiable (security, secrets, deployment traceability) from what can vary (language, framework).
- The team that leaves takes on the <span class="term" data-term="cost-of-difference">cost of its difference</span>: its CI, its updates, its on-call documentation.
- I write the deviation down in an ADR (Nygard, 2011); if three teams ask for the same deviation, it joins the path.
- Example: a Go service for 5,000 messages per second, accepted with its common obligations.

**The answer to avoid**: "No, everyone follows the standard, no exceptions." The team works around the rule without saying so, or suffers in silence, and I lose the signal that would have made the path evolve.

**My 30-second answer**:

> "I start by understanding, because a request to deviate is often a product signal. I separate the non-negotiable, security, secrets, deployment traceability, from what can vary, like the language or the framework. The team that leaves the path takes on the cost of its difference: its CI, its updates, its on-call documentation. I write the deviation in an ADR, a short note that keeps the decision and its reasons, and if three teams ask for the same deviation, it joins the path. For example, I accepted a Go service for 5,000 messages per second, with the common obligations."

**Read next**: [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Designing before coding](../../knowledge/livraison.md#design-before-coding), [Tech radar](../../knowledge/outils.md#tech-radar-thoughtworks-byor-zalando-aoe-cncf), [Waivers and the target architecture](../../knowledge/architecture.md#waivers-and-the-target-architecture)

## Developer portal and documentation

### "Should we set up a developer portal like Backstage?"

**In plain words.** At acme.example, nobody knows who owns the orders service or where its docs are. Backstage is an open source portal that answers these questions, but it is a real application to keep alive, with a team. Before the portal comes an accurate service catalogue.

- I start from the unanswered questions: who owns this service, where are its docs, how do I create a service?
- A <span class="term" data-term="developer-portal">developer portal</span> pays off from a few dozen services; Backstage (Spotify, open source in 2020) is an application to keep alive, with a team.
- I start with the <span class="term" data-term="service-catalog">service catalogue</span>, filled automatically by one `catalog-info.yaml` per repository, checked by CI: a wrong catalogue is worse than none.
- I measure usage (visits, searches without results, services without an owner) before adding plugins, and compare with the <span class="term" data-term="total-cost-ownership">total cost</span> of a commercial portal.

**The answer to avoid**: "Yes, we install Backstage with all the plugins." I end up with an empty or wrong portal nobody opens, and a team busy maintaining it.

**My 30-second answer**:

> "I start from the unanswered questions: who owns this service, where are its docs, how do I create a new service? A portal pays off from a few dozen services, and Backstage needs a team to keep it alive. I start with the service catalogue, filled automatically by a catalog-info.yaml file in each repository, checked by CI, because a wrong catalogue is worse than none. I measure usage, visits, searches without results, services without an owner, before adding plugins. With about fifteen services, a well-kept wiki page is enough, and I always compare with the total cost of a commercial portal."

**Read next**: [Developer portal and catalogue](../../knowledge/devx.md#developer-portal-and-catalogue), [Collaboration: Backstage](../../knowledge/outils.md#collaboration-jira-confluence-slack-backstage), [Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership)

### "How do you treat documentation as a product?", "You get the same questions every week in the help channel, what do you do?"

**In plain words.** In team-core's help channel, grace answers the same question every week: "how do I connect to the test database?". The answer exists, but it is lost in a two-year-old wiki page. Treating docs as a product means starting from the real questions and deleting what is wrong.

- I start from the real questions in the support channel: over a month, the twenty most frequent.
- I put the technical docs in the repository, as <span class="term" data-term="docs-as-code">docs as code</span>: changed in the same MR as the code, reviewed, published by CI.
- I separate page types with <span class="term" data-term="diataxis">Diátaxis</span> (Procida, from about 2017): tutorial, how-to guide, reference, explanation.
- I measure pages read, searches without results and freshness, and I delete what is wrong: a wrong page does more harm than a missing one.

**The answer to avoid**: "We write complete documentation of the whole system." Nobody reads it, it goes stale, and the same questions keep coming into the channel.

**My 30-second answer**:

> "I start from the real questions in the help channel: over a month, I note the twenty most frequent. I put the technical docs in the repository, as docs as code, meaning changed in the same MR as the code, reviewed and published by CI. I separate page types with the Diátaxis method: tutorial, how-to guide, reference, explanation. I measure pages read, searches without results and page freshness. And I delete what is wrong, because a wrong page does more harm than a missing one."

**Read next**: [Documentation](../../knowledge/devx.md#documentation)

### "How do you shorten a newcomer's onboarding?"

**In plain words.** ada joins acme.example and takes three weeks before shipping her first change: waiting for access, a machine to set up, a project that does not start. Onboarding is a new colleague's arrival, and I measure the time to their first change in production.

- Two measures: the <span class="term" data-term="time-to-first-change">time to first change</span> in production, and how the newcomer feels after thirty days.
- I remove blockers one by one: access created automatically by team, machine set up by script, each project startable in one command.
- A list of small real tasks and a buddy for the <span class="term" data-term="onboarding">onboarding</span>.
- Each newcomer fixes the docs that blocked them: they are the best placed to see what is missing.
- Example: from three weeks to an MR merged in production within the first three days [example numbers].

**The answer to avoid**: "We give her a buddy and a week to read the docs." She reads partly wrong docs, waits for her access, and the buddy spends the week unblocking problems the tooling should have solved.

**My 30-second answer**:

> "I follow two measures: the time to first change in production, and how the newcomer feels after thirty days. I remove blockers one by one: access created automatically by team, machine set up by script, each project startable in one command. I prepare a list of small real tasks and a buddy. Each newcomer fixes the docs that blocked them, because they are the best placed to see what is missing. For example, we go from three weeks to an MR merged in production within the first three days, these are example numbers."

**Read next**: [Onboarding](../../knowledge/devx.md#onboarding), [Setting up a project in one command](../../knowledge/devx.md#setting-up-a-project-in-one-command)

## Adoption, migrations and deprecations

### "How do you get a tool adopted without imposing it?", "Your tool is used by only three teams out of twenty, what do you do?"

**In plain words.** I built a deployment tool, and only three teams out of twenty use it. The others are not acting in bad faith: either they gain nothing right away, or switching costs them too much. My job is to find out which of the two, and fix it.

- A developer adopts a tool when they gain something from the first use: I start from a felt problem.
- I start with <span class="term" data-term="early-adopters">volunteer teams</span>, then cross the chasm to the majority (Rogers, 1962; Moore, "Crossing the Chasm", 1991) with peer testimony.
- I lower the <span class="term" data-term="switching-cost">switching cost</span>: a generated migration MR beats a twenty-page guide; I put the tool in the template.
- I talk to five teams that do not use it, without trying to convince them, and fix the most frequent blocker.
- I follow active teams every month through anonymous, per-team <span class="term" data-term="usage-telemetry">usage telemetry</span>.

**The answer to avoid**: "I ask management to make it mandatory." Teams use it grudgingly, work around it, and I never learn why it did not suit them.

**My 30-second answer**:

> "A developer adopts a tool when they gain something from the first use, so I start from a felt problem. I start with volunteer teams, then those peers' testimony convinces the majority, what Moore calls crossing the chasm. I lower the switching cost: a generated migration MR beats a twenty-page guide, and I put the tool in the template. I talk to five teams that do not use it, without trying to convince them, and fix the most frequent blocker. I follow the number of active teams every month through anonymous per-team telemetry, and if the tool still does not get used, I know how to archive it."

**Read next**: [Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Exercise 9: CLI telemetry](exercices.md#exercise-9-measure-the-usage-of-an-internal-cli-without-monitoring-developers), [Influence without authority and communities of practice](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice), [Usage telemetry for an internal tool or CLI](../../knowledge/devx.md#usage-telemetry-for-an-internal-tool-or-cli)

### "How do you retire an internal tool still used by many teams?"

**In plain words.** The old acme.example logging library is still imported in 48 repositories, and some use it in ways nobody expected. To retire it, I must find all those usages, offer a replacement, and do most of the migration myself rather than demand it from the teams.

- I inventory the usages through the syntax tree and call logs; <span class="term" data-term="hyrum-law">Hyrum's law</span> guarantees unexpected ones.
- I make sure the replacement covers the real cases, then announce a schedule: warning on import, freeze of new usages through a <span class="term" data-term="lint-rule">lint rule</span>, shutdown.
- A <span class="term" data-term="codemod">codemod</span> opens the MRs for the common cases, and I help the last ones directly.
- The team retiring the tool bears the migration cost ("Software Engineering at Google", 2020, chapter "Deprecation"); a public board shows the remaining repositories.

**The answer to avoid**: "I announce the tool stops in a month, each team migrates." Services break on shutdown day, and teams pay for a decision they did not make.

**My 30-second answer**:

> "I start with a real inventory of usages, by analyzing the code and the call logs, because Hyrum's law guarantees unexpected ones. I check that the replacement covers the real cases, then announce a schedule: a warning on import, then a lint rule that forbids new usages, then shutdown. A codemod, meaning a script that rewrites code automatically, opens the MRs for the common cases, and I help the last repositories directly. The team retiring the tool bears the migration cost, not the users. A public board shows the remaining repositories, so everyone sees the progress."

**Read next**: [Large-scale migrations](../../knowledge/devx.md#large-scale-migrations), [SemVer and deprecation](../../knowledge/devx.md#semver-the-contract-of-an-internal-library-cli-or-component), [Strangler Fig](../../knowledge/textes-fondateurs.md#fowler-strangler-fig-application-2004), [Exercise 8: retiring a library](exercices.md#exercise-8-prepare-the-removal-of-an-internal-library), [Freezing new usages of a deprecated module](../../knowledge/devx.md#freezing-new-usages-of-a-deprecated-module), [Usage telemetry for an internal tool or CLI](../../knowledge/devx.md#usage-telemetry-for-an-internal-tool-or-cli)

### "How do you move 300 repositories to a new version without spending a year on it?"

**In plain words.** acme.example must move its 300 repositories from Python 3.9 to 3.12 before the end of support. Sending a "please migrate" email to 300 teams would take a year. At this scale, a script makes the change and opens one MR per repository, and I run the campaign.

- At this scale, a migration is a program, not an instruction: a script or codemod makes the change, a tool opens one MR per repository.
- I test on about ten representative repositories, then run in waves so as not to flood CI or reviewers.
- I run a <span class="term" data-term="migration-campaign">campaign</span> with a board per repository (MR open, CI green, merged) and group failures by cause to fix the tool, not each repository.
- For the version part, Renovate is often enough; the tail of the migration needs individual help.
- Example: Python 3.9 to 3.12 on 300 repositories before the end of support.

**The answer to avoid**: "I send an instruction and a deadline to every team." Half have no time, the other half each migrate their own way, and the deadline passes.

**My 30-second answer**:

> "At this scale, a migration is a program, not an instruction: a script or codemod makes the change, and a tool opens one MR per repository. I first test on about ten representative repositories, then run in waves so as not to flood CI or reviewers. I track the campaign with a board per repository, MR open, CI green, merged, and I group failures by cause to fix the tool rather than each repository. For the version bump part, Renovate is often enough. The last repositories need individual help, and I plan for it from the start."

**Read next**: [Large-scale migrations](../../knowledge/devx.md#large-scale-migrations), [Codemod example](../../knowledge/devx.md#codemod-example-changing-an-import-in-48-repositories), [Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies)

## AI coding assistants

!!! info "Section written in November 2026"
    AI tools for code, their terms of use and the studies on their effects change very fast. Numbers and tool names are to be checked at the time of reading.

### "How would you roll out an AI coding assistant to the teams?"

**In plain words.** Developers at acme.example start pasting code into a personal AI assistant, without knowing where the data goes. Before rolling out an official tool, I set the frame with security and legal, then run a measured pilot. Code written with AI follows the same rules as the rest: reviewed and tested.

- First the frame, with security and legal: data sent to the provider, used or not for <span class="term" data-term="model-training">training</span>, <span class="term" data-term="secret">secrets</span> in the code, rights of an agent that runs commands.
- A one-page <span class="term" data-term="ai-usage-policy">usage policy</span>: forbidden data, mandatory human review, a service account with limited rights.
- A pilot of a few weeks with varied teams (not only the enthusiasts) and a baseline.
- Concrete training per language, and instruction files in the repositories (`AGENTS.md`), useful to humans too.
- Same rules as before: all merged code is reviewed and passes CI; I watch MR size.

**The answer to avoid**: "I turn the tool on for everyone tomorrow, people will figure it out." Secrets leak to the provider, nobody measures the effect, and giant generated MRs swamp the reviewers.

**My 30-second answer**:

> "I start with the frame, with security and legal: which data goes to the provider, is it used to train its models, how to avoid sending secrets, and what rights an agent that runs commands has. I write a one-page usage policy: forbidden data, mandatory human review, a service account with limited rights. I run a pilot of a few weeks with varied teams, not only the enthusiasts, and a baseline. I give concrete training per language and add instruction files like AGENTS.md to the repositories, useful to humans too. The rules do not change: all merged code is reviewed and passes CI, and I watch MR size."

**Read next**: [AI coding assistants](../../knowledge/devx.md#ai-coding-assistants), [Writing an effective instructions file](../../knowledge/ia-agents.md#writing-an-effective-instructions-file), [What the AI Act changes for a dev team](../../knowledge/ia-entreprise.md#what-it-changes-for-a-dev-and-qa-team), [Exercise 10: AI assistant](exercices.md#exercise-10-case-study-rolling-out-an-ai-coding-assistant), [Proving a tool's value with a pilot](../../knowledge/devx.md#proving-a-tools-value-with-a-pilot)

### "How do you measure the real effect of AI assistants, without monitoring people?"

**In plain words.** The AI assistant's vendor announces that 40% of suggestions are accepted at acme.example [example figure]. That says the tool is used, not that teams deliver faster or better. To know the real effect, I measure our own delivery flow, before and after, with a group that does not have the tool for comparison.

- I do not stop at the suggestions' <span class="term" data-term="acceptance-rate">acceptance rate</span>: it is an activity measure, provided by the vendor.
- I measure the flow (lead time, failure rate, MR size, review time) and perception, before and after, with a <span class="term" data-term="comparison-group">comparison group</span>.
- I quote both studies with their caveats: about 55% faster on an isolated task (Peng et al., preprint, 2023) [Take with caution: a single task, authors linked to the vendor]; 19% slower while developers thought they were faster (METR, July 2025) [Take with caution: 16 developers, early-2025 tools].
- For usage, per-team counters without content, knowing that an "anonymous" mode is often pseudonymization.
- No external number replaces a measure on our own flow, especially before a hiring decision.

**The answer to avoid**: "Studies show 55% more productivity, so we can hire less." I decide on a single study, done on one isolated task by authors linked to the vendor, while another study says the opposite.

**My 30-second answer**:

> "I do not stop at the suggestions' acceptance rate: it is an activity measure, provided by the vendor. I measure the flow, lead time, failure rate, MR size, review time, and perception, before and after, with a comparison group. I quote the studies with their limits: about 55% faster on an isolated task in a 2023 preprint linked to the vendor, and 19% slower in the METR study from July 2025, on 16 developers who still believed they were faster. For usage, I keep per-team counters without content, knowing that a so-called anonymous mode is often only pseudonymous. No external number replaces a measure on our own flow, especially before a hiring decision."

**Read next**: [AI coding assistants](../../knowledge/devx.md#ai-coding-assistants), [Measuring an AI assistant's usage in a team](../../knowledge/ia-entreprise.md#measuring-ai-assistant-usage-in-a-team), [Anonymization or pseudonymization](../../knowledge/ia-entreprise.md#why-anonymous-mode-is-actually-pseudonymisation), [Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data)

## Vision of the DevX Engineer role

### "What would you do in your first three months?"

**In plain words.** I join acme.example as the first DevX Engineer, and in the first week every team sends me its request list. If I handle them one by one, I become a help desk. I first spend a month understanding, then show a first win, then propose a plan.

- Month 1, understand: about twenty interviews, three observations, a survey, a first flow map and a published <span class="term" data-term="baseline">baseline</span>; I make a contribution myself in a few repositories.
- Month 2, prove: one or two <span class="term" data-term="quick-win">quick wins</span>, visible and low-risk, like a cache in the most used CI template.
- Month 3, set the direction: a roadmap of three to five projects with numbers, including what I will not do, validated by the teams and management.
- I group the request lists instead of handling them one by one (Watkins, "The First 90 Days", 2003).

**The answer to avoid**: "I start right away by setting up Backstage." I pick the tool before knowing the problems, and I risk building something nobody needs.

**My 30-second answer**:

> "In the first month, I understand: about twenty interviews, three observations of developers at work, a survey, a first flow map and a baseline that I publish. I also make a contribution myself in a few repositories, to live their daily work. In the second month, I prove with one or two quick wins, visible and low-risk, like a cache in the most used CI template. In the third month, I propose a roadmap of three to five projects with numbers, including what I will not do, validated by the teams and management. Throughout, I group the request lists instead of handling them one by one."

**Read next**: [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Value stream mapping](../../knowledge/culture-entreprise.md#value-stream-mapping), [One-pager](../../knowledge/culture-entreprise.md#one-pager), [The first 90 days in a new role](../../knowledge/culture-entreprise.md#the-first-90-days-in-a-new-role)

### "How do you prioritize when everyone has a request for the DevX team?"

**In plain words.** Ten teams each ask the DevX team for something: a cache, a new template, a doc. I cannot do it all, so I group the requests into common problems and rank them with a criterion everyone understands. The cost of delay is what the company loses for each week the problem stays unsolved.

- I group requests into common problems, then rank them by impact (developers affected, frequency, time lost) and size.
- A shared criterion: the <span class="term" data-term="cost-of-delay">cost of delay</span> divided by duration (CD3, or WSJF in SAFe).
- I reserve a share of <span class="term" data-term="reserved-capacity">capacity</span>, for example 20%, for support and maintenance.
- I often prefer helping a team become autonomous, as an <span class="term" data-term="enabling-team">enabling team</span>, rather than taking everything on.
- I publish the prioritization board, refusals included, with the date of the next review.

**The answer to avoid**: "I handle requests in order of arrival", or "I do first what the loudest team asks for." Big shared problems wait behind isolated requests, and quiet teams never get served.

**My 30-second answer**:

> "I first group requests into common problems, then rank them by impact, developers affected, frequency, time lost, and by size. I use a shared criterion: the cost of delay divided by the project duration, called CD3, or WSJF in SAFe. I reserve a share of capacity, for example 20%, for support and maintenance, so each emergency does not wreck the plan. I often prefer helping a team become autonomous rather than taking everything on. I publish the prioritization board, refusals included, with the date of the next review, so everyone knows where their request stands."

**Read next**: [Cost of delay](../../knowledge/culture-entreprise.md#cost-of-delay), [Team Topologies](../../knowledge/culture-entreprise.md#team-topologies), [Little's law and WIP limits](../../knowledge/culture-entreprise.md#littles-law-and-wip-limits)

## Tool choices

!!! info "Section written in November 2026"
    The features and maturity of the tools quoted change fast. I check their official documentation before recommending them.

### "Monorepo or several repositories, and with which build tool?"

**In plain words.** acme.example has one shared library and twelve applications in twelve repositories. Every library fix needs twelve MRs and weeks to reach everywhere. A monorepo is one repository for everything: the change happens in one go, but it needs a CI that can rebuild only what is touched.

- I do not decide on principle: I look at how often changes span several projects and how many languages there are.
- A <span class="term" data-term="monorepo">monorepo</span> makes a cross-cutting change atomic and can keep a single version of each dependency, but it requires a CI that rebuilds only what is touched, a <span class="term" data-term="remote-build-cache">remote build cache</span> and a <span class="term" data-term="codeowners">CODEOWNERS</span> file.
- The simplest that is enough: workspaces then Nx or Turborepo in JavaScript, Bazel or Pants for multi-language with a <span class="term" data-term="hermetic-build">hermetic build</span> and a team to maintain them.
- I migrate in steps (one library and two pilot applications) and measure the delay between a library change and its arrival in production.
- The repository structure ends up mirroring the team structure (Conway's law, 1968).

**The answer to avoid**: "Monorepo is what Google does, so it is better." I copy a choice without looking at our situation, and end up with a CI that rebuilds everything on every commit.

**My 30-second answer**:

> "I do not decide on principle: I look at how often a change touches several projects, and how many languages we use. A monorepo makes a cross-cutting change atomic and can keep a single version of each dependency, but it requires a CI that rebuilds only what is touched, a shared build cache and a CODEOWNERS file that says who reviews what. I take the simplest that is enough: workspaces, then Nx or Turborepo in JavaScript, and Bazel or Pants only for multi-language with a team to maintain them. I migrate in steps, one library and two pilot applications, and measure the delay between a library change and its arrival in production. If projects rarely change together, I keep several repositories."

**Read next**: [Monorepo and workspaces](../../knowledge/gestionnaires-paquets.md#monorepo-and-workspaces), [Conway's law](../../knowledge/lois-et-principes.md#conways-law), [Monorepo or several repositories: how to decide](../../knowledge/gestionnaires-paquets.md#monorepo-or-several-repositories-how-to-decide)

### "Local or remote development environment: how do you choose?"

**In plain words.** At acme.example, one team just has different Node versions from one machine to another, another must run six system services, a third cannot take health data out of the cloud. These are not the same problems, so not the same solution. I take the lightest one that solves the real problem.

- I start from the problem and take the lightest option that is enough.
- Different tool versions: a version manager like mise is enough.
- Many system services: a <span class="term" data-term="devcontainer">Dev Container</span> (open specification containers.dev, 2022) describes the environment in the repository.
- Data that must not leave the cloud, underpowered machines: a <span class="term" data-term="remote-dev-environment">remote environment</span> based on the same Dev Container, with automatic shutdown for cost.
- Bit-for-bit reproducibility and a team at ease with it: <span class="term" data-term="nix">Nix</span>, at the price of a steep learning curve.

**The answer to avoid**: "We move everyone to remote environments in the cloud." I pay for a heavy solution for teams that only needed to align one tool version.

**My 30-second answer**:

> "I start from the problem and take the lightest solution that is enough. If the issue is different tool versions, a version manager like mise is enough. If there are many system services, a Dev Container, meaning an environment described in the repository and run in a container, does the job. If data must not leave the cloud or machines are underpowered, I move to a remote environment based on the same Dev Container, with automatic shutdown to limit the cost. And only if the team wants perfect reproducibility and is at ease with the tool do I propose Nix, warning that its learning curve is steep."

**Read next**: [Local or remote environment](../../knowledge/devx.md#local-or-remote-environment)

### "Build an internal tool, take open source or buy a SaaS?", "How does your company choose its technologies?"

**In plain words.** team-core wants to write its own feature flag system, those switches that turn a feature on without redeploying. That does not set acme.example apart from its competitors: tools already exist. I build only what sets us apart, and buy or reuse the rest.

- First question: does this tool set us apart? CI, a portal or feature flags almost never do; a component that became a commodity is bought (Wardley maps, 2005).
- I compare <span class="term" data-term="saas">SaaS</span> and self-hosted <span class="term" data-term="open-source">open source</span> over three years, human time included (maintenance, security, on-call).
- A home-made tool only for a truly specific need, knowing it will need maintenance for years.
- Open formats to keep an exit door, like <span class="term" data-term="openfeature">OpenFeature</span> (CNCF project since 2022) for feature flags.
- For technology choices, a company radar with its four rings and a justification for each entry.

**The answer to avoid**: "We code it ourselves, it will fit better and it is free." It is not free: it will need maintenance, security work and on-call for years, instead of the product.

**My 30-second answer**:

> "My first question is: does this tool set us apart from our competitors? CI, a portal or feature flags almost never do, and a component that became a commodity is bought. I compare a SaaS and self-hosted open source over three years, human time included: maintenance, security, on-call. I only build a home-made tool for a truly specific need, knowing it will need maintenance for years. I favor open formats to keep an exit door, like OpenFeature for feature flags, which lets us change tools without touching the code. And for technology choices in general, I rely on a company radar where each entry is justified."

**Read next**: [Build, buy or partner](../../knowledge/culture-entreprise.md#build-buy-or-partner), [Wardley maps](../../knowledge/culture-entreprise.md#wardley-maps), [Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership), [Feature flags: Unleash](../../knowledge/outils.md#feature-flags-unleash), [Tech radar](../../knowledge/outils.md#tech-radar-thoughtworks-byor-zalando-aoe-cncf), [Company tech radar](../../knowledge/architecture.md#company-tech-radar), [Vendor lock-in, a cost to price](../../knowledge/culture-entreprise.md#vendor-lock-in-a-cost-to-price), [OpenFeature: switching flag tools without touching the code](../../knowledge/outils.md#openfeature-switching-flag-tools-without-touching-the-code)

## Elimination criteria

Three questions where a single wrong answer is enough to rule out a DevX candidate.

| Interviewer's question | Answer that eliminates | What I answer | Read next |
|---|---|---|---|
| "What do you answer if you are asked to rank developers by productivity?" | "I can pull the number of commits and lines per person from Git." | I refuse the individual ranking and explain why: the person on call or the one onboarding newcomers would land at the bottom, and <span class="term" data-term="goodhart-law">Goodhart's law</span> would get the number gamed. I propose per-team measures and escalate the request in writing if it is maintained. | [Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Goodhart's law](../../knowledge/lois-et-principes.md#goodharts-law) |
| "What do you do if nobody uses the tool you built?" | "I ask management to make it mandatory", or "the teams do not see its value". | It is my problem, not the teams': I talk to those who do not use it, fix the main blocker or bring the information where they already are, and I know how to archive a tool that is not used. | [Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done) |
| "Should a tool be made mandatory to speed up its adoption?" | "Yes, it is the fastest", or "never, each team does as it likes". | A mandate is legitimate for security and compliance (dependency scanning, secrets), made easy to follow; voluntary adoption for comfort tools; the mandate comes at the end, as an announced deprecation of the old tool. | [Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Large-scale migrations](../../knowledge/devx.md#large-scale-migrations) |

## The 3 things a DevX Engineer always does

1. **Start from real, measured frictions.** I observe, ask and measure before building. Example: before speeding up CI, I split the lead time and find that waiting for the weekly deployment weighs more than CI.
2. **Make the right path easier than the others.** Templates, CI templates, ready environments and reliable docs: the good practice becomes the simplest one. Example: the logging configuration moves into a versioned library rather than a written instruction.
3. **Treat the platform as a product and check its effect.** I measure adoption, satisfaction and effect on the flow, I listen to those who do not adopt, and I know how to stop what is not used. Example: after an AI assistant, I compare the pilot teams' lead time and failure rate with their previous numbers.

## A simple structure for answering out loud

For a behavioural question ("tell me about a time..."), I follow the <span class="term" data-term="star-method">STAR method</span>: the situation, the task that was mine, the action I took, the result with numbers, then what I learned ([Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit)). For a scenario question, I follow this thread:

1. **Users**: which developers hit which friction, how often?
2. **Measure**: what is the starting number (minutes, days, rate, survey score)?
3. **Options**: which solutions, from the lightest to the heaviest?
4. **Decision**: why this one, and what I do not do.
5. **Adoption**: how teams will discover it, try it and migrate.
6. **Result**: how I check the friction really went down.
7. **Wider benefits**: what the approach improves beyond the immediate problem.

The core idea: a DevX Engineer does not build tools for their own sake. They treat developers' daily work as a product, measure frictions, make the right path easier, support adoption without imposing it, and check that the teams' work is actually better for it.

## Measuring success

I almost always get asked "how do you know it helped?". My answer has the same shape for every project: a **baseline** measured before (for example the CI duration at p95 over the last two weeks), the **same measure after**, over a comparable period, and a **guard metric** that must not get worse (the change failure rate, or the pipeline rerun rate). Then I give, per solution, an <span class="term" data-term="sli">SLI</span> and an internal <span class="term" data-term="slo">SLO</span>; an <span class="term" data-term="sla">SLA</span> makes no sense here, since developers are not customers under contract.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| faster CI (`needs`, cache, shards) | pipeline duration at p95, read in CI | under 10 minutes for 95% of `main` pipelines [Take with caution: example value, to set per repository] | n/a: no external contract |
| one-command setup | time from clone to first green test, timed with each newcomer | under 30 minutes for 9 newcomers out of 10 [Take with caution: example value] | n/a: no external contract |
| flaky test quarantine | share of pipelines failed because of a flaky test | under 2% over a rolling 14 days [Take with caution: example threshold, to set by the organization] | n/a: no external contract |
| golden path for creating a service | delay from request to first deployment in integration | same day for 90% of the services created [Take with caution: example value] | n/a: no external contract |
| docs as code | repeated questions per week in the help channel | half as many as before, over a quarter [Take with caution: example value] | n/a: no external contract |
| adoption of an internal tool | active teams per month, read in the anonymous telemetry | 15 teams out of 20 within six months [Take with caution: example value] | n/a: no external contract |
| AI coding assistant | median lead time of the pilot teams, compared with the group without the tool | going down, with a stable change failure rate [Take with caution: example goal, no external study sets a value] | n/a: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Starting with the tool**: I answer "Backstage" or "Bazel" before talking about the users. | The interviewer hears someone who follows hype, not someone who solves a problem. | I first name the friction and its number, then the lightest tool that is enough ([Structure for answering](#a-simple-structure-for-answering-out-loud)). |
| **Forgetting the baseline**: I propose a project without saying where I start from. | I cannot prove the gain, so the answer sounds theoretical. | I quote a baseline, the same measure after and a guard metric ([Measuring success](#measuring-success)). |
| **Measuring people**: I accept a per-developer indicator to please management. | Elimination criterion: I lose the teams' trust and the numbers get gamed. | I measure teams and systems, with a public charter ([Elimination criteria](#elimination-criteria)). |
| **Mandating to go fast**: I propose to make the tool mandatory from day one. | Workarounds, resentment, and a visible adoption failure. | Voluntary adoption, then an announced deprecation of the old tool ([Adoption](#adoption-migrations-and-deprecations)). |
| **Answering in the conditional**: I say "I would" without any lived story. | The answer sounds like a page learned by heart, with no proof of experience. | I prepare one STAR story per theme, with my numbers ([Structure for answering](#a-simple-structure-for-answering-out-loud)). |
| **Believing the vendor's number**: I quote "55% more productivity" without qualifying it. | I show that I decide on a marketing number. | I give the source, its limit, and propose a measure on our own flow ([AI coding assistants](#ai-coding-assistants)). |
| **Reciting a framework without its limit**: I quote SPACE or DORA like a recipe. | The interviewer digs in and the answer collapses. | I give the framework, an example, then what it does not measure, like DORA saying where but not why ([Measuring experience](#measuring-experience-and-productivity)). |
