# Staff Engineer: live exercises

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: senior developer aiming for a Staff role, Staff or Principal Engineer, tech lead, software architect, quality or platform engineer.
    - **Uses**: I practice a code review out loud before a technical interview; I get forty minutes to design a test strategy and want a worked answer to compare with; I prepare a case study like "the QA team is a bottleneck"; I review the idempotency of a `POST /orders` with code to show.

These practical exercises come with detailed worked answers. They complement the [Staff Engineer interview: the questions](questions.md) page. There is no single answer: these are **concrete reference answers**, with code, architecture decisions, choice criteria and an oral phrasing.

Each exercise starts with an **In plain words** part: the situation told simply, the words to know before reading the statement, an everyday picture, and what the interviewer is really looking for. If the topic is new to me, I read that part first.

The role is mostly about helping several teams progress: architecture, quality, tooling, reliability, measurement and cross-team influence. The exercises therefore cover code, but also trade-offs and case studies. Each exercise ends with a **Read next** line pointing to the Knowledge sections that explain the notions it uses.

## How to use this document

In a live interview, the interviewer mostly watches **how** I search, not only what I find. For each exercise:

1. I read the statement without looking at the answer.
2. **I ask two or three questions before answering**: "how many teams?", "what volume?", "what is already in place?". It shows I am not pasting a ready-made solution.
3. **I think out loud**: I explain my reasoning before proposing a solution, then I say what I am checking and why, even while I write code.
4. I give a simple solution, then state its limits and possible next steps.
5. I make the trade-offs explicit: cost, risk, operational complexity and adoption by the teams.
6. **I end with a lived example**: "in a previous role, I had a similar case...". The answers are theoretical, experience is what makes the difference.

The code examples are deliberately small so they can be done in an interview. They illustrate the expected reasoning, not a complete production architecture. They are in PHP; exercises 1 and 4 also have a Python version, so I can answer in either language.

---

## Exercise 1. Code review: reliability, security and maintainability

### In plain words

**The situation.** The interviewer shows me a small PHP function that fetches a user from the database. It works, but it has serious flaws. I must find them, from the most to the least serious, write a fixed version and say how I test it.

**Words to know.**

- **SQL injection**: a value sent by the user is pasted as is into an SQL query, and it changes the query. With `1 OR 1=1` instead of a number, the condition is always true and the query targets the whole table.
- **Prepared statement**: the query goes to the database with an empty slot (`:id`), and the value goes separately. The database never reads it as SQL.
- **Contract**: what the function promises: what it accepts as input, what it returns, what it does on an error.
- **Strict typing** (`strict_types`): a PHP setting that rejects a string where an integer is expected, instead of silently converting it.
- **Automated analysis rule**: a tool that reads the code of every MR and blocks a dangerous pattern, like a query built with `.` and a variable.

!!! noob "As noob"
    The SQL query is a sentence I send to the database: "give me user number 42". Pasting the value into the sentence lets the visitor finish my sentence: they can write "42, or anyone". A prepared statement is a form with a reserved box: whatever is written in the box stays a value, never an instruction. **The value goes in the box, never in the sentence.**

**What the interviewer looks at.** That I rank the problems by severity, that my fix really holds (strict typing included), and above all that I think beyond the function: look for the same flaw elsewhere and stop it from coming back.

### Problem

The interviewer shows me this PHP function:

``` { .php .ex-bad title="Avoid · function to review" }
// Avoid: query built by concatenation, unclear return contract
function getUser(PDO $db, $id) {
    $sql = "SELECT * FROM users WHERE id = " . $id;
    $result = $db->query($sql);
    return $result->fetch();
}
```

"Identify the problems, propose a fixed version and explain what you
would check in the tests."

The `users` table also holds `password_hash` and internal columns;
the caller only needs `id`, `email` and `display_name`. No contract is
documented: it is up to me to propose what the function returns when
the user does not exist.

**What I am asked for**, in 20 minutes, in PHP (or in Python if I
prefer):

1. The list of problems, from the most to the least serious.
2. A fixed version of the function.
3. The tests I would write, and what I would do beyond this function.

### Expected answer

#### Problems to point out

-   **<span class="term" data-term="sql-injection">SQL injection</span>**: the value of `$id` is concatenated into the
    query.
-   **Vague contract**: we do not know whether `$id` must be a positive
    integer, nor what is returned when the user does not exist.
-   **`SELECT *`**: potentially fetches unneeded columns and makes the
    contract depend on the schema.
-   **Error handling**: the behavior depends on the PDO configuration
    and no convention is stated.
-   **Weak typing**: input and output types are not
    documented.
-   **Responsibilities**: the function mixes data access with the
    lack of an explicit error policy.

#### Fixed version

``` { .php .ex-good title="Recommended · get_user.php" }
--8<-- "staff-engineer/01-sql-injection-review/en/get_user.php"
```

This version assumes the chosen contract is: positive identifier,
`null` when no user exists, exception on a database error. Another
convention can be acceptable as long as it is consistent across the
application.

The `declare(strict_types=1);` line is essential. Without it, the `int $id` type does not fully protect, because PHP converts some strings into integers instead of rejecting them:

- since PHP 8, a string like `"1 OR 1=1"` is already rejected;
- but PHP still accepts `" 1"` or `"1.0"`;
- and it converts `"1.5"` into `1`, with a mere deprecation warning, instead of rejecting it.

With that line, any string throws a `TypeError`. One trap: this mode only applies to calls written in the file that declares it. If another file calls `getUser` without that line, the silent conversion comes back. The line must therefore also be in the files that call `getUser`. The simplest way is to make it a project rule, checked automatically.

Equivalent Python version. Python type hints are not checked at
runtime: the `isinstance` check plays the role of `strict_types`, and
mypy reports the error before the code even runs.

``` { .python .ex-good title="Recommended · Python version · users.py" }
--8<-- "staff-engineer/01-sql-injection-review/en/users.py"
```

#### Tests to plan

1.  An existing identifier returns the expected fields.
2.  A non-existent identifier returns `null`.
3.  A zero or negative identifier throws `InvalidArgumentException`.
4.  A hostile string like `"1 OR 1=1"` throws a `TypeError`: it never
    reaches the query, whose structure stays intact.
5.  A database error is propagated according to the project's error
    convention.

Example <span class="term" data-term="integration-test">integration tests</span>, here on an in-memory SQLite database
(the test schema and PDO configuration must be adapted to the project;
the test file also declares `strict_types`):

``` { .php .ex-good title="Recommended · integration tests · GetUserTest.php" }
--8<-- "staff-engineer/01-sql-injection-review/en/GetUserTest.php"
```

#### What a Staff Engineer should add

-   Do not stop at the local fix: search for the same pattern across
    all repositories (an SQL query built with `.` and a variable).
-   Add an <span class="term" data-term="lint-rule">automated analysis rule</span> (Semgrep, a tool that finds code
    patterns, or SonarQube) that blocks this pattern in new <span class="term" data-term="merge-request">MRs</span>. Fixing
    one function fixes one bug; the rule prevents the next ones.
-   Document the safe pattern and make it easy to adopt through
    examples, helpers or standards.
-   Avoid imposing a generic abstraction when a <span class="term" data-term="prepared-statement">prepared statement</span> is
    enough.

#### Possible spoken answer

> "I first fix the SQL injection with a prepared statement, I turn on
> strict typing and I clarify the return contract. Then I search for
> the same pattern across all repositories. If it comes back, I add an
> automated analysis rule that blocks it in new MRs, rather than a
> simple instruction in the documentation."

<div class="exec-run" data-exercise="staff-engineer/01-sql-injection-review"></div>

