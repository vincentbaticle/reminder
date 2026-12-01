# QA Engineer interview: live exercises

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: QA engineer, tester, software development engineer in test (SDET), QA lead, developer aiming for a quality-oriented job.
    - **Uses**: I am asked live to list the test cases of a date form and I want a method that fits in ten minutes; I must fix a flaky Playwright test in front of the interviewer; I am given a customer complaint and must write the bug report; I must recommend a go or a no-go from a release situation.

Hands-on exercises with detailed worked answers. This page complements [the interview questions](questions.md): there is no single answer, but **concrete reference answers** (test cases, code, reports and oral phrasing) that I use as a structure.

Each exercise starts with an **In plain words** part: the situation told simply, the words to know before reading the statement, an everyday picture, and what the interviewer is really looking for. If the topic is new to me, I read that part first.

The target job asks to design and write tests, find and report bugs, automate at the right level and help the team decide to ship. The exercises therefore cover test design techniques, code (Playwright in TypeScript, <span class="term" data-term="pytest">pytest</span>, k6, SQL), reviews and decisions.

## How to use this page

In a live interview, the interviewer mostly watches **how** I search, not just what I find. For each exercise:

1. I read the statement without looking at the answer.
2. **I ask two or three questions before answering**: "who are the users?", "what is the exact rule?", "what is already tested?". A QA who starts by questioning the specification already shows their craft.
3. **I think out loud**: I name the technique I apply ("I do <span class="term" data-term="equivalence-partitioning">equivalence partitioning</span>, then boundary values"), then I say what I check and why, even while I write code.
4. I start with the riskiest cases, then widen. I also say what I would not test, and why.
5. For code, I give a simple version that works, then state its limits (stability, data, parallelism).
6. **I finish with a lived example**: "in my current job, I had a similar bug...". The worked answers are theoretical, experience is what makes the difference.

The code examples are deliberately small so they can be done in an interview. Service, URL and data names are made up. Tool syntax should be checked against their version.

## Exercise 1. Designing the tests of a booking period field

### In plain words

**The situation.** A bike rental site has a form with a start date and an end date, and three rules to respect. I must say which cases I would test, write the automated tests of the function that checks those rules, then say what I would test around it. The goal: find the cases that break, not only the ones that work.

**Words to know.**

- **Equivalence partition**: a group of values the system must treat the same way, so one value is enough to test the whole group. For example, a start at D+10 stands for every start between today and D+90.
- **Boundary value**: the value right at the edge of a rule, and its two neighbours: D+89, D+90, D+91. That is where coding mistakes hide most often.
- **Decision table**: a table that crosses the conditions (is the start in the past? is the length right?) and gives the expected result for each combination.
- **State transition**: the booking moving from one state to another, for example from "draft" to "confirmed" once paid.
- **Parametrized test**: a test written once, that pytest runs with several sets of values, with a separate result for each set.

!!! noob "As noob"
    Think of checking a car park barrier set for vehicles up to 1.90 m. I do not test a hundred cars of 1.50 m: one is enough, they all go through the same way. I mostly test 1.89 m, 1.90 m and 1.91 m, because a bad setting shows at the edge. **Few cases, but picked where the rule flips.**

**What the interviewer looks at.** That I ask questions before testing (is the end date included? in which time zone?), that I name my techniques, and that I think of the date traps: clock change, 29 February, the user's time zone.

### Statement

A bike rental website has a form with a start date and an end date. Rules given by the PO:

- the start date cannot be in the past;
- the rental lasts from 1 to 14 days inclusive;
- booking is at most 90 days in advance.

The rules live in the Python function `validate_booking(start, end, today)` of the `booking.rules` module. It returns the list of errors, empty when the period is valid, with these codes: `start_in_past`, `too_far_ahead`, `end_before_start`, `too_long`. Once validated and paid, the booking moves from draft to confirmed; it can then be cancelled before the start date, or end on the end date.

**What I am asked for**, in 30 minutes:

1. The list of test cases I would propose, with the technique that leads to each one.
2. The pytest tests of `validate_booking`.
3. What I would test on top of that, beyond the function.

### Worked answer

