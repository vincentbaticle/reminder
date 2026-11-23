# Data Analyst interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: data analyst, data quality analyst, regulatory reporting control analyst, business analyst moving towards data, QA engineer aiming at a data role.
    - **Uses**: I prepare a data analyst interview in a data control team and I want the list of questions with an answer outline; the day before, I reread a single theme, like reconciliation; I look for the Knowledge page that explains a notion I want to quote, like the data quality dimensions; I prepare one lived story per theme, like a data issue whose root cause I found.

This page lists, theme by theme, the questions a <span class="term" data-term="data-analyst">data analyst</span> gets asked, worded the way the interviewer says them. It mostly targets **data quality control** roles, for example in a team that guarantees a bank's regulatory reports (EMIR, MiFIR, SFTR): about two thirds investigating data issues, the rest designing checks, writing Python scripts and running acceptance tests. For each question, I read the answer outline (a few lines, in the first person), then I open the linked Knowledge section, which holds the full explanation, the examples and the pitfalls. The outline is not something to recite: it structures **a lived story**, with my own numbers. When I have not lived a case, I present it as a scenario and explain my reasoning.

A data analyst interview mixes behavioural questions ("tell me about a hard data issue"), technical questions (SQL, Python, data quality) and often a live exercise: a query to write, a file to analyse, a data issue to investigate. The bank `my-bank`, its applications (`trade-store`, the trades database; `report-builder`, which builds the reports; `ctrl-hub`, the control tool), the people (ada the analyst, grace the IT lead, alan from middle office, katherine from compliance) and all numbers are made up. The live exercises, with worked queries, scripts and documents, are in [Data Analyst interview: the exercises](exercices.md).

## The data analyst role

### "What is a data analyst, and how do they differ from a data engineer or a data scientist?"

- A data analyst answers questions with existing data: queries, compares, explains a gap and makes it understandable for someone who decides.
- A data engineer builds and runs the pipes that carry the data; a data scientist builds models that predict.
- In a control team, the analyst is the first to see a data issue and the last to check that it is fixed; they do not fix other teams' systems themselves.
- Example: I am not accountable for "the query runs", but for "the regulator receives correct amounts, and we prove it every day".

