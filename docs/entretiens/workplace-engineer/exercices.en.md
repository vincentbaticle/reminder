# Workplace Engineer interview: the exercises

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: workplace engineer (or corporate engineer), system administrator, IT engineer who automates support, security engineer focused on identity and devices.
    - **Uses**: I practise a live exercise where I am asked to write the joiner and leaver automation; I want a reference answer for an osquery query or a Terraform module for the identity provider; I prepare an oral case study, like a compromised account at 2 a.m.; I check with the final checklist that my answer forgets neither the rollback nor the audit evidence.

This page gathers practical exercises with detailed worked answers. It complements [Workplace Engineer interview: the questions](questions.md). There is no single right answer: what I have here are **concrete reference answers** (scripts, queries, configurations, plans and timelines) and an oral phrasing.

Each exercise starts with an **In plain words** part: the situation told simply, the words to know before reading the statement, an everyday picture, and what the interviewer is really looking for. If the topic is new to me, I read that part first.

The role aims at making identity, devices and support correct and fast for every employee. The exercises therefore mix code (Python, SQL for osquery, Terraform), debugging, and case studies where the hard part is the order of the steps, the rollback and the coordination with security and HR. The company `acme.example`, the team `team-core` and the people `ada` and `grace` are fictitious; all numbers are examples.

## How to use these exercises

In a live interview, the interviewer mostly watches **how** I search, not only what I find. For each exercise:

1. I read the statement without looking at the answer.
2. **I ask two or three questions before answering**: "what is the source of truth?", "how many people and devices?", "what is already automated?". Each exercise lists the questions I ask first.
3. **I think about failure before the happy path**: what happens if the call fails halfway, if the event arrives twice, if the address is wrong?
4. **I think out loud**: I explain what I check and why, even while I write code.
5. I give a simple solution, then its rollback, its security and privacy risks, and how to measure it.
6. **I end with a lived example**: "in my current job, I brought access cut-off down from three days to one hour...". The answers are theoretical; my own experience with numbers is what makes the difference.

Each exercise states its **level** (beginner: explain a notion; intermediate: diagnose and propose a fix; advanced: design, manage risks and edge cases). If I get stuck, I open the **progressive hints** one at a time, like the information an interviewer gives along the way, before reading the answer. After my spoken answer, I **score myself out of 20** with the exercise's grid (understanding, technical reasoning, security, communication), and I keep my scores to track my progress.

The examples are deliberately small to fit in an interview. The Python targets version 3.12; API names, osquery tables and Terraform resources are to check in the documentation of the version in use.

## Exercise 1. Automating joiners and leavers from the HRIS

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** When someone joins or leaves the company, HR enters it in its software. Today, someone in IT then has to create or close the account by hand, and sometimes forgets. I write the small program that does it on its own, as soon as HR has entered the information.

**Words to know.**

- **HRIS**: the HR software, where hires and departures are entered.
- **Identity provider**: the service that manages every employee's account and their login to all applications (Okta, Entra ID, Google).
- **Webhook**: a message the HRIS sends to my program on its own when something happens, like a notification: "grace leaves on 30 November".
- **SCIM**: the standard way to tell the identity provider, from a program, "create this account" or "deactivate this account".
- **Signature**: a code computed with a secret key that only the HRIS and I know. It proves the message really comes from the HRIS, not from a stranger.
- **Idempotent**: if I receive the same message twice, the result is the same as once. I do not create two accounts.

!!! noob "As noob"
    Think of a building's front desk that handles badges. HR calls: "ada starts on Monday", "grace leaves on Friday evening". The front desk checks the call really comes from HR, prepares ada's badge the evening before, deactivates grace's badge at the time she leaves (without destroying it, in case it has to be undone), and does not make two badges if HR calls again. **The right account, at the right time, only once, and only on a verified order.**

**What the interviewer looks at.** Not only that the account gets created: mostly what happens when the message is fake, arrives twice, or announces a departure three weeks ahead.

### Statement

The <span class="term" data-term="hris">HRIS</span> of `acme.example` sends a <span class="term" data-term="webhook">webhook</span> for every joiner and every leaver. I write the handler that creates or deactivates the account in the identity provider, through its <span class="term" data-term="scim">SCIM</span> API. Example of a received event:

``` { .json .ex-illus title="Illustration · webhook body sent by the HRIS" }
{
  "event_id": "evt-2026-11-04-0017",
  "type": "leaver",
  "employee_id": "hris-10051",
  "email": "grace@acme.example",
  "team": "team-core",
  "effective_at": "2026-11-30T18:00:00+00:00"
}
```

A joiner has the same shape, with `"type": "joiner"` and, in `effective_at`, the first day at 9 a.m. The HRIS signs the body with a shared key (header `X-Hris-Signature: sha256=...`) and resends the event until it gets a 2xx answer.

**What I am asked for**, in 45 minutes, in Python:

1. The function that receives the raw body and the signature header, then creates, activates or deactivates the account through SCIM.
2. The tests of the decision logic, with no network.
3. What I answer the HRIS (HTTP code) in each case, and what I would add with more time.