#### 1. Questions to ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "1 to 14 days": does a rental from Monday to Monday last 7 or 8 days? Is the end date included? (The end date is included: from the 1st to the 1st is 1 day, and from Monday to the next Monday, 8 days.)
- "Not in the past": is today allowed? In which time zone is "today" computed? (Today is allowed, and "today" is computed in the agency's time zone, Europe/Paris.)
- What happens if the end date is before the start date? (The period is rejected with the `end_before_start` error.)
- Is the rule checked on the server side, and not only in the browser? (The browser shows the errors, but the API also calls `validate_booking` before saving.)

#### 2. Equivalence partitions

An equivalence partition is a group of values the system must treat the same way: a single value of the group is enough to represent it. For example, a start at D+10 represents every start between today and D+90.

| Parameter | Valid partition | Invalid partitions |
|---|---|---|
| Start | today to D+90 | past, beyond D+90 |
| Duration | 1 to 14 days | 0 or negative (end before start), 15 days and more |
| Format | two valid dates | empty date, impossible date (31/02), text |

#### 3. Boundary values

With the <span class="term" data-term="boundary-value">three-value method</span> around each boundary:

| Boundary | Values tested | Expected |
|---|---|---|
| Earliest start | yesterday, today, tomorrow | rejected, accepted, accepted |
| Latest start | D+89, D+90, D+91 | accepted, accepted, rejected |
| Minimum duration | end = start minus 1 day, end = start, end = start plus 1 day | rejected, accepted (1 day), accepted (2 days) |
| Maximum duration | 13, 14, 15 days | accepted, accepted, rejected |

#### 4. Date-specific cases

- A period that crosses the clock change (end of March, end of October).
- A period that crosses 29 February of a leap year.
- A period that spans two years (from 28 December to 3 January).
- A user in another time zone, at 23:30 Paris time: "today" is not the same day for them.

#### 5. Decision table and state transitions

A <span class="term" data-term="decision-table">decision table</span> crosses the conditions and gives the expected result for each useful combination; each column becomes a test case. "-" means "does not matter for this rule".

| Condition / result | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Start in the past | yes | no | no | no |
| Duration of 1 to 14 days | - | no | yes | yes |
| Start at most at D+90 | - | - | no | yes |
| Expected result | rejected `start_in_past` | rejected `too_long` or `end_before_start` | rejected `too_far_ahead` | accepted |

<span class="term" data-term="state-transition">State transitions</span> test what the booking becomes after validation. Three valid transitions, and a forbidden one to test as well:

| Start state | Event | End state |
|---|---|---|
| Draft | valid dates and payment accepted | Confirmed |
| Confirmed | cancellation before the start date | Cancelled |
| Confirmed | end date passed | Completed |

Forbidden transition: a cancelled booking that receives a payment must stay cancelled (and the payment be rejected or refunded).

#### 6. The tests of the validation function

The function `validate_booking(start, end, today)` returns an empty list of errors when the period is valid. The classic mistake is to let the test read the real date. Its dates then change on every run. The test passes today, then breaks on another day, when D+90 lands on another boundary (a clock change, a 29 February), without the code having changed.

``` { .python .ex-bad title="Avoid" }
from datetime import date, timedelta

from booking.rules import validate_booking


# Avoid: the real date, so the result changes with the day CI runs
def test_booking_ninety_days_ahead():
    start = date.today() + timedelta(days=90)
    assert validate_booking(start, start) == []
```

The fix: I pass `today` as a parameter. The test picks the current date itself, so it gives the same result whatever day it runs. `@pytest.mark.parametrize` runs the same test function once per row of the list: here seven cases, seven separate results in the report, each named by its `id`.

``` { .python .ex-good title="Recommended · test_booking.py" }
--8<-- "qa-engineer/01-booking-dates/en/test_booking.py"
```

The last test checks that a rental from 20 February to 4 March 2028 lasts 14 days, 29 February included, so it stays accepted.

#### What a QA Engineer should add

- The same set of cases must be replayed **on the API**, not only on the function: a check done only in the browser can be bypassed.
- A single E2E test is enough to check that the error shows next to the right field and is readable by a <span class="term" data-term="screen-reader">screen reader</span>.
- The PO's answers to the opening questions go into the <span class="term" data-term="acceptance-criteria">acceptance criteria</span>, so nobody has to ask again.

#### Possible oral answer

> "I would start by clearing the ambiguities: is the end date included, and in which time zone is today computed? Then I would split into equivalence partitions, valid and invalid, and add the boundary values around each boundary: yesterday, today, D+90, D+91, 14 and 15 days. I would add the date-specific traps: clock change, 29 February, the user's time zone. I would write these cases as <span class="term" data-term="parametrized-test">parametrized</span> unit tests, with an injected current date so they do not depend on the calendar, then replay the main ones on the API."

<div class="exec-run" data-exercise="qa-engineer/01-booking-dates"></div>

**Read next**: [Equivalence partitioning and boundary values](../../knowledge/conception-tests.md#equivalence-partitioning-and-boundary-values), [Decision table](../../knowledge/conception-tests.md#decision-table), [State transitions](../../knowledge/conception-tests.md#state-transitions), [pytest](../../knowledge/outils.md#pytest)

## Exercise 2. Writing a bug report from a complaint

### In plain words

**The situation.** A customer complains they were charged twice. While trying to reproduce it, I find that a quick double click on "Pay" creates two payments. I must write the bug report the developers will read, propose its severity, and say what I do besides.

**Words to know.**

- **Bug report**: the ticket that describes the problem so a developer can reproduce it without asking me anything: steps, expected result, actual result, evidence.
- **Minimal reproduction**: the smallest number of steps that makes the bug appear every time.
- **Isolation**: finding where the problem really is, for example in the browser or on the server.
- **Severity**: how bad the impact is, here money charged twice. Priority, on the other hand, says in which order to fix, and the PO sets it.
- **Idempotency key**: a unique identifier sent with a payment request. If the same key comes twice, the server knows it is the same request and pays only once.
- **curl**: a command-line tool that sends an HTTP request without a browser. Here it shows the server accepts the same request twice.

!!! noob "As noob"
    Think of a witness describing a fender bender to the insurer. "It went wrong" allows nothing. "At the station crossroads, at 6 pm, the blue car ran the red light, here is the photo" allows action. A good bug report tells facts anyone can check again. **A useful report reproduces without me and points to the real cause.**

**What the interviewer looks at.** That I turn a vague, angry message into checkable facts, that I find the server does not protect itself (the button is not the real problem), and that I warn the team right away, because money is at stake.

### Statement

Support forwards this message from a customer:

> "Hello, I tried to pay for my order last night and it crashed. I tried again and now I have been charged twice! Your website is awful."

Reproducing it on the test environment, I observe: on the payment page, clicking "Pay" twice quickly sends two `POST /payments` requests, and two payments are recorded for the same order.

My reproduction notes: integration environment, front 4.2.0, payments-service 2.7.1, Chrome 130 and Firefox 131. Account ada@example.test, test card 4242 4242 4242 4242, order 9812 for €40.00. 10 tries out of 10 give two payments when the two clicks are less than 300 ms apart. The two requests carry the X-Request-Ids a81f and a820. Two identical `POST /payments` requests sent with curl, without a browser, also create two payments, and reloading the page during the payment gives the same result.

**What I am asked for**, in 20 minutes:

1. The written bug report, ready to be created in the tracker.
2. The severity I propose, and why.
3. What I do on top of the report.

### Worked answer

#### 1. What to check before writing

- **Minimal reproduction**: is the double click enough, or is a network error needed? Does the bug also show when reloading the page during payment, or with the back button?
- **Server side or client side**: the button should be disabled after the first click (client), but above all the server should never accept two payments for the same order. Sending two identical requests with a tool (curl, API test) shows whether the server protects itself.
- **Impact**: money charged twice. How many cases in production? Logs or the database can tell (see exercise 8).

#### 2. The report

The filled-in report, with made-up data:

``` { .markdown .ex-illus title="Illustration" }
Title: Double charge when clicking "Pay" twice quickly

Environment: integration, front 4.2.0, payments-service 2.7.1,
Chrome 130 and Firefox 131
Proposed severity: critical (money charged twice)
Frequency: 10 tries out of 10 with two clicks less than 300 ms apart

Steps
1. Log in with ada@example.test
2. Add an item to the cart, go to payment
3. Enter the test card 4242 4242 4242 4242
4. Click "Pay" twice quickly

Expected: a single payment recorded, the second click is ignored
Actual: two payments of €40.00 recorded for order 9812

Isolation
- The button stays active while the first payment is processed.
- Two identical POST /payments requests sent with curl:
  two payments created. The server does not protect against repetition.
- Same result when reloading the page during payment.

Evidence: Playwright trace, X-Request-Id a81f and a820, excerpt of the
payments table attached.

Original complaint: customer support ticket, double charge last night.
```

#### 3. What makes this report good

- The title says what and under which condition, without judgement.
- The steps are minimal, with the exact data.
- The "Isolation" section proves the real problem is on the server side: even without a browser, two identical requests create two payments. So disabling the button is not enough. The fix must be on the server: an <span class="term" data-term="idempotency-key">idempotency key</span> (a unique identifier per payment attempt, that the server handles only once) or a unique constraint on the order (the database refuses a second successful payment for the same order).
- The <span class="term" data-term="bug-severity">severity</span> is justified by the impact, and the link to the real customer lets support answer them.

Severity measures the impact of the bug: how much it hurts. <span class="term" data-term="bug-priority">Priority</span> says in which order to fix it, and the PO sets it. A common four-level scale:

| Severity | What it means | Example |
|---|---|---|
| Critical | loss of money or data, security hole, service down | double charge in this report |
| Major | important feature broken, a workaround exists | sort by price reversed, sorting by relevance works |
| Minor | annoying without blocking anyone | typo in a confirmation email |
| Cosmetic | visual defect only | icon shifted by a few pixels |

The two axes do not always go together. Two examples:

- a crash in an admin screen used once a year: major severity, but low priority, because almost nobody runs into it;
- the brand name misspelled on the home page: cosmetic severity, but high priority, because every visitor sees it.

#### What a QA Engineer should add

- Warn the PO and the team right away: a bug that charges money twice in production must not wait for the next triage.
- Propose to find the other affected customers in the database, and refund them.
- Propose a non-regression API test: two simultaneous requests for the same order, a single payment expected.

#### Possible oral answer

> "Before writing, I would look for the minimal reproduction and check whether the server protects itself, by sending two identical requests without the browser. Here it does not, so disabling the button would not be enough. I would write a factual title, minimal steps, expected and actual, an isolation section that points at the server, and a critical severity. Since money is charged twice in production, I would warn the team right away, without waiting for triage."

**Read next**: [The bug report](../../knowledge/conception-tests.md#the-bug-report), [Severity and priority](../../knowledge/conception-tests.md#severity-and-priority), [HTTP methods](../../knowledge/api-rest-async.md#http-methods), [Idempotency](../../knowledge/architecture.md#idempotency)

## Exercise 3. Fixing a flaky Playwright test

### In plain words

**The situation.** An automated test that drives the browser fails about one time in five on the continuous integration server, and never on my machine. I must find out why, line by line, write a version that no longer flickers, and prove the fix holds.

**Words to know.**

- **Flaky test**: a test that passes or fails without the code having changed. After a few false alarms, nobody believes it any more.
- **CI**: continuous integration, that is the server that runs all the tests on every code change. It is often slower than a developer's machine.
- **Auto-waiting**: Playwright retries a check for a few seconds until it is true, instead of looking only once.
- **Selector**: the way to point at an element of the page: "the Add to cart button", or a CSS class such as `.add-btn`.
- **Isolated test data**: data the test creates itself, so it does not depend on what other teams add or remove.
- **Trace**: the recording of a run (screenshots, network calls, steps), that I replay afterwards to see what happened.

!!! noob "As noob"
    Think of picking up a friend at the station and always leaving three minutes after the train's scheduled time. When the train is on time, it works. When it is late, I leave without my friend. Better to watch the platform until I see them step off, with a reasonable limit. **A reliable test waits for an observable fact, not a fixed duration.**

**What the interviewer looks at.** That I spot every cause (fixed wait, shared data, result order, brittle selectors), that I do not "fix" it by adding seconds or automatic retries, and that I check the failure was not hiding a real bug.

### Statement

This test fails about one time in five in CI, never locally.

**What I am asked for**, in 30 minutes, in TypeScript with Playwright:

1. The causes of flakiness, line by line.
2. A fixed version of the test.
3. How I check that the fix holds.

``` { .typescript .ex-bad title="Avoid" }
import { test, expect } from '@playwright/test';

// Avoid: fixed pause, one-shot reads, shared catalogue data and CSS selectors
test('search for a product and add it to the cart', async ({ page }) => {
  await page.goto('https://staging.shop.example.test');
  await page.fill('#search', 'mug');
  await page.keyboard.press('Enter');
  await page.waitForTimeout(3000);
  const results = await page.$$('.product-card');
  expect(results.length).toBe(12);
  await page.click('.product-card:first-child .add-btn');
  const count = await page.textContent('.cart-count');
  expect(count).toBe('1');
});
```

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is the staging catalogue stable?" (No: it is shared with other teams who add and remove products every day, and results are sorted by popularity.)
- "Can I create my own test data?" (Yes, the `POST /api/test/products` route creates a product, on every environment except production.)
- "Does the Playwright config define a `baseURL`?" (Yes, one per environment, in `playwright.config.ts`.)
- "Do the elements have roles or `data-testid`s?" (The search field has the label "Search", each result is an `<article>` with an "Add to cart" button, and the cart counter carries `data-testid="cart-count"`.)
- "Do we have the trace of a CI failure?" (Yes, a single one, from the last failure, that nobody has opened yet.)

### Worked answer

#### 1. The causes of flakiness

| Line | Problem | Why it is flaky |
|---|---|---|
| `waitForTimeout(3000)` | fixed wait | in CI, the search can take more than 3 s; locally it is faster |
| `$$('.product-card')` then `length` | one-shot read, no waiting | if results arrive in two batches, we count too early |
| `toBe(12)` | depends on data | a product added to or removed from the staging catalogue breaks the test |
| `textContent('.cart-count')` | one-shot read | the counter updates after the API response, the test reads too early |
| `:first-child` | depends on order | result order can change (sort by popularity) |
| hard-coded URL | depends on the environment | impossible to run the test elsewhere |
| CSS selectors | brittle | a class change breaks the test without any behaviour change |

#### 2. The fixed version

``` { .typescript .ex-good title="Recommended · tests/search.spec.ts" }
--8<-- "qa-engineer/03-flaky-playwright/en/tests/search.spec.ts"
```

What changed:

- The URL comes from `baseURL` in the configuration, so the test runs on any environment.
- The test creates its own product through the API: it no longer depends on the catalogue or on result order (isolated <span class="term" data-term="test-data">test data</span>).
- No fixed wait left. `expect(...).toHaveCount()` and `toHaveText()` do not look only once: they retry until the condition is true, or until the configured timeout. So the test waits just as long as needed, whether the CI is slow or fast. This is Playwright's <span class="term" data-term="auto-wait">auto-waiting</span>.
- The <span class="term" data-term="selector">selectors</span> use role and label, more stable and checking accessibility along the way.

#### 3. Validating the fix

``` { .bash .ex-ref title="Reference" }
# Example: replay the test 50 times on 4 workers to check it no longer flickers
npx playwright test search.spec.ts --repeat-each=50 --workers=4
```

If the 50 runs pass, the test can leave <span class="term" data-term="test-quarantine">quarantine</span>. To diagnose a remaining failure, I turn on `trace: 'on-first-retry'` in `playwright.config.ts` and open the trace with `npx playwright show-trace`.

#### What a QA Engineer should add

- Check that the failure was not a real bug: if the trace shows a 500 error from the search API, the product is unstable, not the test.
- Delete the test product at the end, or use a unique name, so parallel runs do not collide.
- Do not "fix" it by raising `waitForTimeout` or adding `retries: 3`: that hides the problem.

#### Possible oral answer

> "I see three families of causes: fixed waits and one-shot reads instead of retrying assertions, a dependency on the catalogue and on result order, and brittle CSS selectors. I would create the test data through the API, use `getByRole` and waiting `expect` calls, and remove the hard-coded URL. I would validate with `--repeat-each=50`, and look at the trace of an old failure to make sure it was not hiding a real bug."

<div class="exec-run" data-exercise="qa-engineer/03-flaky-playwright"></div>

**Read next**: [Strategy for a flaky test](../../knowledge/qualite.md#strategy-for-a-flaky-test), [Causes of flakiness that are not test bugs](../../knowledge/qualite.md#causes-of-flakiness-that-are-not-test-bugs), [Playwright, Cypress, Selenium](../../knowledge/outils.md#playwright-cypress-selenium), [Test vocabulary](../../knowledge/qualite.md#testing-vocabulary), [Test data: Builder, Object Mother, isolation](../../knowledge/conception-tests.md#test-data-builder-object-mother-isolation), [Quarantining without blocking](../../knowledge/qualite.md#quarantining-without-blocking)

## Exercise 4. Writing API tests with pytest

### In plain words

**The situation.** An API lets me create a user, then read it back. I write in Python the automated tests that check it does its job: the case that works, the expected errors, and the token protection.

**Words to know.**

- **API**: the entrance of a service for programs. I send it a request (`POST /users`), it answers with a code and data.
- **Response code**: the number that sums up the answer: `201` created, `404` not found, `409` conflict (email already taken), `422` invalid data, `401` not authenticated.
- **Token**: a kind of temporary badge, obtained with an identifier and a secret, then sent with every request.
- **Fixture**: a pytest function that prepares what a test needs, such as a client or a token. The test receives it by naming it in its parameters.
- **Environment variable**: a value given to the program from outside, at launch, instead of being written in the code. That is where secrets go.

!!! noob "As noob"
    Think of testing a town hall counter. I check that a complete file is accepted and can be found afterwards, that an incomplete file is refused with the right reason, that a file filed twice is refused the second time, and that I am not served without a ticket. I take the ticket once in the morning, not before every file. **Testing an API means checking the right answers and the right refusals.**

**What the interviewer looks at.** How I organise the suite (shared fixtures, secrets out of the code, unique data to run tests in parallel), and whether I think of errors, boundary values and access rights, not only the case that works.

### Statement

The `my-api` API exposes:

- `POST /users`: creates a user. Body: `email` (required, unique, email format), `name` (required, 1 to 50 characters). Response `201` with `id` (a UUID), `email`, `name`. An invalid body returns `422`, an email already taken `409`.
- `GET /users/{id}`: returns the user, `404` if it does not exist.
- Both routes require a token (`Authorization: Bearer ...`) and return `401` without it. The token comes from `POST /auth/token` with a `client_id` and a `client_secret`.

The base URL and the test client credentials are provided in the environment variables `API_BASE_URL`, `TEST_CLIENT_ID` and `TEST_CLIENT_SECRET`.

**What I am asked for**, in 45 minutes, in Python with pytest and httpx: a test suite with its <span class="term" data-term="test-fixture">fixtures</span>, the happy path, parametrized error cases and authentication, then what I would add with more time.

### Worked answer

#### 1. Layout

``` { .text .ex-illus title="Illustration" }
tests/
├── conftest.py        # fixtures: client, token, unique user
└── test_users.py      # the tests
```

#### 2. The fixtures

A fixture is a function marked `@pytest.fixture` that prepares a resource. A test receives it by declaring a parameter with the same name: pytest sees the name, calls the fixture and passes the result.

``` { .python .ex-illus title="Illustration" }
import pytest


# Example: a fixture that prepares an empty cart
@pytest.fixture
def cart():
    return {"items": [], "total_cents": 0}


# Example: the test receives the fixture by declaring a parameter with the same name
def test_empty_cart_total_is_zero(cart):
    assert cart["total_cents"] == 0
```

The classic mistake makes two errors at once:

- the secret is written in the code, so it goes into Git history, readable by everyone with access to the repository;
- every test asks for a new token, so the suite calls the authentication server hundreds of times.

``` { .python .ex-bad title="Avoid" }
import httpx


# Avoid: hard-coded secret and a new token for every test
def test_get_user():
    token = httpx.post(
        "https://my-api.example.test/auth/token",
        data={"client_id": "qa", "client_secret": "s3cr3t"},
    ).json()["access_token"]
    response = httpx.get(
        "https://my-api.example.test/users/42",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
```

The suite's fixtures, put in `conftest.py` so every test file sees them:

``` { .python .ex-good title="Recommended · tests/conftest.py" }
--8<-- "qa-engineer/04-api-pytest/en/tests/conftest.py"
```

- The token is fetched once per session (`scope="session"`), not for every test.
- <span class="term" data-term="secret">Secrets</span> come from environment variables, never from the code.
- Each test gets a unique email: tests can run in parallel without collisions.

#### 3. The tests

``` { .python .ex-good title="Recommended · tests/test_users.py" }
--8<-- "qa-engineer/04-api-pytest/en/tests/test_users.py"
```

#### 4. What the suite covers

| Category | Tests |
|---|---|
| Happy path | creation then read back |
| Boundary values | 50-character name accepted, 51 rejected, empty name rejected |
| Invalid inputs | missing email, malformed email |
| Business rule | duplicate email rejected (`409`) |
| Missing resource | `404` |
| Authentication | `401` without a token on both routes |

#### What a QA Engineer should add

- An authorization test if users must only see their own record: this is the <span class="term" data-term="bola">BOLA</span> flaw.
- Validation of the response schema against the <span class="term" data-term="openapi">OpenAPI</span> file, if the team maintains one.
- Cleanup of the created users, or an environment reset regularly.
- A test of two simultaneous creations with the same email, to check that uniqueness holds under concurrency.

#### Possible oral answer

> "I would put the fixtures in `conftest.py`: a token fetched once per session, an authenticated client, an anonymous client and a unique email per test so I can run in parallel. I would write the happy path with a read back, then a parametrized test for invalid inputs, with the boundary values of the name length. I would add the uniqueness rule, the 404 and the 401. Secrets would come from environment variables. Then I would complete it with an authorization test between two users."

<div class="exec-run" data-exercise="qa-engineer/04-api-pytest"></div>

**Read next**: [pytest](../../knowledge/outils.md#pytest), [Testing a REST API](../../knowledge/api-rest-async.md#testing-a-rest-api), [Response codes](../../knowledge/api-rest-async.md#response-codes), [The most common API flaws](../../knowledge/securite.md#the-most-common-api-vulnerabilities), [Secrets](../../knowledge/securite.md#secrets)

## Exercise 5. Writing a load test with k6

### In plain words

**The situation.** On Black Friday, 300 people at once will browse the catalogue and add products to their cart. The team wants to know before that day whether the API will hold. I write a script that simulates those visitors and fails clearly if response times go over the target.

**Words to know.**

- **Load test**: simulating many users at once to see whether the service stays fast.
- **k6**: a load testing tool whose scenarios are written in JavaScript.
- **Virtual user**: (VU) a simulated visitor: a loop that goes from page to page non-stop. 300 VUs are 300 loops in parallel.
- **Think time**: the pause between two pages, the time a real person reads the screen (`sleep` in the script).
- **p95**: the time under which 95% of requests complete. If p95 is 400 ms, 5 requests out of 100 are slower than that.
- **Threshold**: the target written in the script, for example "p95 under 400 ms". If it is not met, k6 ends with an error.

!!! noob "As noob"
    Think of the dress rehearsal before a shop opens on a sales day. I let the extras in gradually, they wander through different aisles, one in three goes to the till, and I time the queues. If they all ran to the same aisle without ever stopping, the rehearsal would not look like the real day. **A realistic load and a figure to meet, otherwise the result says nothing.**

**What the interviewer looks at.** That the scenario looks like real traffic (journey, pauses, varied products), that the thresholds make the test fail, and that I know how to read the result alongside the server metrics.

### Statement

The team wants to know whether the catalogue API holds the expected Black Friday peak: 300 simultaneous users, who browse the product list, open a product page, and a third of them add a product to the cart. Target: 95% of requests under 400 ms (600 ms for adding to the cart, which writes to the database), fewer than 1% errors.

The useful routes, all protected by a `Bearer` token: `GET /products?page=1` (the list), `GET /products/{id}` (the product page, ids from 1 to 5,000), `POST /cart/items` (adding to the cart, response `201`).

**What I am asked for**, in 30 minutes: the k6 script in JavaScript (load scenario and thresholds), the command that runs it, and what I look at in the result.

### Worked answer

#### 1. Questions to ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- On which environment? It must be sized like production, and the other teams must be warned. (On `perf.my-api.example.test`, sized like production; I warn the other teams before starting.)
- Does the peak build up progressively or all at once at midnight? (It builds up over a few minutes after midnight, then stays at its highest for about twenty minutes.)
- Is one account per virtual user needed for the cart? (No, for this first test a single test token is enough, provided in the `TEST_TOKEN` variable.)
- Who watches the server metrics during the test? (A developer from the catalogue team, on the API dashboard, for the whole test.)

#### 2. The script

The classic mistake: 300 virtual users looping on the same URL, with no think time and no threshold. Three consequences:

- with no pause, each loop fires requests back to back, so the test sends far more requests than 300 real people;
- always the same page, so it only measures the cache of that page;
- with no threshold, nothing can make it fail, so it goes green whatever the result.

``` { .javascript .ex-bad title="Avoid" }
import http from 'k6/http';

export const options = { vus: 300, duration: '1m' };

// Avoid: a single URL, no pause, no threshold, so nothing can fail the test
export default function () {
  http.get('https://perf.my-api.example.test/products/1');
}
```

``` { .javascript .ex-good title="Recommended · catalog.js" }
--8<-- "qa-engineer/05-k6-load/en/catalog.js"
```

Run: `k6 run -e BASE_URL=https://perf.my-api.example.test -e TEST_TOKEN=... catalog.js`

#### 3. The choices explained

A <span class="term" data-term="virtual-user">virtual user</span> (VU) is a loop that replays the `default` function non-stop, like a visitor going from page to page: 300 VUs are 300 loops in parallel. The three `stages` give this curve:

``` { .text .ex-illus title="Illustration" }
VU
300 |        ______________________
    |       /                      \
    |      /                        \
  0 |_____/                          \_____
    0 min  5 min               25 min  28 min
     ramp-up      plateau        ramp-down
```

| Choice | Reason |
|---|---|
| 5-minute ramp-up | see at which load latency starts to climb, instead of an instant shock |
| 20-minute plateau | give caches, connection pools and queues time to settle |
| random `sleep` | a real user reads the page; without think time, 300 VUs send far more requests than 300 people |
| random product ID | avoid everything being served from the cache of a single product |
| `tags: { name }` | thresholds and results per request type |
| <span class="term" data-term="load-threshold">Thresholds</span> | `k6 run` exits with an error if a target is missed, CI can use it |

#### 4. Reading the result

- Look at the <span class="term" data-term="p95">p95</span> and p99 per request type, not the average.
- Compare the moment latency climbs with the server metrics: CPU, memory, database connections, SQL query time.
- Check that the <span class="term" data-term="load-generator">load generator</span> itself was not saturated (CPU of the machine running k6).

#### What a QA Engineer should add

- A <span class="term" data-term="smoke-test">smoke test</span> first (`--vus 2 --duration 1m`) to validate the script before launching 300 VUs.
- A <span class="term" data-term="stress-test">stress test</span> next, beyond 300, to know the headroom.
- A kept reference measurement, to compare the next version.

#### Possible oral answer

> "I would model the real journey: list, product page, and a third adding to the cart, with random think times and varied products so I do not only test the cache. I would use a progressive ramp-up, a twenty-minute plateau at 300 VUs, and thresholds on the p95 and the error rate, so the test fails clearly if the target is missed. I would first run a smoke test, and during the test I would watch the server metrics with a developer, to know why it is slow if it is."

<div class="exec-run" data-exercise="qa-engineer/05-k6-load"></div>

**Read next**: [Performance testing](../../knowledge/qualite.md#performance-test), [k6, JMeter, Locust](../../knowledge/outils.md#k6-jmeter-locust), [p95 latency](../../knowledge/observabilite.md#p95-latency)

## Exercise 6. Choosing what to automate

### In plain words

**The situation.** I have eight test cases the team replays by hand before each release, and two weeks to automate some of them. For each one, I must say whether I automate it, at which level and why, then in which order I go about it.

**Words to know.**

- **Automating a test**: writing a program that replays it on its own, instead of doing it by hand.
- **Test level**: how much of the system the test goes through. Unit: one function alone. API: the whole service, without a screen. E2E (end to end): everything, through the browser.
- **Test pyramid**: the idea of having many fast tests at the bottom (unit) and few slow tests at the top (E2E).
- **Exploratory charter**: a time-boxed manual testing mission, where I look freely for problems instead of following a script.
- **Sandbox**: a fake environment of the payment provider, where test cards charge nothing.

!!! noob "As noob"
    Think of choosing which chores to hand to a machine. The dishes come back every day: a dishwasher pays for itself quickly. Tidying the attic once a year does not justify buying a robot. Choosing the decoration needs a human eye. **I automate what comes back often, costs a lot if it breaks, and no longer changes every day.**

**What the interviewer looks at.** My criteria (frequency, risk, stability, cost), the choice of the lowest possible level for each case, and that I own in writing what I do not automate.

### Statement

Here are eight test cases from a manual campaign. I have two weeks to automate. Which do I automate, at which level, and which do I keep manual?

1. Login with a valid email and password.
2. Shipping fee calculation for 30 country and weight combinations.
3. The new dashboard is "pleasant to read" (currently redone every sprint).
4. Card payment with 3-D Secure.
5. Yearly accounting export, run once a year in January.
6. A customer cannot see another customer's order.
7. The order confirmation email contains the right amount.
8. The site displays correctly on an old browser used by 0.2% of visitors.

**What I am asked for**, in 20 minutes, orally with a table: for each case, automate or not, at which level (unit, API, E2E) and why, then the order I tackle them in over the two weeks.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "How often do we release?" (Once a week, and the manual campaign is replayed before each release.)
- "Does the payment provider have a sandbox?" (Yes, with test cards that trigger the 3-D Secure window.)
- "Will the dashboard keep changing?" (Yes, it is redone every sprint until the end of the quarter.)
- "Am I alone on these two weeks?" (Yes for automation, but the developers already write unit tests and agree to add some.)

### Worked answer

#### 1. The selection criteria

For each case: how many times will it run, which risk does it cover, is the feature stable, how much does automation cost, and what is the lowest level that covers it?

The level of a test is the part of the system it goes through. The same shipping fee check (case 2) at three levels, amount and route given as examples:

| Level | What the test does | Duration | What can break it |
|---|---|---|---|
| Unit | calls `shipping_fee(total_cents=4999, country="FR")` and expects 490 | a few milliseconds | the calculation rule |
| API | sends `POST /cart/quote` and reads `shipping_fee` in the JSON | about 100 ms | the rule, serialization, the route |
| E2E | opens the browser, adds an item, reads the amount shown in the cart | several seconds | everything, including a renamed selector |

The lower the level, the faster and more stable the test: that is the logic of the <span class="term" data-term="test-pyramid">test pyramid</span>.

#### 2. The decision

| Case | Decision | Level | Reason |
|---|---|---|---|
| 1. Login | automate | E2E (1 test) + API | vital journey, run at each release, stable; it is also a good smoke test |
| 2. Shipping fees | automate first | parametrized unit | 30 tedious cases by hand, precise rule, runs in one second |
| 3. "Pleasant" dashboard | manual | <span class="term" data-term="test-charter">exploratory charter</span> | human judgement, screen that changes every sprint |
| 4. 3-D Secure payment | automate | E2E with the sandbox or a fake service | high risk; the 3-D Secure window needs some setup, but the journey brings in money |
| 5. Yearly export | manual, with a written procedure | | one run a year, automating it costs more than it brings; revisit if the export becomes monthly |
| 6. Another customer's order | automate | API | serious security hole, short and very stable test |
| 7. Amount in the email | automate | API or integration (content of the generated email) | check the content, not the inbox; the real sending is tested by hand from time to time |
| 8. Old browser | do not test, risk accepted and written down | | 0.2% of visitors; to discuss again if the figure grows |

A charter for case 3, in Elisabeth Hendrickson's "Explore ... with ... to discover ..." format, "Explore It!" (2013):

``` { .text .ex-illus title="Illustration" }
Explore      : the dashboard, with an account of 500 orders then an empty account
With         : Chrome on a 1280 px screen, then a phone
To discover  : what makes the figures hard to read or misleading
Duration     : 60 minutes, notes and screenshots as I go, 10-minute debrief
```

#### 3. The order over the two weeks

1. Cases 2 and 6: quick to write, high risk, very stable.
2. Case 1: login, the base of the other E2E tests (reused session).
3. Case 7: email content.
4. Case 4: the longest to set up, to start in parallel.

#### What a QA Engineer should add

- Write the list of what is not automated and why: it is a decision, not an oversight.
- Propose that developers write case 2 themselves: it is a unit test of their code.
- Revisit the decision on case 3 when the dashboard settles.

#### Possible oral answer

> "I would sort by frequency, risk, stability and cost, and for each case pick the lowest level. Shipping fees and access to another customer's order come first: high risk, fast and stable tests, as unit and API tests. Login and payment become E2E tests, the email a content test. I would keep the dashboard manual, since it changes too much and needs judgement, and the yearly export too. I would not test the old browser, and I would write that choice down so it is owned."

**Read next**: [Choosing the right test level](../../knowledge/qualite.md#choosing-the-right-test-level), [Pyramid, trophy, honeycomb](../../knowledge/qualite.md#pyramid-trophy-honeycomb-the-shape-of-a-suite), [Session and charter (SBTM)](../../knowledge/conception-tests.md#session-and-charter-sbtm), [Testing vs checking](../../knowledge/conception-tests.md#testing-vs-checking), [Choosing what to automate](../../knowledge/qualite.md#choosing-what-to-automate)

## Exercise 7. Test strategy for a new feature in 30 minutes

### In plain words

**The situation.** The team is about to build a monthly subscription to a coffee box, paid automatically every month. The code does not exist yet. In 30 minutes, I present how I will test it: what can go wrong, which tests at which level, and when I consider it ready.

**Words to know.**

- **Test strategy**: the plan that says what to test, how and in which order, based on the risks.
- **Risk**: something that can go wrong, rated by its likelihood and by how serious its consequences are.
- **Charge**: the automatic payment taken every month from the customer's card.
- **Exit criteria**: measurable conditions, set in advance, that say when the version can ship.
- **Idempotency**: running the same operation twice gives the same result as once. Here: rerunning the job of the 1st of the month charges nobody twice.
- **Shift-right**: keeping on testing after the release, by watching what happens for real.

!!! noob "As noob"
    Think of preparing a group trip. Before booking, I list what would ruin the trip (expired passport, cancelled flight, full hotel), I deal first with what would cost the most, and I set in advance the moment I say "fine, we go". **I test first what would cost the most if it broke.**

**What the interviewer looks at.** That I manage my time, that I rank the risks instead of listing everything, that I put each test at the right level, and that I also say what I do not test.

### Statement

The team will build "the monthly subscription": a customer picks a coffee box delivered every month, paid automatically by card. They can pause, change box or cancel. The charge happens on the 1st of each month.

**What I am asked for**, in 30 minutes, orally with a whiteboard: a test strategy, meaning the ranked risks, the tests at each level, the exit criteria and what I do not test.

### Worked answer

#### 1. Questions (5 minutes)

The interviewer's answers are in parentheses: the worked answer relies on them.

- What happens if the charge fails (expired card, insufficient funds)? How many retries? (The subscription moves to "payment failed", three retries happen over six days, and no box ships until the month is paid.)
- Does a box change on the 30th apply to the next month? (Yes, any change after the 25th applies to the next month; before the 25th, the price difference is prorated.)
- Is a pause limited in time? (Yes, three months at most, with no charge during the pause.)
- Which payment provider, and does it have a sandbox? (An external provider, with a sandbox that simulates card declines and delays.)
- How many subscribers are expected at launch, and are they all charged at the same time on the 1st? (About 5,000, all charged by the same nightly job on the 1st.)
- Are the subscription emails in scope? (Marketing emails are handled by another team, out of scope.)

#### 2. The risks (10 minutes)

Priority 1 = to cover first, 3 = last. It combines likelihood and impact.

| Risk | Likelihood | Impact | Priority |
|---|---|---|---|
| Customer charged twice in the same month | medium | very high (money, trust) | 1 |
| Cancelled customer still charged | medium | very high | 1 |
| Failed charge not handled, box sent for free | medium | high | 2 |
| End-of-month box change applied wrongly | high | medium | 2 |
| Load on the 1st of the month (all charges at once) | medium | high | 2 |
| Wrong display of the next charge date | high | low | 3 |

#### 3. Tests per level (10 minutes)

| Level | What we test |
|---|---|
| Unit | calculation of the next charge date (end of month, February, clock change), pause rules, prorated price on a box change |
| <span class="term" data-term="state-machine">Subscription states</span> | active, paused, payment failed, cancelled: every valid transition, and the forbidden ones (resuming a cancelled subscription, charging while paused) |
| API | create, pause, change, cancel; authorization (a customer does not change another customer's subscription) |
| Integration with the provider | fake service for refusals, delays and duplicate answers; a nightly test with the real sandbox |
| 1st-of-the-month job | charging job run twice: no double charge (<span class="term" data-term="idempotency">idempotency</span>) |
| E2E | a single journey: subscribe and see the next charge date |
| Performance | charging job with 10 times the expected number of subscribers |
| <span class="term" data-term="exploratory-testing">Exploratory</span> | one session on end-of-month changes, one on payment error messages |

To test the 1st of the month without waiting for the calendar, the code must allow injecting the date: I ask the developers for it during refinement.

#### 4. Exit criteria and what is not tested (5 minutes)

<span class="term" data-term="exit-criteria">Exit criteria</span> are measurable conditions, set before testing, that say when the version can ship:

- Every priority 1 risk covered by a green automated test.
- The charging job run twice on a set of 1,000 test subscriptions: zero double charges.
- Not tested: marketing emails related to the subscription (out of scope, another team).
- After release: an alert when the number of charges per customer per month is above 1.

#### What a QA Engineer should add

- Show time management: questions, risks, tests, criteria. In an interview, announcing this split at the start reassures.
- Say what we do not do, and why.
- Propose <span class="term" data-term="shift-right">shift-right</span>: monitoring the first 1st of the month in production is the real final test.

#### Possible oral answer

> "I would start with five minutes of questions, mostly on charge failures and end-of-month changes. Then I would list the risks: double charging and charging after cancellation come first, because they touch money and trust. I would place each test at the right level: dates and rules as unit tests, the subscription life cycle as transition tests, a simulated provider for errors, the charging job replayed twice to check idempotency, a single E2E test. I would finish with exit criteria and a production alert on double charges."

**Read next**: [Risk-based testing](../../knowledge/conception-tests.md#risk-based-testing), [Exit criteria and the go/no-go decision](../../knowledge/conception-tests.md#exit-criteria-and-the-gono-go-decision), [State transitions](../../knowledge/conception-tests.md#state-transitions), [Idempotency](../../knowledge/architecture.md#idempotency), [Shift-left and shift-right](../../knowledge/qualite.md#shift-left-and-shift-right-when-to-test)

## Exercise 8. Checking data consistency with SQL

### In plain words

**The situation.** After the double payment bug, the team wants to know how many orders are affected in production. I write three SQL queries that look for inconsistencies in the database, and I say which precautions I take so I damage nothing.

**Words to know.**

- **SQL**: the language used to query a database.
- **Join**: (`JOIN`) linking the rows of two tables, here each payment to its order. A `LEFT JOIN` also keeps the orders that have no payment.
- **GROUP BY and HAVING**: `GROUP BY` makes one bundle of rows per order, `HAVING` keeps only the bundles that meet a condition, such as "more than one payment".
- **NULL**: the value "nothing", for example the sum of payments of an order that has none.
- **Foreign key**: a database rule that forbids storing a payment pointing to an order that does not exist.
- **Read-only account**: an access that can read the database but not change it.

!!! noob "As noob"
    Think of a bank reconciliation. I put the invoices on one side, the transfers received on the other, and I look for invoices paid twice, invoices marked "paid" with no transfer at all, and transfers that match no invoice. **I look for what does not match between two lists, including what is missing.**

**What the interviewer looks at.** That my queries do not hide the most serious cases (a "paid" order with no payment at all), and that I take precautions in production: read-only, limited period, no personal data in tickets.

### Statement

After the double payment bug (exercise 2), I am asked to check production data in read-only mode. Simplified schema:

``` { .sql .ex-illus title="Illustration" }
-- Example: the two useful tables, simplified columns
orders   (id, customer_id, total_cents, status, created_at)
payments (id, order_id, amount_cents, status, created_at)
```

Amounts are in cents. `orders.status` is `pending`, `paid` or `cancelled`; `payments.status` is `succeeded`, `failed` or `refunded`.

**What I am asked for**, in 30 minutes: three SQL queries (PostgreSQL), then the precautions I take before running them in production. The queries find:

1. orders with more than one successful payment;
2. paid orders whose total of successful payments does not match the order amount;
3. payments that point to an order that does not exist.

### Worked answer

#### 1. Orders with more than one successful payment

``` { .sql .ex-good title="Recommended · double_payments.sql" }
--8<-- "qa-engineer/08-sql-consistency/en/double_payments.sql"
```

`GROUP BY` makes one bundle of payments per order. `HAVING` then filters those bundles, and keeps the ones with more than one payment. I cannot put `COUNT(*) > 1` in the `WHERE`: the `WHERE` sorts rows one by one, before grouping, when the count does not exist yet.

#### 2. Total paid different from the order amount

The classic mistake is to filter the payment status in the `WHERE`: "paid" orders with no successful payment disappear from the result, although they are the most serious ones.

``` { .sql .ex-bad title="Avoid · amount_mismatch_avoid.sql" }
--8<-- "qa-engineer/08-sql-consistency/en/amount_mismatch_avoid.sql"
```

``` { .sql .ex-good title="Recommended · amount_mismatch.sql" }
--8<-- "qa-engineer/08-sql-consistency/en/amount_mismatch.sql"
```

- The `LEFT JOIN` keeps every "paid" order, even those with **no** successful payment. A plain <span class="term" data-term="sql-join">join</span> keeps only the orders that have a matching payment, so it would make those orders disappear, although it is a serious inconsistency.
- The condition `p.status = 'succeeded'` is in the `ON`, not in the `WHERE`. For an order with no payment, the `LEFT JOIN` fills the payment columns with `NULL`. A `WHERE p.status = 'succeeded'` would drop those rows, so it would cancel the effect of the `LEFT JOIN`. In the `ON`, the condition only chooses which payments to attach, and the order stays.
- `COALESCE` replaces a missing payment (`NULL`) with 0. The sum is then 0 instead of "nothing", and the comparison with the order amount works.

#### 3. Orphan payments

``` { .sql .ex-good title="Recommended · orphan_payments.sql" }
--8<-- "qa-engineer/08-sql-consistency/en/orphan_payments.sql"
```

If the database has a <span class="term" data-term="foreign-key">foreign key</span> from `payments.order_id` to `orders.id`, this query must return zero rows. If it returns some, the constraint is missing, and that is a defect to report.

#### 4. Precautions in production

- Use a <span class="term" data-term="read-only-account">read-only account</span>, or a replica, never the application's account.
- Limit the period (`created_at >= ...`) and add `LIMIT` on the first tries, so as not to load the database.
- Check the execution plan (`EXPLAIN`) if the tables are large.
- Do not copy personal data into a ticket: order IDs, not names or emails.

#### What a QA Engineer should add

- Turn these queries into an automatic check: a nightly job that alerts if query 1 returns a row.
- Propose the structural fix: a <span class="term" data-term="unique-constraint">unique constraint</span> on successful payments per order, which prevents the problem instead of detecting it.
- Give support the list of orders to refund.

#### Possible oral answer

> "For double payments, I would group successful payments by order with a `HAVING COUNT(*) > 1`. For inconsistent amounts, I would use a `LEFT JOIN` with the status filter in the `ON`, to keep paid orders with no payment at all, which are the most serious case. For orphans, a `LEFT JOIN` with `IS NULL`. I would run all this with a read-only account, on a limited period, then propose a unique constraint and a nightly automatic check."

<div class="exec-run" data-exercise="qa-engineer/08-sql-consistency"></div>

**Read next**: [SQL for QA](../../knowledge/sql.md#sql-for-qa), [HAVING: filtering after grouping](../../knowledge/sql.md#having-filtering-after-grouping), [Finding what is missing](../../knowledge/sql.md#finding-what-is-missing-left-join-is-null), [Joining tables](../../knowledge/sql.md#joining-tables), [Constraints: the database keeps the rules](../../knowledge/sql.md#constraints-the-database-keeps-the-rules)

## Exercise 9. Reviewing a test MR

### In plain words

**The situation.** A colleague proposes tests for a discount coupon function. I review their code before it enters the project. I must list the problems from most to least serious, propose a better version, and write two comments as I would post them.

**Words to know.**

- **MR**: (merge request) a request to add code to the project, that others review before accepting it.
- **Code review**: reading that request to find mistakes and suggest improvements.
- **Assertion**: the line that checks the result, such as `assert result == 9_000`. Too vague, it passes even when the code is wrong.
- **Secret**: a password or an access key. Once pushed to Git, it stays in the history, even if I remove it afterwards.
- **`pytest.raises`**: the pytest way to check that an error is really raised.
- **Mutation testing**: breaking the code on purpose (changing `10` into `20`) to check the tests notice it.

!!! noob "As noob"
    Think of checking the smoke detector a colleague has just installed. If it stays silent when I bring smoke near it, it gives a false sense of safety, which is worse than no detector. And if the alarm code is stuck on the front door, anyone can read it. **A test that cannot fail protects nothing.**

**What the interviewer looks at.** That I rank the problems by severity (the password first), that I show why each assertion checks almost nothing, and that my comments are useful and kind, with a concrete fix.

### Statement

A colleague proposes this MR that adds tests for the function `apply_coupon(cart_total_cents, coupon)`. The `shop.coupons` module also defines the `Coupon(code, percent_off, min_total_cents)` class, and `apply_coupon` raises `ValueError` for a negative total. The MR does not say what the rules of the `SUMMER` coupon are.

**What I am asked for**, in 20 minutes: the problems ranked from most to least serious, a fixed version of the tests in Python, and two review comments written as I would post them.

``` { .python .ex-bad title="Avoid" }
import time
import requests

from shop.coupons import apply_coupon

USER = "admin"
PASSWORD = "Admin123!"


# Avoid: hard-coded secret, network call, pause, vague assertions and a swallowed exception
def test_coupon():
    coupon = requests.get(
        "https://staging.shop.example.test/api/coupons/SUMMER",
        auth=(USER, PASSWORD),
    ).json()
    time.sleep(2)
    result = apply_coupon(10000, coupon)
    assert result
    result2 = apply_coupon(5000, coupon)
    assert result2 < 5000
    try:
        apply_coupon(-1, coupon)
    except Exception:
        pass
```

### Worked answer

#### 1. The problems, from most to least serious

| Problem | Why it is a problem | Fix |
|---|---|---|
| Hard-coded credentials (`admin`, `Admin123!`) | a <span class="term" data-term="secret">secret</span> in the Git repository, visible to everyone, and it stays in history | environment variables, and get this password changed |
| Real call to staging in a unit test | the test depends on the network and staging data, it will be slow and flaky | build the coupon in the test |
| `time.sleep(2)` | slows down for no reason, protects from nothing | remove it |
| `assert result` | passes for any non-null value, even a wrong one | check the exact expected value |
| `assert result2 < 5000` | passes even if the discount is wrong (4,999 or 1) | exact value |
| `try / except / pass` | the test passes whether the exception is raised or not | `pytest.raises` |
| A single test for everything | a failure does not say which rule broke | one test per behaviour, parametrized |
| Name `test_coupon` | does not say what is checked | name the behaviour |

#### 2. The proposed version

``` { .python .ex-good title="Recommended · test_coupons.py" }
--8<-- "qa-engineer/09-coupon-review/en/test_coupons.py"
```

The rules (10%, minimum of 20 euros) are assumed: the review must ask the colleague to confirm them, since the original tests do not state them.

#### 3. The tone of the review

An effective review comment explains the risk and proposes a concrete fix. For example, on the password line:

> "This password will stay in Git history even if it is removed later. Could it go through an environment variable? And since it was pushed, it should also be changed on staging."

And on `assert result`:

> "This test would also pass if the discount were 90% instead of 10%. I suggest checking the exact value, `9_000`, so the test fails the day the calculation changes."

#### What a QA Engineer should add

- Check that the new tests fail when the code is broken: change `10` to `20` in the calculation and rerun, which is the idea behind <span class="term" data-term="mutation-testing">mutation testing</span>.
- Sort the comments: blocking (secret, assertions that check nothing), suggestions (naming).
- Propose an automatic rule (secret detection in a <span class="term" data-term="pre-commit-hook">pre-commit hook</span> or in CI) so the next password is blocked before review.

#### Possible oral answer

> "The most serious issue is the hard-coded password: it must be removed, moved to an environment variable and changed, because it stays in history. Next, the assertions check almost nothing: `assert result` and `< 5000` would pass with a wrong calculation, and the `try / except / pass` makes the last case always green. I would propose unit tests without network calls, with a coupon built in the test, exact values, the boundary values of the threshold and `pytest.raises`. Finally I would check that the tests fail when I break the calculation."

<div class="exec-run" data-exercise="qa-engineer/09-coupon-review"></div>

**Read next**: [Code review](../../knowledge/qualite.md#code-review), [Prove each comment](../../knowledge/qualite.md#proving-every-comment), [Secrets](../../knowledge/securite.md#secrets), [Mutation testing](../../knowledge/qualite.md#mutation-testing-testing-the-tests), [DAMP over DRY in tests](../../knowledge/conception-tests.md#damp-over-dry-in-tests), [Preparing my MR and receiving a review](../../knowledge/qualite.md#preparing-my-mr-and-receiving-a-review)

## Exercise 10. Go/no-go decision

### In plain words

**The situation.** The new version must go to production in three hours. There is still a red test, two bugs, a feature not fully tested, and a rollback never tried. I must recommend in writing whether to ship, and say on which conditions we could ship.

**Words to know.**

- **Go / no-go**: the decision to ship (go) or to wait (no-go).
- **Rollback**: putting the old version back if the new one causes problems.
- **Database migration**: a change to the structure of the database, shipped with the version. Here it deletes a column.
- **Expand / contract**: doing a migration in two steps: first the new version stops using the column, then a later version deletes it.
- **Feature flag**: a switch that lets me ship a feature turned off, then turn it on later without a new release.

!!! noob "As noob"
    Think of a pilot before take-off. A broken reading light in the cabin does not stop the flight: the pilot logs it for repair. But if told there will be no way to land again if something goes wrong, the pilot stays on the ground until it is fixed. **I block what removes the safety net, and accept in writing what has a workaround.**

**What the interviewer looks at.** That I sort the facts by severity, that I spot the real blocker (the rollback), that I propose conditions to be able to ship, and that I leave the decision to the PO and the tech lead, in writing.

### Statement

It is 3 pm, the release of version 5.0 is planned for 6 pm. The situation:

- critical E2E suite: 47 tests out of 48 pass; the failure is on "download a PDF invoice", flaky for two weeks;
- two open bugs: a major one (sort by price is reversed in search, workaround: sort by relevance) and a minor one (typo in an email);
- the new "pay in three instalments" feature was tested on the sandbox, but not the failures of the second or third charge;
- rollback has not been tested since this version's database migration, which drops the `orders.legacy_ref` column.

**What I am asked for**, in 20 minutes: a go or no-go recommendation, written as the opinion I send to the PO, with the conditions that would allow a go.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Does the old version still read the dropped column?" (Yes, 4.x reads `orders.legacy_ref` every time an order is displayed.)
- "Is pay in three instalments behind a flag?" (Yes, the `split-payment` flag, which can ship turned off.)
- "When can the failures of the second and third charge be tested?" (Thursday at the earliest.)
- "Do we have the trace of the last failure of the PDF invoice E2E?" (Yes, but nobody has looked at it yet.)
- "Who decides, and when?" (The PO and the tech lead, at 4 pm; they expect my written opinion before that. The sort bug has a fix planned in 5.0.1.)

### Worked answer

#### 1. Sorting the facts

| Item | Severity | What to find out |
|---|---|---|
| Red PDF invoice E2E | to qualify | flaky or real bug? Look at the trace of the last failure |
| Sort by price reversed | major, workaround exists | how many customers sort by price? |
| Typo in an email | minor | blocks nothing |
| Pay in three instalments, failures untested | high risk | money; what happens if the 2nd charge fails? |
| Untested <span class="term" data-term="rollback">rollback</span>, dropped column | **blocking** | if the version causes trouble, we cannot roll back without losing data |

#### 2. The blocking point

The migration drops a column. Here is what happens if version 5.0 causes problems in production:

1. I must go back to the old version, 4.x.
2. Version 4.x reads the column `orders.legacy_ref` every time an order is displayed.
3. That column no longer exists, since the 5.0 migration deleted it.
4. So the rollback breaks the application, or loses data.

It is the only point that makes the release dangerous whatever happens, because it removes the safety net.

Options to lift it:

- split the migration in two steps (<span class="term" data-term="expand-contract">expand / contract</span>): 5.0 no longer uses the column, but does not drop it; the drop ships in a later version;
- or test the rollback in pre-production before 6 pm, with a verified backup.

#### 3. The recommendation

The written opinion, with made-up bug numbers:

``` { .markdown .ex-illus title="Illustration" }
QA opinion, version 5.0, 3:30 pm

Recommendation: NO-GO at 6 pm, GO possible tomorrow if two conditions
are met.

Blocking
- Rollback impossible: the migration drops the column
  orders.legacy_ref, which 4.x still reads. Proposal: remove the
  column drop from 5.0 (two-step migration).

To handle before the GO
- Pay in three instalments: ship behind the `split-payment` flag,
  turned off, until the failures of the 2nd and 3rd charge are
  tested (planned Thursday).

Accepted, to write in the release notes and tell support
- BUG-412 sort by price reversed (major, workaround: sort by
  relevance), fix in 5.0.1.
- BUG-415 typo in the email (minor).

To qualify tonight
- PDF invoice E2E: trace of the last failure under analysis. If
  it is a real bug, it becomes blocking.

Decision: PO and tech lead, at 4 pm.
```

The `split-payment` flag is only turned on once its exit criteria are ticked (percentages and durations given as examples):

``` { .markdown .ex-illus title="Illustration" }
- [ ] 2nd charge fails: the customer gets an email, the order
      moves to "to settle" and the customer can no longer pay in
      three instalments until it is settled.
- [ ] 3rd charge fails: same behaviour, tested separately.
- [ ] Flag turned off in pre-production: one-off payment stays
      available and payments in progress are not lost.
- [ ] Turned on for 5% of customers, charge failure rate
      watched for 48 hours before widening.
```

#### What a QA Engineer should add

- Clearly separate facts, risks and recommendation.
- Propose a way out (<span class="term" data-term="feature-flag">flag</span>, two-step migration) rather than a plain refusal.
- Remind that the decision belongs to the PO and the tech lead, and that it must be written down.
- Afterwards, add "rollback tested" to the exit criteria of every version with a migration.

#### Possible oral answer

> "I would sort the facts first. The real problem is neither the sort bug nor the red E2E, it is rollback: the migration drops a column, so if 5.0 breaks, we cannot go back to 4.x. I would recommend a no-go at 6 pm, and a go as soon as the column drop is out of this version. I would ship pay in three instalments behind a flag turned off until its failures are tested, accept the sort bug with its workaround, and qualify the red E2E tonight. The decision belongs to the PO, but I would make sure it is taken knowingly and written down."

**Read next**: [Exit criteria and the go/no-go decision](../../knowledge/conception-tests.md#exit-criteria-and-the-gono-go-decision), [Migrating a schema without downtime](../../knowledge/sql.md#zero-downtime-schema-migrations), [Progressive deployment](../../knowledge/livraison.md#progressive-deployment), [Feature flags: Unleash](../../knowledge/outils.md#feature-flags-unleash)

## Preparation grid for a live exercise

Before wrapping up an answer, I check that I covered:

- [ ] **Questions**: did I clarify the rule, the users and the context before testing?
- [ ] **Risks**: did I start with what would cost the most if it broke?
- [ ] **Techniques**: did I name and apply a technique (partitions, boundary values, decision table, states, <span class="term" data-term="pairwise-testing">pairs</span>)?
- [ ] **Level**: did I put each test at the lowest level that covers it?
- [ ] **Negative**: did I test errors, authorization and invalid inputs, not just the happy path?
- [ ] **Stability**: are my tests independent, with no fixed wait, with their own data?
- [ ] **Communication**: did I say what I do not test, and how I report the result?
- [ ] **After release**: did I think about monitoring and rollback?

### If I get stuck during the interview

I can say out loud:

> "I will start with the questions I would ask the PO, then list the risks, and pick a test design technique for each. I start with the happy path, then the errors."

That is better than a rushed answer. For a QA Engineer, the visible method (questions, risks, named techniques, priorities) counts as much as the final list of test cases.

### Revision priority if I am short on time

1. Design techniques: partitions, boundary values, decision tables, state transitions (exercise 1).
2. Bug report and severity (exercise 2).
3. Flaky tests and waits in Playwright (exercise 3).
4. API tests with pytest, fixtures and parametrization (exercise 4).
5. Risk-based test strategy (exercise 7).
6. Go/no-go and rollback (exercise 10).
7. Test review (exercise 9).
8. Automation choices (exercise 6).
9. Consistency SQL and k6 load test (exercises 8 and 5).

The goal is not to recite these answers word for word. I use them as structures, then link them to my real experience: the bugs I found, the suites I stabilized, the release decisions I took part in.

## Measuring success

I know my practice works when I solve a new exercise out loud, on time, naming my techniques. Before starting, I write down a baseline: I do three exercises of this page without looking at the answer, timed, and count the points of the preparation grid I covered. I take the same measure a week later on three other exercises. The guard metric is correctness: going faster does not count if I forget the negative cases or rollback.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| doing the exercises timed without the answer | share of exercises finished in the announced time (30 minutes for exercise 7) | 7 out of 10 [Take with caution: example value, to adjust to my starting level] | n/a: no external contract |
| following the preparation grid | number of grid points covered per exercise | 7 out of 8 [Take with caution: example value] | n/a: no external contract |
| asking questions before answering | share of exercises where I ask at least two questions before the first test case | 100% of exercises | n/a: no external contract |
| writing code that runs | share of code snippets written from memory that pass on the first local run | 8 out of 10 [Take with caution: example value] | n/a: no external contract |
| linking to a lived story | share of exercises ended with a real example or one presented as hypothetical | 100% of exercises | n/a: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Rushing to the cases**: I list values as soon as I read the statement. | I test a misunderstood rule, like an end date I believe excluded. | I first ask two or three questions ([Exercise 1](#exercise-1-designing-the-tests-of-a-booking-period-field)). |
| **Forgetting the negative**: I only test the happy path. | The interviewer concludes I do not think like a QA. | I cover errors, authorization and invalid inputs ([Exercise 4](#exercise-4-writing-api-tests-with-pytest)). |
| **Fixing with a pause**: I lengthen `waitForTimeout` to make a flaky test pass. | The test stays flaky, gets slower, and can hide a real bug. | I use retrying assertions and test-owned data ([Exercise 3](#exercise-3-fixing-a-flaky-playwright-test)). |
| **Stopping at the button**: I conclude that disabling the button solves the double payment. | A second direct API call still charges twice. | I isolate the server side with two identical requests ([Exercise 2](#exercise-2-writing-a-bug-report-from-a-complaint)). |
| **Filtering in the WHERE**: I put the payment status in the `WHERE` of a `LEFT JOIN`. | Paid orders with no payment, the most serious ones, disappear. | I put the filter in the `ON` ([Exercise 8](#exercise-8-checking-data-consistency-with-sql)). |
| **Saying no without a way out**: I recommend a no-go without proposing a path. | The team sees me as a brake, and the decision is made without me. | I propose a flag or a two-step migration ([Exercise 10](#exercise-10-gono-go-decision)). |
| **Measuring the average**: I judge a load test on the mean time. | Slow users are invisible in the result. | I set thresholds on the p95 and the error rate ([Exercise 5](#exercise-5-writing-a-load-test-with-k6)). |