**Read next**: [Checking data quality](../../knowledge/donnees-decision.md#checking-data-quality), [Data platform](../../knowledge/donnees-decision.md#data-platform), [Data science and predictive models](../../knowledge/donnees-decision.md#data-science-and-predictive-models)

### "Why regulatory data control?", "What do you know about our business?"

- I show that I understand what is at stake: the regulator only sees the market through these reports, so a wrong row is a hole in its view.
- I name the team's regimes and what they cover: EMIR for derivatives, MiFIR for securities transactions, SFTR for securities financing, MMSR for the money market.
- I link it to what I enjoy: finding a cause, proving it with data, getting several teams moving.
- I do not invent finance experience I do not have: I say what I learned and what I can transfer.

**Read next**: [Why these reports exist](../../knowledge/reporting-reglementaire.md#why-these-reports-exist), [The main regimes](../../knowledge/reporting-reglementaire.md#the-main-regimes)

## SQL

### "What is the difference between INNER JOIN and LEFT JOIN? How do you find the trades missing from the report?"

- `INNER JOIN` keeps what exists on both sides; `LEFT JOIN` keeps the whole left table, with `NULL`s where nothing matches.
- To find what is missing: `LEFT JOIN` the report onto the source, then `WHERE r.trade_id IS NULL`.
- For a full reconciliation (missing and extra), `FULL OUTER JOIN` and one status per row.
- I say how many rows each query returns on a small example: that is what the interviewer checks.

**Read next**: [Finding what is missing](../../knowledge/sql.md#finding-what-is-missing-left-join-is-null), [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources), [Exercise 1](exercices.md#exercise-1-reconciling-the-source-and-the-report-in-sql)

### "How do you find duplicates?", "How do you keep the latest version of each trade?"

- Duplicates: `GROUP BY` on the business key, `HAVING COUNT(*) > 1`, then I read the rows to tell a real duplicate from two versions.
- Latest version: `ROW_NUMBER() OVER (PARTITION BY trade_id ORDER BY version DESC)` in a CTE, then `WHERE rn = 1`.
- I point out that `WHERE` cannot filter on the rank directly, hence the outer query.
- I name the trap: two versions with the same timestamp, so I add a second sort key for a stable result.

**Read next**: [Finding duplicates](../../knowledge/sql.md#finding-duplicates), [Window functions](../../knowledge/sql.md#window-functions), [Subquery and CTE](../../knowledge/sql.md#subquery-and-cte-with), [Exercise 2](exercices.md#exercise-2-keeping-the-latest-version-of-each-trade-and-finding-duplicates)

### "Which traps make a query wrong?"

- `NULL` is not compared with `=` or `<>`: `IS NULL`, `IS DISTINCT FROM`.
- Row multiplication: a join on a non-unique key doubles the sums with no visible error.
- Dates and time zones: a trade at 11:30 pm in Paris is the next day in UTC, so it moves to another reporting day.
- Money: never a floating-point type, and a written tolerance to compare two computed amounts.

**Read next**: [NULL is not compared with =](../../knowledge/sql.md#null-is-not-compared-with), [The multiplication trap](../../knowledge/sql.md#the-multiplication-trap), [Dates and time zones](../../knowledge/sql.md#dates-and-time-zones), [Money](../../knowledge/sql.md#money)

## Data quality and checks

### "What are the data quality dimensions?"

- I name the six dimensions from DAMA UK (2013): completeness, uniqueness, timeliness, validity, accuracy, consistency.
- One example per dimension, taken from the business: 40 trades missing from the report (completeness), a currency `EURO` (validity), a wrong but well-formed notional (accuracy).
- I stress that validity is easy to check and accuracy is not: it needs a source of truth.

**Read next**: [Data quality dimensions](../../knowledge/donnees-decision.md#data-quality-dimensions)

### "How do you design a new check?"

- A sheet before the code: rule and dimension, population, source of truth, threshold, severity, owner of the issue, proof that it works.
- An acceptance test: it catches an injected case and stays green on a clean day.
- A shadow run of two to four weeks on real data before it alerts anyone.
- A regular review: false positive rate, issues found, retirement when it no longer helps.

**Read next**: [Designing a check](../../knowledge/donnees-decision.md#designing-a-check), [The lifecycle of a check](../../knowledge/donnees-decision.md#the-lifecycle-of-a-check), [Exercise 6](exercices.md#exercise-6-designing-and-acceptance-testing-a-new-check)

### "How do you reconcile two sources?"

- Control totals first (row count, sum of notionals per day and per product), then row level when they differ.
- A stable matching key, unique on both sides, checked before joining.
- An outer join and four statuses: ok, break, missing, extra; a written tolerance for amounts.
- I end with the totals per status, readable by someone who did not write the query.

**Read next**: [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources), [Exercise 1](exercices.md#exercise-1-reconciling-the-source-and-the-report-in-sql)

### "A check raises 300 alerts a day and the team ignores them, what do you do?"

- I measure: on a sample, how many are real issues, how many are <span class="term" data-term="false-positive">false positives</span>, and why.
- I fix the rule (badly defined population, threshold too low, stale reference source) rather than raising the threshold at random.
- I put it back in shadow mode while I validate the new version.
- I retire the check if it finds nothing another check does not already find.

**Read next**: [Designing a check](../../knowledge/donnees-decision.md#designing-a-check), [The control framework](../../knowledge/reporting-reglementaire.md#the-control-framework)

## Investigating data issues

### "A check failed this morning, what do you do?"

- I assess first: how many rows, since when, which field, already sent or not, is the cause still active?
- I narrow it down with a `GROUP BY` (product, client, source system, date): the breakdown often tells the family of cause.
- I follow one row step by step (source, enrichment, mapping, file sent) up to the link where the value changes.
- I look for what changed on the start date, then I check my cause with a prediction on other rows.
- I warn the right people early with one sentence of impact, before I understand everything.

**Read next**: [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause), [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Exercise 4](exercices.md#exercise-4-investigating-a-failing-check)

### "How do you find the root cause, and how do you know it is the right one?"

- I put the cause in a family: sourcing, mapping, transformation, reference data, timing, manual entry.
- I ask why until I reach a cause a team can fix (the "5 whys"), and I also write down what let the error through.
- A cause is confirmed when it predicts correctly: every row it explains is affected, the others are not.
- I do not stop at "someone keyed it wrong": I look for why the system allowed it.

**Read next**: [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause), [Finding the cause](../../knowledge/incidents.md#finding-the-cause-debugging-methodically), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem)

### "How do you assess the impact of a data issue? How do you prioritise?"

- Six questions: which obligation, which field, how many rows, since when, already sent, is the cause still going?
- I do not judge by volume: three trades never reported come before 3,000 rounded timestamps.
- I write one sentence of impact for a non-specialist: "since June 2, the regulator sees our swaps a thousand times smaller".
- I leave the decision to notify the authority to compliance, with my written assessment.

**Read next**: [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Exercise 7](exercices.md#exercise-7-prioritising-a-backlog-of-data-issues-and-tracking-the-action-plan)

## Regulatory reporting

### "What are EMIR, MiFIR, SFTR? What is the difference?"

- EMIR: derivatives, reported on T+1 to a trade repository, by both counterparties, and tracked over their whole life.
- MiFIR: transactions in financial instruments, reported on T+1 to the authority, often through an ARM, by the executing firm.
- SFTR: securities financing (repos, securities lending), reported on T+1 to a trade repository.
- I also mention MMSR (money market, for the ECB) and the UK equivalents since Brexit, saying what I still need to check.

**Read next**: [The main regimes](../../knowledge/reporting-reglementaire.md#the-main-regimes), [The path of a transaction report](../../knowledge/reporting-reglementaire.md#the-path-of-a-transaction-report)

### "What is a LEI, a UTI? Why does a report get rejected?"

- The <span class="term" data-term="lei">LEI</span> identifies a legal entity (20 characters, ISO 17442), renewed every year; the <span class="term" data-term="uti">UTI</span> identifies a trade, shared by both counterparties.
- Common rejections: LEI missing, malformed or lapsed, UTI different from the counterparty's, unknown ISIN, empty mandatory field, date format.
- I check before sending: format and MOD 97-10 check digits of the LEI, then its status in the GLEIF public file.

**Read next**: [The identifiers that get reports rejected](../../knowledge/reporting-reglementaire.md#the-identifiers-that-get-reports-rejected)

### "Is an accepted report correct?", "You find a field has been wrong for three months, what do you do?"

- The acknowledgement validates the format, not the truth: a notional a thousand times too small goes through.
- I assess, get the source fixed, then send the corrections of the history in small batches, checking the acknowledgements.
- I have compliance decide on notifying the authority.
- I add the accuracy check that would have seen the error on day one.

**Read next**: [Rejections, corrections and late reports](../../knowledge/reporting-reglementaire.md#rejections-corrections-and-late-reports), [The control framework](../../knowledge/reporting-reglementaire.md#the-control-framework)

## Python and automation

### "How do you compare two files in Python?"

- pandas: read with explicit types (identifiers as text, otherwise `00123` becomes `123`).
- `merge(how="outer", indicator=True, validate="one_to_one")`: the outer join sees what is missing, `validate` fails on a duplicate key instead of multiplying rows.
- A tolerance on amounts, and `NaN` handled separately, because `NaN == NaN` is false.
- Beyond a few gigabytes, I filter in SQL first, or I use Polars or DuckDB.

**Read next**: [Analysing and automating with pandas](../../knowledge/donnees-decision.md#analysing-and-automating-with-pandas), [Exercise 3](exercices.md#exercise-3-writing-a-data-quality-check-in-python)

### "Which check have you automated, and how do you make it reliable?"

- I tell the story of a check run by hand that I turned into a scheduled script, with the time saved [example numbers].
- The script lives in a Git repository, with tests on a small dataset that holds the broken cases.
- It runs in the control tool or the orchestrator, not on my laptop, and it has an owner.
- It produces a readable output: a total per status and the list of rows that break.

**Read next**: [Analysing and automating with pandas](../../knowledge/donnees-decision.md#analysing-and-automating-with-pandas), [Orchestrating jobs](../../knowledge/donnees-decision.md#orchestrating-jobs), [Testing data quality](../../knowledge/donnees-decision.md#testing-data-quality)

## Business requirements and UAT

### "How do you write a business requirement for an IT team?"

- A finding with numbers and a verifiable example, the impact in one sentence, the cause if I know it.
- The need written as an expected result, not as a technical solution.
- The out of scope, the <span class="term" data-term="acceptance-criteria">acceptance criteria</span> (non-regression included) and a justified deadline.
- I have it read by someone who does not know the issue: if they do not understand it in two minutes, I rewrite it.

**Read next**: [Writing a business requirement](../../knowledge/conception-tests.md#writing-a-business-requirement), [Exercise 5](exercices.md#exercise-5-writing-the-business-requirement-for-a-remediation)

### "How do you acceptance test a fix or a new check?"

- Positive cases: the case from the ticket is fixed, or caught by the check.
- Negative cases: nothing else changes, and the check stays green on a clean day.
- Boundaries (zero amount, midnight UTC, currency without decimals) and a full real day compared before and after, row by row.
- I sign off or refuse in writing, with the evidence.

**Read next**: [Acceptance testing a fix or a check](../../knowledge/conception-tests.md#acceptance-testing-a-fix-or-a-check), [Characterization tests and golden master](../../knowledge/conception-tests.md#characterization-tests-and-golden-master), [Exercise 6](exercices.md#exercise-6-designing-and-acceptance-testing-a-new-check)

## Stakeholders and follow-up

### "The IT team does not prioritise your fix, what do you do?"

- I check that my request is clear and that the impact is written for a non-specialist.
- I put a number on the cost of delay: how many wrong reports are added each day to the backlog to correct.
- I offer a controlled temporary workaround if one exists, and I document the <span class="term" data-term="accepted-risk">accepted risk</span> if not.
- I escalate through the agreed channel (follow-up committee, regime owner), with facts, not against a person.

**Read next**: [Mapping and aligning stakeholders](../../knowledge/product-management.md#mapping-and-aligning-stakeholders), [Communicating a trade-off](../../knowledge/product-management.md#communicating-a-trade-off), [Time-limited waivers and risk acceptance](../../knowledge/qualite.md#time-limited-waivers-and-risk-acceptance)

### "How do you coordinate IT, front office, middle office and compliance?", "How do you track an action plan?"

- I name who does what for each issue (a <span class="term" data-term="raci">RACI</span> matrix): IT fixes, middle office validates the data, compliance decides on notification.
- One action plan per serious issue: action, owner, date, closing criterion.
- A short regular check-in, and a shared board everyone can read without me.
- I only close after checking the effect in production: the check stays green several days in a row.

**Read next**: [RACI](../../knowledge/culture-entreprise.md#raci), [Following up on actions](../../knowledge/incidents.md#following-up-on-actions), [Exercise 7](exercices.md#exercise-7-prioritising-a-backlog-of-data-issues-and-tracking-the-action-plan)

### "How do you present your results to a busy manager?"

- The conclusion first, in one sentence, then the number that proves it, then what I need from them.
- A simple chart: the trend of the issue backlog, or issues by cause.
- I say what I do not know yet and when I will know it.

**Read next**: [Visualising data](../../knowledge/donnees-decision.md#visualising-data), [Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data)

## Behavioural questions

### "Tell me about a hard data issue you solved"

- I use the <span class="term" data-term="star-method">STAR method</span>: situation, task, action, result, then what I learned.
- I show my approach: assessment, narrowing down, one row followed end to end, the cause checked with a prediction.
- I end with the permanent fix and the check I added, with a number: "the issue never came back, the check caught two similar cases the next quarter" [example numbers].

**Read next**: [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method), [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause)

### "Tell me about a mistake you made"

- A real case, for example a control query with an `INNER JOIN` that did not see missing rows.
- How I found it, what I did right away (warn, fix), and what I changed in how I work (an acceptance test with an injected missing case).
- No fake flaw: the interviewer is looking for someone who reports their mistakes, not someone who never makes any.

**Read next**: [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method), [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources)

### "You found an error in a report already sent, and your manager tells you to wait. What do you do?"

- I document the issue and my assessment in writing, with the numbers.
- I explain the risk of waiting: the backlog to correct grows, and an error found by the regulator costs more than an error reported.
- I suggest that compliance, who owns the decision, makes it.
- I do not hide the issue and I do not fix it quietly.

**Read next**: [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Rejections, corrections and late reports](../../knowledge/reporting-reglementaire.md#rejections-corrections-and-late-reports)

## Elimination criteria

Three questions where a single bad answer is enough to rule out a data quality control analyst candidate.

| Interviewer's question | Answer that eliminates | What I answer | Read next |
|---|---|---|---|
| "How do you find what is missing from the report?" | "I compare the two tables with a join on the ID." (without saying which one, or with an `INNER JOIN`) | An outer join that starts from the source, one status per row, and the totals per status; I say that the `INNER JOIN` hides exactly the missing rows. | [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources) |
| "A check is failing, what do you do?" | "I fix the rows in the report so that it passes." | I assess, look for the cause at the source, have the faulty link fixed by its owner and check the effect. | [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause) |
| "You find an old error already sent to the regulator?" | "If nobody saw it, it is not urgent." | I assess it in writing, warn my manager and compliance, who decides on notification; I have the source and the history corrected. | [Rejections, corrections and late reports](../../knowledge/reporting-reglementaire.md#rejections-corrections-and-late-reports) |

## The 3 things a data control analyst does all the time

1. **Prove with data, not intuition.** Every statement comes with a query, a number and a verifiable example. Example: "3,400 swaps since June 2, including T-88213", not "there is an issue with swaps".
2. **Trace back to the cause, and get it fixed there.** A fix in the report is a plaster; the permanent remediation sits with the owner of the faulty link. Example: the mapping table fixed and protected, rather than 200 rows patched every day.
3. **Turn every issue into a check.** What was found by hand once must be found automatically next time. Example: an accuracy check of the notional against the source, added after the investigation.

## Simple structure for an oral answer

For a behavioural question, I follow the STAR method and end with what I learned ([Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method)). For a case study (a data issue, a check to design), I follow this thread:

1. **Clarify**: which data, which rule, which deadline? One or two questions, not ten.
2. **Assess**: how many, since when, which field, already sent, still going?
3. **Narrow down**: by product, client, system, date.
4. **Trace back**: one row followed end to end, what changed on the start date.
5. **Check**: does the cause correctly predict the other rows?
6. **Fix**: who fixes what, at the source and in the history, with which acceptance criteria.
7. **Prevent**: the check that would have seen it on day one.

The core idea: a data control analyst is not judged by the number of queries written. They quickly find what is wrong, prove why, get the right team to fix the source, and leave behind a check that stops the error from coming back.

## Measuring success

I am often asked "how do you know your work helped?". My answer takes the same shape: a **baseline** measured before (for example, 60% of data issues found by our checks, the rest by the trade repository or other teams), the **same measure after** on the next period, and a **guardrail metric** that must not degrade (the false positive rate of the checks). Then I give, per solution, an internal <span class="term" data-term="sli">SLI</span> and <span class="term" data-term="slo">SLO</span>; an <span class="term" data-term="sla">SLA</span> only exists when a contract provides for it, for example when the bank reports on behalf of a client.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| daily checks | share of data issues found by our checks rather than by the trade repository or the regulator | at least 95% [Take with caution: example value] | not applicable: no external contract |
| investigation | median time between the alert and the identified cause | 2 working days at most [Take with caution: example value, depends on complexity] | not applicable: no external contract |
| remediation plans | serious issues open for more than 30 days | none [Take with caution: example value] | not applicable: no external contract |
| quality of the checks | false positive rate per check over the month | under 10% [Take with caution: example value] | not applicable: no external contract |
| reporting for a client under delegation | share of the client's reports accepted on T+1 | at least 99.5% | per the delegation contract, with possible penalties |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Reciting the regimes**: I recite EMIR articles without saying what the regulator does with the data. | The interviewer sees a learned sheet, not understanding. | I start from what the regulator does not see because of an error ([Regulatory reporting](#regulatory-reporting)). |
| **Fixing without looking**: to "a check is failing", I answer with a fix of the rows. | Elimination criterion: I show that I treat the symptom. | Assess, narrow down, trace back, check, get the source fixed ([Investigating data issues](#investigating-data-issues)). |
| **Inner join**: I write an `INNER JOIN` to find the breaks. | Missing rows, the most serious issue, never show up. | Outer join and one status per row ([SQL](#sql)). |
| **Everything is critical**: I present every issue as urgent. | IT teams no longer know what to do first. | The six assessment questions, one sentence of impact ([Investigating data issues](#investigating-data-issues)). |
| **Writing the solution for IT**: my business requirement says which table to change. | I become responsible for a technical choice, and IT does not suggest anything better. | The need as an expected result, with acceptance criteria ([Business requirements and UAT](#business-requirements-and-uat)). |
| **Answering in the conditional**: I say "I would" without any lived story. | The answer sounds like a recited manual. | One STAR story per theme, with my numbers ([Behavioural questions](#behavioural-questions)). |
| **Hiding an error**: I imply that an old error can wait if nobody saw it. | The interviewer hears a risk for the bank. | I assess, warn, and compliance decides ([Behavioural questions](#behavioural-questions)). |