The web server around the function already exists: I only write the handler.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Can the HRIS send the same event twice, or out of order?" (Yes, it resends until it gets a 2xx, and a resend can arrive after the next event.)
- "Does a departure arrive in advance with a future date, or at the time of the departure?" (Usually two to three weeks in advance, with the future date in `effective_at`. For a joiner, the account must be ready the evening before, not earlier.)
- "Do we delete the account when someone leaves?" (No: security wants it kept deactivated for 90 days, for the history and the file transfer.)
- "What about groups: does the script manage them, or do identity provider rules compute them from the team?" (Rules already exist in the identity provider, based on the `department` attribute.)
- "Can the email address change?" (Yes, after a marriage or a corrected typo; only `employee_id` is stable.)
- "Do contractors go through the HRIS?" (No, they are out of scope for this exercise.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. Before calling SCIM, I ask myself how I know the message really comes from the HRIS, and what happens if the same `event_id` arrives twice.
    2. I separate the decision (create, activate, deactivate, defer, ignore) from the network calls: a pure function that takes the event, the current time and the account found can be tested without any network.
    3. I look at `effective_at`: a departure three weeks away is not handled now, a joiner gets a deactivated account, and I look the account up by `externalId` (the `employee_id`), never by email address, and I never delete it.

### Expected answer

#### The naive version

``` { .python .ex-bad title="Avoid" }
# Avoid: no signature checked, no safe replay, immediate deletion
@app.post("/hris/events")
def hris_event(event: dict) -> dict:
    if event["type"] == "joiner":
        requests.post(f"{IDP}/scim/v2/Users", json={"userName": event["email"]})
    elif event["type"] == "leaver":
        found = requests.get(
            f"{IDP}/scim/v2/Users",
            params={"filter": f'userName eq "{event["email"]}"'},
        ).json()
        requests.delete(f"{IDP}/scim/v2/Users/{found['Resources'][0]['id']}")
    return {"ok": True}
```

What concretely happens with this version:

- **No check of the sender**: anyone on the internet can send a fake departure and delete the CFO's account.
- **No memory**: when the HRIS resends the same event, the program raises an error or creates a second account.
- **No date**: grace's departure, planned for 30 November, cuts her access as soon as HR enters it, on the 4th.
- **Deletion**: grace's history is erased, and the files she shared are no longer reachable by anyone.
- **Always "ok"**: if the call to the identity provider fails, the program still answers that all is well. So the HRIS never resends the event, and nobody notices.

#### The recommended version

``` { .python .ex-good title="Recommended · jml.py" }
--8<-- "workplace-engineer/01-jml-webhook/en/jml.py"
```

The web layer, a few lines around `handle_event`, turns the outcome into an HTTP status:

| Outcome | Answer to the HRIS | Why |
|---|---|---|
| `rejected` | 401 | a fake call must trigger nothing, and I get an alert |
| `duplicate`, `applied` | 200 | the HRIS stops resending |
| `deferred` | 202 | the event is for later (a departure in three weeks, or a joiner whose account is created deactivated ahead of time). I keep it aside, and a small program run every 15 minutes checks whether the time has come: it deactivates the account at the departure time, and activates the joiner's account the evening before |
| `busy` | 503 with `Retry-After` | another worker is processing the same event right now; the HRIS resends a little later and then gets `duplicate` |
| exception (SCIM error, timeout) | 500 | the event is released in the register, and the HRIS resends later; since the handler is <span class="term" data-term="idempotency">idempotent</span>, the replay creates no duplicate |

The real SCIM client, with a timeout and an explicit error:

``` { .python .ex-good title="Recommended · scim_client.py" }
--8<-- "workplace-engineer/01-jml-webhook/en/scim_client.py"
```

#### What each choice brings

| Choice | What it prevents |
|---|---|
| <span class="term" data-term="webhook-signature">webhook signature</span> checked in constant time | a fake departure sent by anyone |
| `employee_id` validated by a regular expression | a crafted value slipped into the SCIM filter |
| lookup by `externalId`, the HRIS identifier | confusion after an email address change (marriage, corrected typo) |
| events recorded in a table, with a unique key on `event_id` | a duplicate when the HRIS resends, after a restart, or when two workers receive the same event |
| actions recomputed from the account's real state on every retry | an action done twice after a failure halfway |
| future departure deferred | access cut three weeks too early |
| early joiner created inactive then deferred | an account active three weeks before the start date, or an account never activated because nobody replays the event |
| deactivation, never deletion | the loss of history and shared files |
| <span class="term" data-term="dry-run">dry-run</span> mode | a first real run without review |
| team sent in `department`, groups computed by a rule | a script that must know every group (see [exercise 9](#exercise-9-managing-identity-provider-groups-in-terraform)) |

The event register is a real table, not an in-memory set. An in-memory set forgets everything on restart, and two workers running in parallel do not share it: the same departure would be processed twice. The table has a unique key on `event_id`, so only one worker can claim an event:

``` { .python .ex-good title="Recommended · event_store.py" }
--8<-- "workplace-engineer/01-jml-webhook/en/event_store.py"
```

What this register gives in three situations:

| Situation | What happens |
|---|---|
| the service restarts, then the HRIS resends an event already applied | the `done` row is still in the table: `duplicate`, nothing is redone |
| two workers receive the same event in the same second | the first inserts the row, the second hits the unique key: `busy`, it touches nothing |
| the account is created, then the SCIM response is lost (timeout) | the event is released; on retry, `find_by_external_id` finds the account already created through the HRIS ID, so the plan no longer contains a creation: no duplicate |

The last case shows why the register alone is not enough: each action must also be idempotent, which the `externalId` lookup before any creation guarantees. A claim abandoned by a crashed worker is taken over after 10 minutes [example delay].

#### Tests

``` { .python .ex-good title="Recommended · test_jml.py" }
--8<-- "workplace-engineer/01-jml-webhook/en/test_jml.py"
```

The rarer cases (on-time leaver, early joiner, changed email, restart, two workers, failure halfway):

``` { .python .ex-good title="Recommended · test_jml_cases.py" }
--8<-- "workplace-engineer/01-jml-webhook/en/test_jml_cases.py"
```

#### What a Workplace Engineer adds

- A **nightly reconciliation**: I compare the list of active people in the HRIS with the identity provider's, to catch a lost webhook. It stops and asks for human approval if it wants to deactivate more than 20 accounts at once [example threshold]: an empty HRIS export must not cut off the whole company.
- An **emergency gesture** for an immediate departure (dismissal), which calls the same function with an effective date of now.
- The **measures**: delay between departure time and deactivation, number of failed events per week, active accounts with no active person in the HRIS.

#### Possible oral answer

> "The HRIS is the source of truth, so I start from its webhook. I check the signature first, otherwise anyone can cut off an account. I look the account up by the HRIS identifier, not by email. The decision is a pure function, tested without a network: create, activate the day before, deactivate at the departure time, never delete. The handler is idempotent, because the HRIS resends events, and it has a dry-run mode. A nightly reconciliation catches lost events, with a cap that blocks a suspicious mass departure."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the HRIS retries, future dates, the "deactivate, never delete" rule and the stable identifier clarified before writing a line | /5 |
| Technical reasoning | decision in a pure function tested without network, lookup by `externalId`, idempotent handling, the right HTTP code for each result (401, 200, 202, 503, 500), persistent register with a unique key on `event_id`, retry without duplicate after a failure | /5 |
| Security and risk management | signature checked in constant time, `employee_id` validated before the SCIM filter, dry-run mode, a cap that blocks a mass deactivation | /5 |
| Communication and prioritization | I think out loud, I handle failure before the happy path, and I mention the nightly reconciliation and the metrics as next steps | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/01-jml-webhook"></div>

**Read next**: [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris), [Automatic provisioning: SCIM](../../knowledge/workplace.md#automatic-provisioning-scim), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis), [Webhook](../../knowledge/api-rest-async.md#webhook), [Idempotency](../../knowledge/architecture.md#idempotency)

## Exercise 2. Debugging a failing SAML login

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** On Monday morning, nobody can log in to one of the company's applications any more, while all the others work. I must find the cause methodically, then fix it. The interviewer then gives me two other versions of the outage.

**Words to know.**

- **SSO**: a single login for all the company's applications.
- **SAML**: the way the identity provider tells an application "this person really is ada, I vouch for it".
- **SAML assertion**: that message of guarantee. It is a small XML document that goes through the browser, with the person's name, the target application and a validity period.
- **Signing certificate**: the identity provider's official stamp. The application keeps a copy to check the message is not a fake.
- **NameID**: the field of the assertion that says who the person is, often their email address.
- **Clock skew**: a server whose time is wrong by a few minutes.

!!! noob "As noob"
    The SAML assertion is a stamped pass, and the application is the security guard. The guard checks three things: the stamp, the validity date, and the name on the list. If the identity provider changed its stamp without telling the guard, everyone is turned away. If the guard's watch is slow, the pass looks not yet valid. If the name changed, only one person is turned away. **I read the pass and look for which check fails.**

**What the interviewer looks at.** My method: do I narrow the problem down (who is affected, since when) before searching, and do I read the facts instead of guessing.

### Statement

Since Monday 9 a.m., nobody can log in to the expense tool `expenses.acme.example`: the page shows "SAML response invalid". All the other SSO applications work. I have the identity provider's console, the application's logs and ada's browser. When I say where I look, the interviewer tells me what I read there.

Then the interviewer adds two variants, each to be handled as a new incident:

- **Variant A**: one login out of two fails, with the same message.
- **Variant B**: everyone logs in, except ada.

**What I am asked for**, in 30 minutes:

1. My approach, out loud, from the first question to checking the fix.
2. A small Python script that decodes the captured `SAMLResponse` value and prints the fields to compare.
3. The cause and the fix for the starting case and for each variant, then what I put in place so it does not happen again.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is everyone affected, or only some people? Since when exactly?" (Everyone, from the first login on Monday at 9 a.m.; on Friday evening, everything worked.)
- "What changed this weekend: certificate, domain, application version, servers?" (Nothing announced: no domain change, no new application version. For the identity provider, the console is available to me.)
- "Does the application have several servers behind a load balancer?" (Yes, two servers, which receive logins in turn.)
- "Which identifier does the identity provider send in `NameID`?" (The person's email address, as written in the directory.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. One application, everyone, since a precise time: I look for a configuration gap between the identity provider and that application, and I ask myself what may have changed over the weekend.
    2. I capture the `SAMLResponse` value in the browser, decode it with a safe parser, and compare field by field: issuer, audience, return address, dates, `NameID`, certificate fingerprint.
    3. The application log names the check that fails. For variant A, I look at the faulty server's clock; for variant B, at the exact form of `NameID` compared with the identifier the application knows.

### Expected answer

#### The approach

1. **Scope**: a single application, everyone, since a precise time. It is a configuration mismatch between the identity provider and this application, not a general outage.
2. **Read the <span class="term" data-term="saml-assertion">SAML assertion</span>**: in the identity provider's log, or by capturing the response in ada's browser (developer tools, network tab, POST request to the application's ACS address, `SAMLResponse` field).
3. **Compare field by field** with what the application expects: issuer, audience, return address, dates, identifier, signing certificate.
4. **Read the application's log**: it often names the refused field.
5. **Fix the cause**, not the symptom, then check with a real login.

#### Reading the response without trusting it

The `SAMLResponse` value is base64-encoded XML. I decode it to read it; this script does not check the signature, that is the application's job.

``` { .python .ex-bad title="Avoid" }
# Avoid: the standard XML parser on data coming from outside
from xml.etree import ElementTree

root = ElementTree.fromstring(base64.b64decode(saml_response))
```

The value comes from the browser, so anyone can forge it. And Python's `xml.etree` module is not protected against booby-trapped XML files: a file of a few lines can define a word as ten times another word, itself defined as ten times another, and so on. When read, it grows until it fills the memory and crashes the script. The Python documentation recommends `defusedxml`, which refuses such files.

``` { .python .ex-good title="Recommended · saml_inspect.py" }
--8<-- "workplace-engineer/02-saml-inspect/en/saml_inspect.py"
```

!!! warning "Decoding is not verifying"
    This script reads the assertion, it does not prove it is authentic. Anyone can forge a `SAMLResponse` that decodes cleanly, with the right audience and the right dates. Only the cryptographic check of the XML signature, against the identity provider's certificate, proves it comes from it: that is the job of the application or of a maintained SAML library (xmlsec, for example, to check depending on the stack). I use this script to compare fields during a diagnosis, never to decide on access.

#### The statement's case: a certificate renewed on one side only

The application's log says `Signature validation failed`. The fingerprint printed by the script does not match the one stored in the application. In the identity provider's console, a new signing <span class="term" data-term="x509-certificate">certificate</span> became active on Sunday at midnight: someone activated it before publishing it in the application.

``` { .bash .ex-ref title="Reference · reading the certificate published by the identity provider" }
# Example: subject, expiry date and SHA-256 fingerprint of the certificate
openssl x509 -in idp-signing.pem -noout -subject -enddate -fingerprint -sha256
```

The fix: publish the new certificate in the application (or make it reread the metadata), check a login, then put the next expiry date in the team's calendar. A clean rotation happens in two steps: the new certificate is published next to the old one, and the switch only happens once every application is ready.

#### Variant A: every other login fails

The log says `Assertion is not yet valid`, on only one of the application's two servers. The assertion's `NotBefore` field says "valid from 09:04:58". But the faulty server thinks it is 09:02:11: its clock is almost three minutes behind, this is <span class="term" data-term="clock-skew">clock skew</span>. To that server, the message comes from the future, so it refuses it. Since the load balancer sends logins to each server in turn, every other login lands on that server and fails.

``` { .bash .ex-ref title="Reference · checking clock synchronization (Linux with chrony)" }
# Example: gap with the time source and synchronization status
chronyc tracking
timedatectl status
```

The fix: repair the server's NTP synchronization. I do not raise the application's tolerance to one hour: a stolen assertion would stay replayable for longer.

#### Variant B: only ada fails

The log says `User not found`. `NameID` is `Ada.Lovelace@acme.example` while the application knows `ada@acme.example`: the address changed after a name change, and the application compares the identifier as is. The fix: send a stable identifier (the identity provider's internal ID, or the lowercase address), and let SCIM update the address in the application.

| Symptom | Where to look first | Likely cause |
|---|---|---|
| everyone, one application, since a precise time | signature and certificate | certificate renewed on one side only |
| every other login, or only some servers | `NotBefore`, `NotOnOrAfter`, server clocks | clock skew |
| everyone, after a domain change | `Audience`, `Recipient`, `Destination` | entity ID or ACS address not updated |
| a single person | `NameID`, account status in the application | identifier changed, account disabled or missing |

#### What a Workplace Engineer adds

- A **list of SAML applications** with their certificate's expiry date and an alert 30 days before; ideally, applications reread the metadata on their own.
- A **knowledge base article** for support: how to capture a SAML response without pasting it into a public ticket, since it stays usable until it expires.
- A **probe** that logs in to critical applications every hour with a test account, to detect the outage before employees do.

#### Possible oral answer

> "A single application and everyone: it is a configuration mismatch, not the identity provider. I capture the SAML response, decode it with a safe parser, and compare issuer, audience, return address, dates, identifier and certificate. Here, the certificate fingerprint does not match: it was renewed on Sunday on one side only. I publish the new certificate, check, and put the expiry dates in a calendar with an alert. If every other login failed, I would look at server clocks; if a single person failed, at their identifier."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I narrow the scope (one application, everyone, since Monday 9 a.m.) before searching, and I ask what changed and how many servers run | /5 |
| Technical reasoning | I read the assertion field by field, link each symptom to its cause (certificate, clock, identifier) and check the fix with a real login | /5 |
| Security and risk management | safe XML parser (`defusedxml`), no signature check turned off, no widened clock tolerance, SAML response never pasted into a public ticket | /5 |
| Communication and prioritization | I think out loud, I restore service first, then I propose the certificate deadline list and the hourly probe | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/02-saml-inspect"></div>

**Read next**: [Debugging a SAML login](../../knowledge/workplace.md#debugging-a-saml-login), [Identity provider and SSO](../../knowledge/workplace.md#identity-provider-and-sso), [Finding the cause: debugging methodically](../../knowledge/incidents.md#finding-the-cause-debugging-methodically)

## Exercise 3. Finding non-compliant devices with osquery

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** An auditor wants proof that every computer in the company is protected: disk encrypted, system up to date. Security also wants to know how many still have an old version of Chrome. Instead of checking 420 computers one by one, I query them all at once with SQL queries.

**Words to know.**

- **osquery**: a small program installed on each computer, which lets me query it like a database: `SELECT version FROM os_version`.
- **Fleet**: the console that sends the same query to every computer and gathers the answers.
- **Disk encryption**: if the computer is stolen, its content stays unreadable without the password (FileVault on a Mac).
- **Compliance rule** (*policy* in Fleet): a query that answers, for each device, "compliant" or "not compliant".
- **Silent device**: a computer that has not answered for several days, because it is switched off, lost, or no longer managed.

!!! noob "As noob"
    It is a survey sent at the same time to 420 people: "is the disk encrypted? which Chrome version is installed?". Two traps: a badly written question gives wrong answers, and forgetting those who did not answer gives a report that looks too good. **Good proof counts the yeses, the noes and the silences.**

**What the interviewer looks at.** The traps: comparing versions as text, writing the rule the wrong way round, and forgetting the devices that no longer answer.

### Statement

An auditor asks for proof that every Mac at `acme.example` has an encrypted disk and an up-to-date macOS version. The same day, security asks how many devices still run a vulnerable version of Google Chrome, below 131 [example version]. The fleet has 420 Macs, with <span class="term" data-term="osquery">osquery</span> deployed through Fleet. The Fleet configuration is already managed in Git.

**What I am asked for**, in 30 minutes, in SQL for osquery:

1. The queries that check disk encryption, the macOS version and the Chrome version.
2. The Fleet compliance policies that carry these checks, in the repository's YAML file.
3. The table I hand to the auditor, and what I do with non-compliant devices.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is the whole fleet under osquery, and how do I know?" (It should be, but nobody has checked; the MDM inventory and the purchase records are available for comparison.)
- "Which macOS version is the target, and from when is a device late?" (macOS 15.6, the latest update validated by the team: a device below it is late. A device that has not answered for 7 days is counted separately.)
- "Who reads the results, and what happens to a non-compliant device: alert, ticket, conditional access?" (The auditor wants a dated report, security wants the devices involved. The identity provider can already block access from a device that fails a critical Fleet policy.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. Before writing a query, I ask myself how I know all 420 Macs actually answer osquery, and what I do with those that no longer answer.
    2. osquery stores versions as text: I ask myself in which order two strings like `'99.0'` and `'131.0'` are sorted, and how to compare a number instead.
    3. In Fleet, a policy passes when the query returns at least one row. I ask myself what happens to a device without Chrome under a "Chrome is up to date" policy, and I only look at the root volume for encryption.

### Expected answer

#### Disk encryption

<span class="term" data-term="disk-encryption">Disk encryption</span> is read from the `disk_encryption` table. I only look at the volume mounted at the root, otherwise an external disk or a system volume shows up as a false positive.

``` { .sql .ex-ref title="Reference · osquery, is the root volume encrypted? (macOS and Linux)" }
--8<-- "workplace-engineer/03-osquery-compliance/en/disk_encryption.sql"
```

#### Versions: the string comparison trap

``` { .sql .ex-bad title="Avoid · chrome_bad.sql" }
--8<-- "workplace-engineer/03-osquery-compliance/en/chrome_bad.sql"
```

osquery stores the version as text. And two texts are compared character by character, like in a dictionary: `'99.0'` comes after `'131.0'`, because its first character, `9`, comes after `1`. So `'99.0' < '131.0'` is false, and a device with Chrome 99, the most outdated of all, does not show up in the result. That is exactly the device I am looking for. The fix: I take the first number of the version (`99`) and compare it as a number.

``` { .sql .ex-good title="Recommended · chrome_good.sql" }
--8<-- "workplace-engineer/03-osquery-compliance/en/chrome_good.sql"
```

`split` is one of the SQL functions added by osquery (to check for the deployed version). For macOS itself, the `os_version` table already gives the separate numbers:

``` { .sql .ex-ref title="Reference · osquery, macOS version" }
--8<-- "workplace-engineer/03-osquery-compliance/en/os_version.sql"
```

#### Compliance policies in Fleet

In Fleet, a policy follows a simple convention: **if the query returns at least one row, the device is compliant; if it returns nothing, it is not**. So I write each query to return a row when all is well. The configuration lives in Git, like the rest.

``` { .yaml .ex-good title="Recommended · policies.yml (Fleet GitOps structure, to check)" }
--8<-- "workplace-engineer/03-osquery-compliance/en/policies.yml"
```

Why does the Chrome policy ask "no vulnerable version" and not "Chrome is up to date"? Take a device where Chrome is not installed. It is at no risk, so it is compliant. But a query "is Chrome on version 131 or later?" finds no Chrome, returns no row, and Fleet wrongly marks the device non-compliant.

#### What I answer the auditor

| Control | Compliant devices | Non-compliant devices | Devices silent for 7 days |
|---|---|---|---|
| disk encrypted | 414 | 2 | 4 |
| macOS 15.6 or later | 391 | 25 | 4 |
| Chrome 131 or later | 409 | 7 | 4 |

Example figures. The four silent devices count as much as the non-compliant ones: a device that no longer reports may be lost, switched off in a drawer or out of management. I match them against the MDM inventory and the purchase records, and I export the dated report for the audit.

#### What a Workplace Engineer adds

- I connect the critical policies to **conditional access**: an unencrypted device loses access to sensitive applications, with a message that says what to do.
- I send the people concerned the **self-service fix**, before involving their manager.
- I measure the share of compliant devices every week, and I publish the trend rather than a list of names.

#### Possible oral answer

> "First I check the fleet is fully covered, comparing osquery with the MDM and the purchase records. For encryption, I only look at the root volume. For versions, I avoid string comparison, which hides the most outdated devices; I compare the major version as a number. In Fleet, a policy passes when the query returns a row, so I write 'no vulnerable version' rather than 'Chrome up to date'. I give the auditor compliant, non-compliant and silent devices, with the date, and I connect critical policies to conditional access."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the target version and the report's reader clarified, and I compare osquery coverage with the MDM and purchases | /5 |
| Technical reasoning | correct queries: root volume for encryption, major version compared as a number, Fleet policies written the right way round | /5 |
| Security and risk management | I count silent devices separately, I wire critical policies to conditional access, and I forget no uncovered device | /5 |
| Communication and prioritization | a dated three-column report for the auditor, a self-service fix first, a trend rather than a list of names | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/03-osquery-compliance"></div>

**Read next**: [EDR and osquery](../../knowledge/workplace.md#edr-and-osquery), [Disk encryption](../../knowledge/workplace.md#disk-encryption), [Compliance and evidence](../../knowledge/workplace.md#compliance-and-evidence), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

## Exercise 4. Designing zero-touch onboarding for a remote hire

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** ada, a new employee, lives 600 km away and will not come to the office for a month. I organize her arrival so that at 9 am on day one her computer is ready and her access is open, without anyone in IT touching the computer. The trickiest part: giving her very first access without an attacker being able to grab it.

**Words to know.**

- **Zero-touch**: the computer goes from the reseller straight to the person, still in its box, and configures itself when first switched on.
- **MDM**: the tool that manages the company's computers remotely (settings, applications, encryption).
- **Apple Business Manager**: Apple's register that says "the computer with serial number X belongs to acme.example and must be handed to its MDM".
- **MFA**: the second proof asked at login, on top of the password.
- **Passkey**: a login without a password, tied to the device and unlocked by fingerprint or face. A fake site cannot steal it.
- **Temporary access code**: a code that works only once and expires after one hour, just long enough to register the passkey.

!!! noob "As noob"
    It is handing over the keys of a flat to someone I cannot see. Everything is ready in advance, but I do not send the keys in an envelope anyone could open. I check the person's identity with a procedure written in advance, then give them a code that works only once, so they create their own key. **Everything is ready the day before, except the first secret, given at the last moment to the right person.**

**What the interviewer looks at.** That I walk through the whole chain in order, that I take the first secret seriously, and that I plan for what can go wrong (late parcel, late HR entry).

### Statement

ada joins `team-core` on Monday 7 December 2026. She lives 600 km from the office and will not come in for a month. I design everything that happens between her signature and the end of her first week, so that she is ready at 9 a.m. on day one, without anyone from support touching her laptop. Her laptop is a Mac, like the whole fleet, managed by the company's MDM.

**What I am asked for**, in 30 minutes, orally with a whiteboard:

1. The timeline, from the entry in the HRIS to the one-month review.
2. The technical flow between the HRIS, the identity provider, the reseller, the MDM and the laptop.
3. How ada logs in the first time without any secret travelling by email.
4. The cases that break the promise, and how I measure that it is kept.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "How many days before the start date does HR enter the hire in the HRIS?" (Usually fifteen days before, but sometimes only three.)
- "Are laptops bought through a channel that ties them to the company automatically?" (Yes: a reseller ties the serial numbers to `acme.example` in Apple Business Manager, linked to the MDM. A few laptops are still bought on consumer websites.)
- "How does the person prove her identity the first time, without a password sent by email?" (Today, support sends an initial password to the personal address. The identity provider can issue a one-time temporary access code, and accepts passkeys.)
- "Who is her manager, and how are her accesses decided?" (grace; ada will be a developer. Identity provider rules give the team's groups and applications from the `department` attribute.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. I start from the source of truth: when does the HRIS know about ada's arrival, and what must be ready the evening before?
    2. I walk through the chain HRIS, identity provider, reseller, Apple Business Manager, MDM, laptop, and I place each step on a D-15 to D+30 timeline.
    3. The weak point is the very first secret: I ask myself how ada proves who she is without a password sent by email, then what breaks the promise (late HR entry, stuck parcel, laptop bought outside the channel).

### Expected answer

#### The timeline

``` { .text .ex-illus title="Illustration · ada joins on Monday 7 December" }
D-15  HR enters the hire in the HRIS: team-core, manager grace, developer role
D-15  the identity provider creates the account, disabled; team sent in department
D-14  the laptop order goes to the reseller, serial number tied to acme.example
D-10  email to ada's personal address: date, planned equipment, contact, nothing secret
D-4   laptop delivered to ada, still wrapped, tracked delivery
D-1   6 p.m.: account activated, team-core groups and applications created by the rules
D0    8:45 a.m.: ada reaches support through the set channel, identity checked per the procedure
D0    8:55 a.m.: ada receives a single-use temporary access code, valid for 1 hour
D0    9 a.m.: ada turns the laptop on, it enrolls in the MDM, ada registers her passkey
D0    9:30 a.m.: encryption on, applications installed, device ready
D+1   the manager confirms the access; ada requests two more through the portal
D+30  three questions about her onboarding
```

#### The technical path

```mermaid
sequenceDiagram
    participant H as HRIS
    participant I as Identity provider
    participant R as Reseller
    participant A as Apple Business Manager
    participant M as MDM
    participant P as ada's laptop
    H->>I: ada joins, team-core, on 7 December
    I->>I: account created, disabled until D-1
    R->>A: serial number tied to acme.example
    A->>M: device assigned to the MDM
    I->>I: D-1 6 p.m., account activated, groups computed
    P->>A: first boot, who do I belong to?
    A-->>P: enroll with the MDM
    P->>M: supervised enrollment
    M-->>P: profiles, encryption, team-core applications
    P->>I: ada logs in with her temporary code
    I-->>P: passkey registration, code invalidated
```

#### The first secret: how ada logs in the first time

This is the weak point of every remote onboarding. The usual version sends a password where an attacker can read it.

``` { .text .ex-bad title="Avoid" }
D-3  support sends the initial password to ada's personal email address
D0   ada logs in with it, then registers her MFA
```

What happens: the password sits for three days in a personal mailbox, maybe already compromised, and anyone who reads it can register their own MFA before ada. It is also exactly the scenario an attacker imitates when calling support pretending to be a new hire.

``` { .text .ex-good title="Recommended" }
D-10  HR checked ada's identity when she signed her contract, and recorded her phone number
D0    ada reaches support through the channel set by the procedure (for example the number HR recorded)
D0    the agent follows the checks written in the procedure, then an authorized role issues the code
D0    temporary access code, single use, valid for one hour, logged with the agent's name
D0    ada registers a passkey on the managed laptop; the code is no longer usable
```

Identity checking is not improvised by support. It is a written procedure approved by security and HR, which says: which proofs count, on which channel the code is handed over, who may issue it, how long it lives, and what is logged. A video call with an ID can be part of it, but on its own it can be bypassed (fake document, faked video): I combine it with information only HR knows, or with a channel registered in advance. Identity providers offer this kind of code (Entra ID's *Temporary Access Pass*, for example, to check depending on the tool).

#### The cases that break the promise

| Situation | Consequence | What I plan |
|---|---|---|
| HR enters the hire three days before | the laptop does not arrive in time | an agreed entry delay (10 business days) and a published compliance indicator |
| the laptop is stuck with the carrier | ada has nothing on day one | a stock of loan laptops already tied to the company, sent by express |
| the laptop was bought on a consumer website | it is not tied, automatic enrollment does not happen | mandatory purchasing channel; failing that, manual enrollment with support |
| ada cannot pass the check set by the procedure (registered phone lost, for example) | no safe first secret | approval by the manager who knows her, or a security key sent by tracked mail |

#### What a Workplace Engineer adds

- The measured promise: <span class="term" data-term="day-one-readiness">day-one readiness</span>, the share of joiners ready at 9 a.m., and the number of tickets opened in the first week.
- A **welcome message** on the laptop that says where to find help, and a short article per frequent first-week question.
- For a developer, what comes next (getting a project running, first change in production) belongs to the onboarding of development teams.

#### Possible oral answer

> "I start from the HRIS, fifteen days ahead. The account is created disabled, the laptop is bought through a channel that ties it to the company by serial number, and delivered wrapped to ada. The day before, the account activates and the group rules give the team-core access. In the morning, the delicate point is the first secret: no password by email, but an identity check per the approved procedure and a one-hour temporary code, then a passkey on the managed device. I plan the failures: late entry, stuck parcel, laptop outside the channel. And I measure the share of joiners ready at 9 a.m."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the HR entry delay, the purchasing channel, the first-access method and how rights are decided clarified | /5 |
| Technical reasoning | full chain in order, account created deactivated then activated the evening before, automatic enrollment by serial number, groups computed from `department` | /5 |
| Security and risk management | no secret by email, identity check per an approved procedure (not improvised), single-use temporary code, passkey on the managed device, a fallback for a hire who cannot pass the check | /5 |
| Communication and prioritization | I handle the cases that break the promise with a counter for each, and I measure the share of joiners ready at 9 a.m. | /5 |
| **Total** | | **/20** |

**Read next**: [Zero-touch enrollment](../../knowledge/workplace.md#zero-touch-enrollment), [Joining and leaving as a product](../../knowledge/workplace.md#joining-and-leaving-as-a-product), [Phishing-resistant MFA](../../knowledge/workplace.md#phishing-resistant-mfa), [Social engineering](../../knowledge/cybersecurite.md#social-engineering), [Onboarding (DevX)](../../knowledge/devx.md#onboarding)

## Exercise 5. Planning a major macOS upgrade

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** Apple releases a new major version of macOS. Security wants all 420 Macs on it before the end of the year, but teams are afraid their tools will stop working. I propose a plan that upgrades everyone, step by step, without breaking everything at once.

**Words to know.**

- **Major version**: a big change of the system, like going from macOS 15 to macOS 26, as opposed to a small fix.
- **Defer**: block the update for a few weeks in the MDM, so nobody installs it before the checks.
- **Rings**: bigger and bigger groups that get the update one after the other: IT, then volunteers, then half the fleet, then everyone.
- **Stop criterion**: a rule written in advance, for example "more than 4 tickets about the update, I stop".
- **Declarative management**: the MDM sends the Mac the target version and a deadline; the Mac warns the person, then installs on its own at that date.

!!! noob "As noob"
    It is tasting a dish before serving it to 400 guests: the cook tastes, then a few friends, then one table, then the whole room. If the dish is bad, only a small part has eaten it. Limit of the picture: here I cannot take the plate back, since an installed macOS version cannot be uninstalled. **My rollback is to stop before the next group.**

**What the interviewer looks at.** That I write the stop criteria before starting, and that I can say what my rollback is when going back to the old version is impossible.

### Statement

Apple releases a new major macOS version in mid-September. `acme.example` has 420 Macs managed by an MDM. Security wants the whole fleet on the new version before the end of the year; teams fear breaking their tools.

**What I am asked for**, in 30 minutes, orally with a document:

1. The dated plan, from the release to the enforced deadline.
2. The rings: who, how many devices, how long, and the stop criteria written beforehand.
3. How I enforce the date on late devices, and what serves as my rollback.
4. The success criteria I track.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which tools are critical and depend on the system: EDR, ZTNA or VPN client, video tool, printer drivers, developer tools?" (An EDR, a ZTNA client, the video tool, the office printer driver, and Docker and compilers for developers.)
- "Can the MDM delay the update and enforce a date, and through which mechanism?" (Yes: every Mac is supervised, and the MDM supports Apple's declarative management.)
- "Are there periods to avoid (financial close, trade show)?" (Finance closes its books in the first days of each month: nothing must be forced on it during the close.)
- "Who can try the new version first?" (The IT team, with its 10 Macs, and volunteers: each department can provide a few, 40 in total.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. On release day, I ask myself how to stop employees from starting the upgrade on their own before I have checked the critical tools.
    2. I split the fleet into bigger and bigger groups, and for each one I write, before starting, the rule that makes me stop.
    3. A major macOS version cannot be uninstalled: I ask myself what serves as my rollback, then how to enforce the date on latecomers without surprising them.

### Expected answer

#### Step 1: freeze, then check compatibility

On release day, I defer the major update in the MDM (Apple lets supervised devices defer updates for up to 90 days, to check for the current version), so nobody starts it alone before the checks. Then a compatibility matrix of the critical tools:

| Tool | Compatibility announced by the vendor | Tested by the team | Decision |
|---|---|---|---|
| EDR | yes, version 7.18 [example] | yes, ring 0 | prerequisite: EDR on 7.18 before the upgrade |
| ZTNA client | yes | yes | no change |
| video tool | yes | screen sharing to re-authorize | knowledge base article ready |
| office printer driver | not announced | failed | print through the generic driver, ticket opened with the vendor |
| developer tools (Docker, compilers) | yes | yes on 5 volunteers' devices | no change |

#### Step 2: the rings

```mermaid
gantt
    title macOS upgrade, example plan
    dateFormat YYYY-MM-DD
    section Preparation
    Freeze and compatibility matrix :a0, 2026-09-15, 14d
    section Rings
    Ring 0, IT team, 10 devices :a1, after a0, 7d
    Ring 1, volunteers from each department, 40 devices :a2, after a1, 14d
    Ring 2, half the fleet :a3, after a2, 14d
    Ring 3, the rest of the fleet :a4, after a3, 21d
    section Control
    Enforced deadline for laggards :milestone, after a4, 0d
```

``` { .yaml .ex-illus title="Illustration · ring rollout plan" }
change: macOS, new major version
prerequisites:
  - EDR on version 7.18 or later on the device
  - at least 25 GB free
rings:
  - name: ring-0-it            # 10 devices from the IT team
    wait: 7 days
    stop_if: a critical tool broken
  - name: ring-1-volunteers    # 40 devices, at least one per department
    wait: 14 days
    stop_if: more than 4 related tickets, or a business tool broken with no workaround
  - name: ring-2-half          # 50% of the fleet, finance excluded during the close
    wait: 14 days
    stop_if: "update" tickets up by more than 30%
  - name: ring-3-all           # the rest
enforcement: deadline 30 days after the ring opens, forced restart with 24 h notice
rollback: no version rollback, so stop the ring and document a workaround
```

An important difference with a configuration profile: a major macOS version cannot be uninstalled. "Rollback" means **stopping the next rings** and giving a workaround to the devices already upgraded. That is why rings 0 and 1 are longer.

#### Step 3: enforcing the date without brutality

With <span class="term" data-term="declarative-device-management">declarative device management</span>, the MDM sends the target version and a deadline; the Mac warns the person, then installs at the set time.

``` { .json .ex-ref title="Reference · enforced update declaration (Apple documentation structure, to check)" }
{
  "Type": "com.apple.configuration.softwareupdate.enforcement.specific",
  "Identifier": "com.acme.example.macos-major",
  "Payload": {
    "TargetOSVersion": "26.1",
    "TargetLocalDateTime": "2026-11-20T19:00:00"
  }
}
```

Example version number. The date falls on a weekday evening, never before a weekend, and after the message that announces the deadline.

#### Step 4: the success criteria

| Indicator | Where I read it | Example target |
|---|---|---|
| share of the fleet on the new version | MDM or osquery (`os_version`) | 95% on 15 December |
| upgrade-related tickets per ring | ticketing tool, dedicated label | under 10% of upgraded devices |
| devices with a failed installation | MDM report | under 2% |
| guardrail: logins refused by conditional access | identity provider logs | no increase |

[Take with caution: example targets, to set with security and according to fleet size]

#### What a Workplace Engineer adds

- **Communication in three steps**: announcement with the schedule, reminder in the ring's week, message the day before the deadline, each with the link to the article that answers frequent questions.
- **Ring 1 volunteers** get a direct channel; their feedback feeds the knowledge base before ring 2.
- A **review** at the end, with the numbers, to shorten the freeze next time.

#### Possible oral answer

> "On release day, I defer the update in the MDM so nobody starts it alone. I build a compatibility matrix of critical tools, the EDR first. Then four rings, with stop criteria written beforehand, longer at the start because a major version cannot be uninstalled: my rollback is stopping the rings and documenting a workaround. I then enforce a date through declarative management, on a weekday evening, after three messages. I follow the share of the fleet upgraded and the tickets per ring, with access refusals as the guardrail."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the critical tools, the MDM's capabilities, the periods to avoid (finance closing) and the available volunteers clarified | /5 |
| Technical reasoning | freeze on release day, compatibility matrix, dated rings, date enforced through declarative management | /5 |
| Security and risk management | stop criteria written beforehand, rollback explained (stopping the rings and a workaround), EDR prerequisite, a deadline that respects the closing | /5 |
| Communication and prioritization | three-step communication, volunteers' feedback fed into the knowledge base, indicators with a guardrail | /5 |
| **Total** | | **/20** |

**Read next**: [Patching: cadence and deadlines](../../knowledge/workplace.md#patching-cadence-and-deadlines), [Rollout rings](../../knowledge/workplace.md#rollout-rings), [Apple declarative device management](../../knowledge/workplace.md#apple-declarative-device-management), [Progressive deployment](../../knowledge/livraison.md#progressive-deployment)

## Exercise 6. Responding to a compromised account

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** In the middle of the night, an alert says that the account of grace, an accountant, is being used from the other side of the world. A rule has just been created in her mailbox to send her invoices to an outside address: someone is preparing a fraud. I am on call. First I block the attacker, then I keep the evidence, then I find out what they did.

**Words to know.**

- **Compromised account**: an account someone else has taken control of.
- **Impossible travel**: two logins too far apart for the time between them, like Lyon then another continent 40 minutes later.
- **MFA fatigue**: the attacker, who already has the password, sends dozens of approval requests to the victim's phone, until she taps "approve" out of weariness or by mistake.
- **Session**: being already logged in. Changing the password does not log out someone who is already logged in.
- **OAuth consent**: a permission given to an application to read the mailbox, without needing the password.
- **Contain**: cut the attacker's access right away, before even investigating.

!!! noob "As noob"
    A burglar made a copy of my keys. Changing the lock of the front door (the password) is not enough if they are already inside (an open session), if they left a window open (an authorized application), or if they asked the post office to forward my mail to them (the forwarding rule). **I close every way in first, then I look at what was stolen.**

**What the interviewer looks at.** The order: contain, then keep the evidence, then investigate. And the classic trap: believing a password change is enough.

### Statement

Tuesday, 2:10 a.m. The identity provider's alert reports a login to grace's account, an accountant, from another continent, 40 minutes after her last login from Lyon. The log shows twenty refused MFA notifications between 1:55 and 2:02, then one accepted. At 2:18, a rule in grace's mailbox forwards to an outside address every message containing "invoice". I am on call. When I look at a log, the interviewer tells me what it shows.

**What I am asked for**, in 45 minutes:

1. The timeline of the first hour, out loud: what I do, and why in that order.
2. A Python containment script, run on grace's account. An admin client `workplace` already exists: it wraps the APIs of the identity provider, the mail system, the audit logs and the ticketing tool.
3. What I do not do, and what follows after the first hour.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is there a runbook, and who is on call in security?" (A runbook exists, but nobody has ever rehearsed it. Security has an on-call person reachable by phone, who leads the investigation.)
- "Do I have the rights to suspend the account and revoke sessions, or must I wake someone up?" (Yes, my admin role lets me suspend, revoke sessions, and remove MFA factors, OAuth consents and mailbox rules.)
- "How long are login and mail logs kept?" (30 days for logins, 90 days for mail.)
- "Which MFA does grace use, and how do I reach her?" (A notification to accept on her phone, like all of finance. Her phone number is in the directory.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. The three signals point the same way: I ask myself what a mistake costs in each direction (suspending a healthy account, or waiting on a stolen one).
    2. Changing the password logs nobody out. I list every door the attacker keeps: sessions, tokens, added MFA method, OAuth consents, forwarding rule.
    3. I keep the order contain, preserve, investigate, and I ask myself through which channel to warn grace without the attacker reading it.

### Expected answer

#### Reading the signals

Three signals point the same way:

- <span class="term" data-term="impossible-travel">impossible travel</span>: Lyon, then another continent 40 minutes later;
- <span class="term" data-term="mfa-fatigue">MFA fatigue</span>: twenty requests denied, then one approved, because grace wanted her phone to stop buzzing, or by mistake;
- a rule forwarding the invoices: the attacker is preparing a fraud, for example a fake change of a supplier's bank details.

I do not wait to be sure before acting. If I am wrong and suspend a healthy account, grace loses an hour of work. If I wait and the account really is stolen, the company can lose a wire transfer.

#### The first hour

``` { .text .ex-illus title="Illustration · response timeline" }
02:12  I open the incident, alert security on call, note every action with its time
02:15  account suspended (not deleted)
02:16  sessions and refresh tokens revoked, identity provider and mail
02:18  MFA method registered tonight removed; tonight's OAuth consents removed
02:20  forwarding rule deleted, screenshot and export of the rule kept
02:25  log export: logins over 7 days, sent messages, sharing, rules
02:40  scope: 3 messages read, none sent, 1 shared document viewed
03:00  check-in with security: no other account hit from the same IP address
08:30  grace called on her phone, identity checked per the procedure, new passkey registered
09:00  account reactivated; accounting told to check any change of bank details
```

#### The containment script

``` { .python .ex-bad title="Avoid" }
# Avoid: change the password and consider it done
def respond(email: str) -> None:
    workplace.idp.reset_password(email)
```

Open sessions stay valid, the application authorized through OAuth still reads the mailbox, the forwarding rule keeps sending the invoices. The attacker does not even need the new password.

``` { .python .ex-good title="Recommended · contain.py" }
--8<-- "workplace-engineer/06-contain-account/en/contain.py"
```

`workplace` is a fictitious client, passed as a parameter, that wraps the admin APIs, as on the Knowledge page; the tests swap in a fake that records every call. The real calls exist at the providers, for example:

``` { .http .ex-ref title="Reference · revoking sessions (Microsoft Graph and Okta, to check)" }
POST https://graph.microsoft.com/v1.0/users/grace@acme.example/revokeSignInSessions

DELETE https://acme.okta.com/api/v1/users/00u5grace/sessions?oauthTokens=true
```

#### What I do not do

| Reflex | Why I avoid it |
|---|---|
| delete the account | I erase evidence and break the sharing of her files |
| email grace on her mailbox | the attacker reads the message and knows they have been spotted |
| do everything alone without telling security | I can damage evidence or miss other affected accounts |
| reactivate with the same push-notification MFA | the same attack starts again the next night |

#### What follows, after the first hour

- With security: look for other accounts targeted from the same IP address or by the same phishing message.
- With accounting: check that no supplier's bank details were changed based on an email received this week.
- A blameless postmortem: grace is not the cause, push-notification MFA is. Actions: phishing-resistant MFA for finance first, an automatic alert on any new external forwarding rule.

#### What a Workplace Engineer adds

- The script above, **tested every quarter** on a fictitious account, like the emergency accounts: a runbook never practised does not work at 2 a.m.
- **Automatic external forwarding forbidden** by default in the suite, which removes this step from most incidents.
- A measure: the delay between the alert and session revocation, tracked incident after incident.

#### Possible oral answer

> "The signals agree, so I act without waiting to be sure. I contain first: suspend without deleting, revoke sessions and tokens, remove the MFA registered tonight, the OAuth consents and the forwarding rule. Changing the password alone is useless. Then I preserve: export the logs before they expire. Then the scope, with security, who leads the investigation. I warn grace by phone, not by email. I restore with a passkey, registered after the identity check procedure, and the postmortem targets push-notification MFA, not grace."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I read the three signals, I decide to act without waiting for certainty, and I get the runbook, rights, log retention and grace's MFA clarified | /5 |
| Technical reasoning | full containment in order: suspend, revoke sessions and tokens, remove tonight's MFA and consents, delete the rule, export the logs | /5 |
| Security and risk management | no account deletion, evidence kept before it expires, security alerted, return with a passkey and not the same push-notification MFA | /5 |
| Communication and prioritization | every action noted with its time, grace warned by phone, accounting alerted about bank details, a postmortem that targets the MFA and not grace | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/06-contain-account"></div>

**Read next**: [Compromised account: contain, then investigate](../../knowledge/workplace.md#compromised-account-contain-then-investigate), [The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [Roles during the incident](../../knowledge/incidents.md#roles-during-the-incident), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Phishing-resistant MFA](../../knowledge/workplace.md#phishing-resistant-mfa)

## Exercise 7. Choosing what to automate from a ticket export

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** The IT team says it is overwhelmed. I have the list of every help request of the quarter. I write a small script that shows where the time goes, then I pick the three things to automate first, and I say how many hours they will save.

**Words to know.**

- **Ticket**: a recorded help request, like "I have no access to the BI tool".
- **CSV export**: a text file where each line is a ticket, with columns separated by commas.
- **Median**: the middle value when the durations are sorted. It is more reliable than the average when a few tickets took hours.
- **Reopened ticket**: a ticket closed, then reopened because the problem was not really solved.
- **Repetitive task**: a task always done the same way, so a program can do it for me.

!!! noob "As noob"
    It is tidying a garage: I do not start with the most numerous items (the screws), but with those taking the most room (the bike, the boxes). Here, the room is the team's time. **I rank by hours spent, not by number of tickets.**

**What the interviewer looks at.** That I do not pick the most frequent category out of habit, and that I put a figure on the gain with written assumptions.

### Statement

The IT team at `acme.example` (4 people, 380 employees) says it is overwhelmed. I have the CSV export of last quarter's tickets: identifier, date, category, handling minutes, reopened or not.

``` { .text .ex-illus title="Illustration · first lines of the export" }
ticket_id,created_at,category,handling_minutes,reopened
T-10231,2026-07-01,application access,20,false
T-10232,2026-07-01,employee onboarding,125,true
T-10233,2026-07-02,MFA reset,,false
```

**What I am asked for**, in 45 minutes, in Python:

1. A script that reads the export and ranks the categories. Once the script is written, the interviewer shows me the table it produces on the full export.
2. The three automations I build first, with the reading of the table that justifies them.
3. The estimated gain in hours per quarter, compared with the cost of each automation.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Are the categories reliable, or picked at random by employees?" (Picked by the agent when closing the ticket: fairly reliable, but some overlap, and a few rows have none.)
- "Is handling time entered, or computed between opening and closing?" (Entered by the agent when closing, in `handling_minutes`; it is missing on a few rows.)
- "What is already automated, and what costs the company outside support, like a person blocked for a day?" (Nothing is automated: access, onboarding and hardware are done by hand. A person waiting for an access often stays blocked for half a day.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. The number of tickets does not say where the time goes: I ask myself which column of the file gives the real cost of each category.
    2. For each category, I compute total hours, the median and the reopen rate, and I plan for rows with no minutes or no category.
    3. A high reopen rate means the answer given does not fix the problem: I ask myself whether it is a gesture to automate or a cause to find, then I put a figure on the gain with written assumptions.

### Expected answer

#### Ranking by time spent, not by count

``` { .python .ex-bad title="Avoid" }
# Avoid: ranking by number of tickets only
from collections import Counter

counts = Counter(row["category"] for row in rows)
print(counts.most_common(3))
```

The count alone puts password resets on top, which take three minutes, and hides the "application access" category, which takes twenty and blocks the person for half a day.

``` { .python .ex-good title="Recommended · tickets_report.py" }
--8<-- "workplace-engineer/07-ticket-report/en/tickets_report.py"
```

#### The result and how to read it

| Category | Tickets over 3 months | Support hours | Median (min) | Reopened | Repetitive gesture? |
|---|---|---|---|---|---|
| application access | 410 | 137 | 20 | 6% | yes |
| hardware (screen, headset, cable) | 160 | 80 | 30 | 3% | yes |
| employee onboarding | 36 | 72 | 120 | 25% | yes |
| MFA reset | 170 | 23 | 8 | 2% | yes |
| Wi-Fi and network | 105 | 53 | 25 | 18% | no |
| other | 320 | 107 | 15 | 9% | to check |

Example figures. Three readings:

1. **Application access** weighs the most: 410 tickets at 20 minutes. The gesture is repetitive, so automatable: groups computed from the HRIS for obvious access, a form with the owner's approval for the rest.
2. **Employee onboarding** has only 36 tickets, but two hours each and a quarter reopened: every badly prepared onboarding also costs the person's first day. It is the best ratio, even with little volume.
3. **Wi-Fi and network** is not a repetitive task: 18% of tickets are reopened, so the answer given does not really fix the issue. It points to one hidden cause behind all these tickets, like a faulty Wi-Fi access point. ITIL calls that a "problem": I look for that cause and fix it once, instead of automating an answer that does not work.

The <span class="term" data-term="pareto-principle">Pareto principle</span> often holds: the first two or three categories make up half the time.

#### Costing the gain

| Automation | Hours per quarter today | Estimated share avoided | Hours saved per quarter | Estimated cost |
|---|---|---|---|---|
| computed groups and access form | 137 | 70% | 96 | 3 weeks |
| onboarding driven by the HRIS | 72 | 80% | 58, plus the joiners' first day | 5 weeks |
| hardware catalog with delivery | 80 | 50% | 40 | 2 weeks |

[Take with caution: estimated avoided shares, to measure afterwards; the gain for blocked employees is not counted]

Over a 13-week quarter, the three automations give back about 194 hours per quarter, a bit more than a month of one person's work, for 10 weeks of one-off work. The <span class="term" data-term="roi">return on investment</span> comes in under a year, and the time given back goes to the "other" category, which deserves a review.

#### What a Workplace Engineer adds

- I **fix the categories** before deciding: I reread 50 random tickets, and I merge overlapping categories.
- I measure afterwards: the same query on the next quarter, <span class="term" data-term="ticket-deflection">ticket deflection</span> per category, and satisfaction as a guardrail.
- I also look at what the table does not show: requests made by direct message, outside the ticketing tool.

#### Possible oral answer

> "I do not rank by number of tickets, but by time spent, and I look at the reopen rate. Application access weighs the most: it becomes computed groups and a form with approval. Onboardings are few but expensive, and they also cost the person's first day. Wi-Fi is not to automate: reopenings say there is a cause to find. I cost the gain in hours with written assumptions, compare it with the cost, and take the same measure the next quarter."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the reliability of categories, the origin of the minutes and what costs outside support (a blocked person) clarified | /5 |
| Technical reasoning | ranking by hours spent, median rather than mean, incomplete rows handled, reopens read correctly | /5 |
| Security and risk management | gain assumptions written down and flagged as estimates, categories checked on a sample before deciding, satisfaction as a guardrail | /5 |
| Communication and prioritization | three automations justified by the table, gain compared with cost, and the same measure rerun the next quarter | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/07-ticket-report"></div>

**Read next**: [Ticket queues, self-service portal and knowledge base](../../knowledge/workplace.md#ticket-queues-self-service-portal-and-knowledge-base), [ITIL 4: incident, request, problem, change](../../knowledge/workplace.md#itil-4-incident-request-problem-change), [Return on investment](../../knowledge/culture-entreprise.md#return-on-investment)

## Exercise 8. Designing SaaS offboarding with data transfer

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** grace is leaving the company. She uses about twenty applications, and some are not connected to the central account system. I plan how to close all her access at the time she leaves, without losing the files and tools the team still needs.

**Words to know.**

- **SaaS**: an application rented online and used in the browser, like a survey or BI tool.
- **SSO and SCIM**: with SSO, the application goes through the company's single login, so cutting the central account cuts access. With SCIM on top, the account in the application is also deactivated automatically. Without SSO, the person has a separate password that the central cut does not touch.
- **Sole administrator**: the only person allowed to manage the tool (add people, pay, export the data).
- **Legal hold**: an obligation, often tied to a lawsuit, to delete nothing.
- **Shadow IT**: a tool bought by a team without going through IT, often discovered in the expenses.

!!! noob "As noob"
    It is a colleague leaving who holds the keys of several cupboards. Before taking her key ring back, I collect the keys of the cupboards she is the only one to have a copy of. Otherwise the cupboard stays locked for everyone. **I transfer first, then I deactivate.**

**What the interviewer looks at.** That I think of the applications outside SSO, and of the case where the leaver is the only one who can administer a tool.

### Statement

grace leaves `acme.example` on 30 November; her manager is ada. She uses about twenty applications: the office suite, the ticketing tool, the BI tool, and a survey tool bought with a card, without SSO, of which she is the only administrator. I design the departure process for all applications, not just for her, while keeping the data the team needs.

**What I am asked for**, in 30 minutes:

1. A classification of the applications by case, with what happens at departure for each.
2. A Python function that builds the ordered offboarding plan from the inventory, and the plan it produces for grace.
3. What happens to her files, her mailbox and her licences, and how I check that no active account remains.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is there an inventory of applications, with SSO, SCIM and the owner for each?" (Yes, a spreadsheet kept by IT. The office suite and the ticketing tool have SSO and SCIM, the BI tool SSO only. The survey tool was added when it was found in the expenses.)
- "What is the retention policy, and is a legal hold in progress?" (An account is kept 60 days after the departure, then archived and deleted. No legal hold covers grace, but the process must check it for every departure.)
- "Who receives the files and the mailbox: the manager, or a person designated by HR?" (The manager, here ada. The policy limits mailbox access to a few weeks, because it may contain private or HR exchanges.)
- "At what time must access be cut?" (On 30 November at 6 p.m., at the end of her last day.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. I first sort the applications by what cutting the central account really does in each one: with SSO and SCIM, with SSO only, without SSO.
    2. I ask myself what happens if grace is the only person who can administer a tool, and I order that before any deactivation.
    3. I think about the data (files, mailbox, licences), the legal hold to check, then how to prove at D+1 that no active account is left.

### Expected answer

#### Sorting applications by case

| Case | Example | What happens at departure |
|---|---|---|
| SSO and SCIM | office suite, ticketing tool | the identity provider deactivates the account and frees the licence |
| SSO without SCIM | BI tool | no more login possible, but the account and licence remain: deactivation task |
| no SSO | survey tool | grace can still log in with her password: closing task, before the departure time if possible |
| the person is the only owner or administrator | survey tool, BI dashboards | deactivating first would lose administration: **transfer before deactivating** |

#### Planning in the right order

``` { .python .ex-bad title="Avoid" }
# Avoid: deactivate everything at once, without looking at who owns what
def offboard(email: str) -> None:
    for app in inventory.apps_of(email):
        app.deactivate(email)
```

If grace is the only administrator of the survey tool, deactivating her first leaves a paid tool that nobody can administer, with the customer list inside; the vendor will ask for weeks of proof before giving access back.

``` { .python .ex-good title="Recommended · offboarding_plan.py" }
--8<-- "workplace-engineer/08-offboarding-plan/en/offboarding_plan.py"
```

Example plan produced for grace:

``` { .text .ex-illus title="Illustration · grace's departure plan" }
--8<-- "workplace-engineer/08-offboarding-plan/en/output.txt"
```

#### The data

- **Files**: ownership goes to the manager within the week; the suite does it in bulk (ownership transfer in Google Workspace, OneDrive access in Microsoft 365).
- **Mailbox**: automatic reply and delegated access for a few weeks, limited to what the policy allows, because it can hold private or HR exchanges.
- **Not just a technical step**: giving ada access to grace's mailbox and files means giving access to personal data. What the manager may see, for how long, and on what basis, is written in the policy approved by HR, legal and the data protection officer, and announced to employees. I never widen access case by case on a simple request: a request outside the policy (reading all of grace's old mail) goes to HR and legal, with a written trace.
- **Retention**: a <span class="term" data-term="legal-hold">legal hold</span> suspends any deletion; the plan checks it before D+60.
- **Licences**: an archive licence when the suite offers one, rather than a full licence for a suspended account.

#### What a Workplace Engineer adds

- The "only owner" case is handled **before** departures: a monthly alert lists applications with a single administrator, and I ask for a second one.
- The survey tool, discovered through spending, is <span class="term" data-term="shadow-it">shadow IT</span>: it gets a team owner, and I offer to connect it to SSO or replace it.
- The D+1 check becomes an indicator: departures with at least one active account left, kept at zero.

#### Possible oral answer

> "I sort applications into four cases: SSO and SCIM, SSO only, no SSO, and only owner. The trap is the last one: I transfer administration before deactivating, otherwise the tool becomes orphaned with customer data inside. At the departure time, I suspend and revoke, SCIM deactivates what it can, tasks cover the rest. Files go to the manager, the mailbox is shared for a few weeks within the policy, and I check for a legal hold before deleting. A D+1 check confirms nothing is left."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the inventory, the retention policy, the legal hold, the data recipient and the departure time clarified | /5 |
| Technical reasoning | four clearly separated cases, an ordered plan that transfers administration before deactivating, tasks for applications without SCIM or SSO | /5 |
| Security and risk management | all access closed at the set time, mailbox access limited by the policy, legal hold checked before any deletion | /5 |
| Communication and prioritization | manager told about the file transfer, a D+1 check, a monthly alert on applications with a single administrator | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/08-offboarding-plan"></div>

**Read next**: [Departure: retaining and transferring data](../../knowledge/workplace.md#departure-retaining-and-transferring-data), [SaaS sprawl and shadow IT](../../knowledge/workplace.md#saas-sprawl-and-shadow-it), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis)

## Exercise 9. Managing identity provider groups in Terraform

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** Access groups (which team has access to which application) are created by hand in the Okta console. Nobody knows who decided what, and a group has already been deleted by mistake. I propose to describe these groups in code files, reviewed by a colleague before each change, like an application's code.

**Words to know.**

- **Group**: a set of people, here a team. Giving an application to a group gives it to all its members.
- **Terraform**: a tool that reads a file describing what must exist ("the team-core group, with the bi application") and makes the changes so that reality matches.
- **Plan**: the list of what Terraform will create, change or destroy, shown before acting.
- **Merge request and CI**: the change proposal, reviewed by a colleague, and the automatic checks run on it.
- **Import**: telling Terraform "this group already exists, take it over as it is" instead of creating it again.
- **Drift**: a change made by hand in the console, which the code does not know about.

!!! noob "As noob"
    It is a wedding seating plan written on paper, instead of moving chairs around at random. Everyone sees who sits where, and any change goes through the plan. Before changing, I see the exact list of what will move, and a rule refuses removing a whole table. **Access is written down and reviewed, and a deletion never goes through silently.**

**What the interviewer looks at.** That I do not list people by hand, that I block accidental deletions, and that I take over what exists without cutting access.

### Statement

Okta groups and application assignments are created by hand in the console: nobody knows why `team-core` has access to the BI tool, and an administrator deleted a group by mistake last month. I propose moving team groups and their applications to Terraform, with a review that prevents an accidental deletion. To start, two teams: `team-core` uses the expense tool (`expenses`) and the BI tool (`bi`); `team-data` uses the same, plus the data warehouse (`warehouse`).

**What I am asked for**, in 45 minutes:

1. The Terraform code: one group per team, its membership, and its applications.
2. The CI pipeline that produces the plan in every merge request and applies it after review.
3. The check that blocks an accidental deletion.
4. How I take over the existing groups, and how I detect a change made by hand in the console.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which HRIS attribute reaches the identity provider for the team?" (`department`, filled by the HRIS as in [exercise 1](#exercise-1-automating-joiners-and-leavers-from-the-hris).)
- "Who must review an access change: the IT team alone, or the application owner too?" (The IT team reviews every change; the application owner must also review when their application changes.)
- "What about groups already created by hand: import them, or recreate them?" (My call, but they carry the current access: no outage is acceptable during the takeover.)
- "Where does the code live, and with which CI?" (In a GitLab project, with GitLab CI; Terraform 1.9 and the Okta provider.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. I never list people by hand: I ask myself which attribute coming from the HRIS can fill each group on its own.
    2. I describe the teams in a single table and generate one group, its rule and its assignments per team, then I have a plan produced in every merge request.
    3. I ask myself what prevents an accidental deletion, including a rename that Terraform reads as "destroy then recreate", and how to take over existing groups without cutting access.

### Expected answer

#### The code

``` { .hcl .ex-bad title="Avoid" }
# Avoid: one block copied per team, people listed by hand
resource "okta_group" "team_core" {
  name = "team-core"
}

resource "okta_group_memberships" "team_core" {
  group_id = okta_group.team_core.id
  users    = ["00u1ada", "00u2grace"]
}
```

What happens: the list does not follow departures or team changes, and each new team adds a copied block, so one more copy error.

``` { .hcl .ex-good title="Recommended · teams.tf" }
--8<-- "workplace-engineer/09-terraform-groups/en/teams.tf"
```

To keep it short, I do not show here the blocks that find each application by its name (`data "okta_app_saml"`): they are in the `apps.tf` file of the runnable exercise. The `terraform validate` command checks that the names used really exist in the Okta provider 4.20.0, without needing a real Okta account. It does not prove the result does what I want: that is still to check in the documentation.

#### The review in the CI

Every merge request runs a <span class="term" data-term="terraform-plan">plan</span>. A colleague reviews the summary, and an automatic check blocks any deletion of a group or a rule.

``` { .yaml .ex-good title="Recommended · .gitlab-ci.yml" }
--8<-- "workplace-engineer/09-terraform-groups/en/.gitlab-ci.yml"
```

Two technical details of the file, for anyone who wants to reproduce it. The check runs in a separate step, with a Python image, because the `hashicorp/terraform` image does not contain Python. And that image starts `terraform` as soon as it launches: the line `entrypoint: [""]` turns this off, so GitLab can run the script's commands one by one. The image version numbers are examples.

``` { .python .ex-good title="Recommended · check_plan.py" }
--8<-- "workplace-engineer/09-terraform-groups/en/check_plan.py"
```

A less visible trap: if I rename a team in the file (for example `team-core` to `team-platform`), Terraform does not understand it is the same one. It plans to destroy the old group and then create a new one. In between, the whole team loses its access. So the check blocks this case too. To rename without destroying anything, I add a `moved` block, which tells Terraform "this is the same group, under a new name".

#### Taking over the existing setup and watching drift

- Groups created by hand are **imported** (`import` blocks, Terraform 1.5 and later), not recreated: recreating changes their identifier and breaks the assignments.
- A nightly `terraform plan` reports <span class="term" data-term="configuration-drift">drift</span>: a group changed in the console shows up as a change to apply.
- Console rights are reduced for objects managed by Terraform; the Terraform token lives in a secret manager.

#### What a Workplace Engineer adds

- A `CODEOWNERS` file that adds the application owner as a mandatory reviewer when their application changes.
- A **trial in a test organization** of the identity provider, with fictitious accounts, for rule changes.
- An indicator: the share of groups and assignments managed as code, and the number of drifts detected per week.

#### Possible oral answer

> "I describe the teams in a single table, and Terraform creates one group per team, a rule that fills it from the HRIS attribute, and the application assignments to the group. Never a list of people. Every MR produces a plan, reviewed by a colleague, and a script blocks any group deletion, which also catches clumsy renames. Existing groups are imported, not recreated. A nightly plan detects changes made by hand in the console."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the HRIS attribute, the mandatory reviewers, the fate of existing groups and the CI tool clarified | /5 |
| Technical reasoning | one team table, groups filled by rule, assignments per group, a plan in every MR, `import` and `moved` blocks | /5 |
| Security and risk management | a check that blocks any deletion or recreation, token in a secrets manager, console rights reduced, drift detected every night | /5 |
| Communication and prioritization | a no-outage takeover presented in steps, the application owner as mandatory reviewer, coverage and drift indicators | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/09-terraform-groups"></div>

**Read next**: [Configuration in Git](../../knowledge/workplace.md#configuration-in-git), [Groups, roles and access reviews](../../knowledge/workplace.md#groups-roles-and-access-reviews), [Secret managers](../../knowledge/securite.md#secret-managers-for-machines-and-for-humans), [Modeling permissions: RBAC](../../knowledge/securite.md#modeling-permissions-rbac-abac-rebac)

## Exercise 10. Hardening an inherited Google Workspace tenant

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** I join a 400-person company whose mail, files and calendars are on Google Workspace. The company account was set up quickly six years ago, with many settings far too open. I propose a three-month plan to secure it, without blocking the teams' work.

**Words to know.**

- **Tenant**: the company's space at Google, with all its accounts and settings.
- **Super administrator**: an account that can do everything. The more there are, the easier it is to steal just one.
- **2-Step Verification**: Google's name for MFA.
- **OU** (organizational unit): a folder of accounts that get the same settings.
- **SPF, DKIM and DMARC**: three domain settings that stop a stranger from sending mail pretending to be `@acme.example`. SPF lists the servers allowed to send, DKIM signs each message, and DMARC says what to do with a message that fails (nothing, send it to spam, or reject it) and sends reports.
- **Vault**: Google's tool that keeps mail for as long as the law requires.

!!! noob "As noob"
    It is taking over a house where many flatmates have lived. I first walk around to count the copies of keys in circulation, then I change the most important locks, and I only rearrange the rooms at the end. I warn the residents before each change. **I measure first, I close first what is most risky and least disruptive, and I cut nothing without warning.**

**What the interviewer looks at.** The order of the steps and why, and that I do not break legitimate mail (payroll, for example) while tightening DMARC.

### Statement

I join `acme.example`, 400 employees, everything on Google Workspace. The tenant was set up quickly six years ago: 9 super admins, 2-step verification "recommended" but not enforced, one OU per team (31 OUs), external sharing open to everyone, no rule on third-party apps, SPF published but neither DKIM nor DMARC, no Vault rule. My manager asks for a three-month plan that does not block the teams' work. When I say what I measure, the interviewer gives me the figures.

**What I am asked for**, in 30 minutes, orally with a document:

1. What I measure before changing anything.
2. The three-month plan, week by week, with the reason for the order.
3. How I move DMARC to reject without blocking a legitimate sender.
4. How I measure the result, and when I slow down.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which tools send mail on behalf of the domain?" (The marketing email tool, the payroll platform, customer support; nobody has the full list.)
- "Which partners do we share documents with?" (An accounting firm and two agencies.)
- "Has legal set retention periods, and is there a dispute in progress?" (5 years for mail, and no dispute in progress.)
- "Which Google Workspace edition?" (An edition that includes Vault.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. I change nothing before measuring: I list the figures I record in the first week to get a baseline.
    2. I order the actions by risk reduced over disruption caused: I ask myself what closes a lot of risk while bothering few people, and what first needs an approved path to be opened.
    3. DMARC moves to reject in steps: I ask myself what the `p=none` reports teach me about legitimate senders, like the payroll platform, and which written criterion moves me to the next step.

### Expected answer

#### 1. Measure before changing

I do not start by clicking: I write the audit script from [Hardening a tenant](../../knowledge/workplace.md#hardening-a-tenant-the-checklist) and record the baseline.

``` { .text .ex-illus title="Illustration · baseline recorded in the first week" }
super admins                                         9
active accounts without 2-step verification        143 / 400
connected third-party apps                          212, of which 38 with Gmail access
files shared "anyone with the link"                6,400, of which 310 in Finance and HR
automatic forwarding rules to outside addresses      17
senders seen in DMARC reports                        to measure (no DMARC yet)
```

#### 2. The three-month plan

| Week | Action | Why in this order |
|---|---|---|
| 1 | super admins cut from 9 to 3, delegated roles (help desk, devices) for the others, security keys for the 3 | it is the biggest risk for the fewest people disrupted |
| 1 | DKIM turned on, DMARC published with `p=none` and reports | breaks nothing, and starts collecting the senders |
| 2 to 4 | 2-step verification enforced in waves of OUs, with a two-week enrollment period and an article | 143 people to support, the helpdesk has to absorb it |
| 2 | automatic forwarding to outside addresses blocked; the 17 existing rules reviewed one by one with their owner | classic exfiltration technique; some rules may be legitimate |
| 3 to 6 | third-party apps: the most used classified "trusted", then the others blocked with a way to request them | blocking everything at once would break tools the teams depend on |
| 4 to 8 | external sharing set to warn by default, forbidden for Finance and HR, trusted domains for the three partners; the 310 sensitive public links reviewed with their owners | open an approved path before closing |
| 6 to 10 | DMARC: each legitimate sender added to SPF or signed with DKIM, then `p=quarantine` at 25 %, 100 %, then `p=reject` | the reports tell who would break |
| 8 | 5-year Vault rule on mail, approved in writing by legal; former employees' accounts suspended with an archive licence | a rule that deletes cannot be undone |
| 10 to 12 | OUs reorganized by settings need (Employees, Finance and HR, Contractors, Service accounts, Former employees), teams become groups | the riskiest for inherited settings: done once everything else is stable |

Every change goes to a pilot OU first (the IT team and volunteers), like an MDM profile ([Rollout rings](../../knowledge/workplace.md#rollout-rings)), and is announced beforehand, with an article.

#### 3. DMARC without breaking sending

Avoid: publishing `p=reject` in the first week. Payslips, sent by the payroll platform on behalf of `paie@acme.example`, would be rejected on payday.

``` { .text .ex-bad title="Avoid" }
; Avoid: immediate reject without reading a single report
_dmarc.acme.example.  TXT  "v=DMARC1; p=reject"
```

``` { .text .ex-good title="Recommended · successive versions of the record" }
; Good: weeks 1 to 6, monitoring and aggregate reports
_dmarc.acme.example.  TXT  "v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.example"
; Good: week 7, a share of failing mail sent to spam
_dmarc.acme.example.  TXT  "v=DMARC1; p=quarantine; pct=25; rua=mailto:dmarc-reports@acme.example"
; Good: week 10, once 99 % of legitimate mail has passed DMARC for two weeks
_dmarc.acme.example.  TXT  "v=DMARC1; p=reject; rua=mailto:dmarc-reports@acme.example"
```

The criterion for moving to the next step is written beforehand: at least 99 % of legitimate mail passes DMARC in the reports, over two weeks [Take with caution: example threshold].

#### 4. Measure afterwards

I rerun the audit every month with the same script, and I present the same lines as the baseline. Guardrail: the number of tickets caused by the changes, and partner complaints; if they spike, I slow down the next wave.

#### What a Workplace Engineer adds

- A short document for the technical committee at the start, with the plan, who will be disrupted, and the rollback for each step ([Presenting to a technical committee](../../knowledge/workplace.md#presenting-to-a-technical-committee-or-an-architecture-review)).
- A level 1 procedure for each change ("a partner no longer receives our documents", "I cannot sign in without 2-step verification") before the launch, not after.
- Release tracks: the IT team on Rapid Release, to see new features before employees do.

#### Possible oral answer

> "I start by measuring with a script on the Directory API: super admins, accounts without 2-step verification, third-party apps, public links. Then I order by risk reduced over disruption caused: super admins and DKIM in the first week, DMARC in monitoring mode to discover the senders, 2-step verification in waves, automatic forwarding blocked. Then third-party apps and external sharing, opening an approved path before closing. DMARC moves to reject in steps, on a written criterion. Vault with legal's approval, and I keep the OU reorganization for the end, because it changes the most settings at once. Everything goes through a pilot OU, and I measure again every month."

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the domain's senders, the partners, retention periods and the edition clarified, and I measure before changing | /5 |
| Technical reasoning | a justified week-by-week plan, DMARC in steps with a numeric criterion, OUs reorganized last, external sharing and third-party apps with an approved path | /5 |
| Security and risk management | super admins reduced and protected first, external forwarding blocked, Vault rule approved by legal, a pilot OU for every change | /5 |
| Communication and prioritization | announcement before each change, level 1 procedure ready before launch, a short document for the technical committee, monthly re-measure with a guardrail | /5 |
| **Total** | | **/20** |

**Read next**: [Google Workspace in depth](../../knowledge/workplace.md#google-workspace-in-depth), [Gmail: authenticating the domain](../../knowledge/workplace.md#gmail-authenticating-the-domain-and-blocking-phishing), [Vault](../../knowledge/workplace.md#vault-retention-and-legal-holds), [Third-party apps, Context-Aware Access and the alert center](../../knowledge/workplace.md#third-party-apps-context-aware-access-and-the-alert-center)

## Exercise 11. Diagnosing a DNS, Wi-Fi or VPN problem

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** On Monday morning, at the Lyon office, several employees write to support: "the internet is down". In reality, some sites open and others do not. I must find on which floor of the network the outage sits, with a few simple commands, instead of rebooting the Wi-Fi access point at random. The interviewer then gives me two other versions of the outage.

**Words to know.**

- **IP address**: the computer's number on the network, like `10.20.4.57`. Without a valid IP address, the computer cannot talk to anyone.
- **DHCP**: the network service that automatically gives each device that connects an IP address, the gateway's address and the DNS server's address. A Mac that received nothing gives itself an address in `169.254.x.x`, which leads nowhere.
- **Gateway**: the exit door from the local network to other networks and to the internet, usually the office router or firewall, or the home box.
- **DNS**: the directory that turns a name (`wiki.corp.acme.example`) into an IP address. The **resolver** is the DNS server my computer asks.
- **Layer 3**: in the layered view of networks, the floor of IP addresses and routes. "L3 reflexes" are the checks at that floor: do I have an address, a gateway, a route to the destination?
- **Split-tunnel VPN**: the VPN links my computer to the company network; with a split tunnel, only the traffic to company networks goes through the tunnel, the rest leaves directly through the home box.
- **ping and traceroute**: `ping` asks an address "are you there?"; `traceroute` shows each router crossed on the way to it.

!!! noob "As noob"
    It is a parcel that does not arrive. Before blaming the carrier, I check in order: do I have an address (otherwise nobody can deliver to me), is my street served (the gateway), does the directory give the courier the right address (DNS), and does the courier take the right road (routes, VPN). **I check floor by floor, from the bottom up, and I stop at the first floor that fails.**

**What the interviewer looks at.** That I narrow the problem down before acting (who, where, since when, which sites), that I test by IP address and then by name to separate the network from DNS, and that I read the command outputs instead of guessing.

### Statement

Monday 9:20 a.m., at the Lyon office of `acme.example` (80 people on site). Over the weekend, a contractor replaced the Wi-Fi access points and created a new network, `acme-staff`. Since this morning, grace writes: "the internet is down". Support confirms: webmail and public sites open, but the internal wiki `wiki.corp.acme.example` and the internal expenses tool show "Server not found". Remote employees, connected to the VPN, have no problem. I can run commands on grace's Mac; when I run a command, the interviewer shows me the output.

Then the interviewer adds two variants, each to be handled as a new incident:

- **Variant A**: ada, working from home, is connected to the VPN. The wiki's name resolves fine, but the page never loads. Her remote colleagues have no issue.
- **Variant B**: at the office, from 10 a.m., everyone who arrives sees the Wi-Fi as "connected", but nothing works, neither webmail nor the wiki. People who arrived earlier work normally.

**What I am asked for**, in 30 minutes, orally with a terminal:

1. My approach, floor by floor, with the commands I run and what I expect from each.
2. The cause and the fix for the starting case and for each variant.
3. What I put in place so that support finds it alone next time.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Who is affected: the whole office, one floor, a single Wi-Fi network, or remote people too?" (The whole office, on `acme-staff`; remote work over VPN is fine.)
- "What changed recently?" (The access points and the new `acme-staff` network, this weekend, by the contractor. Nothing else announced.)
- "Which sites fail exactly: all of them, or only internal names?" (Only names under `corp.acme.example`.)
- "Who runs internal DNS and the office DHCP?" (Internal DNS runs on two servers, `192.168.1.10` and `192.168.1.11`, in the server network `192.168.1.0/24`, which dates back to the company's creation. The Wi-Fi DHCP lives in the office firewall, configured by the contractor.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. Public sites open: so the Mac has an address and a way out to the internet. I ask myself what separates an internal name from a public one, and who can answer for each.
    2. I look at which DNS server the Mac asks (the `SERVER` line of `dig`, or `scutil --dns`), then who gave it that server: the DHCP of the new network.
    3. For variant A, I compare the wiki's address with the address of ada's home network. For variant B, I look at the Mac's IP address: an address in `169.254` means DHCP gave nothing, and I ask myself what DHCP still has left to hand out.

### Expected answer

#### The approach: from the bottom up

1. **Scope**: the whole office, a single Wi-Fi network, only internal names, since the access point change. Public sites open, so the address, the gateway and the internet exit work. I suspect DNS, but I check it instead of assuming it.
2. **Each floor has its command**, and I stop at the first one that fails:

```mermaid
flowchart TD
    A["Does the Mac have a valid IP address?"] -->|"no, 169.254.x.x"| A1["DHCP: network, lease, addresses left"]
    A -->|"yes"| B["Does the gateway answer ping?"]
    B -->|"no"| B1["Wi-Fi, access point, local network"]
    B -->|"yes"| C["Does a public address answer, by its IP?"]
    C -->|"no"| C1["Internet exit, firewall"]
    C -->|"yes"| D["Does the name resolve, and through which DNS server?"]
    D -->|"no"| D1["DNS: resolver handed out, internal zone"]
    D -->|"yes"| E["Is the route to the address the right one?"]
    E -->|"no"| E1["Routes, VPN, overlapping networks"]
    E -->|"yes"| F["Above: firewall, proxy, application"]
```

``` { .bash .ex-ref title="Reference · the command for each floor (macOS)" }
# Example: the Mac's IP address on Wi-Fi, then everything DHCP gave it
ipconfig getifaddr en0
ipconfig getpacket en0
# Example: does the gateway answer? does a public address answer, without going through DNS?
ping -c 3 10.20.4.1
ping -c 3 1.1.1.1
# Example: does the name resolve, and which server answered?
dig wiki.corp.acme.example
# Example: the same question, asked directly to the internal DNS
dig @192.168.1.10 wiki.corp.acme.example +short
# Example: which way traffic to an address leaves, and which routers it crosses
route -n get 192.168.1.25
traceroute -n 192.168.1.25
```

`nslookup wiki.corp.acme.example` gives the same information as `dig`, in less detail; on Windows, `ipconfig /all` replaces `ipconfig getpacket`.

#### The statement's case: the new Wi-Fi hands out a public DNS

The first two floors pass: grace's Mac has the address `10.20.4.57`, the gateway and `1.1.1.1` answer. The third one fails:

``` { .text .ex-illus title="Illustration · dig on grace's Mac (real format, made-up values)" }
; <<>> DiG 9.10.6 <<>> wiki.corp.acme.example
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 41213
;; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1

;; QUESTION SECTION:
;wiki.corp.acme.example.        IN      A

;; Query time: 18 msec
;; SERVER: 8.8.8.8#53(8.8.8.8)
;; WHEN: Mon Dec 07 09:24:11 CET 2026
```

Two lines are enough: `status: NXDOMAIN` ("this name does not exist") and `SERVER: 8.8.8.8`. The Mac asked Google's public resolver, which does not know the `corp.acme.example` zone: that zone only exists on the two internal DNS servers. The same question asked directly to the internal DNS answers `192.168.1.25`. The DHCP packet confirms where the wrong resolver comes from:

``` { .text .ex-illus title="Illustration · ipconfig getpacket en0, excerpt (real format, made-up values)" }
yiaddr = 10.20.4.57
dhcp_message_type (uint8): ACK 0x5
server_identifier (ip): 10.20.4.1
lease_time (uint32): 0x93a80
subnet_mask (ip): 255.255.255.0
router (ip_mult): {10.20.4.1}
domain_name_server (ip_mult): {8.8.8.8, 8.8.4.4}
```

The contractor left the default resolvers of their template in the new network's DHCP. Employees on the VPN saw nothing, because the VPN client gives them the internal resolvers.

``` { .bash .ex-bad title="Avoid" }
# Avoid: working around it on each device by writing the address by hand
sudo sh -c 'echo "192.168.1.25 wiki.corp.acme.example" >> /etc/hosts'
```

What happens: the line fixes one name out of dozens of internal applications, on one Mac, and it stays there forever. The day the wiki changes address, those Macs break and nobody understands why.

``` { .text .ex-good title="Recommended · DHCP options of the acme-staff network (generic form, the syntax depends on the firewall)" }
# Good: DHCP hands out the internal resolvers, which also resolve public names
subnet              10.20.4.0/24
router              10.20.4.1
domain-name-servers 192.168.1.10, 192.168.1.11
domain-search       corp.acme.example
```

After the fix, I ask for a new lease on grace's Mac (turn Wi-Fi off and on), I flush the DNS cache (`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`), and I run `dig` again: `status: NOERROR`, `SERVER: 192.168.1.10`. Then I tell the office the Wi-Fi is fixed, and that turning Wi-Fi off and on again is enough.

**Risks.** With internal resolvers, the whole office depends on two servers: if both go down, no name resolves any more, not even public ones. So I keep two servers on two different machines, and a probe that watches them.

#### Variant A: the name resolves, but the page never loads

`dig` does answer `192.168.1.25` through the VPN resolver. But `ping 192.168.1.25` gets no answer, and the route shows the problem:

``` { .text .ex-illus title="Illustration · route -n get 192.168.1.25 on ada's Mac (real format, made-up values)" }
   route to: 192.168.1.25
destination: 192.168.1.0
       mask: 255.255.255.0
  interface: en0
```

Traffic leaves through `en0`, the home Wi-Fi, instead of the VPN interface (`utun3`, for example). ada's box uses the `192.168.1.0/24` network, the same as the company's server network. For the Mac, `192.168.1.25` is "right next door", on the home network: it never sends it into the tunnel. `traceroute -n 192.168.1.25` shows only stars, from the first hop.

The immediate fix: ada changes her box's address range (for example `192.168.50.0/24`), with support's help. The lasting fix: stop depending on such a common range. Either I renumber the server network into a range home boxes rarely use, or, better, I publish internal applications through <span class="term" data-term="ztna">ZTNA</span>, which gives access to each application by its name without adding any route on the device. I also count the "VPN connected but nothing works" tickets: if there are many, overlapping networks explain a good share of them.

#### Variant B: after 10 a.m., newcomers get no address

`ipconfig getifaddr en0` answers `169.254.33.7`: the Mac got no answer from <span class="term" data-term="dhcp">DHCP</span> and gave itself an address. In the firewall, the DHCP of the `acme-staff` network shows 253 leases handed out of 253: it has nothing left to give. The contractor kept a range of about 250 addresses (a `/24`) and a 7-day lease. Yet 80 people, each with a laptop and a phone, plus phones whose private Wi-Fi address changes regularly (each new address takes a new lease, to check depending on the iOS and macOS version), fill the range in one morning. The first arrivals have their lease; the next ones get nothing.

The fix: a bigger range (a `/22`, about 1,000 addresses), an 8-hour lease, personal phones sent to the guest Wi-Fi, and an alert when 80% of the range is handed out [example thresholds].

| Symptom | Where I look first | Likely cause |
|---|---|---|
| internal names fail, public sites fine, at the office only | `SERVER` line of `dig`, DHCP options | DHCP handing out a public resolver |
| name resolved, but nothing answers, remote over VPN | `route -n get`, home network | home network overlapping the company's |
| Wi-Fi "connected", `169.254` address, for the latest arrivals | DHCP leases | address range exhausted |
| everything fails, even `ping` to the gateway | Wi-Fi, access point, <span class="term" data-term="ieee-8021x">802.1X</span> certificate | Wi-Fi association refused or access point down |

#### What a Workplace Engineer adds

- **An article for level 1 support**: the four commands in order, what a normal output shows, and the symptom table. Support solves most cases alone.
- **A probe at the office** that resolves one internal name and one public name every minute, from the `acme-staff` network, with an alert: this Monday's outage would have been seen on Sunday evening.
- **A checklist after every network change**, required from the contractor: resolving an internal name, DHCP options, room left in the range, 802.1X login from a managed device.

#### Possible oral answer

> "I narrow it down first: the whole office, one Wi-Fi network, only internal names, since the access point change. Then I go up floor by floor: IP address, gateway, a public address by its IP, then DNS. dig answers NXDOMAIN, and above all the SERVER line says 8.8.8.8: the new DHCP hands out a public resolver that does not know our internal zone. I fix the DHCP options, not the devices one by one, and I check with dig. If the name resolves over VPN but nothing answers, I look at the route: often the home box uses the same network as our servers. If the latest arrivals get a 169.254 address, the DHCP range is full. Then an article for level 1 and a probe that resolves an internal name every minute."

:material-book-open-variant: Reference docs: [RFC 1035, Domain Names: Implementation and Specification](https://datatracker.ietf.org/doc/html/rfc1035) (1987); [RFC 2131, Dynamic Host Configuration Protocol](https://datatracker.ietf.org/doc/html/rfc2131) (1997); [BIND 9, manual pages including dig](https://bind9.readthedocs.io/en/latest/manpages.html) (accessed December 2026)
{ .doc-ref }

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get who is affected, where, since when and which sites, and I link the symptom to the weekend's access point change | /5 |
| Technical reasoning | I go up floor by floor (address, gateway, public IP, DNS, route), I read `status` and `SERVER` in `dig`, and I explain the three causes without guessing | /5 |
| Security and risk management | I refuse the `/etc/hosts` workaround, I keep two internal resolvers, and I propose ZTNA rather than widening the VPN routes | /5 |
| Communication and prioritization | I first fix the DHCP that hits 80 people, I tell the office the gesture to make, then I equip level 1 and monitoring | /5 |
| **Total** | | **/20** |

**Read next**: [Office network](../../knowledge/workplace.md#office-network), [Finding the cause: debugging methodically](../../knowledge/incidents.md#finding-the-cause-debugging-methodically), [Support tiers and escalation](../../knowledge/workplace.md#support-tiers-and-escalation), [Documenting for the helpdesk and for employees](../../knowledge/workplace.md#documenting-for-the-helpdesk-and-for-employees)

## Exercise 12. Understanding why our mail lands in Gmail spam

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** Since Monday, some of the company's customers who use Gmail find our invoices in their spam folder, and some do not see them at all. Accounting is worried: unread invoices mean late payments. I must understand why Gmail distrusts our mail, by reading a message's headers and the domain's DNS records, then fix it without opening the door to impersonators.

**Words to know.**

- **Mail headers**: the hidden technical lines above the message, which say which servers it went through and which checks it passed. In Gmail: the message menu, "Show original".
- **MX**: the DNS record that says where to deliver mail **addressed to** `acme.example`. It says nothing about who is allowed to send.
- **SPF**: the list, published in DNS, of servers allowed to send for a domain. It is checked against the envelope address (`Return-Path`), not against the displayed address.
- **DKIM**: a signature added to each message by the sending server; the `d=` field says which domain signs.
- **DMARC**: the rule published by the owner of the domain shown in `From:`. The message passes DMARC only if SPF or DKIM succeeds **for that same domain**; otherwise the domain says what to do (nothing, spam, reject).
- **Alignment**: the domain checked by SPF or DKIM being the same as the `From:` domain. An SPF pass for a vendor's domain does not count for `acme.example`.

!!! noob "As noob"
    It is a registered letter sent on behalf of the company by an agency. The recipient looks at the letterhead ("acme.example"), then at the stamp ("certified by the agency"). Both are genuine, but they do not speak for the same company: the company asked, through a public rule, that people distrust a letter in its name without its own stamp. **A check succeeding is not enough: it must succeed for the displayed domain.**

**What the interviewer looks at.** That I read the headers instead of guessing, that I understand alignment (the trap of this exercise), that I do not mix up MX and SPF, and that I do not "fix" it by weakening the domain's protection.

### Statement

`acme.example` sends its invoices through an online billing tool, `billing-saas.example`, from the address `factures@acme.example`. Last Thursday, the IT team moved DMARC from `p=none` to `p=quarantine`, as planned in the domain hardening plan. Since Monday, several Gmail customers find the invoices in spam. A customer forwards me the original of an invoice. I can run `dig` and read the billing tool's console; when I look at something, the interviewer tells me what I see.

Then two variants, each to be handled as a new incident:

- **Variant A**: a customer replies to an invoice and gets an error message: the address `factures@acme.example` does not exist.
- **Variant B**: a month later, replies from the customer support tool land in spam, right after marketing added a new email marketing tool to SPF.

**What I am asked for**, in 30 minutes:

1. The header lines I read, and what they say.
2. The DNS records I check, with the commands.
3. The cause and the fix for the starting case and each variant, and what I do about invoices already sent.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "What changed just before?" (DMARC moved to `p=quarantine` on Thursday. Nothing else on the IT side.)
- "Are all recipients affected, or mostly Gmail?" (Mostly Gmail; a few customers on other mail providers report nothing, without certainty.)
- "Which tools send on behalf of the domain, and does the billing tool sign with our domain?" (Google Workspace, the billing tool, the customer support tool and marketing's email tool. As for the signature, nobody knows.)
- "Does anyone read the DMARC reports?" (They arrive in a `dmarc-reports@acme.example` mailbox nobody opens.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. In the original message, I look for the `Authentication-Results` line added by Gmail: it gives the result of SPF, DKIM and DMARC, and for which domain each was checked.
    2. SPF and DKIM can both pass while DMARC fails. I compare the domain of `smtp.mailfrom` and of `header.d` with that of `header.from`.
    3. The fix happens in the billing tool: make it sign with the `acme.example` domain. For variant A, I look at what MX is for; for variant B, I count SPF's DNS lookups.

### Expected answer

#### Reading the headers

In "Show original", Gmail summarizes the three checks at the top of the page, then shows the full headers. The useful lines:

``` { .text .ex-illus title="Illustration · headers of the invoice received by the customer (real format of Gmail headers, made-up values)" }
Return-Path: <bounces+8812@mail.billing-saas.example>
From: Acme Billing <factures@acme.example>
DKIM-Signature: v=1; a=rsa-sha256; d=billing-saas.example; s=s1; ...
Authentication-Results: mx.google.com;
       dkim=pass header.i=@billing-saas.example header.s=s1;
       spf=pass (google.com: domain of bounces+8812@mail.billing-saas.example designates 198.51.100.24 as permitted sender) smtp.mailfrom=bounces+8812@mail.billing-saas.example;
       dmarc=fail (p=QUARANTINE sp=QUARANTINE dis=QUARANTINE) header.from=acme.example
```

I read three domains:

| Check | Result | Domain checked | Aligned with `From: acme.example`? |
|---|---|---|---|
| SPF | pass | `mail.billing-saas.example` (envelope address) | no |
| DKIM | pass | `billing-saas.example` (`d=` field) | no |
| DMARC | fail | `acme.example` | at least one of the two checks must be aligned |

The billing tool sends correctly, but under its own technical name. While DMARC was `p=none`, the failure changed nothing. Since Thursday, `acme.example` itself asks for failing mail to be sent to spam: Gmail obeys, and `dis=QUARANTINE` confirms it.

#### Checking the domain's DNS

``` { .bash .ex-ref title="Reference · reading the domain's records with dig" }
# Example: the domain's DMARC rule
dig +short TXT _dmarc.acme.example
# Example: the SPF list of allowed servers
dig +short TXT acme.example
# Example: the DKIM key of a selector, here the one the billing tool should use
dig +short TXT bill1._domainkey.acme.example
# Example: where mail addressed to the domain arrives
dig +short MX acme.example
```

``` { .text .ex-illus title="Illustration · answers obtained (made-up values)" }
"v=DMARC1; p=quarantine; rua=mailto:dmarc-reports@acme.example"
"v=spf1 include:_spf.google.com include:mail.billing-saas.example ~all"
(no answer for bill1._domainkey.acme.example)
1 smtp.google.com.
```

Nothing is wrong in these records: what is missing is the billing tool's DKIM signature on behalf of `acme.example`. Adding the tool to SPF is not enough, since SPF is checked against the envelope address, which stays at the tool. Almost all sending tools offer an "authenticated domain" setting (the name varies by tool, to check): they give two or three records to publish, and then sign with `d=acme.example`.

#### Fixing without weakening the domain

``` { .text .ex-bad title="Avoid · DNS zone of acme.example" }
; Avoid: opening SPF to any server on the planet
acme.example.  TXT  "v=spf1 +all"
```

What happens: DMARC still fails, since the problem is alignment and not the list; on top of that, anyone can now send a message that passes SPF for `acme.example`. Deleting the DMARC record would be a bad idea too: I lose the reports and the protection against impersonation, for all the domain's mail.

``` { .text .ex-good title="Recommended · DNS zone of acme.example (names given by the tool, to check in its console)" }
; Good: the billing tool signs with d=acme.example, thanks to its key published on our side
bill1._domainkey.acme.example.  CNAME  bill1.dkim.billing-saas.example.
bill2._domainkey.acme.example.  CNAME  bill2.dkim.billing-saas.example.
; Good: the envelope address moves under our domain, so SPF aligns too
bounces.acme.example.           CNAME  bounces.billing-saas.example.
```

After publishing, the tool checks the records, I send a test invoice to a Gmail mailbox, and I read `Authentication-Results` again: `dkim=pass header.i=@acme.example`, `dmarc=pass`. I keep `p=quarantine`.

And if the fix takes several days (the billing tool has to open a ticket with its vendor, for example)? I can move DMARC back to `p=none` **for a written period**, with accounting and security agreeing, rather than leave invoices in spam. It is an <span class="term" data-term="accepted-risk">accepted risk</span>, dated, with the return date to `p=quarantine` noted in the ticket.

For invoices already sent: accounting pulls the list of invoices sent to Gmail addresses since Thursday, and sends them again once the signature is fixed, with a note for customers with a late payment.

#### Variant A: a customer cannot reply

The error message the customer received says `550 5.1.1 The email account that you tried to reach does not exist`. The <span class="term" data-term="mx-record">MX</span> record does point to Google (`smtp.google.com`): the message reaches Google Workspace, which finds no mailbox and no group `factures@acme.example`. The billing tool sends from that address, but nobody ever created it on the Google side. The fix: a Google group `factures@acme.example`, as a collaborative inbox, with accounting in it, and mail from outside allowed. The takeaway: **MX says where mail arrives; SPF, DKIM and DMARC say who may send**.

#### Variant B: SPF breaks after a tool is added

The headers of a reply from the support tool say `spf=permerror`. The SPF standard caps the number of DNS lookups made to evaluate the list at 10 (RFC 7208); each `include:` counts at least one, and vendors' `include:` entries contain more. With marketing's new tool, the list goes over the limit: SPF fails for **all** the domain's mail. Mail sent by Google or by the billing tool still passes DMARC thanks to its aligned DKIM; the support tool, which relies on SPF only, lands in spam. The fix: remove the `include:` entries of tools that no longer send, set up the support tool's aligned DKIM, and check the lookup count before every addition.

| Symptom | Line to read | Likely cause |
|---|---|---|
| `spf=pass`, `dkim=pass`, `dmarc=fail` | domains of `smtp.mailfrom`, `header.d`, `header.from` | third-party tool signing with its own domain |
| `spf=permerror` | `Authentication-Results`, count of `include:` | more than 10 DNS lookups in SPF |
| `dkim=fail (body hash did not verify)` | `DKIM-Signature` | message changed after signing (footer added by a gateway) |
| `550 5.1.1` error on a reply | MX, then the admin console | address never created on the receiving side |

#### What a Workplace Engineer adds

- **DMARC reports read** every week, through a tool that aggregates them: they would have shown the unaligned billing tool **before** the move to `p=quarantine`. That is the criterion the plan was missing.
- **A sender inventory** (tool, address used, SPF or DKIM aligned, owner), updated with every new tool; marketing no longer publishes an `include:` without review.
- **Google Postmaster Tools** to follow the domain's reputation and the spam complaint rate, which Google asks to keep below 0.3% (sender guidelines, to check).

#### Possible oral answer

> "I ask for the original of an invoice and I read Authentication-Results. SPF and DKIM pass, but for the billing tool's domain, not for acme.example: DMARC fails for lack of alignment. While we were on p=none, it did not show; since Thursday, we ourselves ask Gmail to send that mail to spam. I make the tool sign with our domain, by publishing its DKIM records, and I align the envelope address. I do not open SPF and I do not delete DMARC. If the fix drags on, I go back to p=none for a written period. I have the invoices sent since Thursday sent again, and I set up DMARC report reading before any tightening."

:material-book-open-variant: Reference docs: [RFC 7489, DMARC](https://datatracker.ietf.org/doc/html/rfc7489) (2015); [RFC 7208, SPF](https://datatracker.ietf.org/doc/html/rfc7208) (2014); [RFC 6376, DKIM](https://datatracker.ietf.org/doc/html/rfc6376) (2011); [Gmail, "Trace an email with its full header"](https://support.google.com/mail/answer/29436?hl=en) (accessed December 2026); [Google, "Email sender guidelines"](https://support.google.com/a/answer/81126?hl=en) (accessed December 2026)
{ .doc-ref }

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I link the start of the problem to the move to `p=quarantine`, and I separate receiving (MX) from sending (SPF, DKIM, DMARC) | /5 |
| Technical reasoning | I read `Authentication-Results`, I explain alignment with the three domains, and I find SPF's 10-lookup limit in variant B | /5 |
| Security and risk management | I refuse `+all` and deleting DMARC, and any return to `p=none` is dated, approved and tracked | /5 |
| Communication and prioritization | I handle the invoices first (signature, resending, note to customers), then the sender inventory and report reading | /5 |
| **Total** | | **/20** |

**Read next**: [Gmail: authenticating the domain and blocking phishing](../../knowledge/workplace.md#gmail-authenticating-the-domain-and-blocking-phishing), [Hardening a tenant: the checklist](../../knowledge/workplace.md#hardening-a-tenant-the-checklist), [Admin console, organizational units and groups](../../knowledge/workplace.md#admin-console-organizational-units-and-groups), [Exercise 10](#exercise-10-hardening-an-inherited-google-workspace-tenant)

## Exercise 13. A Mac no longer enrolls in the MDM

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** ada starts on Monday. Support prepared grace's old MacBook for her, grace having left last month: they erased it, as usual. But on first boot, the Mac does not show the company's management screen: it sets itself up like a personal Mac, with no enforced encryption and no applications. I must find out why, then the interviewer gives me three other versions of the outage, one of which hits the whole fleet.

**Words to know.**

- **MDM**: the tool that manages the company's Macs remotely (settings, applications, encryption, locking).
- **Apple Business Manager** (ABM): Apple's registry that says "this serial number belongs to acme.example, and it must go to this MDM server".
- **Setup Assistant**: the first-boot screens. A Mac tied to the company shows a "Remote Management" screen there and enrolls in the MDM without any way to refuse.
- **APNs** (Apple Push Notification service): Apple's service that wakes a Mac up to tell it "your MDM has a command for you". The MDM reaches it with a **push certificate**, valid for one year.
- **Releasing a device**: in ABM, permanently removing a serial number from the company's account. It is meant for a resale, and it cannot be undone.
- **HTTPS inspection**: a firewall or proxy that decrypts encrypted traffic to analyse it, by posing as the site being visited.

!!! noob "As noob"
    The new Mac is a new employee arriving at the reception of a big building. They ask the central registry (ABM): "which company do I work for, and which floor do I go to?". If the registry sends them to the old floor, no longer knows them, if the floor's intercom is broken (APNs), or if the guard at the entrance opens their sealed mail (HTTPS inspection), they never find their desk. **I check in order: the registry, the address given, the intercom, the road.**

**What the interviewer looks at.** That I separate a one-Mac problem from a whole-fleet problem, that I know where to read the enrollment state on the Mac and in ABM, that I know the yearly deadlines that break everything, and that I do not enroll the Mac "by hand" to go faster.

### Statement

`acme.example` has 420 Macs, bought from a reseller that ties them to the company's ABM account. Last year, the company changed MDM: the old server, `legacy-mdm`, still exists in ABM, next to the new one, `mdm-acme`. On Monday, grace's MacBook, erased for ada, sets itself up like a personal Mac. I have the ABM console, the MDM console, and a terminal on the Mac. When I look at something, the interviewer tells me what I see.

Then three variants, each to be handled as a new incident:

- **Variant A**: one Tuesday morning, no command reaches the Macs any more (lock, application install), and new Macs fail to enroll. The MDM console shows a red banner.
- **Variant B**: another Mac, erased for a new hire, cannot be found in ABM when I search for its serial number.
- **Variant C**: new Macs enroll without trouble at remote employees' homes, but stay stuck on the "Remote Management" screen when set up at the office, since the firewall was replaced.

**What I am asked for**, in 30 minutes:

1. My approach: how I know whether the problem hits one Mac or the whole fleet, and where I look.
2. The cause and the fix for the starting case and each variant.
3. What I put in place so that these outages do not come back.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Is only one Mac affected, or also the new Macs delivered this week?" (Only this Mac. Two new Macs enrolled normally on Friday.)
- "Was this Mac ever managed by the current MDM?" (No: grace got it two years ago, before the migration, and it was moved to the new MDM with a profile installed by hand.)
- "Who manages the ABM account and the push certificate, and with which Apple account?" (The IT team manages ABM. The push certificate was created by a former administrator, with their own Apple account.)
- "Is the Mac being set up at the office or elsewhere?" (At the office, on the staff Wi-Fi.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. Two new Macs enrolled on Friday: the MDM, APNs and the network work. The problem belongs to this Mac, so to its record in ABM.
    2. On the Mac, `sudo profiles show -type enrollment` shows what Setup Assistant received from Apple, including the MDM server's address. I compare it with the current MDM's address.
    3. For variant A, I look for what expires every year; for variant B, I look at ABM's activity log; for variant C, I look at who signed the certificate Apple's servers present from the office.

### Expected answer

#### The approach: one Mac or the whole fleet?

| Question | If yes | Where I look |
|---|---|---|
| all Macs, including enrolled ones, receive nothing any more? | shared outage: push certificate, ABM token, MDM | MDM console banners, expiry dates |
| only Macs set up at a given place? | network: filtering, proxy, HTTPS inspection | same Mac on another network, certificate presented |
| a single Mac? | its ABM record: missing, released, assigned to the wrong server | ABM, then `profiles` on the Mac |

Here, two new Macs enrolled on Friday at the same office: I look at this Mac's record.

#### The statement's case: assigned to the old MDM server

``` { .bash .ex-ref title="Reference · enrollment state as seen by the Mac (macOS, run as administrator)" }
# Example: is the Mac enrolled, and through automated enrollment?
sudo profiles status -type enrollment
# Example: what Apple answered at first boot, including the MDM server's address
sudo profiles show -type enrollment
```

``` { .text .ex-illus title="Illustration · output on grace's Mac (approximate format, made-up values, to check)" }
Enrolled via DEP: No
MDM enrollment: No

Device Enrollment configuration:
{
    ConfigurationURL = "https://legacy-mdm.acme.example/enroll";
    IsMDMUnremovable = 1;
    IsSupervised = 1;
    OrganizationName = "acme.example";
}
```

The address is the old MDM's, shut down since the migration: the Mac calls it, gets nothing, and Setup Assistant carries on as for a personal Mac. In ABM, the serial number's record confirms it: "MDM Server: legacy-mdm". During the migration, the team changed the default rule for **new** Macs, but not for Macs already in service, moved to the new MDM with a manual profile. Every Mac from that period that gets erased and reassigned will fall into the same trap.

``` { .bash .ex-bad title="Avoid" }
# Avoid: enrolling the Mac by hand with the downloaded profile, so ada has her device at 9 a.m.
open ~/Downloads/acme-enroll.mobileconfig
```

What happens: the Mac is enrolled, but not supervised, and ada can remove the management profile in Settings. Some settings reserved for supervised Macs do not apply, and if the Mac is stolen then erased, it does not re-enroll: the company can no longer lock it.

``` { .text .ex-good title="Recommended" }
1. ABM: serial number record, "Edit MDM Server", server mdm-acme
2. ABM: list of every Mac still assigned to legacy-mdm, reassigned in one go
3. MDM: sync with ABM, the Mac shows up among pending devices
4. Mac: erase, then Setup Assistant; the "Remote Management" screen appears
5. Check: sudo profiles status -type enrollment answers "Enrolled via DEP: Yes"
```

If the reassignment cannot be done before 9 a.m., ada gets a loaner Mac from stock, already enrolled, and I hand her own back during the day: she does not start on an unmanaged device.

On a Mac already set up, `sudo profiles renew -type enrollment` asks Apple again without erasing (to check depending on the macOS version); for a Mac reassigned to a new hire, I erase anyway, to give her a clean device. Finally, I remove `legacy-mdm` from ABM once it has no devices left: a ghost server always invites an assignment mistake.

#### Variant A: nothing goes through, across the whole fleet

The banner says the push certificate expired yesterday. The <span class="term" data-term="apns">APNs certificate</span> is renewed every year on Apple's push certificates portal. Without it, the MDM can no longer wake the Macs: no command leaves, no enrollment completes.

The trap is in how it is renewed. I must **renew** the existing certificate, with the same Apple account that created it. If I create a **new** certificate instead, the Macs no longer recognize their MDM, and each of the 420 must be re-enrolled (to check in the MDM's documentation). Yet the certificate was created with a former administrator's personal Apple account: the first step is to recover that account, with HR and the person if needed, not to click "create".

Prevention: a managed Apple account, owned by the team and not by one person, with two administrators; an alert 30 days before the push certificate's deadline, and another for the MDM server token in ABM, which also expires every year (to check).

#### Variant B: the Mac vanished from ABM

ABM's activity log shows that the serial number was **released** when its previous user left, by a technician who thought they were "freeing the slot" before reassigning the Mac. A release is permanent: in Apple's eyes, the Mac no longer belongs to the company, and it never re-enrolls on its own again.

The fix: add the Mac back to the ABM account with Apple Configurator for iPhone, which can add a Mac already bought. During a provisional period (30 days, to check), the user can still remove management. Then I fix the departure procedure: a Mac is **reassigned** in the MDM, it is only **released** in ABM at resale or recycling, and that step is reserved to two people.

#### Variant C: it works at home, not at the office

From the office, I look at who signed the certificate presented by Apple's enrollment server:

``` { .bash .ex-ref title="Reference · who signs the certificate an Apple server presents?" }
# Example: issuer of the certificate received for the enrollment service
openssl s_client -connect mdmenrollment.apple.com:443 -servername mdmenrollment.apple.com </dev/null 2>/dev/null | openssl x509 -noout -issuer
# Example: is the push notification port open?
nc -vz -w 5 1-courier.push.apple.com 5223
```

``` { .text .ex-illus title="Illustration · answers at the office, then at home (made-up values)" }
issuer=CN=acme-office-firewall-ca
nc: connectx to 1-courier.push.apple.com port 5223 (tcp) failed: Operation timed out

issuer=C=US, O=Apple Inc., CN=Apple Public Server RSA CA 12 - G1
Connection to 1-courier.push.apple.com port 5223 [tcp] succeeded!
```

At the office, the certificate is signed by the firewall's authority: the new firewall does HTTPS inspection. Apple says it in its page on enterprise networks: its services fail any connection whose HTTPS traffic is intercepted. On top of that, push notification port 5223 is closed. The fix, on the firewall: no inspection towards the Apple names listed in that page, and outbound access allowed to `*.push.apple.com` on ports 443, 80, 5223 and 2197, and to `deviceenrollment.apple.com`, `mdmenrollment.apple.com` and `iprofiles.apple.com` on port 443. If the firewall only filters by IP address, Apple gives the range `17.0.0.0/8`.

**Risks.** An inspection exception that is too broad ("everything ending in .com") opens a hole much bigger than needed: I stick to the names in Apple's page, and I reread that page with every update, since it changes (last change noted in July 2026 when I read it).

#### What a Workplace Engineer adds

- **A calendar alert and an MDM alert** for the two yearly deadlines (push certificate, ABM token), with a named owner and the renewal procedure written down.
- **A monthly check**: no Mac assigned to an MDM server that no longer exists, no fleet Mac missing from ABM, by comparing the MDM inventory with the ABM list.
- **The full lifecycle** in the procedure: reassignment with erase, release only when leaving the fleet.
- **A test Mac** enrolled from the office after every firewall change.

#### Possible oral answer

> "I first separate one Mac from the whole fleet: two new Macs enrolled on Friday, so the MDM, the push certificate and the network work, and I look at this Mac's record. profiles show gives me the server address received from Apple: it is the old MDM. In ABM, the Mac is still assigned to legacy-mdm; I reassign it, along with every Mac from its period, I sync and I erase. I do not enroll it by hand, it would not be supervised. If the whole fleet goes down, I think of the expired push certificate, which I renew with the same Apple account, without creating a new one. If the Mac vanished from ABM, it was released: I add it back with Apple Configurator. If it only fails at the office, I look for HTTPS inspection and port 5223."

:material-book-open-variant: Reference docs: [Apple, "Use Apple products on enterprise networks"](https://support.apple.com/en-us/101555) (accessed December 2026); [Apple, "Apple Business Manager User Guide"](https://support.apple.com/guide/apple-business-manager/welcome/web) (accessed December 2026); [Apple, "Automated Device Enrollment and device management"](https://support.apple.com/guide/deployment/automated-device-enrollment-management-dep73069dd57/web) (accessed December 2026)
{ .doc-ref }

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I immediately separate "one Mac", "one place" and "the whole fleet", and I link the starting case to the MDM migration | /5 |
| Technical reasoning | I read the enrollment state with `profiles`, I know where to act in ABM, and I explain the push certificate, the release and HTTPS inspection | /5 |
| Security and risk management | I refuse unsupervised manual enrollment, I do not create a new push certificate, and I limit the inspection exception to Apple's names | /5 |
| Communication and prioritization | I handle the whole-fleet outage first when it comes, I give ada a stopgap, and I put the deadlines in a calendar with an owner | /5 |
| **Total** | | **/20** |

**Read next**: [Zero-touch enrollment](../../knowledge/workplace.md#zero-touch-enrollment), [MDM and configuration profiles](../../knowledge/workplace.md#mdm-and-configuration-profiles), [Hardware fleet and lifecycle](../../knowledge/workplace.md#hardware-fleet-and-lifecycle), [Office network](../../knowledge/workplace.md#office-network), [Exercise 4](#exercise-4-designing-zero-touch-onboarding-for-a-remote-hire)

## Exercise 14. An employee has too many rights in Google Drive

**Level**: intermediate (diagnose and propose a solution)

### In plain words

**The situation.** ada used to work in finance. Four months ago, she moved to the development team `team-core`. During the quarter's access review, we find out she can still edit the finance shared drive's documents, and open the salary file. I must find **through which paths** she still has access, close each one at its source, and make sure the next team change does not leave the same trace.

**Words to know.**

- **Shared drive**: a Google Drive space that belongs to the organization, not to a person. Its members have a role on **all** of its content.
- **Shared drive roles**: from strongest to weakest, Manager, Content manager, Contributor, Commenter, Viewer.
- **Inherited access**: a right that does not come from the file itself, but from the shared drive or the folder containing it.
- **Group**: a list of people; giving access to a group gives it to all its members, and a group can contain other groups.
- **Link sharing**: "anyone at acme.example with the link" or "anyone with the link"; whoever has the link gets in, without being named anywhere.
- **External sharing**: access given to an address outside the company.

!!! noob "As noob"
    ada moved offices, but she still has three ways into the old one: a key in her name, the finance team badge nobody took back, and the door code, written on a sticky note everybody knows. Taking back her key is not enough. **I list every way in before closing one, and I close each one where it is granted.**

**What the interviewer looks at.** That I look for every access path (person, group, inheritance, link, outside) before cutting, that I fix the cause (the badly handled team change) and not only ada's case, and that I handle the topic without blaming ada.

### Statement

`acme.example` is on Google Workspace. The shared drive "Finance - Closings" holds, in a "Payroll" subfolder, the file "Salaries 2027". ada moved from finance to `team-core` four months ago. The access review shows she still has the Content manager role on the shared drive, and that she can open "Salaries 2027". The same review flags that a "Firm exchanges" folder in that drive is shared with `contact@former-firm.example`, an accounting firm that has not worked with the company since June. I have the admin console, the security investigation tool and the Drive API. When I look at something, the interviewer tells me what I see.

**What I am asked for**, in 30 minutes:

1. How I find every path through which ada has access, and what I read.
2. What I fix, in which order, and with whom.
3. What I change so that the next team change does not leave access behind.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Does ada still need any finance access, even read-only?" (No, according to her current manager and the head of finance.)
- "How are shared drive members added: by group, or person by person?" (Both: the group `finance@acme.example`, plus a few people added by hand by the head of finance.)
- "Is the `finance@` group filled from the HRIS, or by hand?" (By hand, by the head of finance.)
- "Am I allowed to look at what ada opened since her team change?" (Only with security and HR, according to the IT policy.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. Access to a Drive file can come from five places: the named person, a group, the shared drive or a parent folder, a shared link, or an external share. I check them all before cutting anything.
    2. The Drive API returns, for each permission on a file, its type (`user`, `group`, `domain`, `anyone`), its role, and whether it is inherited (`permissionDetails`, `inherited`, `inheritedFrom`).
    3. ada's case is only the symptom: the real question is why a team change removes nothing. I look at how the `finance@` group is filled.

### Expected answer

#### Listing every path before cutting

``` { .text .ex-bad title="Avoid" }
1. I remove ada from the members of the "Finance - Closings" shared drive
2. I close the access review ticket
```

What happens: ada keeps access through the `finance@` group, which is also a member of the drive, and anyone with the link to "Salaries 2027" still opens it. The next review will find exactly the same thing.

So I ask the Drive API for the permissions of the sensitive file:

``` { .http .ex-ref title="Reference · listing a file's permissions (Drive API v3)" }
GET https://www.googleapis.com/drive/v3/files/1AbCsalaries2027/permissions?supportsAllDrives=true&fields=permissions(id,type,role,emailAddress,domain,allowFileDiscovery,permissionDetails)
```

``` { .json .ex-ref title="Reference · permissions.list response (documented format, made-up values)" }
{
  "permissions": [
    {
      "type": "group",
      "role": "writer",
      "emailAddress": "finance@acme.example",
      "permissionDetails": [
        {"permissionType": "member", "role": "writer", "inherited": true, "inheritedFrom": "0AFinanceClosings"}
      ]
    },
    {
      "type": "user",
      "role": "fileOrganizer",
      "emailAddress": "ada@acme.example",
      "permissionDetails": [
        {"permissionType": "member", "role": "fileOrganizer", "inherited": true, "inheritedFrom": "0AFinanceClosings"}
      ]
    },
    {
      "type": "domain",
      "role": "reader",
      "domain": "acme.example",
      "allowFileDiscovery": false,
      "permissionDetails": [
        {"permissionType": "file", "role": "reader", "inherited": false}
      ]
    }
  ]
}
```

I read three paths for this file, plus a fourth on the neighbouring folder:

| Path | What I read | Where it comes from |
|---|---|---|
| ada named on the drive | `type: user`, `fileOrganizer` (Content manager), `inherited: true` | added by hand two years ago |
| `finance@` group | `type: group`, `writer` (Contributor), inherited from the drive | ada stayed in the group, filled by hand |
| internal link | `type: domain`, `reader`, `inherited: false`, `allowFileDiscovery: false` | shared on the file itself: anyone in the company with the link can read the salaries |
| external share | `type: user`, `contact@former-firm.example` on "Firm exchanges" | partnership over, access never removed |

`fileOrganizer` matches the Content manager role; `organizer` would be Manager. The mapping between API names and interface names is to check in the API docs.

#### Fixing each path at its source

1. **With the head of finance**, business owner of the drive: I show her the table, and she approves each removal. It is not up to me alone to decide who sees payroll.
2. **ada named**: removed from the drive's members.
3. **`finance@` group**: ada removed from the group, and the group becomes a rule computed from the HRIS team attribute (see [exercise 9](#exercise-9-managing-identity-provider-groups-in-terraform)). The next team change will update it on its own.
4. **Internal link on "Salaries 2027"**: set to "Restricted". I look for the drive's other link-shared files with the security investigation tool.
5. **Payroll in its own drive**: in a <span class="term" data-term="shared-drive">shared drive</span>, each member has their role on all the content. A "Payroll" subfolder in the middle of "Finance - Closings" can therefore be read by all of finance. I move payroll into a "Finance - Payroll" drive with three members. Google now also lets me restrict a folder to some members of a shared drive (to check depending on the edition); a separate drive stays simpler to understand and to review.
6. **External share**: `contact@former-firm.example` removed. For the finance organizational unit, external sharing moves to "trusted domains only", with the current firm on the list.

Did ada open "Salaries 2027" since her team change? Drive's audit log says so. But looking at one specific person's activity is done with security and HR, as the policy requires, and ada asked for nothing: the access was left to her by the process. I do not start an investigation on her on my own, and I do not blame her in the write-up.

**Risks.** Cutting quickly, without the table, can remove access someone really needs the day before a closing: I have the list approved by the drive's owner. Conversely, closing only ada's access leaves the internal link open to 300 people: I first fix what exposes the most people.

#### Preventing it from coming back

| Cause | Lasting fix |
|---|---|
| team group filled by hand | group computed from the HRIS; the team change updates it |
| people added one by one to the drive | drive members only through groups; alert if a person is added directly |
| sensitive files in a big drive | one shared drive per sensitivity level, few members |
| open sharing links on payroll | link sharing forbidden for finance, or a sensitivity label and a data loss prevention rule |
| external sharing never reviewed | trusted domains, and a review of external shares every quarter |
| team change not handled | "mover" step of the process: removal of the old team's groups, access review by the manager at D+30 |

#### What a Workplace Engineer adds

- **A quarterly access review** sent to the managers of each sensitive drive, with the list of members, groups and external shares, and a mandatory "keep or remove" answer.
- **An automatic report** of files shared by link or outside in the finance and HR drives, pulled from the investigation tool or from a script on the Drive API.
- **A measure**: number of people with access to a sensitive drive without being in the owning team, at zero, and the delay between a team change and the removal of old access.

#### Possible oral answer

> "Before cutting, I list every path: ada named on the drive, the finance group she never left, an internal link on the salary file, and a forgotten external share on a neighbouring folder. The Drive API tells me, for each permission, its type, its role and whether it is inherited from the drive. I have the list approved by the head of finance, then I close each path at its source, starting with the link open to the whole company. I move payroll into its own drive, because a shared drive member sees all its content. And I fix the cause: the finance group becomes computed from the HRIS, and the team change removes the old groups. I do not blame ada: the process is what left her the access."

:material-book-open-variant: Reference docs: [Google Workspace, "How file access works in shared drives"](https://support.google.com/a/users/answer/12380484?hl=en) (accessed December 2026); [Google Drive API v3, "permissions" resource](https://developers.google.com/workspace/drive/api/reference/rest/v3/permissions) (accessed December 2026); [Google Workspace, "Investigate file sharing"](https://support.google.com/a/answer/7584076?hl=en) (accessed December 2026)
{ .doc-ref }

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I see that ada's case is the symptom of a badly handled team change, and I get who owns the drive and who still needs access | /5 |
| Technical reasoning | I find the four paths (person, group, link, outside), I read `permissionDetails` and inheritance, and I explain why a sensitive subfolder in a big drive is a problem | /5 |
| Security and risk management | I first close the link open to the whole company, I have the owner approve, and I follow the policy before looking at ada's activity | /5 |
| Communication and prioritization | I present a clear table to the head of finance, I do not blame ada, and I propose the lasting fixes with an indicator | /5 |
| **Total** | | **/20** |

**Read next**: [Drive: shared drives and external sharing](../../knowledge/workplace.md#drive-shared-drives-and-external-sharing), [Groups, roles and access reviews](../../knowledge/workplace.md#groups-roles-and-access-reviews), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris), [Data loss prevention (DLP)](../../knowledge/workplace.md#data-loss-prevention-dlp)

## Exercise 15. A Google Workspace outage hits 300 employees

**Level**: advanced (design, manage risks and edge cases)

### In plain words

**The situation.** On Wednesday morning, Gmail no longer loads, Meet calls drop, and Drive crawls for the company's 300 employees. The support channel is in Google Chat: it is down too. I must quickly know whether the outage comes from Google or from us, warn everyone without the usual tools, keep the important work going, then learn the lessons. The interviewer then gives me a variant where the outage comes from us.

**Words to know.**

- **Google Workspace Status Dashboard**: the public page where Google shows ongoing incidents on Gmail, Drive, Meet and the other services.
- **Local or global outage**: a global outage hits Google's customers everywhere; a local outage hits only us (our network, our identity provider, a setting changed on our side).
- **Fallback channel**: a way to warn employees that does not depend on the broken tool: SMS, a status page hosted elsewhere, a call to managers.
- **Business continuity**: what lets important work continue during the outage, prepared beforehand (offline mode, a backup video tool, a printed contact list).
- **Incident coordinator**: the person who runs the incident, hands out roles and decides; they do not look for the cause themselves.
- **Postmortem**: the written report after the incident, without blame, which ends with actions with an owner and a date.

!!! noob "As noob"
    The power is out in the building. Before calling the electrician, I look out of the window: if the whole street is dark, it is the utility, and all I can do is wait and get organized. If only my building is dark, it may be our circuit breaker. Either way, I warn the neighbours by knocking on doors, since the intercom no longer works, and I take out the torches stored for that. **I locate the outage, I warn through another path, I keep the essentials running, and I learn for next time.**

**What the interviewer looks at.** That I quickly separate "Google" from "us", that I have a communication channel that does not depend on Google, that I think of the day's critical activities, and that I do not promise a recovery time I do not control.

### Statement

Wednesday 10:05 a.m., `acme.example`, 300 employees, everything on Google Workspace: mail, calendar, Drive, Meet and Google Chat, where the support channel also lives. The identity provider is Okta, which opens the Google session through SAML. Support gets calls on the landline: Gmail shows "Temporary Error (502)", calls drop, Drive takes a minute to open a file. Today, finance must send the payroll transfers before 3 p.m., and customer support answers customers by email. I am on duty.

Then one variant:

- **Variant**: same symptoms another day, but Google's dashboard stays green, and an employee says his personal Gmail works perfectly on his phone.

**What I am asked for**, in 45 minutes, orally:

1. How I know, within ten minutes, whether the outage comes from Google or from us.
2. How I warn the 300 employees and management, and what I tell them.
3. What lets critical work continue today.
4. The postmortem: what I look at, and the actions I draw from it.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which communication means do we have outside Google?" (Employees' work mobile numbers, in the HRIS, which can send SMS. A status page hosted with another provider exists, but nobody has updated it for a year.)
- "What is critical today?" (The payroll transfers before 3 p.m., made in the banking tool, which does not depend on Google; but approvals happen by email. And customer support.)
- "Was a change made on our side this morning?" (Nothing announced.)
- "Do we have a video tool outside Google?" (A few licences of another video tool, in customer support.)

??? tip "Progressive hints (open one at a time if I get stuck)"
    1. I compare three viewpoints: Google's dashboard, a Google account that is not ours on a network that is not ours (a phone on 4G), and an acme account on that same phone.
    2. To warn, I use nothing that goes through Google, and I give a time for the next update rather than a recovery time.
    3. In the variant, if personal accounts work and ours do not, the outage sits between our employees and Google: the identity provider, or an access setting changed on our side this morning.

### Expected answer

#### The first ten minutes: Google or us?

```mermaid
flowchart TD
    A["Symptoms on several Google services"] --> B{"Does Google's dashboard report an incident?"}
    B -->|"yes"| G["Outage at Google: I communicate and organize continuity"]
    B -->|"no, or not yet"| C{"Does a personal Google account work on 4G?"}
    C -->|"no"| G
    C -->|"yes"| D{"Does an acme account work on 4G?"}
    D -->|"no"| E["On our side, account level: SSO, Context-Aware Access, this morning's setting"]
    D -->|"yes"| F["On our side, office level: network, DNS, proxy"]
```

The dashboard is not instant: it often reports an incident several minutes after the first symptoms. A green dashboard at 10:10 therefore proves nothing. I do not stop there, and I run both tests on 4G.

At 10:15, here: a personal account does not load Gmail either, on 4G; at 10:25, the dashboard turns orange for Gmail, Meet and Drive. The outage is at Google. I cannot fix it: my job becomes communication and continuity.

#### Roles and timeline

``` { .text .ex-illus title="Illustration · timeline of the morning" }
10:05  first calls on the support landline
10:08  I open the incident; I take coordination, a support colleague takes communication, another notes everything with the time
10:15  test on 4G: a personal account fails too; Okta answers normally
10:20  SMS to the 300 employees, from the HRIS; external status page updated
10:25  Google's dashboard confirms the incident on Gmail, Meet and Drive
10:30  call with the finance director: plan for the payroll transfers
10:45  check-in with customer support: answers by phone, backup video tool for meetings
11:20  second SMS: still down, next update at 12:00
12:05  Gmail comes back; Google reports a gradual recovery
12:30  last message: back to normal, what to check
```

For how to run it, I follow [Roles during the incident](../../knowledge/incidents.md#roles-during-the-incident): one person coordinates, one communicates, one takes notes; nobody does all three.

#### Warning without Google

``` { .text .ex-bad title="Avoid" }
Message in Google Chat, "Everyone" space:
"Google is down, we don't know when it will be back."
```

What happens: the message does not go out, since Chat is down. And even if it did, it says neither what to do nor when the next news will come: everyone calls support to find out, and the line saturates.

``` { .text .ex-good title="Recommended · SMS sent at 10:20" }
[IT acme] Gmail, Meet, Drive and Chat have been down at Google since 10:05, for everyone.
It is not your computer: no need to restart.
Meanwhile: Docs and Gmail stay readable on computers where offline mode is on;
urgent meetings by phone; questions to support at +33 4 00 00 00 00.
Next update by SMS at 11:20, or earlier if it comes back.
```

The message says what works and what does not, reassures about the device, gives a gesture to make and a time for the next update. It promises **no** recovery time: I do not know it, and at first neither does Google. The same information goes on the external <span class="term" data-term="status-page">status page</span>, and management gets a call with, in addition, the impact on critical activities.

#### Keeping the essentials running

| Critical activity | What breaks | What I put in place |
|---|---|---|
| payroll transfers before 3 p.m. | approvals happen by email | approval by phone between the head of finance and the finance director, noted with the time in the incident log; the banking tool itself works |
| customer support | customers write by email, the team cannot answer | answers by phone to urgent customers; incoming mail is not lost: sending servers retry for several days (to check depending on the outage and the sender) |
| customer video meetings | Meet drops | customer support's backup video tool, links sent by SMS or phone |
| documents needed today | Drive unreachable | offline copies for those who had turned it on; otherwise, wait |

I do not improvise a risky workaround during the outage: having payroll documents sent from personal mailboxes, for example, creates a data leak to save an hour. If an activity cannot wait and has no planned solution, management decides, and I note the decision.

#### Variant: the dashboard is green, and personal Gmail works

The two 4G tests say: personal account fine, acme account failing, with the page "You don't have access to this application" instead of a 502 error. The outage is on our side, at account level. I look at what changed this morning: the admin console's audit log shows that at 9:55, a <span class="term" data-term="context-aware-access">Context-Aware Access</span> rule was applied to the whole organization instead of the pilot unit. It requires a device level the computers do not report yet. I put it back on the pilot unit (rollback), I check with a test account, then I warn by SMS. If the log shows nothing, my next suspect is the identity provider: a SAML certificate renewed on one side only also gives "everyone, since a precise time" (see [exercise 2](#exercise-2-debugging-a-failing-saml-login)).

#### The postmortem

Within two days, a blameless <span class="term" data-term="postmortem">postmortem</span>, with the timeline noted during the incident. If Google is the cause, I cannot fix the outage, but I control everything else:

| Question | Example finding | Action, owner, date |
|---|---|---|
| how long to warn people? | 15 minutes, status page a year old | status page kept up to date, SMS template ready, tested every quarter; IT team, end of month |
| who knew what to do? | nobody had a list of critical activities | list of critical activities with their fallback, approved by each department; with management, within two months |
| which fallback tools exist? | backup video only in support | offline mode for Gmail and Docs turned on for managed devices, backup video for management and finance; to be costed |
| was the outage covered by the contract? | Google's commitment of 99.9% monthly uptime | read the incident report Google publishes, request a credit if the threshold is missed (to check against the contract terms) |

In the variant, the postmortem looks at the change: why could the rule hit the whole organization at once? The action targets the process (mandatory pilot unit, four-eyes review), not the person who clicked.

**Risks.** Betting everything on one provider makes the outage total; doubling every tool is expensive and complicates daily work. I only double the critical activities identified with the departments, and I accept in writing to wait for the rest.

#### What a Workplace Engineer adds

- **An outage drill twice a year**: "Google is unavailable for two hours, what do we do?". We find out in one hour what is missing, instead of finding out on a payroll day.
- **A fallback channel that depends on nothing internal**: SMS from a tool outside Google, a status page with another provider, and a printed list of managers' numbers at reception.
- **The measures**: delay between the first symptoms and the first message to employees, number of calls to support during the outage, share of critical activities that held.

#### Possible oral answer

> "I locate the outage within ten minutes: Google's dashboard, but it is often late, so also a personal account and an acme account on a phone on 4G. If the personal account fails too, it is Google: I fix nothing, I coordinate. I take the coordination role, a colleague communicates, another takes notes. I warn by SMS and on the external status page, never through Chat: what works, what does not, what to do, and the time of the next update, without promising a recovery time. I protect the day's activities: payroll approvals by phone, customer support by phone, backup video. If only our accounts fail, I look for a change from this morning, like an access rule applied to everyone, and I roll it back. The postmortem targets what I control: fallback channel, offline mode, list of critical activities, and an outage drill twice a year."

:material-book-open-variant: Reference docs: [Google Workspace Status Dashboard](https://www.google.com/appsstatus/dashboard/) (accessed December 2026); [Google Workspace, service level agreement](https://workspace.google.com/terms/sla.html) (accessed December 2026); [Google SRE Book, "Postmortem Culture: Learning from Failure"](https://sre.google/sre-book/postmortem-culture/) (2016); [ISO 22301:2019, Business continuity management systems](https://www.iso.org/standard/75106.html) (2019)
{ .doc-ref }

**I score myself** (out of 20, right after my oral answer):

| Criterion | What earns 5/5 | My score |
|---|---|---|
| Understanding the problem | I get the day's critical activities and the channels outside Google before talking tech | /5 |
| Technical reasoning | I separate Google from us with three tests (dashboard, personal account on 4G, acme account on 4G), I know the dashboard lags, and I find this morning's change in the variant | /5 |
| Security and risk management | I refuse workarounds that leak data, I keep a trace of phone approvals, and I roll back the faulty rule | /5 |
| Communication and prioritization | separate roles, a message outside Google with a gesture to make and the next update time, no promised recovery time, a postmortem with owners and dates | /5 |
| **Total** | | **/20** |

**Read next**: [Business continuity](../../knowledge/workplace.md#business-continuity), [Communicating](../../knowledge/incidents.md#communicating), [Roles during the incident](../../knowledge/incidents.md#roles-during-the-incident), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Third-party apps, Context-Aware Access and the alert center](../../knowledge/workplace.md#third-party-apps-context-aware-access-and-the-alert-center)

## Preparation checklist for a live exercise

Before wrapping up an answer, I check that I covered:

- [ ] **Source of truth**: did I say where the triggering information comes from (HRIS, MDM, ticket)?
- [ ] **Full chain**: did I walk through the steps end to end, in the right order?
- [ ] **Failure and replay**: did I say what happens if a step fails or an event arrives twice?
- [ ] **Rollback**: did I plan how to roll back, or say why it is not possible?
- [ ] **Security**: did I talk about rights, secrets and social engineering?
- [ ] **Privacy**: did I say what is collected about employees, and who reads it?
- [ ] **Measure**: did I define the starting number, the number after and a guardrail?
- [ ] **Evidence**: did I say what trace remains for the audit?

### If I get stuck during the interview

I can say out loud:

> "I will start from the person concerned and the source of truth, walk through the chain step by step, then look at what happens when a step fails, and how I measure it."

That beats a rushed answer. For a workplace engineer, the order of the steps and the rollback matter as much as the exact command.

### Revision priority if I am short on time

1. Automated joiners and leavers ([exercise 1](#exercise-1-automating-joiners-and-leavers-from-the-hris)).
2. Compromised account ([exercise 6](#exercise-6-responding-to-a-compromised-account)).
3. Failing SAML login ([exercise 2](#exercise-2-debugging-a-failing-saml-login)).
4. Remote zero-touch onboarding ([exercise 4](#exercise-4-designing-zero-touch-onboarding-for-a-remote-hire)).
5. Major macOS version in rings ([exercise 5](#exercise-5-planning-a-major-macos-upgrade)).
6. Non-compliant devices with osquery ([exercise 3](#exercise-3-finding-non-compliant-devices-with-osquery)).
7. Groups in Terraform ([exercise 9](#exercise-9-managing-identity-provider-groups-in-terraform)).
8. Ticket export and SaaS offboarding ([exercises 7](#exercise-7-choosing-what-to-automate-from-a-ticket-export) and [8](#exercise-8-designing-saas-offboarding-with-data-transfer)).
9. Hardening a Google Workspace tenant ([exercise 10](#exercise-10-hardening-an-inherited-google-workspace-tenant)): move it to the top if the role centres on Google Workspace.
10. Network reflexes and a suite outage ([exercises 11](#exercise-11-diagnosing-a-dns-wi-fi-or-vpn-problem) and [15](#exercise-15-a-google-workspace-outage-hits-300-employees)): move them up for a level 3 role.
11. Gmail deliverability, a Mac that no longer enrolls, Drive rights ([exercises 12](#exercise-12-understanding-why-our-mail-lands-in-gmail-spam), [13](#exercise-13-a-mac-no-longer-enrolls-in-the-mdm) and [14](#exercise-14-an-employee-has-too-many-rights-in-google-drive)).

I do not recite these answers word for word. I use them as structures, then link them to my own experiences: a departure I automated, an account incident I handled, an update I rolled out, with my numbers.

## Measuring success

I know my practice works when I solve an exercise in limited time without forgetting failure or measurement, not when I have read every answer. Before starting, I take a **baseline**: I do three exercises cold, timed, and count the checklist boxes I covered. I take **the same measure** a week later on three other exercises. The **guardrail metric** is the share of my answers that rest on a lived story: if it drops while my speed rises, I am reciting the answers.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| timed exercise, out loud | minutes to reach a complete, explained solution | 20 minutes at most for a coding exercise [Take with caution: example duration, depending on the interview format] | not applicable: no external contract |
| checklist reread at the end of the answer | checklist boxes covered, out of 8 | at least 7 out of 8, three exercises out of three [Take with caution: example threshold] | not applicable: no external contract |
| questions asked before answering | number of clarifying questions asked at the start | at least two per exercise | not applicable: no external contract |
| failure handled before the happy path | share of answers that mention replay, rollback or safety cap | 100% of exercises 1, 5, 6 and 9 | not applicable: no external contract |
| lived story at the end | share of exercises closed with a lived example with numbers | 100% of the top five priorities | not applicable: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Coding right away**: I write the webhook handler as soon as the statement ends. | I forget duplicates, future dates and the signature, which the interviewer expected. | I ask the exercise's questions first ([How to use these exercises](#how-to-use-these-exercises)). |
| **Deleting instead of deactivating**: my script deletes the account at departure. | History and shared files lost, and no rollback in case of a mistake. | I deactivate, then delete after the retention period ([Exercise 1](#exercise-1-automating-joiners-and-leavers-from-the-hris)). |
| **Fixing SAML by lowering the guard**: I turn off signature checking or raise the clock tolerance. | Login works again, and anyone can forge or replay an assertion. | I fix the certificate or the clock ([Exercise 2](#exercise-2-debugging-a-failing-saml-login)). |
| **Comparing versions as strings**: `'99.0' < '131.0'` in a query. | The most outdated devices vanish from the report. | I compare the major version as a number ([Exercise 3](#exercise-3-finding-non-compliant-devices-with-osquery)). |
| **Initial password by email**: I send the first secret to the personal address. | Anyone who reads the mailbox can register their MFA before the new hire. | Video call with ID and a one-hour temporary code ([Exercise 4](#exercise-4-designing-zero-touch-onboarding-for-a-remote-hire)). |
| **Only changing the password**: I handle a compromised account with a reset. | Sessions, OAuth tokens and the forwarding rule keep serving the attacker. | Contain in order, then preserve evidence ([Exercise 6](#exercise-6-responding-to-a-compromised-account)). |
| **Ranking tickets by count**: I automate the most frequent category. | I save few hours and miss onboardings, rare but expensive. | I rank by time spent and reopen rate ([Exercise 7](#exercise-7-choosing-what-to-automate-from-a-ticket-export)). |
| **DMARC to reject in the first week**: I publish `p=reject` without reading the reports. | Payslips sent by the payroll platform are rejected on payday. | Monitoring, sender inventory, then step-by-step tightening ([Exercise 10](#exercise-10-hardening-an-inherited-google-workspace-tenant)). |
| **Deactivating the only administrator**: I cut every account at once. | A paid tool is left with no administrator, data inside. | I transfer ownership before deactivating ([Exercise 8](#exercise-8-designing-saas-offboarding-with-data-transfer)). |
