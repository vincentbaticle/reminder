# Determinism and AI

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: QA, developer, game developer, technical writer, product manager of an AI-based product, medical device software engineer, architect
    - **Uses**: I want AI to help me write tests without my tests becoming flaky; I want the documentation assistant to give the same answer to the same question; I put a character driven by a language model into a networked game without desyncing the players; I must explain to an auditor why a medical device's AI gave this result; I prepare an interview question on AI and quality

!!! abstract "Scales"
    The colored badges under the headings say at which scale a notion applies:

    - <span class="pill pill-scope pill-scope-code">Code</span> the classes, functions and modules of one program;
    - <span class="pill pill-scope pill-scope-app">Application</span> one service or application and its internal split;
    - <span class="pill pill-scope pill-scope-system">System</span> several services talking to each other over the network;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> servers, network, zones and clusters, physical or virtual;
    - <span class="pill pill-scope pill-scope-enterprise">Enterprise</span> the whole information system and its organization.

    Details and ambiguous words: [map of scales](architecture.md#map-of-scales).

An AI model does not answer the same way twice, while most uses need stable results: a test must be red or green for a reason, documentation must tell everyone the same thing, an online game must be the same for every player, a medical result must be explainable and redoable. This page starts from that tension. It first explains where the variation comes from and the strategy that works everywhere (**AI at design time, determinism at run time**), then applies it domain by domain: writing and recording tests, providing information and documentation, video games, medicine, and other domains (finance, legal, support, document extraction, code review).

The core without AI (seed, clock, order, network isolation) is in [Determinism](determinisme.md). Temperature and an agent's mechanisms (hooks, permissions, structured output) are in [Determinism: where to put it](ia-capacites.md#determinism-where-to-put-it).

In the examples, `ada` and `grace` are fictitious users, and the numbers are examples.

:material-swap-horizontal: The tools mentioned on this page: which ones replace each other, which ones combine? See [Complementary or competing](outils.md#complementary-or-competing).
{ .doc-ref }

## Terminology

### Determinism, reproducibility, model version

- **<span class="term" data-term="determinism">Deterministic</span>**: with the same inputs, the system always gives the same output. A language model is not, even with the same inputs.
- **Reproducible**: I can redo a specific run and get the same result, because I kept everything that varied. With a model, the safest way is often to **keep the answer itself**, rather than hope to regenerate it.
- **<span class="term" data-term="llm-temperature">Temperature</span>**: the setting that says how boldly the model picks less likely words. At 0, it takes the most likely one, with no guarantee of getting the same answer twice.
- **<span class="term" data-term="model-version-pinning">Pinned model version</span>**: I call a precise, dated model version, not an alias that follows the latest one. Otherwise the provider changes the model under my feet and my results move with no change on my side.
- **<span class="term" data-term="desync">Desync</span>** and **<span class="term" data-term="state-hash">state hash</span>**: in a networked game, two machines that should compute the same game diverge; a fingerprint of the state computed every turn shows at which turn.

``` { .text .ex-illus title="Illustration" }
same question to the documentation assistant, 5 times

"What is the refund period?"
1  14 days after the return is received
2  14 days after the return is received
3  within 14 days
4  14 days after the return is received, 30 days for premium customers   <- invented
5  14 days after the return is received
```

:material-book-open-variant: Reference docs: [Thinking Machines, Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) (September 2025)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)**: the indicator I actually measure, as a share of good events. Example: the share of reference questions for which the assistant gives the expected answer, over 100 runs.

**SLO (Service Level Objective)**: an internal numeric target on an <span class="term" data-term="sli">SLI</span>, for example "at least 95% correct answers on the reference set, measured every night".

**SLA (Service Level Agreement)**: the promise written in a customer's contract, with a penalty. Few providers sign an <span class="term" data-term="sla">SLA</span> on the correctness of a model's answers; contracts cover availability and latency instead. The internal correctness <span class="term" data-term="slo">SLO</span> remains the main tool.

:material-book-open-variant: Reference docs: [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Why an AI model is not deterministic

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a>

### The sources of variation

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Before choosing a remedy, I name the source. The model is only one of the causes; everything that goes into the context can change too.

| Source | What changes | Example | What I do |
|---|---|---|---|
| **sampling** | the model draws each word among the most likely ones | two wordings of the same summary | low temperature, and above all not requiring an identical text |
| **server-side computation** | the batching of requests changes the rounding, so sometimes the chosen word | a different answer at temperature 0 | keep the answer rather than regenerate it |
| **model version** | the provider updates the model behind an alias | the skill that worked triggers less well since Tuesday | pinned dated version, evals before changing |
| **context** | the documents found, the order of tool results, the conversation history | the assistant cites another article since the index update | versioned index, stable sort, context built by code |
| **instruction** | a sentence of the prompt or the skill changed | "be concise" added, the answer forgets a case | prompt versioned like code, evals on every change |
| **external tools** | a web search, an API that answers something else | today's date, a price | tool result recorded with the answer |

### What the settings really promise

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

- **Temperature 0**: more repeatable answers, not identical ones, and not more correct (details in [Determinism: where to put it](ia-capacites.md#determinism-where-to-put-it)).
- **`seed` parameter**: some APIs offer one. OpenAI describes it as "best effort", and returns a fingerprint of the server configuration (`system_fingerprint`) that changes when the server changes: the same seed guarantees nothing if the fingerprint changed. [To check: whether this parameter exists and how it behaves varies from one provider to another.]
- **Dated version**: it protects from silent updates, not from variation between two calls.

Conclusion: no setting makes a model deterministic. Determinism is built **around** the model.

!!! noob "As noob"
    Asking a model the same thing twice is like asking a passer-by for directions twice: they will say almost the same thing, in other words, and sometimes get the street wrong. If I want everyone to follow the same route, I do not ask the passer-by every time: I draw the map once, check it, then photocopy it. The takeaway: **I freeze what the AI produces, I do not count on it to reproduce.**

:material-book-open-variant: Reference docs: [OpenAI Cookbook, How to make your completions outputs consistent with the seed parameter](https://cookbook.openai.com/examples/reproducible_outputs_with_the_seed_parameter) (2023)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the team knows the model does not always answer the same way and does not compare its outputs with an exact text |
    | N2 | the model version is pinned, prompts are versioned in the repository, the context is built by code |
    | N3 | a model or prompt change only goes through after an automatic eval against the current version |
    | N4 | the team tracks answer variation on a reference set and knows which source of the table dominates |

    **I measure**: the share of identical or equivalent answers over 10 runs of a set of reference questions, read in the eval history.

## The strategy: AI at design time, determinism at run time

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

One idea settles most cases: **AI works while I design, and what it produces is reviewed then frozen; at run time, deterministic code or data runs.** When that is not possible (the AI must answer live), I surround it with deterministic code, keep its answers, and measure as a rate.

```mermaid
flowchart LR
  subgraph design["Design: the AI proposes"]
    G["generates a test, a doc,<br/>a dialogue, a rule"] --> R["human review"]
    R --> F["frozen in the repository<br/>versioned"]
  end
  subgraph run["Run time: nothing varies"]
    F --> E["the test, the doc, the game<br/>run with no model"]
  end
  subgraph live["If the AI must answer live"]
    M["model"] --> V["deterministic shell<br/>schema, rules, thresholds"]
    V --> L["answer kept<br/>with version and context"]
    L --> T["measured as a rate<br/>evals"]
  end
```

### Generate once, review, freeze

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

The simplest and most solid case: the AI writes an artifact (code, test, documentation page, dataset, dialogue text), a human reviews it in an MR, and the artifact is committed. From there, it is deterministic like any file: it only moves if someone changes it in review.

**When.** Everything that can be produced in advance. **Why.** I keep the AI's speed without its variation; the review catches its errors once and for all. **Risks.** A quick review of a large generated volume lets plausible errors through: I generate in small pieces and test what can be tested.

### A deterministic shell around the model

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

When the model must answer live, its text never goes straight to the user or to another system. Code checks the shape (a <span class="term" data-term="structured-output">structured output</span> with a schema), applies the business rules that are not up for debate, and sends to a human what does not pass.

``` { .python .ex-bad title="Avoid" }
# Avoid: the model's free text alone decides the ticket priority
answer = llm.complete(f"What priority for this ticket? {ticket.text}")
ticket.priority = answer.strip().lower()
```

``` { .python .ex-good title="Recommended" }
# Good: schema enforced, business rules applied by code, doubt sent to a human
class Triage(BaseModel):
    priority: Literal["low", "normal", "urgent"]
    confidence: float

def triage(ticket) -> str:
    result = Triage.model_validate_json(llm.complete_json(TRIAGE_PROMPT, ticket.text))
    if ticket.customer_tier == "enterprise" and "outage" in ticket.text.lower():
        return "urgent"
    if result.confidence < 0.7:
        return send_to_human_queue(ticket)
    return result.priority
```

The first version sooner or later files a ticket as "Urgent!" or "medium", which the rest of the system does not know. The second can only produce three values, applies the "enterprise and outage" customer rule every time, and does not decide alone when the model is unsure.

**Risks.** The confidence a model returns is not a calibrated probability: I set the threshold from an eval, not by guesswork.

### Record and replay the answers

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

To test the code around the model, and to be able to explain an answer afterwards, I keep every answer with what produced it. In tests, I replay these answers like an HTTP <span class="term" data-term="http-cassette">cassette</span>: the code is tested deterministically, without calling the model.

``` { .python .ex-good title="Recommended" }
# Good: each call is stored under a key that depends on everything that produced it, and replayed in tests
def call_model(model: str, prompt: str, params: dict, mode: str = "live") -> str:
    key = hashlib.sha256(json.dumps([model, prompt, params], sort_keys=True).encode()).hexdigest()
    path = Path("recordings") / f"{key}.json"
    if mode == "replay":
        return json.loads(path.read_text())["output"]
    output = client.complete(model=model, prompt=prompt, **params)
    path.write_text(json.dumps({"model": model, "params": params, "output": output}))
    return output
```

**Risks.** A recorded answer ages: a new model answers differently, the test stays green. I re-record on every model change, in review, and evals cover the real behavior.

### Measure as a rate when freezing is impossible

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

What remains variable (the model's choice, the wording) cannot be tested in one run. I measure a rate on a fixed set of cases, replayed several times: that is an <span class="term" data-term="llm-eval">eval</span>. pass@k (at least one of k trials succeeds) fits when a human picks among proposals; <span class="term" data-term="pass-at-k">pass^k</span> (all k trials succeed) when the system acts alone. The full method is in [Testing an agent-based system](ia-capacites.md#testing-an-agent-based-system) and, for a skill, in [Testing a skill](ia-capacites.md#testing-a-skill).

### Keep a human where errors are expensive

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

When an error is expensive (diagnosis, credit decision, legal answer), the model proposes and a human decides: this is <span class="term" data-term="human-in-the-loop">human in the loop</span>. Determinism then moves to the process: who validated, which proposal, with which model version.

**Risks.** A human who validates a hundred proposals an hour ends up accepting everything (automation bias): I measure the share of proposals they correct, and worry when it drops to zero.

| I want... | I use... |
|---|---|
| an artifact that no longer moves, such as a test, a doc page or a dataset | generate once, review in an MR, commit |
| the model's answer never to send an unknown value to the rest of the system | structured output, business rules in code, human queue for doubt |
| to test my code around the model without calling it | recorded answers replayed |
| to know whether a prompt or model change improves things | eval on a fixed set, several runs |
| a model error never to become a serious decision | human in the loop, traceable validation |

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | what the AI produces is reviewed before being used |
    | N2 | generated artifacts are committed and reviewed in MRs; live calls go through a schema and rules in code |
    | N3 | answers are recorded with model, prompt and context, replayed in tests, and an eval blocks changes that degrade the rate |
    | N4 | for each use, the team chooses between freezing, wrapping and measuring, based on the cost of an error and the measured rates |

    **I measure**: the share of AI uses whose result is frozen or wrapped by code, and the eval success rate per use.

## Writing and recording tests with AI

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

A test is a judge: it must say the same thing on every run. AI is useful for writing tests, not for deciding at run time whether the test passes.

### From a recorded scenario to a frozen test

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

*Playwright: competes with Cypress, Selenium; complements Checkly*
{ .tool-rel }

The PO records a journey with Playwright Codegen: they click, the tool writes the raw script. The AI turns this draft into a readable test that follows the repository's conventions (page objects, role-based selectors, data created by the test, assertions on the expected result). The test is reviewed in an MR and committed: it then runs with no model at all.

``` { .typescript .ex-ref title="Reference · raw Playwright Codegen output" }
await page.goto('https://shop.example/');
await page.locator('#root > div > div:nth-child(3) > button').click();
await page.getByPlaceholder('Promo code').fill('XMAS10');
await page.getByRole('button', { name: 'Apply' }).click();
```

``` { .typescript .ex-good title="Recommended" }
// Good: the test rewritten by the AI then reviewed, stable selectors, result checked, no model at run time
test('a valid promo code reduces the total by 10%', async ({ page, cart }) => {
  await cart.withItem({ sku: 'A1', price: 50 });
  await page.goto('/cart');
  await page.getByPlaceholder('Promo code').fill('XMAS10');
  await page.getByRole('button', { name: 'Apply' }).click();
  await expect(page.getByTestId('cart-total')).toHaveText('€45.00');
});
```

Playwright also offers test agents (a planner, a generator and a healer, introduced with version 1.56, 2025) that explore the application and write test files. Their output follows the same rule: reviewed, committed, then run without AI.

**When.** To turn a business scenario or a recording into a lasting test. **Why.** Writing goes faster, and the test remains a deterministic file everyone can read. **Risks.** The AI invents an assertion that passes but checks nothing useful ("the page is displayed"): the review first checks that the expected result comes from the scenario, not from the current behavior. Recording details are in [Recorded scenario](conception-tests.md#recorded-scenario-playwright-codegen).

:material-book-open-variant: Reference docs: [Playwright, Test generator](https://playwright.dev/docs/codegen) (accessed November 2026); [Playwright, Test Agents](https://playwright.dev/docs/test-agents) (accessed November 2026)
{ .doc-ref }

### Fixing a test: propose, do not improvise at run time

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A button changes its label and twenty tests break. Some tools offer a <span class="term" data-term="self-healing-test">self-healing test</span>: at run time, an AI looks for "the right button" when the selector fails. The test then becomes non-deterministic, and worse, it can pass on the wrong element: a "Cancel" button found instead of "Pay" turns the test green while payment is broken.

``` { .typescript .ex-bad title="Avoid" }
// Avoid: the model picks the element during the test, the result changes from one run to the next
const selector = await ai.findSelector(page, 'the button to pay');
await page.locator(selector).click();
```

The right place for AI is **outside** the run: when the test breaks, an agent analyzes the trace and proposes a selector fix as an MR. A human reviews it; the test stays fixed.

``` { .text .ex-good title="Recommended" }
CI red : checkout.spec.ts, getByRole('button', { name: 'Pay' }) not found
agent  : the button has been called "Pay now" since commit 4f2a1c
MR #812: selectors/checkout.ts
         - payButton: { role: 'button', name: 'Pay' }
         + payButton: { role: 'button', name: 'Pay now' }
review : ada checks the label change is intended, then merges
```

**Risks.** Even proposed as an MR, a fix can hide a real bug (the button disappeared because payment is broken): the agent says why the element changed, and the MR shows the commit that changed it.

### Generated test data and cases: once, with a seed

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

AI is very good at inventing realistic data (customers, addresses, comments) and ideas for edge cases. But called on every run, it gives different data every time: a failure can no longer be replayed.

``` { .python .ex-bad title="Avoid" }
# Avoid: new data invented by the model on every run of the suite
@pytest.fixture
def customers():
    return json.loads(llm.complete("Generate 20 realistic French customers as JSON"))
```

``` { .python .ex-good title="Recommended" }
# Good: generated once by a script, reviewed, committed with the model used; the suite reads the file
@pytest.fixture
def customers():
    return json.loads(Path("tests/fixtures/customers.json").read_text())
```

The `customers.json` file carries the model and the generation date in its header; the script that produced it is in the repository. For cases in volume, I combine both: the AI proposes the categories of cases (names with an apostrophe, addresses without a postcode), a seeded generator produces them in number.

**Risks.** Invented data can look like real people, or contain real data learned by the model: I check that no real personal data is in it before committing.

### Testing skills and agents

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

When the AI itself must be tested (a skill, an agent), the rule is the same: everything that can be deterministic (files, scripts, code that reads the answer) is tested on every MR, and the rest is measured as a rate. The four-level method is in [Testing a skill](ia-capacites.md#testing-a-skill).

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | AI helps write tests, reviewed before merging |
    | N2 | no test calls a model at run time; generated data is committed with its origin |
    | N3 | a red test triggers a proposed fix as an MR, never a silent repair at run time |
    | N4 | the team tracks the share of AI-written tests that caught a real defect, and the share of proposed fixes rejected in review |

    **I measure**: the number of model calls during test execution (zero expected, read by a lint rule or the CI network logs) and the share of proposed fixes accepted in review.

## Providing information and documentation

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#map-of-scales">Scale · Enterprise</a>

Information is only worth something if everyone gets the same: two customers asking support the same question must get the same answer, two developers reading the docs the same rule.

### Generated documentation: generate, review, version

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

AI quickly drafts a guide, a reference page or release notes. The page is then treated like code (<span class="term" data-term="docs-as-code">docs as code</span>): reviewed in an MR, versioned, published. What readers read only changes through an MR.

I separate two kinds of content:

| Content | How to produce it | Why |
|---|---|---|
| exact reference (API parameters, error codes, CLI options) | generated by a deterministic tool from the source (OpenAPI, code) | must be right to the character, and regenerate identically |
| explanation (guide, tutorial, why) | written with AI, reviewed by a human, committed | needs writing choices a human validates |

``` { .text .ex-bad title="Avoid" }
docs/api/errors.md   written by AI from "list our error codes"
  -> invents a 4029 code that does not exist, forgets the 4091 added last week
```

``` { .text .ex-good title="Recommended" }
docs/api/errors.md   generated by scripts/gen_errors.py from openapi.yaml, on every build
docs/guides/retry.md written with AI, reviewed in an MR by grace, explains when to retry which code
```

**Risks.** A generated page never reviewed afterwards ages like any other: the last review date is shown, and a test checks that every code mentioned in the guides exists in `openapi.yaml`.

:material-book-open-variant: Reference docs: [Write the Docs, Docs as Code](https://www.writethedocs.org/guide/docs-as-code/) (accessed November 2026)
{ .doc-ref }

### Answering questions: same question, same answer

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

The documentation assistant answers live, from the pages found by a search (<span class="term" data-term="rag">RAG</span>). Two customers ask the same question and get two different refund periods, one of them invented. To reduce that variation:

- **a deterministic search**: versioned index, and a stable tie-break when two pages have the same score (otherwise the order changes and the model relies on another page);
- **canonical answers** for frequent and sensitive questions (prices, deadlines, legal terms): the answer is written and validated once, and the assistant returns it as is;
- **citations**: every answer cites the pages used, and code checks that the cited page exists and contains the figure given;
- **an explicit refusal** when no page answers, rather than an invented answer.

``` { .python .ex-bad title="Avoid" }
# Avoid: unstable page order, no reference answer, figure never checked
docs = index.search(question, k=4)
return llm.complete(f"Answer with these documents: {docs}\nQuestion: {question}")
```

``` { .python .ex-good title="Recommended" }
# Good: canonical answer first, stably sorted search, figures checked in the cited sources
def answer(question: str) -> Answer:
    if (canonical := CANONICAL.match(question)) is not None:
        return canonical
    hits = sorted(index_v42.search(question, k=4), key=lambda h: (-h.score, h.doc_id))
    draft = Answer.model_validate_json(llm.complete_json(ANSWER_PROMPT, question, hits))
    if not draft.citations or not all_numbers_found(draft, hits):
        return Answer.refuse("I could not find this information in the documentation.")
    return draft
```

**When.** Documentation, support or internal assistant. **Why.** Questions that commit the company have a single answer, and the others rest on verifiable sources. **Risks.** Too many canonical answers turn the assistant into a rigid FAQ: I keep them for topics where variation is costly (money, law, safety), and measure the refusal rate to see the documentation's gaps.

:material-book-open-variant: Reference docs: [Anthropic, Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (September 2024)
{ .doc-ref }

### Tracing every answer

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A customer complains: "your assistant told me 30 days". Without a trace, I can neither check nor understand. For every answer, I keep in an <span class="term" data-term="audit-log">audit log</span> everything needed to explain it:

``` { .json .ex-illus title="Illustration" }
{"at": "2026-11-27T10:14:03Z", "question": "What is the refund period?",
 "model": "model-2026-09-15", "prompt_version": "answer-v7", "index_version": "v42",
 "retrieved": ["refunds.md#period", "premium.md#benefits"],
 "answer": "14 days after the return is received.", "citations": ["refunds.md#period"],
 "canonical": false}
```

**Risks.** The log holds customers' questions, so sometimes personal data: fixed retention period, restricted access, pseudonymization where possible.

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | pages written with AI are reviewed before publication |
    | N2 | the exact reference is generated from the source; the assistant cites its sources and has canonical answers for sensitive topics |
    | N3 | every answer is traced with model, prompt and index version; a nightly eval checks the answers to the reference questions |
    | N4 | the team tracks the rate of disputed answers and the refusal rate, and completes the documentation where the assistant refuses or is wrong |

    **I measure**: the share of reference questions that get the expected answer over 10 runs, and the number of disputed answers per month.

## Video games and AI

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a>

Video games are the domain that pushed determinism the furthest: sending very little data over the network, replaying any game, generating whole worlds from one number. AI arrives there in two ways (content generated by a model, and agents that play to test), and must respect that determinism instead of breaking it. The following subsections first describe what a game requires, then the place of AI.

### What determinism gives a game

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

| Need | What determinism allows | Known example |
|---|---|---|
| playing online with hundreds of units | send only the players' commands, each machine recomputes the same game | real-time strategy games (Age of Empires, according to the Bettner and Terrano article, 2001) |
| replaying a game | a replay is just a seed and a list of inputs, a few kilobytes for an hour of play | strategy and fighting game replays |
| fighting online with no felt latency | predict the opponent's input, then go back and recompute if the prediction was wrong | fighting games with rollback (GGPO) |
| generating a world | the same seed gives the same map to every player, without storing it | sandbox-style generated worlds, a "seed" shared between players |
| reproducing a reported bug | the player sends their replay, the team sees exactly what they saw | studios' internal QA tools (to check, depends on the studio) |

### The simulation

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a>

The simulation is the only part of the game that must be deterministic. Rendering, sound and visual effects can vary from one machine to another without breaking anything, as long as they never change the game state.

#### Fixed timestep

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

#### Floats, platforms and fixed point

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

### The network

<a class="pill pill-scope pill-scope-system" href="../architecture/#map-of-scales">Scale · System</a>

#### Lockstep and rollback: game networking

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

### Generated worlds and replays

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a>

#### Seeded procedural generation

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

#### Record the inputs, replay the game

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

### Testing a deterministic game

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

#### Reference replays, properties and bots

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

### AI in a deterministic game

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

**Content generated by a model.** A character answers the player with a dialogue written by a language model. If every machine calls the model, each gets another line, and if the line changes the game (the merchant lowers his price), the game desyncs. Two clean ways to do it:

- **offline**: dialogues, quests or descriptions are generated during development, reviewed, and shipped as game data; a seed picks which one to show;
- **live, by a single authority**: only the server (or the host) calls the model, and sends the result to the others as a **command**, just like a player's input. The replay records the command, not the call.

``` { .python .ex-bad title="Avoid" }
# Avoid: every machine calls the model during the simulation, the game diverges
def on_talk_to_merchant(world, player):
    reply = llm.complete(f"The merchant negotiates with {player.name}")
    world.merchant.price = parse_price(reply)
```

``` { .python .ex-good title="Recommended" }
# Good: the host calls the model outside the simulation and broadcasts the result as a recorded command
def host_on_talk_to_merchant(session, player):
    reply = Offer.model_validate_json(llm.complete_json(MERCHANT_PROMPT, player.name))
    session.broadcast({"type": "merchant_offer", "price": reply.price, "line": reply.line})

def apply(world, command):
    if command["type"] == "merchant_offer":
        world.merchant.price = command["price"]
```

**Agents that play to test.** An AI agent (reinforcement learning or a language model) explores the game for hours to find blockers, crashes or balance flaws. It is only useful if every finding replays: the agent records the version, the seed and the inputs of its game, exactly like a player, and the bug becomes a reference replay. An agent whose games do not replay produces reports nobody can reproduce.

**Risks.** Content generated live can be inappropriate or break the balance: filters and rules in code (minimum and maximum price, banned words) between the model and the broadcast command.

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the simulation runs on a fixed timestep, separate from rendering, and a replay can be replayed by hand |
    | N2 | compiler options that break determinism are banned, reference replays run on every MR, model-generated content is shipped as data or broadcast as a command |
    | N3 | CI compares state hashes on every target platform; bugs found by players or test agents arrive with a replay and become tests |
    | N4 | the team tracks desyncs per million games and per version, and hardens simulation, networking or AI use where they appear |

    **I measure**: the number of desyncs per million online games, and the share of reported bugs (by players or agents) that arrive with a replayable replay.

## Medicine and health

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#map-of-scales">Scale · Enterprise</a>

Software that helps make a diagnosis is a medical device: it must be validated, and every result must be explainable and redoable. Determinism there is a regulatory requirement as much as a technical one. [To check: texts and their application dates evolve, reread the official sources before any decision.]

### Locked or learning algorithm

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A model that spots nodules on X-rays can be **locked**: once validated, it always gives the same result for the same image, and any change goes through a new validation. Or it can **keep learning** on new data: its behavior changes over time, which makes the initial validation insufficient. The US FDA has spoken of a <span class="term" data-term="locked-algorithm">locked algorithm</span> since its 2019 discussion paper; to frame planned changes, its final guidance of December 2024 describes a <span class="term" data-term="pccp">predetermined change control plan</span> (PCCP): the manufacturer describes in advance which changes the model may undergo, how they will be validated, and how their impact will be assessed.

In Europe, diagnostic software falls under the Medical Device Regulation (MDR, 2017/745), and the AI Act (Regulation 2024/1689) classifies as high-risk the AI systems that are medical devices subject to a notified body. The application date of these obligations, planned for August 2, 2027, is being pushed back to 2028 as part of the "digital omnibus" [to check: political agreement announced in May 2026, final text to confirm in the Official Journal].

**When.** Any software whose result influences a diagnosis or a treatment. **Why.** The doctor, the patient and the authority must be able to rely on a validated behavior, not on a model that has changed since. **Risks.** A locked model ages: the population or the imaging devices change, and its performance drops although it has not moved. I monitor real-world performance and prepare updates through the PCCP, instead of avoiding them.

:material-book-open-variant: Reference docs: [FDA, Marketing Submission Recommendations for a Predetermined Change Control Plan for AI-Enabled Device Software Functions, Federal Register notice](https://www.govinfo.gov/content/pkg/FR-2024-12-04/html/2024-28361.htm) (December 2024); [Regulation (EU) 2024/1689, AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) (2024)
{ .doc-ref }

### A reproducible and traceable result

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Six months after an exam, a doctor asks why the software classified a lesion as benign. I must be able to replay **exactly** the same computation: same image, same model version, same parameters, same preprocessing. In practice:

- the model file is identified by its hash, and the software refuses to run with another one;
- inference runs in deterministic mode, validated on the production hardware (another GPU can give other rounding, see [Parallel computing and floating-point sums](donnees-decision.md#parallel-computing-and-floating-point-sums));
- every result is recorded with the exam identifier, the model hash and the software version.

``` { .python .ex-good title="Recommended" }
# Good: the software refuses an unvalidated model, and every result keeps what produced it
VALIDATED_MODEL_SHA256 = "9c4e...a17f"

def load_model(path: Path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != VALIDATED_MODEL_SHA256:
        raise RuntimeError(f"unvalidated model: {digest}")
    torch.use_deterministic_algorithms(True)
    return torch.load(path, weights_only=True)

def classify(model, study) -> dict:
    score = float(model(preprocess(study.image)))
    return {"study_id": study.id, "score": score, "model_sha256": VALIDATED_MODEL_SHA256,
            "software_version": __version__}
```

The IEC 62304 standard (medical device software life cycle, 2006, amended in 2015) also requires configuration management: every released version must be rebuildable identically (see [Reproducible builds](gestionnaires-paquets.md#reproducible-builds)).

**Risks.** Preprocessing (image resizing, decoding library) often changes without anyone thinking about it, and changes the result as much as the model: it is part of the validated version.

### Language models in clinical documents

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A language model summarizes a consultation or drafts a report. The text varies from one run to the next and can contain a <span class="term" data-term="hallucination">hallucination</span> (a treatment never prescribed). The rules that apply:

- the model **proposes**, the clinician validates and signs; the final document is the validated, frozen text;
- what matters (medicines, doses, allergies) is extracted into structured fields, checked by code against the patient record, and every difference is flagged instead of being silently corrected;
- no care decision is taken automatically on a generated text.

**Risks.** The time saved pushes people to validate without reading: I measure the share of proposals modified by clinicians, and a sudden drop to zero is an alert, not a victory.

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the model version used in production is known and documented |
    | N2 | the software checks the model hash, inference is deterministic on the validated hardware, every result is traced |
    | N3 | an automatic replay of a sample of past exams checks that results are identical, and planned changes follow a validated change plan |
    | N4 | real-world performance is tracked by population and by device, and triggers the preparation of a validated update |

    **I measure**: the share of replayed exams that give the same result, and the performance gap between validation and real-world conditions, per quarter.

## Other domains

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

The same strategy (freeze, wrap, trace, measure) appears wherever a result commits someone.

### Finance: decisions and computations

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A bank uses a model to propose a credit decision or flag suspicious transactions. The regulator expects every decision to be explained and replayable, and the model to be validated and monitored like any risk model (in the United States, the SR 11-7 letter of 2011, replaced by SR 26-2 in April 2026 [to check]). A language model has no place in computing an amount: it extracts or classifies, code computes with decimals (see [Exact computations and replayable reports](reporting-reglementaire.md#exact-computations-and-replayable-reports)), and the decision keeps the model version and the data used.

### Legal and compliance

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A model reads contracts and flags termination clauses. Two readings of the same contract must not flag two different clauses. I set a closed list of clause types (structured output), require the exact quote of the text, and code checks that the quote exists word for word in the contract. The final legal opinion stays human.

### Customer support

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Two customers asking the same question must get the same answer, especially on a refund or a goodwill gesture. Commitments (amounts, deadlines, compensations) come from a rules table applied by code; the model words the answer around them. The rest follows [Answering questions](#answering-questions-same-question-same-answer).

### Document extraction

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A model reads supplier invoices and extracts the amount, date and VAT number. Extraction is wrapped: fixed schema, consistency rules in code (total = sum of lines + VAT, VAT number in the right format), confidence threshold, and a human queue for what does not pass. An invoice already processed is never extracted again: the validated result is kept, otherwise a new pass of the model could change an amount already paid.

``` { .python .ex-good title="Recommended" }
# Good: consistency rules decide, not the model's confidence alone
def accept(invoice: Extracted) -> bool:
    lines_total = sum(line.amount for line in invoice.lines)
    return (invoice.total == lines_total + invoice.vat
            and VAT_NUMBER.fullmatch(invoice.vat_number) is not None
            and invoice.confidence >= 0.9)
```

### Code review and CI with agents

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

An agent reviews every MR. Rerun on the same MR, it does not make the same remarks: a new push must not bring back a remark already dealt with, nor add ten unrelated new ones. I freeze what can be frozen (model version, versioned instruction, list of changed files computed by code), deduplicate remarks by file and line, and the agent never blocks the merge on a single run: blocking checks remain tests and linters, which are deterministic. Details are in [Non-interactive mode](ia-capacites.md#non-interactive-mode-headless).

**Common risks.** In all these domains, the risk is the same: letting a model output become a decision or a figure without going through code or a human. For each use, I look for the precise place where the model's output is checked.

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | every AI use has a human owner who validates its important outputs |
    | N2 | every use has its schema, its rules in code and its trace; amounts and decisions never come from free text |
    | N3 | outputs that fail the rules automatically go to a human queue, and evals run on every model change |
    | N4 | per use, the team tracks the rate of errors caught by rules, by humans and by customers, and moves checks to where errors get through |

    **I measure**: the share of model errors caught before reaching a customer or a decision, read in the human queues and complaints.

## Measuring success

I know a practice from this page works when a number has moved, not when it is in place. I record a baseline before (for example 12% of differing answers on the reference questions, 5 flaky tests caused by a model call and 3 desyncs per week, example figures), I measure the same thing the same way afterwards, over a long enough window (one month), and I keep a guard metric that must not degrade: the assistant's refusal rate must not explode because I tightened the checks.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| tests written with AI then frozen | model calls during test execution | 0 | n/a: no external contract |
| test fixes proposed as MRs | share of proposed fixes accepted in review | at least 70% | n/a: no external contract |
| wrapped documentation assistant | share of reference questions with the expected answer, over 10 runs | at least 95% | rarely an SLA on correctness; assistant availability if a customer pays for the service |
| canonical answers on sensitive topics | disputed answers per month on prices, deadlines and terms | 0 | n/a: no external contract |
| AI in a deterministic game | desyncs per million online games | under 1 | n/a for consumers |
| medical device with a locked model | share of replayed exams that give the same result | 100% | n/a: the commitment goes through regulatory authorization |
| wrapped document extraction | wrong amounts that reached payment, per quarter | 0 | n/a: no external contract |

[Take with caution: example values, to set according to the product and the cost of an error]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Temperature 0 taken for determinism**: I set it and compare the outputs with an exact text. | The test breaks at random, or the answer changes after a server update. | Freeze the answer, or measure as a rate ([What the settings promise](#what-the-settings-really-promise)). |
| **A model alias**: I call "the latest model" with no version. | Behavior changes on a Tuesday with no commit. | Pinned dated version, eval before changing ([The sources of variation](#the-sources-of-variation)). |
| **The self-healing test at run time**: the AI picks the button during the test. | The test passes on the wrong element and hides a real bug. | Fix proposed as an MR, frozen test ([Fixing a test](#fixing-a-test-propose-do-not-improvise-at-run-time)). |
| **Data generated on every run**: the fixture calls the model. | A failure never replays. | Data generated once and committed ([Generated data](#generated-test-data-and-cases-once-with-a-seed)). |
| **The API reference written by AI**: I ask it for the list of error codes. | One invented code, one forgotten code. | Reference generated from the source by a deterministic tool ([Generated documentation](#generated-documentation-generate-review-version)). |
| **Every player calls the model**: the generated dialogue changes the merchant's price. | The game desyncs. | Offline content, or result broadcast as a command ([AI in a deterministic game](#ai-in-a-deterministic-game)). |
| **A medical model that changes without validation**: I replace the model file "with a better version". | Results change without validation, and a past exam no longer replays. | Hash checked, changes through a validated plan ([Locked or learning algorithm](#locked-or-learning-algorithm)). |
| **An invoice extracted again**: I rerun extraction on the whole stock after a model update. | An amount already paid changes. | Validated result kept, never extracted again ([Document extraction](#document-extraction)). |

## What interviews ask

The typical questions:

- "How do you make an LLM-based system reliable when its answers vary?" To answer: I name the sources of variation, then the strategy: freeze what can be frozen, surround live calls with code (schema, rules, human queue), keep the answers, measure as a rate ([The strategy](#the-strategy-ai-at-design-time-determinism-at-run-time)).
- "Would you use a test that heals itself?" To answer: not at run time, because the judge must be stable; a fix proposed as an MR, yes ([Fixing a test](#fixing-a-test-propose-do-not-improvise-at-run-time)).
- "How do you make the documentation assistant give everyone the same answer?" To answer: canonical answers on sensitive topics, stable search, checked citations, explicit refusal, trace of every answer ([Answering questions](#answering-questions-same-question-same-answer)).
- "How does an online game keep the same game for every player, and where would you put a language model?" To answer: fixed-timestep simulation, lockstep or rollback, state hash; the model outside the simulation, its result broadcast as a command ([Video games and AI](#video-games-and-ai)).
- "What is a locked algorithm in healthcare, and how does a medical model evolve?" To answer: same input, same result after validation; changes described in advance in a change plan (PCCP); hash and traceability of every result ([Medicine and health](#medicine-and-health)).

What makes a good answer: saying exactly where the model's output is checked, and what the check does not cover.

The questions by role, with more detailed answers and worked exercises: [QA Engineer](../entretiens/qa-engineer/questions.md), [Software Engineer](../entretiens/software-engineer/questions.md), [Product Manager](../entretiens/product-manager/questions.md).

## What to use in which situation

| Situation | I use |
|---|---|
| the PO recorded a journey and I want a lasting test | AI to rewrite the script as a test following the repository conventions, reviewed in an MR, run with no model |
| twenty tests break because a label changed | an agent that proposes the fix as an MR, never a repair at run time |
| I need realistic test data | generated once, file committed with its origin |
| I publish my API's error codes | deterministic generation from OpenAPI |
| the support assistant must give everyone the same refund period | canonical answer, checked citations, trace |
| a character in my online game talks thanks to a model | offline dialogues, or a call by the host broadcast as a command |
| I want to replay exactly the game a player or a test agent reported | replay: version, seed, inputs |
| my medical imaging software must be able to re-explain a result in six months | locked model checked by hash, deterministic inference, trace |
| a model extracts amounts from invoices | schema, consistency rules, threshold, human queue, no re-extraction |
| an agent reviews our MRs | pinned model, deduplicated remarks, never blocking alone |

## Sources

- [Thinking Machines, Defeating Nondeterminism in LLM Inference (September 2025)](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [OpenAI Cookbook, How to make your completions outputs consistent with the seed parameter (2023)](https://cookbook.openai.com/examples/reproducible_outputs_with_the_seed_parameter)
- [Anthropic, Demystifying evals for AI agents (January 2026)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Anthropic, Introducing Contextual Retrieval (September 2024)](https://www.anthropic.com/news/contextual-retrieval)
- [Hamel Husain, Your AI Product Needs Evals (March 2024)](https://hamel.dev/blog/posts/evals/)
- [Playwright, Test generator (accessed November 2026)](https://playwright.dev/docs/codegen)
- [Playwright, Test Agents (accessed November 2026)](https://playwright.dev/docs/test-agents)
- [Write the Docs, Docs as Code (accessed November 2026)](https://www.writethedocs.org/guide/docs-as-code/)
- [Glenn Fiedler, Fix Your Timestep! (2004)](https://gafferongames.com/post/fix_your_timestep/)
- [Glenn Fiedler, Floating Point Determinism (2010)](https://gafferongames.com/post/floating_point_determinism/)
- [Glenn Fiedler, Deterministic Lockstep (2014)](https://gafferongames.com/post/deterministic_lockstep/)
- [Paul Bettner and Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond (2001)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode (2019)](https://words.infil.net/w02-netcode.html)
- [GGPO (accessed November 2026)](https://github.com/pond3r/ggpo)
- [Erin Catto, Determinism (August 2024)](https://box2d.org/posts/2024/08/determinism/)
- [Hypothesis, Documentation (accessed November 2026)](https://hypothesis.readthedocs.io/)
- [FDA, PCCP for AI-Enabled Device Software Functions, Federal Register notice (December 2024)](https://www.govinfo.gov/content/pkg/FR-2024-12-04/html/2024-28361.htm)
- [Regulation (EU) 2024/1689, AI Act (2024)](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- IEC 62304, Medical device software, Software life cycle processes (2006, amendment 1 in 2015)
- Federal Reserve and OCC, SR 11-7, Guidance on Model Risk Management (April 2011)
- [Federal Reserve, SR 26-2, which replaces SR 11-7 (April 2026)](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.pdf)
- [PyTorch, Reproducibility (accessed November 2026)](https://pytorch.org/docs/stable/notes/randomness.html)
- [Google SRE Book, Service Level Objectives (2016)](https://sre.google/sre-book/service-level-objectives/)