**Read next**: [SQL: Security: SQL injection](../../knowledge/sql.md#security-sql-injection), [Quality: Code rules that prevent defects](../../knowledge/qualite.md#code-rules-that-prevent-defects), [Quality: Code review](../../knowledge/qualite.md#code-review), [Delivery: Automated checks before merging](../../knowledge/livraison.md#automated-checks-before-merging)

---

## Exercise 2. Design a test strategy for an API

### In plain words

**The situation.** An API creates orders: it checks the cart, computes the total, decrements the stock and requests the payment. Its tests take 40 minutes and sometimes fail for no reason, so the teams no longer trust them. I must propose a better way to test, with an example test and figures that prove the progress.

**Words to know.**

- **Unit test**: it tests one small rule on its own, with no database or network, in a few milliseconds. Example: two items at 10 euros make a total of 20 euros.
- **Integration test**: it tests my code with a real dependency, like a real disposable database.
- **Journey test** (end to end): it replays a whole journey, from request to response, with every component. Useful, but slow and fragile.
- **Flaky test**: a test that passes or fails without any code change, for example because it depends on the time of day or on data shared with another test.
- **Quarantine**: a flaky test is set aside. It no longer blocks the MR, and one person is in charge of fixing it.
- **Idempotency key**: an identifier the client attaches to its request, so the API recognizes a resend and does not create two orders.

!!! noob "As noob"
    To check a car, I do not drive 100 km after every adjustment. I test the brakes on one bench, the engine on another, and keep a single road test to check that everything works together. Same here: each check goes to the cheapest place that proves it. **Many small fast tests, a few well-chosen complete ones.**

**What the interviewer looks at.** That I start by putting numbers on the problem, that I put each risk at the right test level, and that I deal with flaky tests instead of rerunning or deleting them.

### Problem

An API creates an order. It checks the cart, computes the
total, decrements the stock and requests a payment. The teams complain
that the test suite is slow and flaky. "Propose a test
strategy."

The API is written in PHP and tested with PHPUnit.

**What I am asked for**, in 30 minutes, spoken with a whiteboard:

1. The critical scenarios and the test level of each one.
2. An example unit test in PHP on a calculation rule.
3. What I do about flakiness, and how I measure success.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Slow and flaky: how much?" (The suite takes 40 minutes, and about 1 run in 5 fails with no code change.)
- "What do the tests look like today?" (Almost all go through the full API, with a database shared between tests and the real payment provider in test mode. There are few unit tests.)
- "Are stock and payment in the same service?" (Stock is in the API's database; payment goes through an external provider.)
- "Can the client resend the same request?" (Yes, and the API already accepts an idempotency key.)
- "Is there a duration target?" (No, it is up to me to propose one.)

### Expected answer

#### 1. Put numbers on the problem

First question: "slow and flaky, how much?" Without baseline figures,
we cannot tell whether the new strategy is better. For example: the
suite takes 40 minutes and 1 run in 5 fails without any code change.

#### 2. Identify the critical scenarios

Before choosing test levels, list with the product team what must not
break, then rank each scenario by impact and likelihood of a defect.
The top of the list gets the most effort.

-   Valid creation: order saved and correct total.
-   Insufficient stock: order rejected, no partial stock decrement.
-   Payment declined: consistent state and stock released according to
    the business rules.
-   Database error: transaction rolled back when
    possible. This scenario is tested with a real disposable database
    (Testcontainers, a tool that starts the database in a container for
    the duration of the test) stopped in the middle of the test, rather
    than with a fake object that simulates the error.
-   Repeated request: no duplicate order or duplicate payment if
    an <span class="term" data-term="idempotency-key">idempotency key</span> is in place.
-   Invalid input: stable and documented 4xx response.

#### 3. Place each scenario at the right test level

| Level | What we check | Examples |
|--------|------------------|----------|
| <span class="term" data-term="unit-test">Unit tests</span> | Deterministic rules without real infrastructure | total calculation, discounts, business rules |
| Integration tests | Interaction with a real, controlled dependency | SQL persistence, transaction, ORM mapping |
| <span class="term" data-term="contract-test">Contract tests</span> | Compatibility between consumers and providers | request/response schema, error codes |
| Journey tests | A few critical end-to-end business scenarios | full order creation with test dependencies |

Do not try to test everything end to end. These tests are useful to
check that the components work together, but they are expensive and more
fragile.

Each scenario from step 2 goes to the lowest level that protects it:
the total calculation as a unit test, the untouched stock as an
integration test, the complete creation as a journey test.

#### 4. Example unit test for the calculation

``` { .php .ex-good title="Recommended · total calculation · OrderTotal.php" }
--8<-- "staff-engineer/02-order-total-unit-test/en/OrderTotal.php"
```

``` { .php .ex-good title="Recommended · unit test · OrderTotalTest.php" }
--8<-- "staff-engineer/02-order-total-unit-test/en/OrderTotalTest.php"
```

Amounts are stored in minor currency units, here in cents: 19.99 euros becomes the integer `1999`. The reason: a decimal number (a *float*) is not exact in a computer. For example, `0.1 + 0.2` gives `0.30000000000000004`. Added up over many lines, these small gaps end up giving a total that is off by one cent. With integers, the calculation is exact.

#### 5. Reduce flakiness

-   Quarantine the existing <span class="term" data-term="flaky-test">flaky tests</span> right away: they no longer block
    MRs, but each one has a ticket and an owner. The team trusts the
    pipeline again while they are being fixed.
-   Replace expectations on implementation details with
    assertions on observable behavior.
-   Use explicit, isolated test data.
-   Avoid dependencies on execution order.
-   Control the clock, randomness and external calls.
-   Keep real calls to third-party services for dedicated tests, not
    for the whole suite.
-   Measure duration and intermittent failure rate before removing or
    moving tests.

#### 6. Measure success

-   Total time and 95th percentile time of the suite.
-   Rate of flaky tests.
-   Pipeline feedback time after a change.
-   <span class="term" data-term="escaped-defect">Defects escaped</span> to production and incidents on critical
    journeys.

These measures are compared with the baseline figures, against concrete
targets: for example feedback in under 10 minutes on an MR and under 1%
flaky tests.

<span class="term" data-term="code-coverage">Code coverage</span> is a signal, not a sufficient goal: an
executed line does not guarantee a meaningful assertion.

#### Possible spoken answer

> "I would start by putting numbers on the problem: suite duration and
> failure rate without any code change. Then I would identify the critical
> scenarios with the product team, rank them by impact, and place each
> one at the cheapest test level that gives enough confidence. I would quarantine the flaky tests, each with a
> ticket and an owner, so the pipeline becomes reliable again while
> they are being fixed. I would not remove tests just because they are
> slow: I would measure their value, their flakiness and their cost,
> then I would move scenarios to more targeted tests when
> possible."

<div class="exec-run" data-exercise="staff-engineer/02-order-total-unit-test"></div>

**Read next**: [Designing tests: Risk-based testing](../../knowledge/conception-tests.md#risk-based-testing), [Quality: Choosing the right test level](../../knowledge/qualite.md#choosing-the-right-test-level), [Quality: Integration tests with Testcontainers](../../knowledge/qualite.md#integration-tests-with-testcontainers), [Quality: Strategy for a flaky test](../../knowledge/qualite.md#strategy-for-a-flaky-test), [Quality: Money in integer cents](../../knowledge/qualite.md#money-in-integer-cents), [Quality: Simulating a third party that fails or is slow](../../knowledge/qualite.md#simulating-a-third-party-that-fails-or-is-slow)

---

## Exercise 3. Design a useful CI rather than an endless one

### In plain words

**The situation.** On every MR, the GitLab pipeline that checks the code takes 25 minutes, and developers wait before merging. I must make it faster, step by step, without removing any of the checks the security team wants to keep.

**Words to know.**

- **CI** (continuous integration): the checks that run automatically on every code change (build, tests, analysis).
- **Pipeline, stage, job**: the pipeline is the whole set of checks. A job is one check. A stage is a step that groups jobs; the steps run one after the other.
- **Cache**: a kept copy of a download, like the dependencies, so they are not downloaded again for every job.
- **Lockfile**: the file that pins the exact version of each dependency (`composer.lock`). If it does not change, the dependencies do not either.
- **Feedback time**: the time between sending my code and the answer "all good" or "it is broken".

!!! noob "As noob"
    Think of an inspection line in a factory. Today, each station waits for every station of the previous step to finish, each worker walks back to the store to fetch their tools, and even parts that did not change get inspected again. I remove no inspection: each station starts as soon as its part is ready, the tools stay on site, and only what changed is inspected again. **Same checks, less waiting.**

**What the interviewer looks at.** That I measure before changing anything, that my gains cost no confidence, and that I refuse fake gains, like making tests non-blocking.

### Problem

The GitLab pipeline takes 25 minutes. Developers often wait for
the result before merging an <span class="term" data-term="merge-request">MR</span>. "Propose a gradual evolution."

The repository is a PHP application (Composer, PHPUnit) split into
several modules, and the Docker image is built at the end of the
pipeline.

**What I am asked for**, in 30 minutes, spoken:

1. What I measure before touching the pipeline.
2. A step-by-step plan, with an example `.gitlab-ci.yml`.
3. What I refuse to do, and how I judge that an improvement worked.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Where do the 25 minutes go?" (Nobody has measured job by job. At a glance, each job reinstalls the dependencies, and the integration tests are the longest.)
- "How is the pipeline organized?" (With stages only, no `needs` and no cache. A new commit on the MR does not cancel the previous pipeline.)
- "Does every MR run everything?" (Yes: an MR that only touches the documentation also runs the integration tests of every module.)
- "Are there flaky tests?" (Yes, developers often rerun a red job until it turns green.)
- "Can we remove checks?" (No: the security team wants to keep all current checks before production.)

### Expected answer

#### Step 1: measure before reorganizing

Collect over a representative period:

- duration per <span class="term" data-term="ci-job">job</span> and total duration;
- waiting time in queues;
- failure rate per job;
- retry rate and <span class="term" data-term="flaky-test">flaky test</span> rate;
- time between opening an MR and the first reliable feedback;
- how often failures are only detected after merge.

#### Step 2: separate fast feedback from more expensive checks

Conceptual example of `.gitlab-ci.yml`:

``` { .yaml .ex-good title="Recommended · .gitlab-ci.yml (illustrative)" }
--8<-- "staff-engineer/03-fast-ci-pipeline/en/.gitlab-ci.yml"
```

Jobs in the same <span class="term" data-term="ci-stage">stage</span> can run in parallel, if the runners (the machines that run the jobs) and the dependencies allow it. The problem is the order between stages: with `stages` alone, a stage waits for the **whole** previous stage to finish. So a fast job waits for the slowest job of the previous step, even when it does not need its result. Four GitLab settings save time without removing any check:

- `needs`: the job starts as soon as `lint` is done, without waiting
  for the other jobs of the previous stage;
- `interruptible: true`: if a new commit is pushed, the old pipeline
  is cancelled instead of running for nothing;
- a cache keyed on the <span class="term" data-term="lockfile">lockfile</span>: dependencies are downloaded again only
  when they change;
- `rules: changes`: the job only runs if the MR changes the listed
  files. In a repository with several modules, the tests of a module
  the MR does not touch are not run.

The YAML is illustrative: scripts, images, caches and rules must match
the real repository.

#### Step 3: improve without reducing confidence

1.  Identify the slowest and most expensive jobs.
2.  Cache dependencies safely, with a key tied
    to the lockfile.
3.  Run independent tests in parallel.
4.  Move fast checks ahead of expensive tests.
5.  Stabilize flaky tests and track their causes.
6.  Keep security and quality checks proportionate to the
    risk.
7.  After merge, keep the checks needed before deployment
    and the production checks.

#### What not to do

-   Remove slow tests without analyzing what they protect.
-   Make tests non-blocking only to show a green
    pipeline.
-   Optimize only the average duration without measuring the real
    feedback time.
-   Build a pipeline so complex that nobody can
    diagnose a failure.

#### Acceptance criteria for an improvement

-   Measurable drop in MR feedback time.
-   No significant increase in escaped defects.
-   Reproducible results and diagnosable failures.
-   Documentation and an identified owner for each important job.

#### Possible spoken answer

> "I would not start by rewriting the pipeline. I would measure where the
> time goes, then aim for the fastest possible
> feedback on frequent errors, while keeping reliable
> safeguards. The first gains often come from settings that remove no
> check: start a job as soon as what it depends on is done, cancel
> pipelines made obsolete by a new commit, cache dependencies and skip
> the tests of an unchanged module. Success is measured both by the
> feedback delay and by the absence of any drop in quality."

<div class="exec-run" data-exercise="staff-engineer/03-fast-ci-pipeline"></div>

**Read next**: [DevX: A fast and reliable CI](../../knowledge/devx.md#a-fast-and-reliable-ci), [Quality: CI and delivery](../../knowledge/qualite.md#ci-and-delivery), [Quality: Parallelising without breaking things](../../knowledge/qualite.md#parallelising-without-breaking-things)

---

## Exercise 4. Creation API: idempotency and double submission

### In plain words

**The situation.** The mobile app sends "create my order". The answer is slow, so the app sends the same request again. Sometimes the server had already created the first order: the customer ends up with two. I must design the API and the code so that a resend never creates a duplicate, even when both requests arrive at the same time.

**Words to know.**

- **Timeout**: the waiting time runs out and the client gives up. It does not know whether the server did the work or not.
- **Idempotent**: sending the same request twice gives the same result as sending it once.
- **Idempotency key**: a unique identifier the app creates for one order and sends again on every attempt (`Idempotency-Key` header). The server uses it to recognize a resend.
- **Uniqueness constraint**: a database rule that rejects two rows with the same value, for example the same customer and key pair.
- **Race condition**: two simultaneous processes read the same situation before either one changes it, and both do the same thing.
- **Fingerprint**: a summary computed from the request content. Two identical contents give the same fingerprint.

!!! noob "As noob"
    Think of a cloakroom with numbered tickets. A customer leaves a coat with ticket 42. If they come back with the same ticket, nobody takes a second coat: the answer is "already done". And if two people hand over ticket 42 at the same instant, there is only one hook 42, so only one coat goes in. Limit: this cloakroom only protects my database, not the payment at the external provider, which needs its own handling. **The database, with its uniqueness rule, settles it, not a check made just before.**

**What the interviewer looks at.** That I explain why "check then create" is not enough when two requests arrive together, and that I think of the edge cases: different content, a request still in progress, expiring keys, external payment.

### Problem

A mobile client can retry a `POST /orders` request after a
<span class="term" data-term="timeout">timeout</span>. Sometimes two orders are created. "How do you fix the
problem?"

**What I am asked for**, in 45 minutes:

1. The API contract: headers and response code in each case.
2. The data model and the processing, in pseudo-code or code (PHP or
   Python).
3. The must-have tests.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is the client authenticated?" (Yes, each request carries the customer's identifier, `customer_id`.)
- "Can we change the mobile app?" (Yes, the next version can send a new header and keep its value between two attempts.)
- "Can two identical requests arrive at the same time?" (Yes: several API instances run behind a load balancer, and the app sometimes retries before the first request has finished.)
- "Where do the order and the payment live?" (The order is in a relational database; payment goes through an external provider.)
- "How long does the app keep retrying?" (A few minutes at most, then it shows an error.)

### Expected answer

#### Principle

A timeout does not mean the server did nothing: it may have
created the order and then lost the response. The client must be able to retry
without triggering a second business operation.

Use an **idempotency key** provided by the client: the app generates a unique identifier for each order it wants to create, and sends the same identifier on every attempt. The server stores this key with the result of the operation, atomically, that is, all or nothing: creating the order and saving its result under the key happen in the same transaction. So a resend always finds the order already created, instead of creating a second one.

#### Proposed API contract

``` { .http .ex-illus title="Illustration · proposed contract" }
POST /orders
Idempotency-Key: 6f4c0f0a-0b35-4c82-9c72-0e7b45f5a9c1
Content-Type: application/json
```

-   First valid request: creation and a `201 Created` response.
-   Same key and same logical request: return the already
    stored result.
-   Same key reused with a different payload: reject, for example
    with `409 Conflict`.
-   Request in progress with the same key: respond `409 Conflict` with a
    `Retry-After` header telling the client in how many seconds to try
    again.

The key is **specific to each customer**, not unique across the whole
application: the same key sent by two different customers stands for
two different intents.

#### Persistence model

An `idempotency_records` table with, at minimum:

-   `customer_id` and `idempotency_key`, with a
    `UNIQUE (customer_id, idempotency_key)` constraint;
-   fingerprint of the relevant payload;
-   status (`processing`, `completed`);
-   order identifier and/or stored response;
-   creation date and expiry date.

A constraint on the key alone is not enough: if two customers happen to
send the same key, the second one receives the first one's saved
response, that is, someone else's order.

Each key has a lifetime, for example 24 hours. A scheduled job then
deletes the expired rows, otherwise the table grows forever.

The **fingerprint** is a hash of the request body, computed after
**<span class="term" data-term="canonicalization">canonicalisation</span>**: the JSON is rewritten in a single form (sorted
keys, no whitespace) so that two equivalent bodies give the same hash,
whatever the field order the client sent.

``` { .text .ex-illus title="Illustration · fingerprint after canonicalization" }
body received       canonical form      sha256 (first 8 characters)
{"a":1,"b":2}       {"a":1,"b":2}       43258cff
{"b": 2, "a": 1}    {"a":1,"b":2}       43258cff   same fingerprint: replay accepted
{"a":1,"b":3}       {"a":1,"b":3}       f9c6777f   different fingerprint: 409 Conflict
```

Without canonicalisation, a client resending the same order with the
fields in another order would wrongly get a `409`.

#### Pseudo-code

The reflex that does not work: look up the key, then create the order if
the key is missing. Two simultaneous requests both pass the check before
either one stores the key, and the customer gets two orders.

``` { .text .ex-bad title="Avoid · look up then insert" }
# Avoid: two simultaneous requests find nothing and each creates an order
handleCreateOrder(customerId, key, request):
    if idempotency record exists for (customerId, key):
        return record.saved_response
    create order
    insert idempotency record (customerId, key, response)
```

The version that holds: try to insert the key first.

``` { .text .ex-good title="Recommended · pseudo-code" }
# Good: the key is inserted first, the unique constraint settles concurrency
handleCreateOrder(customerId, key, request):
    fingerprint = hash(canonicalize(request))

    try:
        insert idempotency record
            (customerId, key, fingerprint, processing, expires in 24 h)
        commit
    on unique constraint violation:
        record = find idempotency record by (customerId, key)

        if record.fingerprint != fingerprint:
            return 409 Conflict

        if record.status == completed:
            return record.saved_response

        return 409 Conflict with Retry-After header

    begin transaction
    validate business rules
    create order
    save response in idempotency record as completed
    commit

    on error:
        delete idempotency record so that a retry can start again

    return saved response
```

When two requests arrive at the same time, the database's <span class="term" data-term="unique-constraint">uniqueness constraint</span> settles it. The order of operations makes all the difference:

- **"Look up then insert"**: both requests look up the key at the same time, neither finds it, and each one creates an order. That is a <span class="term" data-term="race-condition">race</span>.
- **"Insert first"**: both requests try to insert the key. The database accepts only one. The other gets an error, and that error is what tells it a request with the same key already exists.

The `processing` status is saved before the order is created. So if a second request arrives while the first one is still working, it sees that status and gets `409` with `Retry-After`, which tells it in how many seconds to come back.

Same logic in Python with `sqlite3` (the table and the `create_order`
function must be adapted to the project):

``` { .python .ex-good title="Recommended · Python version · idempotency.py" }
--8<-- "staff-engineer/04-idempotent-order-creation/en/idempotency.py"
```

#### Important architecture point

Payment goes through an external provider. Yet an SQL transaction only protects my own database: it cannot cancel a payment already sent to the provider. If the order is saved but the payment fails, or the other way round, the two no longer agree. I therefore need a robust workflow, designed for these cases:

- an <span class="term" data-term="idempotency">idempotent</span> payment identifier, so the provider does not charge twice if I resend the request;
- explicit states, for example "payment requested", "paid", "failed";
- recovery on error;
- depending on the context, the <span class="term" data-term="outbox-pattern">outbox</span> pattern (the order and the "request payment" message are saved together, then the message is sent) or the <span class="term" data-term="saga-pattern">saga</span> pattern (a series of steps, each with its own undo action).

#### Must-have tests

-   Two sequential requests with the same key create only one
    order.
-   Two concurrent requests with the same key create only one
    order.
-   Same key, different payload: explicit conflict.
-   Two different customers with the same key: two separate orders,
    neither receives the other's response.
-   Request arriving while the first one is being processed: `409` with
    `Retry-After`.
-   Timeout after creation then retry: the client gets the existing
    result.
-   Failure during processing: the record is deleted and a new attempt
    starts from scratch without a duplicate.
-   Expired key: the cleanup job deletes the row.

#### Possible spoken answer

> "I start from the fact that a timeout is ambiguous. I make creation
> idempotent with a persisted key, unique per customer, a fingerprint
> of the request and a reusable result. I let the database carry the
> concurrency guarantee, I answer `409` with `Retry-After` while the
> first request is in progress, and keys expire after 24 hours. Then I
> handle external effects such as payment separately."

<div class="exec-run" data-exercise="staff-engineer/04-idempotent-order-creation"></div>

**Read next**: [API: HTTP methods](../../knowledge/api-rest-async.md#http-methods), [Architecture: Idempotency](../../knowledge/architecture.md#idempotency), [SQL: Concurrent writes](../../knowledge/sql.md#concurrent-writes), [Architecture: Outbox](../../knowledge/architecture.md#outbox), [Architecture: Orchestrated or choreographed saga](../../knowledge/architecture.md#orchestrated-or-choreographed-saga), [SQL: Constraints: the database keeps the rules](../../knowledge/sql.md#constraints-the-database-keeps-the-rules)

---

## Exercise 5. Case study: the QA team is described as a bottleneck

### In plain words

**The situation.** Management thinks the team that tests every ticket before production slows deliveries down, and wants to remove it. Nobody has figures. As a Staff Engineer, I neither defend the team on principle nor follow management blindly: I check with data, propose a limited trial and measure.

**Words to know.**

- **Bottleneck**: the slowest step of a chain, the one that sets the speed of everything else.
- **Lead time**: the time between the start of a change and its release to production.
- **Queue time**: the time a ticket waits for someone to pick it up, while nobody works on it.
- **Escaped defect**: a bug that was not found before production, and that users run into.
- **Shift-left**: testing earlier, as the code is written, rather than at the end.

!!! noob "As noob"
    In a bakery, customers complain about the queue and the owner wants to do without the cashier. First, I time it: maybe the queue comes from a slow oven, not from the till. And if I remove the till, someone still has to take the money. **I measure where people really wait before removing a step, and I hand its work over instead of making it disappear.**

**What the interviewer looks at.** That I treat the claim as a hypothesis to check, that I ask for precise figures, and that my trial also watches quality, not just speed.

### Problem

Management claims that a separate quality check slows down
deliveries. It wants to transfer quality activities to the
development teams and remove the central check. "How do you approach
the problem as a Staff Engineer?"

**What I am asked for**, in 30 minutes, spoken: my approach, the data
I ask for, the experiment I propose and how I measure the result.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "What is management basing this on?" (On complaints from the product teams; no figures have been produced.)
- "How does the check work today?" (A central QA team tests each ticket before production; the ticket waits in a "To test" column of the ticket board.)
- "What data exists?" (The ticket history with the date of each column change, the deployments, the incidents and the defects found in production.)
- "Do the development teams write automated tests?" (It varies: some have a good suite, others almost nothing.)
- "Is the decision already made?" (No, management is waiting for a recommendation and accepts a limited trial.)

### Expected answer

#### 1. Do not defend an organization on principle

The right question is not "should we keep a QA team?", but:
**where is the delay really, what risk does the check reduce and
what capability must be kept?**

A centralized QA team can create a queue if every
delivery has to go through it. But removing that team does not
remove the need for testing, security or reliability
requirements. Responsibilities and control mechanisms must
be explicitly redistributed.

#### 2. State testable hypotheses

-   H1: waiting for a QA review is a significant part of the <span class="term" data-term="lead-time">lead time</span>.
-   H2: delays come rather from environments,
    dependencies, product approvals or defects.
-   H3: some checks are repetitive and could be automated.
-   H4: development teams do not everywhere have the skills,
    time or tools to take over these activities.
-   H5: centralization is still needed for some specialized
    risks, for example security, performance or cross-team test
    strategy.

#### 3. Ask for the right data

-   Waiting time before QA picks up the work. Precise source: the time
    tickets spend in the "To test" column of the ticket board, compared
    to the time spent "In progress". If a ticket waits 3 days in "To
    test" for 2 hours of actual testing, the <span class="term" data-term="bottleneck">bottleneck</span> is confirmed
    and quantified.
-   Active processing time versus time in the queue.
-   Change lead time and deployment frequency.
-   Change failure rate, incidents and production defects.
-   Reopens, retests and causes of blockers.
-   Actual tool usage, but also the quality and interpretability of
    the usage data.
-   Differences by team, change type and risk level.

Do not confuse correlation and causation: two things that happen together do not prove that one causes the other. A longer delay when a QA step is present does not on its own prove that this step is the main cause. For example, the riskiest tickets go through QA more often, and they also take longer to develop: the delay then comes from the risk, not from QA.

#### 4. Propose a reversible experiment

1.  Map the current flow and set a numeric baseline.
2.  Pick one or two volunteer teams and a limited scope.
3.  <span class="term" data-term="shift-left">Shift automatable tests left</span> and clarify acceptance
    criteria.
4.  Provide templates, examples, libraries, pipelines and coaching.
5.  Keep cross-team expertise for complex cases,
    standards and high risks.
6.  Compare results with the initial situation and, if possible,
    a comparable team.
7.  Define success criteria and stop conditions up front.

#### 5. Success measures

-   Lower delivery time and waiting time.
-   No unacceptable increase in incidents or <span class="term" data-term="escaped-defect">escaped defects</span>.
-   Teams' ability to diagnose failures.
-   Adoption of the practices and test maintenance cost.
-   Time spent on the handover and on coaching.

#### 6. Staff Engineer stance

The role is neither to protect a silo nor to accept a reorganization
based on a gut feeling. It is to clarify the problem,
propose an organizational and technical architecture, test
the hypothesis and measure the effects.

The change in the QA role is presented positively: QA moves from "the
one who signs off at the end" to "the one who provides tools and
support", with test templates, CI and a review of the test strategy
from the start of the ticket.

#### Possible spoken answer

> "I would treat the bottleneck as a hypothesis to
> verify. I would measure queue time and processing time,
> for example the time spent in the "To test" column compared to the
> actual testing time, then I would look at defects and incidents to
> avoid optimizing speed at the expense of reliability. I would test a
> model where teams own quality day to day,
> supported by shared tools and standards, with cross-team
> expertise for complex risks. QA no longer signs off at the end: it
> provides tools and support."

This is the exercise closest to a QA job, the one where I must be the
most concrete: I end with a lived example of that shift from a QA that
signs off to a QA that provides tools.

**Read next**: [Company culture: Value stream mapping](../../knowledge/culture-entreprise.md#value-stream-mapping), [Company culture: Theory of constraints](../../knowledge/culture-entreprise.md#theory-of-constraints), [Quality: Shift-left and shift-right: when to test](../../knowledge/qualite.md#shift-left-and-shift-right-when-to-test), [Data and decisions: Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data), [Quality: The QA role in an agile team](../../knowledge/qualite.md#the-qa-role-in-an-agile-team)

---

## Exercise 6. DORA: choosing metrics without creating bad behavior

### In plain words

**The situation.** A manager wants to rank the teams by number of deployments and by test coverage, and present the ranking to the executive committee. I must explain why that is risky, then propose a better dashboard.

**Words to know.**

- **DORA metrics**: four measures of software delivery that come from a research program: lead time, deployment frequency, change failure rate, recovery time after a failed deployment.
- **Code coverage**: the share of code lines executed by the tests. It says a line ran, not that a test checked its result.
- **Goodhart's law**: when a measure becomes a target, people optimize the measure instead of the real goal.
- **Change failure rate**: the share of deployments that break something in production and need immediate intervention.
- **Denominator**: the number I divide by. Here, the total number of deployments.

!!! noob "As noob"
    If I grade pupils by the number of pages they write, I get longer essays, not better ones. Ranking teams by coverage works the same way: tests that run code without checking anything appear, and the figure goes up. **A measure is there to learn from; once it is used to rank, it stops telling the truth.**

**What the interviewer looks at.** That I name the risk (Goodhart's law) with a concrete example, and that I propose a usable alternative: shared definitions, each team facing its own curves, four metrics shown together.

### Problem

A manager asks for a dashboard to compare teams. They
propose ranking teams by number of deployments and test
coverage. "What do you answer?"

**What I am asked for**, in 20 minutes, spoken: my answer to the
manager, then the dashboard I propose instead (indicators, definitions,
who sees what).

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "What does the manager want to do with the ranking?" (Present it every month to the executive committee, and maybe use it in annual reviews.)
- "Do the teams work on comparable products?" (No: one ships a mobile app every two weeks, another deploys an API several times a day, a third has regulatory constraints.)
- "What data is available?" (Deployments in the CI/CD tool, incidents in the incident tool, coverage in the pipeline.)
- "Do the teams count failed deployments the same way?" (No, there is no shared definition.)

### Expected answer

#### Why ranking is risky

-   The number of deployments depends on the product, the architecture,
    regulatory constraints and how changes are split.
-   <span class="term" data-term="code-coverage">Code coverage</span> measures execution, not the relevance of the
    assertions.
-   A ranking encourages optimizing the indicator rather than the system.
    This is **<span class="term" data-term="goodhart-law">Goodhart's law</span>** (Charles Goodhart, 1975, wording
    popularized by Marilyn Strathern in 1997): "when a measure becomes
    a target, it ceases to be a good measure". Example: if teams are
    ranked by coverage, tests without assertions appear, coverage goes
    up and quality does not move.
-   Teams can have different risk profiles and
    contexts.

#### A more useful dashboard

Track trends and distributions, per service or product,
rather than a simplistic ranking:

-   **Lead time for changes**: time between a committed change and
    its availability, according to a shared definition.
-   **Deployment frequency**: how often deployments reach production.
-   **Change failure rate**: share of deployments that cause an
    incident or need a fix, according to an agreed
    definition.
-   **Failed deployment recovery time**: time needed to restore
    service after a failed deployment.

Worked example of the change failure rate, over one month (example
figures):

| Production deployment | Counted as a failure? | Why |
|---|---|---|
| 36 deployments with no follow-up | No | nothing to fix |
| 1 deployment undone by <span class="term" data-term="rollback">rollback</span> | Yes | immediate intervention in production |
| 2 deployments followed by an urgent hotfix | Yes | the change degraded the service |
| 1 hotfix fixing one of the two above | No | one more deployment in the denominator, not a failure if it works |
| Red pipeline, never reached production | Out of scope | not a deployment |
| Bug found 3 months later | Out of scope, usually | it belongs to escaped defects, not to a given deployment |

Result: 3 failures out of 40 deployments, that is 7.5%. The figure only
makes sense if every team counts the same events: that is the "agreed
definition" above, to write down before publishing the first chart. The
official definition (a deployment that causes a failure needing
immediate intervention) comes from
[dora.dev](https://dora.dev/guides/dora-metrics-four-keys/) (read in
November 2026, exact wording to check).

Complement these metrics with:

- availability and <span class="term" data-term="slo">SLOs</span>;
- incidents and severity;
- <span class="term" data-term="escaped-defect">escaped defects</span>;
- CI feedback duration;
- flaky test rate;
- unplanned work and operational cost, if relevant.

#### Method

1.  Define events and denominators precisely.
2.  Check data quality.
3.  Set a baseline before any target.
4.  Look at trends and the constraints specific to each service.
5.  Use the metrics to find obstacles and decide on
    experiments.
6.  Show each team **its own** curves over time. Management sees
    overall trends, not a named ranking.
7.  Always show the four <span class="term" data-term="dora-metrics">DORA metrics</span> together on the same screen:
    nobody can improve one by degrading the others without it showing.
8.  Avoid mechanically linking these numbers to individual
    performance reviews.

#### Possible spoken answer

> "I would refuse to turn the metrics into a raw ranking: that is
> Goodhart's law, a measure that becomes a target ceases to be a good
> measure. I would propose a balanced set that measures both flow and
> stability, with shared definitions and a reading in the
> context of each product. Each team sees its own curves, management
> sees overall trends, and the four metrics stay on screen together.
> Metrics should help locate constraints and learn, not push teams to
> game the numbers."

**Read next**: [Delivery: Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Laws and principles: Goodhart's law](../../knowledge/lois-et-principes.md#goodharts-law), [DevX: Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [Quality: What it says and what it does not](../../knowledge/qualite.md#what-it-says-and-what-it-does-not)

---

## Exercise 7. Production incident: what does the Staff Engineer do?

### In plain words

**The situation.** Right after a deployment, the API error rate goes from 0.1% to 15% (figures of the exercise). About fifteen people are talking in the same channel: some look for the faulty commit, others rush to prepare a fix. I am asked to take charge: I say what to do, in which order, then after the incident.

**Words to know.**

- **Incident commander**: the person who leads the incident. They decide and coordinate, but do not debug themselves.
- **Mitigation**: an action that reduces the impact right away, without necessarily fixing the cause. Example: going back to the previous version.
- **Rollback**: redeploying the previous version.
- **Feature flag**: a configuration switch that turns a feature on or off without redeploying.
- **Runbook**: the procedure sheet written in advance for a type of failure.
- **Blameless review**: the post-incident analysis looks for what in the system allowed the mistake, not for who made it.

!!! noob "As noob"
    Think of a fire in a restaurant kitchen. First I turn off the gas and get people out, then I look for why it started. If everyone shouts ideas at once, nobody puts anything out: one person has to give the orders. **First stop the damage, with a single leader, then understand, then prevent it from happening again.**

**What the interviewer looks at.** That I bring order back (roles, communication), that I choose a reversible action after checking it is really possible (the migration), and that the post-incident work improves the system without pointing at a culprit.

### Problem

After a deployment, the API error rate rises sharply. The
teams immediately look for the faulty commit and several people
suggest fixing it in production. "Describe what you do."

**What I am asked for**, in 20 minutes, spoken: what I do during the
incident, in order, then after it.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "What is the impact on users?" (The error rate went from 0.1% to 15% in ten minutes; we do not know yet which journeys are affected.)
- "Who is leading the incident?" (Nobody: about fifteen people are talking in the same channel, and two of them are already preparing a fix.)
- "What was in the deployment?" (Several changes, including a database migration; nobody has checked yet what it does.)
- "Is there a runbook and feature flags?" (A runbook describes the rollback, and the deployment's new feature is behind a feature flag.)
- "What is my role?" (I am available, and I am asked to take charge.)

### Expected answer

#### Priority 1: limit the impact

1.  Name the roles: one person leads the incident (<span class="term" data-term="incident-commander">incident commander</span>)
    and decides, another communicates, the others investigate. The
    person leading does not debug themselves.
2.  Check user impact, scope and service
    indicators.
3.  Follow the <span class="term" data-term="runbook">runbook</span> and consider <span class="term" data-term="rollback">rollback</span>, disabling a
    feature with a <span class="term" data-term="feature-flag">feature flag</span> (a configuration switch that turns the
    feature off without redeploying) or a known mitigation. Rolling
    back is not always possible: if the deployment included a migration
    that drops or renames a column, the old code version looks for a
    column that no longer exists and everything breaks.
4.  Share a factual status with stakeholders at a
    regular cadence.
5.  Avoid simultaneous, uncoordinated changes.

#### Priority 2: diagnose with evidence

-   Compare error rate, latency and saturation before and after the
    deployment.
-   Correlate with version, region, dependencies and feature flags.
-   Look at logs, traces and metrics.
-   Check whether the problem affects all requests or one
    specific journey.
-   State hypotheses and test them one at a time.

#### Priority 3: restore and verify

-   Apply the least risky mitigation.
-   Check that indicators return to the expected level.
-   Watch for side effects.
-   Document the timeline, decisions and uncertainties.

#### After the incident

-   Run a <span class="term" data-term="blameless">blameless</span> review.
-   Separate immediate cause, contributing factors and detection
    gaps.
-   Create few actions, each with an owner, a due date and a success
    criterion.
-   Improve tests, observability, progressive rollout, rollback or
    runbook if needed.
-   Keep rollback possible with two practices: migrations compatible
    with both the old and new versions (add first, drop several
    deployments later), and feature flags to turn a feature off without
    redeploying.

#### Possible spoken answer

> "During the incident, I prioritize reducing impact and clear
> coordination over immediately looking for someone to blame: one
> person leads without debugging, one communicates, the others
> investigate. I rely on observable signals, I choose a reversible
> mitigation, checking that no migration prevents a rollback, and I
> verify recovery. Afterwards, I turn the learnings into tracked
> actions, without reducing the analysis to an individual mistake."

**Read next**: [Incidents: The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [Incidents: Roles during the incident](../../knowledge/incidents.md#roles-during-the-incident), [Incidents: The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [SQL: Zero-downtime schema migrations](../../knowledge/sql.md#zero-downtime-schema-migrations), [Delivery: Progressive deployment](../../knowledge/livraison.md#progressive-deployment)

---

## Exercise 8. Getting a standard adopted without formal authority

### In plain words

**The situation.** I want every team to pass the same automated checks before merging code. Two teams refuse: one fears going slower, the other says its case is different. I manage nobody: I must convince, not impose.

**Words to know.**

- **Quality gate**: an automated barrier on the MR. If a check fails (build, tests, security), the merge is blocked.
- **Merge request** (MR): the request to merge a code change into the main branch, reviewed before it is accepted.
- **False positive**: an alert about a problem that is not one. Too many false positives, and teams ignore the tool.
- **Informational mode**: the check is shown but does not block yet, while I make sure it is reliable.
- **Time-limited exception**: a waiver granted to a team, visible to everyone and with an end date.

!!! noob "As noob"
    It is like proposing a new traffic rule in a neighborhood where I am not the mayor. If I show up with fines, people drive around it. If I first try it on a volunteer street, show there are fewer accidents and remove the useless signs, the other streets ask to follow. **I convince with a successful trial and justified rules, not with an obligation.**

**What the interviewer looks at.** That I listen to objections as information, that I separate a minimal common baseline from each team's own rules, and that I plan who evolves the rules.

### Problem

I propose a common <span class="term" data-term="quality-gate">quality gate</span> on <span class="term" data-term="merge-request">merge requests</span>. Two teams
refuse: one fears it will slow down its deliveries, the other considers
that its context is different. "How do you move forward?"

**What I am asked for**, in 30 minutes, spoken: how I move forward with
these two teams, what the common baseline contains and who evolves the
rules.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "What does the proposed gate contain?" (Build, fast tests, security rules and a coverage threshold.)
- "What problem should it solve?" (Several incidents last year came from MRs merged without tests or with a known vulnerability.)
- "Do I have authority over these teams?" (No, I manage nobody; management supports the idea but does not want to impose it.)
- "What does a different context mean for the second team?" (It maintains an old, poorly tested module: a global coverage threshold would block every one of its MRs.)
- "Are other teams interested?" (Yes, team-core volunteers to try it.)

### Expected answer

#### 1. Understand the objections before trying to convince

-   What problem is the gate meant to prevent?
-   What is the current cost of the defects it targets?
-   What does the gate cost in duration, maintenance and <span class="term" data-term="false-positive">false positives</span>?
-   Do the teams have legitimate constraints or exceptions?
-   Are the proposed rules understandable and actionable?

#### 2. Separate the common baseline from specific rules

Example of a possible baseline:

- compilation or syntax validation;
- fast tests;
- high-risk security rules;
- quality thresholds targeted at new code, if justified.

More expensive rules can run after merge or in an
adapted pipeline, as long as the risk and the detection mechanism
remain acceptable.

#### 3. Prove the value

-   Start with a volunteer team rather than with the two reluctant
    ones: a first success in a team that chose to try convinces better
    than any argument.
-   Run a workshop with the teams.
-   Measure pipeline time and the targeted defects.
-   Try the gate in informational mode before making it blocking.
-   Publish the results, including false positives and costs.
-   Fix the rules that generate noise.
-   Define an explicit, temporary and reviewable exception mechanism,
    and make it visible: for example a label on the MR with an expiry
    date, and a board listing current exceptions. An exception without
    a date becomes a hidden rule.

#### 4. Define the governance

-   Who owns the rules?
-   How are they changed?
-   What is the turnaround time for an exception request?
-   How do we keep the common baseline from becoming too heavy?
-   How do we measure adoption and results?

#### Possible spoken answer

> "I would not try to impose the same tool and all the same
> thresholds everywhere. I would start with a common goal and rules
> justified by risk. I would test the setup with a volunteer team
> first, publish the observed cost and benefit, then make
> blocking only the checks that are reliable and truly necessary.
> Exceptions remain possible, but visible and with an end date.
> Adoption is a success criterion, not a communication detail."

**Read next**: [Quality: Quality gates](../../knowledge/qualite.md#quality-gates), [Quality: Two gates are enough](../../knowledge/qualite.md#two-gates-are-enough), [DevX: Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Company culture: Advice process](../../knowledge/culture-entreprise.md#advice-process), [Company culture: Influence without authority and communities of practice](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice)

---

## Exercise 9. SQL performance: diagnose before optimizing

### In plain words

**The situation.** A page that lists a customer's orders takes 2 to 3 seconds for large customers who go far back in their history. I must find out why before fixing anything, propose an index and better pagination, and prove the gain.

**Words to know.**

- **Index**: a table of contents the database keeps up to date to find rows fast, without reading the whole table.
- **Composite index**: an index on several columns at once, in a precise order, for example customer then date.
- **Execution plan** (`EXPLAIN`): what the database plans to do to answer: which index it uses, how many rows it reads, whether it sorts.
- **`OFFSET` pagination**: "skip the first n rows, then give the next 50". The database still reads the skipped rows.
- **Keyset pagination**: "give the 50 rows that come after the last one I saw".

!!! noob "As noob"
    To reach page 2,000 of a phone book, `OFFSET` means turning the pages one by one from the start. Keyset pagination is a bookmark: I go straight back to where I stopped. Limit: with a bookmark, I can no longer jump straight to page 2,000, only to the next page. **I measure first, then let the database go straight to the right place instead of counting.**

**What the interviewer looks at.** That I start by measuring and reading the execution plan instead of adding an index at random, and that I know the cost of an index (slower writes) and the limit of keyset pagination.

### Problem

A page that lists orders is slow. The query looks like this:

``` { .sql .ex-illus title="Illustration · the query of the slow page · slow_query.sql" }
--8<-- "staff-engineer/09-sql-keyset-pagination/en/slow_query.sql"
```

"What is your approach?"

**What I am asked for**, in 30 minutes: my diagnosis approach, spoken,
then the SQL I propose (index, pagination), explaining how I check its
effect.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which engine?" (MySQL 8, with InnoDB.)
- "Which indexes exist on `orders`?" (The primary key `id` and an index on `customer_id` alone.)
- "What volume?" (About 20 million orders; a few business customers have more than 100,000.)
- "Slow: how slow, and for whom?" (2 to 3 seconds for large customers, who go far back in their history: the page paginates with `LIMIT 50 OFFSET n`.)
- "Does the table receive many writes?" (Yes, a few hundred new orders per minute.)

### Expected answer

#### 1. Measure and understand

-   Reproduce with representative data.
-   Measure latency on the application side and on the database side.
-   Look at `EXPLAIN` or `EXPLAIN ANALYZE` depending on the engine.
-   Check estimated and actual row counts, reads and sorting.
-   Look at existing indexes, data distribution and query
    frequency.

#### 2. Index hypothesis

A <span class="term" data-term="composite-index">composite index</span> `(customer_id, created_at)` can be relevant: the
database finds customer 123's orders **already sorted by date** in the
index. It reads the last 50 and stops, without sorting all of the
customer's orders. The exact choice depends on the engine, cardinality,
sort direction, row size and other queries.

Example:

``` { .sql .ex-good title="Recommended · composite index · composite_index.sql" }
--8<-- "staff-engineer/09-sql-keyset-pagination/en/composite_index.sql"
```

In MySQL, `EXPLAIN` shows it: before, the `Extra` column displays
`Using filesort` (the database sorts the rows by itself); after, that
mention disappears.

One more step is possible. Usually, the database finds the row in the index, then reads the table to fetch the other columns. In InnoDB (MySQL's storage engine), a secondary index always contains the primary key `id`. So with an index on `(customer_id, created_at, status)`, every requested column is already in the index: the database does not even need to read the table. This is called a <span class="term" data-term="covering-index">covering index</span>.

Check the plan after creating it and measure the effect. An extra
index slows down writes and uses space: it should not
be added without validation.

#### 3. Additional points

-   Avoid selecting unneeded columns.
-   Check whether `OFFSET` pagination becomes expensive on
    deep pages; consider <span class="term" data-term="cursor-pagination">cursor pagination</span> if the need
    justifies it.
-   Check for <span class="term" data-term="n-plus-one">N+1</span> on the application side if the page then loads
    details for each order.
-   Check performance changes under load and write
    costs.

What a deep `OFFSET` costs, compared with keyset pagination (the most
common form of cursor pagination):

``` { .sql .ex-bad title="Avoid · deep OFFSET · offset_page.sql" }
--8<-- "staff-engineer/09-sql-keyset-pagination/en/offset_page.sql"
```

``` { .sql .ex-good title="Recommended · keyset pagination · keyset_page.sql" }
--8<-- "staff-engineer/09-sql-keyset-pagination/en/keyset_page.sql"
```

The difference, point by point:

- **With `OFFSET`**, the first query reads 100,050 index entries and throws 100,000 away. The deeper the page, the slower it gets.
- **With keyset pagination**, the second one restarts from the last row seen: its date and `id`, sent back to the client as the cursor. With an index on `(customer_id, created_at, id)`, the database jumps straight to the right place and reads 50 entries, whatever the page.
- **Why the `id`**: two orders can be created in the same second. The `id` breaks the tie, so that no order is skipped or repeated from one page to the next.
- **Limit**: I can no longer jump straight to page 2,000, only to the next one.

A writing detail matters. I write the condition in its expanded form, `created_at < ? OR (created_at = ? AND id < ?)`. The short form `(created_at, id) < (?, ?)` returns the same rows, but on MySQL 8.4, `EXPLAIN` shows that the database does not use it to narrow the range read in the index: it rereads the customer's 100,050 entries, like the `OFFSET`, and the gain is gone.

#### Possible spoken answer

> "I start with the <span class="term" data-term="execution-plan">execution plan</span> and a representative measurement,
> not by automatically adding an index. The
> `(customer_id, created_at)` index is a reasonable hypothesis for this
> filter and this order: the database reads rows already sorted and
> stops at 50. I validate it with the plan, where `Using filesort` must
> disappear, and with measurements. If needed, I add `status` to get a
> covering index. I then check the read/write trade-off and the
> behavior on large volumes."

<div class="exec-run" data-exercise="staff-engineer/09-sql-keyset-pagination"></div>

**Read next**: [SQL: Performance](../../knowledge/sql.md#performance), [SQL: EXPLAIN](../../knowledge/sql.md#explain), [SQL: When an index helps](../../knowledge/sql.md#when-an-index-helps), [API: Pagination](../../knowledge/api-rest-async.md#pagination), [SQL: The N+1 problem](../../knowledge/sql.md#the-n1-problem), [SQL: Composite index: column order and covering index](../../knowledge/sql.md#composite-index-column-order-and-covering-index)

---

## Exercise 10. Security: handling a vulnerable dependency

### In plain words

**The situation.** A security tool reports a flaw in a library the application uses indirectly. The fix exists, but it requires a big upgrade that could break the code. I must assess the real risk, choose a proportionate plan, and make sure the next alerts are handled better.

**Words to know.**

- **Transitive dependency**: a library I did not choose myself, but that one of my libraries uses.
- **Major upgrade**: a version change (from 2.x to 3.x) that can change how the library is used, and so break my code.
- **CVSS**: a score from 0 to 10 that says how serious a flaw is if someone exploits it.
- **EPSS**: a probability that the flaw will actually be exploited within the next 30 days.
- **Reachability**: does my code really call the vulnerable part of the library?
- **Mitigation**: a temporary protection that lowers the risk while waiting for the real fix.

!!! noob "As noob"
    A carmaker recalls a model for a brake defect. Before taking everything apart, I check: does my car have that part, do I drive in the conditions where the defect shows up, and have accidents already happened? If so, I act fast; if not, I plan, and I write down my decision with a review date. **Severity, probability and real exposure set the urgency, not the alert alone.**

**What the interviewer looks at.** That I do not follow the tool blindly, without ignoring the alert because the fix is expensive either, and that every exception is written down, justified and dated.

### Problem

A scanner reports a vulnerability in a dependency. The fix
is available, but the major upgrade could break
the application. "How do you decide?"

**What I am asked for**, in 20 minutes, spoken: how I qualify the risk,
the plan I choose and what I put in place for the next alerts.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is the dependency direct?" (No, transitive: it comes from a direct library whose next major version is the only one that ships the fix.)
- "How severe?" (CVSS 8.1; nobody has looked at the EPSS or searched for a public exploit.)
- "Does our code call the vulnerable function?" (We do not know yet. The service is exposed to the Internet.)
- "How much does the major upgrade cost?" (The team estimates one to two weeks, because the library's API changed.)
- "Is there a remediation policy?" (Yes: a high vulnerability must be fixed within 30 days, or get a written exception.)

### Expected answer

#### 1. Assess the risk

-   Version actually installed and dependency path, direct or
    <span class="term" data-term="transitive-dependency">transitive</span>.
-   Vulnerable version(s) and fixed versions.
-   Exploitability in the real context: affected code, network
    exposure, accessible data.
-   Severity and probability of exploitation. The **<span class="term" data-term="cvss">CVSS</span>** score
    (version 4.0, published in 2023) says how serious a flaw is **if**
    it is exploited. The **<span class="term" data-term="epss">EPSS</span>** score (published since 2021 by FIRST,
    the international association of incident response teams) estimates
    the **probability** that it will actually be exploited within 30
    days. A flaw with CVSS 9 but EPSS 0.1% is not as urgent as a CVSS 7
    flaw with an exploit already circulating.
-   Reachability: some scanners check whether the code actually calls
    the vulnerable function of the library. If it does not, the risk
    drops sharply.
-   Any internal or regulatory obligations.
-   Possibility of a temporary mitigation.

The scanner score is a signal; it does not replace an analysis of
the real exposure.

#### 2. Choose a proportionate plan

-   If the risk is exploitable and high: speed up mitigation and
    upgrade, with a rollback plan.
-   If the fix is compatible: upgrade quickly, test and
    deploy.
-   If a major upgrade is required: isolate the change,
    add compatibility tests, plan a short migration
    and assign an owner.
-   If the risk is low or not applicable: do not close the alert silently. Write the exception in the scanner configuration, with the evidence, the owner and an expiry date. On that date, the alert comes back by itself, and someone has to review it again.

#### 3. Cross-team prevention

-   Reliable inventory of dependencies and <span class="term" data-term="lockfile">lockfiles</span>.
-   Automatic alerts in CI.
-   Remediation time policy per risk level.
-   Compatibility tests and a regular upgrade process.
-   Tracking of exceptions and their expiry.

#### Possible spoken answer

> "I combine severity, measured by CVSS, with the probability of
> exploitation, measured by EPSS, the reachability of the vulnerable
> code and real exposure. I define an action, an owner, a deadline and
> a possible mitigation. If I ignore an alert, I write it in the
> scanner configuration with an expiry date. The goal is neither to
> follow the scanner blindly, nor to downplay an alert because the fix
> is expensive. I also try to make the handling reproducible for other
> teams."

**Read next**: [Cybersecurity: Scoring and triaging a vulnerability](../../knowledge/cybersecurite.md#scoring-and-triaging-a-vulnerability), [Package managers: Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies), [Security: Example: a dependency scan](../../knowledge/securite.md#example-a-dependency-scan), [Quality: Time-limited waivers and risk acceptance](../../knowledge/qualite.md#time-limited-waivers-and-risk-acceptance)

---

## Exercise 11. Architecture: extract a service or keep a monolith?

### In plain words

**The situation.** A team wants to take price calculation out of the main application and turn it into a separate service, because that code is complicated and changes often. I must say what I check before deciding, my starting position, and the steps up to a possible extraction.

**Words to know.**

- **Monolith**: an application in a single block, deployed at once, where modules call each other directly inside the same program.
- **Microservice**: a small separate service, deployed on its own, that the others call over the network.
- **Modular monolith**: a monolith whose modules have clear boundaries: each one exposes a single entry point.
- **import-linter**: a Python tool that fails the CI when a module imports the inside of another one instead of going through its entry point.
- **Conway's law**: a software's architecture ends up mirroring the organization of the teams that build it.

!!! noob "As noob"
    In a house, the kitchen is a mess. Building a second house to put the kitchen in does not tidy anything, and now I have to cross the garden for every meal. First I tidy the kitchen and give it a clear door; I only build next door if it really needs its own hours and its own staff. **I separate in the code first; I separate over the network only if the gain is proven.**

**What the interviewer looks at.** That I tell messy code apart from a real need for a separate service, that I weigh the cost of the network and of running it, and that I propose a first step checked by CI.

### Problem

A team proposes extracting price calculation into a <span class="term" data-term="microservice">microservice</span>
because the module is complex and changes often. "What do you
look at before deciding?"

The product is a Python monolith: the `app.orders` and `app.billing`
modules call the pricing calculation, `app.pricing`.

**What I am asked for**, in 30 minutes, spoken: what I examine, my
starting position and the steps up to a possible extraction. The
questions I ask are at the start of the worked answer.

### Expected answer

#### Questions to ask

The interviewer's answers are in parentheses: the worked answer relies on them.

-   Does the module need to be deployed or scaled
    independently? (No: the calculation load follows the order load.)
-   Does it have a clear business boundary and data that it
    owns? (Mostly yes: the price grids are only used by the calculation, but `app.orders` and `app.billing` import internal functions of the module.)
-   Are the frequent changes blocked by the monolith or
    just hard to test? (Hard to test: a price change often breaks a test elsewhere, while the monolith is deployed several times a day.)
-   What are the availability and latency requirements? (The calculation is called every time the cart is displayed and must answer within a few milliseconds.)
-   What new network failures, retry policies and
    consistency constraints would appear? (None today: the call stays in the same process.)
-   Can the team run the service: observability, alerts,
    on-call, deployment, security? (Not yet: the team has no on-call rotation and runs no service on its own.)
-   What is the migration cost and the <span class="term" data-term="rollback">rollback</span> plan? (Not estimated; the team was thinking of one quarter, with no rollback plan.)

#### Starting position

Code complexity alone is not enough to justify a
microservice. A first step can be a **<span class="term" data-term="modular-monolith">modular monolith</span>**: pricing
becomes a well-isolated module in the same codebase, with a clear
interface and internal contract tests, with no network between the two.

To keep that boundary over time, CI checks it automatically: Deptrac in
PHP or import-linter in Python fail if another module calls the inside
of the pricing module directly instead of going through its interface.
With import-linter, a contract of a few lines in `pyproject.toml` is enough:

``` { .toml .ex-good title="Recommended · pyproject.toml" }
--8<-- "staff-engineer/11-modular-monolith-boundary/en/pyproject.toml"
```

`lint-imports` then fails if `app.orders` imports `app.pricing.internal`, and the only entry point left is `app.pricing`.

The `allow_indirect_imports` line matters. Without it, a `forbidden` contract also forbids indirect paths, that is, paths that go through an intermediate module. Yet the normal path is precisely indirect:

1. `app.orders` imports `app.pricing`, the official entry point;
2. `app.pricing` itself imports `app.pricing.internal`.

Without that line, the tool would see a path from `app.orders` to `app.pricing.internal`, and the CI would fail on correct code.
The full version (layers, frozen exceptions, testing the rule) is in
[Architecture: Fitness functions](../../knowledge/architecture.md#fitness-functions).

Extraction becomes more relevant if it brings a measurable benefit, greater than the cost of a distributed system (network calls that can fail, deployments to coordinate, one more service to watch). That benefit can come from four sides: deploying price calculation on its own, scaling it on its own when the load rises, giving it exclusive ownership of its data, or handing it to a separate team. <span class="term" data-term="conway-law">Conway's law</span> (Melvin Conway, 1968) is a reminder: architecture ends up mirroring the organization. Extracting a service only makes sense if a team can fully own it.

#### Gradual decision

1.  Clarify responsibilities and business boundaries.
2.  Isolate the module in the code, have CI check its boundary and
    measure dependencies.
3.  Define contracts and non-functional requirements.
4.  Prototype or test the major constraints.
5.  Compare total cost and expected benefits.
6.  If extracting: gradual migration, observability, consistency
    strategy and rollback.

#### Possible spoken answer

> "I do not confuse modularity with distribution. I would start with a
> modular monolith: the boundary becomes explicit in the same codebase
> and CI checks that it is respected. Then I would assess whether
> independent deployment or separate scaling is
> really needed. A microservice adds operational costs
> and network failures; I extract it if the benefits are
> concrete and if a team can fully own it."

<div class="exec-run" data-exercise="staff-engineer/11-modular-monolith-boundary"></div>

**Read next**: [Architecture: Which style to choose](../../knowledge/architecture.md#which-style-to-choose), [Architecture: Modular monolith](../../knowledge/architecture.md#modular-monolith), [Architecture: Fitness functions](../../knowledge/architecture.md#fitness-functions), [Architecture: Conway's law](../../knowledge/architecture.md#conways-law)

---

## Exercise 12. Technical coaching: a developer proposes a fragile solution

### In plain words

**The situation.** While reviewing an MR, I see that a developer replaced two small, nearly identical CSV export functions with a generic class that takes six parameters. It works, but it is harder to read than what it replaces. I must write my review comment, propose an alternative in Python, and talk to the developer without discouraging them.

**Words to know.**

- **Abstraction**: a general piece of code that replaces several specific cases, like a class that can do every export.
- **Duplication**: the same code, or nearly, written in two places.
- **Premature abstraction**: an abstraction written before knowing what is truly common, which plans for cases that do not exist.
- **Rule of three**: I accept duplication at the second case, and factor it out at the third.
- **Cognitive cost**: the effort it takes to understand code before being able to change it.

!!! noob "As noob"
    Before buying a toolbox with twenty compartments, I wait to know which tools I actually store. With two screwdrivers, two hooks on the wall are enough. At the third tool, I see what they have in common and choose the right storage. **A bit of repetition costs less than complicated storage designed too early.**

**What the interviewer looks at.** The tone as much as the substance: that I ask questions instead of giving a verdict, that I back my position with a known criterion, and that I help the developer grow rather than impose my own code.

### Problem

During code review, a developer proposes a complex generic
abstraction to avoid a few duplicated lines. The solution works,
but will be hard to understand. "How do you react?"

The MR replaces two six-line CSV export functions (orders and invoices)
with a `GenericExporter` class that takes six parameters.

**What I am asked for**, in 20 minutes: the comment I write in the
review, the alternative I propose in Python, and how I talk about it
with the developer.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Are other exports planned?" (None is planned; a refunds export is mentioned for later.)
- "Do the parameters change from one caller to the other?" (Only the source and the columns change; `delimiter`, `header`, `date_format` and `encoding` have the same value in both.)
- "Has the duplication already caused a bug?" (No.)
- "Who is the developer?" (An experienced and motivated developer, who spent two days on this class.)

### Expected answer

#### Response to avoid

-   "That's bad practice, do it this way."
-   Imposing a personal preference as a universal rule.
-   Rewriting the code myself without explaining the problem.
-   Letting a significant risk through to avoid a disagreement.

#### Constructive approach

1.  Ask what problem the abstraction solves and which future
    changes it makes easier.
2.  Look at how many cases are truly shared and how stable their
    logic is.
3.  Compare the local duplication with the cognitive cost of the abstraction.
4.  Propose a concrete, simpler alternative if possible.
5.  Explain the decision criteria, then let the team take part
    in the choice.
6.  If the disagreement reveals a recurring rule, document a principle
    with examples rather than a dogmatic ban.

In the review comment, ask a question rather than give a verdict, for
example: "What are the next cases this abstraction must cover? If we
don't know any yet, can we keep the two simple versions and factor out
at the third case?"

#### Useful decision rule

An abstraction is worth it when it expresses a stable concept and
genuinely lowers the cost of change. A few similar lines are not
always enough: explicit duplication can be cheaper
than a premature abstraction.

A simple, well-known rule helps decide: the **<span class="term" data-term="rule-of-three">rule of three</span>**. I accept
duplication the second time and factor it out the third time, when I
finally see what is truly common. Sandi Metz sums it up in "The Wrong
Abstraction" (2016): "duplication is far cheaper than the wrong
abstraction".

#### Before / after example

Before: two nearly identical functions, six lines each.

``` { .python .ex-illus title="Illustration · before · before.py" }
--8<-- "staff-engineer/12-rule-of-three/en/before.py"
```

Proposal in review: a generic class with six parameters, four of which
(`delimiter`, `header`, `date_format`, `encoding`) get the same value
from both callers.

``` { .python .ex-bad title="Avoid · premature abstraction" }
# Avoid: six parameters, four of them identical for both callers
exporter = GenericExporter(
    source="orders",
    columns=["id", "created_at", "total"],
    delimiter=";",
    header=True,
    date_format="%Y-%m-%d",
    encoding="utf-8",
)
```

It covers cases that do not exist yet and forces the reader to open the
class to understand a six-line export. Suggested answer: keep the two
functions. When a third export arrives (refunds), the real common part
becomes visible (a header, then one line per item, separated by `;`)
and only that is factored out:

``` { .python .ex-good title="Recommended · factor out at the third case · exports.py" }
--8<-- "staff-engineer/12-rule-of-three/en/exports.py"
```

The small `to_csv` function has two parameters, each export keeps a
readable choice of columns, and a new parameter will only be added the
day an export really needs it.

#### Possible spoken answer

> "I would first try to understand the need and the expected
> changes, asking the question in the review rather than giving a
> verdict. I would compare the cost of the duplication with the cost of
> understanding and maintaining the abstraction. I would propose a
> simpler example and the rule of three: keep two simple versions and
> factor out at the third case. My role is to grow the team's technical
> judgment, not just to get my implementation accepted."

<div class="exec-run" data-exercise="staff-engineer/12-rule-of-three"></div>

**Read next**: [Design principles: DRY, WET and AHA](../../knowledge/principes-conception.md#dry-wet-and-aha), [Design principles: YAGNI and rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three), [Quality: Proving every comment](../../knowledge/qualite.md#proving-every-comment)

---

## Exercise 13. Wrap-up question: my first 90 days

### In plain words

**The situation.** I am asked what I would do during my first three months as a Staff Engineer, in a company with eight product teams and one platform team. I must give a month-by-month plan, with what I deliver at the end of each month.

**Words to know.**

- **Staff Engineer**: a very experienced engineer whose role is to help several teams progress, without managing them.
- **Pain point**: a problem that bothers the teams every day, like tests that fail at random.
- **Small visible win**: a quick, useful improvement that shows I bring something and gives me credibility.
- **Baseline**: the starting measurement, taken before changing anything, so I can compare later.
- **Roadmap**: the list of planned work, in order.

!!! noob "As noob"
    Think of a new doctor joining a hospital ward. They do not operate on day one: they listen, examine, and have the team review their diagnosis. Then they try a treatment on a few patients, and only extend it if it works. **Understand, then try small, then prove before extending.**

**What the interviewer looks at.** That I do not arrive with a ready-made overhaul, that I earn the teams' trust, and that each month has a concrete deliverable and a measurement.

### Problem

"If you are hired as a Staff Engineer, what do you do during the first
three months?"

**What I am asked for**, in 20 minutes, spoken: what I do month by
month, and what I deliver at the end of each month.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "How many teams?" (Eight product teams and one platform team.)
- "What does my manager expect?" (Improve delivery and quality across teams, with no more precise mandate.)
- "What signals already exist?" (Incidents, GitLab pipelines and tickets; no shared dashboard.)
- "Are there known pain points?" (Every team complains about flaky tests, but nobody counts them.)
- "Is any initiative under way?" (Yes, the platform team is migrating the CI.)

### Expected answer

#### Days 1 to 30: Understand

-   Meet the teams, tech leads, product,
    platform, security and operations.
-   Map the systems and the delivery flows.
-   Understand recurring pain points and ongoing initiatives.
-   Look at existing signals: incidents, <span class="term" data-term="lead-time">lead time</span>, pipeline,
    defects and technical debt.
-   Do not immediately launch a general overhaul.
-   Deliver a small visible win, for example a dashboard of flaky tests
    per team: it costs little and builds credibility for what comes
    next.

**Deliverable:** a short, shareable document (problems, risks,
strengths, hypotheses to verify), sent to the teams with one simple
question: "what did I get wrong?". The corrections received are as
valuable as the assessment itself, and teams feel involved from the
start.

#### Days 31 to 60: Prioritize and experiment

-   Pick one or two cross-team problems with a demonstrable
    impact.
-   Define a baseline measurement and an expected outcome.
-   Co-build a solution with the teams involved.
-   Run a limited, reversible and documented experiment.
-   Clarify ownership and maintenance of the solution.

**Deliverable:** a prioritized plan, with hypotheses, owners, measures
and an experiment.

#### Days 61 to 90: Demonstrate and spread

-   Compare the results with the baseline.
-   Fix adoption problems or hidden costs.
-   Document the reusable model.
-   Organize sharing with other teams.
-   Propose next steps based on the results, not on a fixed plan.

**Deliverable:** observed results, decisions made and an updated
roadmap.

#### Possible spoken answer

> "In the first month, I try to understand the systems, the people
> and the real friction points. I deliver a small visible win and I
> have the teams review my assessment by asking them what I got wrong.
> In the second, I select with the teams one or two cross-team problems
> and I run a measurable experiment. In the third, I share the results
> and decide with the stakeholders whether to generalize, adapt or
> stop. I want to build trust and demonstrate impact,
> not multiply standards without evidence."

**Read next**: [Company culture: Staff+ archetypes](../../knowledge/culture-entreprise.md#staff-archetypes), [Company culture: Value stream mapping](../../knowledge/culture-entreprise.md#value-stream-mapping), [Delivery: Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Company culture: The first 90 days in a new role](../../knowledge/culture-entreprise.md#the-first-90-days-in-a-new-role)

---

## Preparation checklist for a live exercise

Before wrapping up an answer, I check that I covered:

-   [ ] **Problem**: did I clarify the need and the constraints?
-   [ ] **Hypotheses**: did I state what I need to verify?
-   [ ] **Minimal solution**: did I propose a concrete and
    understandable approach?
-   [ ] **Risks**: did I talk about errors, security,
    concurrency or operations when relevant?
-   [ ] **Tests**: did I explain how to prove the solution
    works?
-   [ ] **Measurement**: did I define how to check the result?
-   [ ] **Adoption**: did I think about the teams that will have to use and
    maintain the solution?
-   [ ] **Trade-offs**: did I acknowledge the limits and the alternatives?

### If I get stuck during the interview

I can say out loud:

> "I will start by clarifying the constraints, then propose a
> simple solution. I will then look at the edge cases and the
> trade-offs before talking about optimization."

This is better than a rushed answer. For a Staff Engineer, the
quality of the reasoning, the handling of uncertainty and the ability to
make the decision understandable matter as much as the final
solution.

### Review priority if I am short on time

1.  Code review and security.
2.  Test strategy and CI/CD.
3.  Idempotency, transactions and error handling.
4.  Case study on a quality bottleneck.
5.  DORA metrics and preventing perverse effects.
6.  Production incident.
7.  Cross-team influence and adoption.
8.  SQL performance and the monolith vs microservices trade-off.
9.  First 90 days plan.

The goal is not to recite these answers word for word. I use them as
frameworks, then I connect them to my real experience: code in production,
quality tooling, supporting teams and adopting standards. The interview
questions that go with them are in
[Staff Engineer interview: the questions](questions.md).

## Measuring success

I know my practice works when I keep to the time and cover the checklist, not when I know the answers by heart. Before starting, I write down a baseline: I do three exercises out loud, timed, and I count how many points of the [preparation checklist](#preparation-checklist-for-a-live-exercise) I covered without looking. I take the same measure on three other exercises a week later. The guard metric is duration: a forty-minute exercise where I spend thirty minutes on the first idea leaves out the tests and the trade-offs.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| asking framing questions before answering | share of exercises where I ask at least two questions before proposing | 100% of exercises | n/a: no external contract |
| following the preparation checklist | number of checklist points covered without notes, out of 8 | at least 7 out of 8 | n/a: no external contract |
| writing code live | share of coding exercises where the proposed code runs and has at least one test | at least 4 coding exercises out of 5 | n/a: no external contract |
| keeping to the time | duration of an exercise done out loud | 30 to 40 minutes, oral answer included | n/a: no external contract |
| ending with a lived example | share of exercises closed with a real case | at least 3 out of 4 | n/a: no external contract |

[Take with caution: example orders of magnitude, to adjust to the format the interviewer announces]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Rushing into code**: I write the solution right after the statement. | I solve a problem the interviewer did not ask, and find the key constraint too late. | I ask two or three framing questions first ([how to use this document](#how-to-use-this-document)). |
| **Fixing only locally**: I repair the vulnerable function and stop there. | The same pattern stays in the other repositories, and the interviewer expects the Staff view. | I search for the pattern everywhere and add an automatic rule that blocks it ([exercise 1](#exercise-1-code-review-reliability-security-and-maintainability)). |
| **Optimizing without measuring**: I add an index or delete slow tests with no baseline. | I cannot prove the gain, and I sometimes break what the tests protected. | I measure, read the plan, change one thing, measure again ([exercise 9](#exercise-9-sql-performance-diagnose-before-optimizing)). |
| **Look up then insert**: I check whether the idempotency key exists before storing it. | Two simultaneous requests pass the check and create two orders. | I let the unique constraint decide ([exercise 4](#exercise-4-creation-api-idempotency-and-double-submission)). |
| **Ranking teams**: I accept a dashboard that compares teams by deployments or coverage. | Teams optimize the number, not the system. | I show each team its own curves, the four metrics together ([exercise 6](#exercise-6-dora-choosing-metrics-without-creating-bad-behavior)). |
| **Hunting the culprit during the incident**: I let the team argue about the faulty commit. | The service stays degraded while people look for who broke it. | I get it mitigated first, with named roles ([exercise 7](#exercise-7-production-incident-what-does-the-staff-engineer-do)). |
| **Imposing the standard**: I make the quality gate blocking everywhere on day one. | Reluctant teams bypass it and I lose their trust. | I start with a volunteer team, in report-only mode ([exercise 8](#exercise-8-getting-a-standard-adopted-without-formal-authority)). |
