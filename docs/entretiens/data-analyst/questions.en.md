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

**In plain words.** At `my-bank`, the director asks why yesterday's EMIR report has 40 fewer swaps than the `trade-store` database. The data engineer built the pipe that copies the data, the data scientist would predict tomorrow's volumes; ada, the analyst, finds the 40 rows, explains why they are missing and tells the director in one sentence. The analyst answers a question with data that already exists.

- A data analyst answers questions with existing data: queries, compares, explains a gap and makes it understandable for someone who decides.
- A data engineer builds and runs the pipes that carry the data; a data scientist builds models that predict.
- In a control team, the analyst is the first to see a data issue and the last to check that it is fixed; they do not fix other teams' systems themselves.
- Example: I am not accountable for "the query runs", but for "the regulator receives correct amounts, and we prove it every day".

**The answer to avoid**: "A data analyst is the person who builds dashboards." A control team's interviewer hears someone who presents numbers, not someone who finds what is wrong and gets it fixed.

**My 30-second answer**:

> "A data analyst answers questions with data that already exists: they query, compare, explain a gap and make it understandable for someone who decides. A data engineer builds the pipes that carry that data, and a data scientist builds models that predict. For example, if yesterday's report has 40 fewer trades than the source database, I am the one who finds which ones, why, and explains it to the manager. In a control team, I am the first to see the issue and the last to check it is fixed, but I do not fix other teams' systems myself. What I am accountable for is not that my query runs, it is that the regulator receives correct amounts and that we can prove it every day."

**Read next**: [Checking data quality](../../knowledge/donnees-decision.md#checking-data-quality), [Data platform](../../knowledge/donnees-decision.md#data-platform), [Data science and predictive models](../../knowledge/donnees-decision.md#data-science-and-predictive-models)

### "Why regulatory data control?", "What do you know about our business?"

**In plain words.** The regulator does not see the trading floors of `my-bank`: it only sees the reports the bank sends every day (one record per trade, with amount, counterparty, date). If a swap shows up a thousand times smaller, the regulator underestimates the bank's risk without knowing it. My job is to keep that view right.

- I show that I understand what is at stake: the regulator only sees the market through these reports, so a wrong row is a hole in its view.
- I name the team's regimes and what they cover: EMIR for derivatives, MiFIR for securities transactions, SFTR for securities financing, MMSR for the money market.
- I link it to what I enjoy: finding a cause, proving it with data, getting several teams moving.
- I do not invent finance experience I do not have: I say what I learned and what I can transfer.

**The answer to avoid**: "I was looking for a job in finance, and I like data." It is true of a hundred candidates, and it does not show I understand what these reports are for.

**My 30-second answer**:

> "The regulator only sees the market through these reports: a wrong row is a hole in its view of risk. Each regime covers one kind of deal: EMIR for derivatives, MiFIR for securities transactions, SFTR for securities financing such as repos, MMSR for the money market. What draws me is what the job asks every day: finding a cause, proving it with data and getting several teams to fix it. I have not worked on a trading floor, so I say what I learned about these regimes and what I transfer from my own experience, for example root cause work on data that does not add up."

**Read next**: [Why these reports exist](../../knowledge/reporting-reglementaire.md#why-these-reports-exist), [The main regimes](../../knowledge/reporting-reglementaire.md#the-main-regimes)

## SQL

### "What is the difference between INNER JOIN and LEFT JOIN? How do you find the trades missing from the report?"

**In plain words.** The `trade-store` database holds 1,000 trades from yesterday, the report holds 960. An `INNER JOIN` (a join that only keeps rows present on both sides) returns 960 rows and hides the 40 missing ones. A `LEFT JOIN` starting from the source keeps all 1,000, and the 40 with no match have an empty report side (`NULL`): those are the ones I am looking for.

- `INNER JOIN` keeps what exists on both sides; `LEFT JOIN` keeps the whole left table, with `NULL`s where nothing matches.
- To find what is missing: `LEFT JOIN` the report onto the source, then `WHERE r.trade_id IS NULL`.
- For a full reconciliation (missing and extra), `FULL OUTER JOIN` and one status per row.
- I say how many rows each query returns on a small example: that is what the interviewer checks.

**The answer to avoid**: "I join the two tables on the ID and look." Without saying which join, or with an `INNER JOIN`, I show exactly the query that never sees missing rows, the knockout criterion for this job.

**My 30-second answer**:

> "An INNER JOIN only keeps what exists on both sides, a LEFT JOIN keeps the whole left table and puts NULLs where nothing matches. For example, with 1,000 trades in the source and 960 in the report, the INNER JOIN returns 960 rows and the 40 missing ones vanish. To find them, I start from the source, LEFT JOIN the report, and keep the rows where the report-side ID is NULL: I get exactly the 40. If I also want the extra rows in the report, I move to a FULL OUTER JOIN with one status per row: ok, missing, extra."

**Read next**: [Finding what is missing](../../knowledge/sql.md#finding-what-is-missing-left-join-is-null), [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources), [Exercise 1](exercices.md#exercise-1-reconciling-the-source-and-the-report-in-sql)

### "How do you find duplicates?", "How do you keep the latest version of each trade?"

**In plain words.** In `trade-store`, trade T-1001 appears three times: created once, amended twice (versions 1, 2, 3). That is not a duplicate, it is three versions, and the report must keep only the latest. A real duplicate is two identical rows for the same version, which would report the same deal twice.

- Duplicates: `GROUP BY` on the business key, `HAVING COUNT(*) > 1`, then I read the rows to tell a real duplicate from two versions.
- Latest version: `ROW_NUMBER() OVER (PARTITION BY trade_id ORDER BY version DESC)` in a CTE, then `WHERE rn = 1`.
- I point out that `WHERE` cannot filter on the rank directly, hence the outer query.
- I name the trap: two versions with the same timestamp, so I add a second sort key for a stable result.

**The answer to avoid**: "I use DISTINCT to remove duplicates." DISTINCT only removes strictly identical rows: it keeps the three versions of T-1001, and it hides the real duplicates instead of flagging them.

**My 30-second answer**:

> "To find duplicates, I GROUP BY the business key, for example the trade ID and version, with HAVING COUNT(*) greater than 1, then I read the rows found to tell a real duplicate from two versions. To keep the latest version of each trade, I number the rows with ROW_NUMBER, partitioned by trade ID and sorted by version descending, in a CTE, then I keep rank 1. I need the outer query because WHERE cannot filter directly on the result of a window function. And if two versions share the same timestamp, I add a second sort key, otherwise the result can change from one run to the next."

**Read next**: [Finding duplicates](../../knowledge/sql.md#finding-duplicates), [Window functions](../../knowledge/sql.md#window-functions), [Subquery and CTE](../../knowledge/sql.md#subquery-and-cte-with), [Exercise 2](exercices.md#exercise-2-keeping-the-latest-version-of-each-trade-and-finding-duplicates)

### "Which traps make a query wrong?"

**In plain words.** ada compares amounts with `WHERE source_amount <> report_amount` and finds zero breaks. Yet 12 rows have an empty amount (`NULL`, meaning unknown) in the report: comparing with `NULL` gives neither true nor false, so those rows silently drop out. A query can be wrong without any visible error.

- `NULL` is not compared with `=` or `<>`: `IS NULL`, `IS DISTINCT FROM`.
- Row multiplication: a join on a non-unique key doubles the sums with no visible error.
- Dates and time zones: a trade at 0:30 am in Paris is still the previous day in UTC, so it moves to another reporting day.
- Money: never a floating-point type, and a written tolerance to compare two computed amounts.

**The answer to avoid**: "If the query runs without error, the result is right." The worst traps (NULL, a join that doubles rows, time zones) give a wrong number with no message at all, and that number goes to the regulator.

**My 30-second answer**:

> "I watch for four traps that make a result wrong with no error message. The first is NULL: it does not compare with equals or not equals, so I use IS NULL or IS DISTINCT FROM. The second is a join on a key that is not unique: each row gets duplicated and the sums double. The third is time zones: a trade at 0:30 am in Paris is still the previous day in UTC, so it moves to another reporting day. The last is money: never a floating-point type, and a written tolerance to compare two computed amounts."

**Read next**: [NULL is not compared with =](../../knowledge/sql.md#null-is-not-compared-with), [The multiplication trap](../../knowledge/sql.md#the-multiplication-trap), [Dates and time zones](../../knowledge/sql.md#dates-and-time-zones), [Money](../../knowledge/sql.md#money)

## Data quality and checks

### "What are the data quality dimensions?"

**In plain words.** Yesterday's report has three problems: 40 trades missing, a currency written `EURO` instead of `EUR`, and a notional (the reference amount of the contract) of 1,000 instead of 1,000,000. Those are three different dimensions: completeness, validity, accuracy. The last one is the most dangerous, because the value looks fine.

- I name the six dimensions from DAMA UK (2013): completeness, uniqueness, timeliness, validity, accuracy, consistency.
- One example per dimension, taken from the business: 40 trades missing from the report (completeness), a currency `EURO` (validity), a wrong but well-formed notional (accuracy).
- I stress that validity is easy to check and accuracy is not: it needs a source of truth.

**The answer to avoid**: "Quality means the data is clean." The word says nothing measurable, and it does not tell a wrong format, easy to spot, from a wrong but well-formed amount, which goes through everywhere.

**My 30-second answer**:

> "I start from the six dimensions of DAMA UK, published in 2013: completeness, uniqueness, timeliness, validity, accuracy and consistency. I give one business example for each: 40 trades missing from the report is completeness; a currency written EURO instead of EUR is validity; a wrong but well-formed notional is accuracy. Validity is easy to check, with a format rule. Accuracy is not: I need to compare against a source of truth, for example the trade database or the confirmation sent to the client."

**Read next**: [Data quality dimensions](../../knowledge/donnees-decision.md#data-quality-dimensions)

### "How do you design a new check?"

**In plain words.** grace wants a check that every reported swap has a valid LEI (the official identifier of the counterparty company). If ada writes it and switches it on the same day, it may fire 500 times on the first morning because of a stale reference table, and the team learns to ignore it. A check gets designed, tested and run in before it alerts anyone.

- A sheet before the code: rule and dimension, population, source of truth, threshold, severity, owner of the issue, proof that it works.
- An acceptance test: it catches an injected case and stays green on a clean day.
- A shadow run of two to four weeks on real data before it alerts anyone.
- A regular review: false positive rate, issues found, retirement when it no longer helps.

**The answer to avoid**: "I write the query and put it in production." With no design sheet and no trial period, nobody knows who gets the alert or whether it is right, and the check becomes noise in its first week.

**My 30-second answer**:

> "Before writing code, I fill in a sheet: the rule and its dimension, the population, the source of truth, the threshold, the severity, who receives the issue, and how I prove the check works. Then I test it: it must catch a case I inject on purpose and stay green on a clean day. Next I run it in shadow mode for two to four weeks on real data, alerting nobody, to measure its false positives. Once live, I review it regularly, and I retire it when it no longer finds anything useful."

**Read next**: [Designing a check](../../knowledge/donnees-decision.md#designing-a-check), [The lifecycle of a check](../../knowledge/donnees-decision.md#the-lifecycle-of-a-check), [Exercise 6](exercices.md#exercise-6-designing-and-acceptance-testing-a-new-check)

### "How do you reconcile two sources?"

**In plain words.** Reconciling means checking that two systems say the same thing: here `trade-store` and the report that was sent. ada first compares the day's totals, 1,000 rows and 5 billion on one side, 998 rows and 4.9 billion on the other [example numbers]. The totals say there is a gap, then the row-level comparison says which one.

- Control totals first (row count, sum of notionals per day and per product), then row level when they differ.
- A stable matching key, unique on both sides, checked before joining.
- An outer join and four statuses: ok, break, missing, extra; a written tolerance for amounts.
- I end with the totals per status, readable by someone who did not write the query.

**The answer to avoid**: "I compare both files row by row in Excel." On thousands of rows I miss breaks, I cannot rerun the comparison tomorrow, and nobody can check it.

**My 30-second answer**:

> "I start with control totals: the row count and the sum of notionals per day and per product. If the totals match, I stop there; if they differ, I go down to row level. Before joining, I check that my matching key is stable and unique on both sides, otherwise the join multiplies rows. I use an outer join and give each row a status: ok, break, missing or extra, with a written tolerance for amounts. I end with a total per status, readable by someone who did not write the query."

**Read next**: [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources), [Exercise 1](exercices.md#exercise-1-reconciling-the-source-and-the-report-in-sql)

### "A check raises 300 alerts a day and the team ignores them, what do you do?"

**In plain words.** The LEI check sends 300 alerts every morning, and the team deletes them unread. ada picks 30 at random: 27 are false positives (alerts on correct rows), because the LEI reference table has not been refreshed for a month [example numbers]. A check that is ignored no longer checks anything.

- I measure: on a sample, how many are real issues, how many are <span class="term" data-term="false-positive">false positives</span>, and why.
- I fix the rule (badly defined population, threshold too low, stale reference source) rather than raising the threshold at random.
- I put it back in shadow mode while I validate the new version.
- I retire the check if it finds nothing another check does not already find.

**The answer to avoid**: "I raise the threshold so there are fewer alerts." I cut the noise at random, and I may also silence the three real issues of the day.

**My 30-second answer**:

> "I start by measuring: on a sample, for example 30 alerts, I count how many are real issues and how many are false positives, and for what reason. Then I fix the cause in the rule: a badly defined population, a threshold too low, or a stale reference source. I do not raise the threshold at random, because I risk hiding the real issues too. I put the new version back in shadow mode while I validate it. And if the check finds nothing another check does not already find, I retire it."

**Read next**: [Designing a check](../../knowledge/donnees-decision.md#designing-a-check), [The control framework](../../knowledge/reporting-reglementaire.md#the-control-framework)

## Investigating data issues

### "A check failed this morning, what do you do?"

**In plain words.** At 8 am, the notional accuracy check is red on 3,400 swaps. ada does not start by fixing: she asks how many, since when, which field, has it already gone to the regulator. The breakdown shows that every row comes from the same source system since June 2 [example numbers]: the cause is almost found.

- I assess first: how many rows, since when, which field, already sent or not, is the cause still active?
- I narrow it down with a `GROUP BY` (product, client, source system, date): the breakdown often tells the family of cause.
- I follow one row step by step (source, enrichment, mapping, file sent) up to the link where the value changes.
- I look for what changed on the start date, then I check my cause with a prediction on other rows.
- I warn the right people early with one sentence of impact, before I understand everything.

**The answer to avoid**: "I fix the rows in the report so it passes." That is the knockout answer for the job: I hide the symptom, the error comes back tomorrow, and nobody knows what was already sent wrong.

**My 30-second answer**:

> "First I assess: how many rows, since when, which field, has it already been sent, and is the cause still active? Then I narrow it down with a GROUP BY on product, client, source system and date, because the breakdown often shows the family of cause. Next I follow one row step by step, from the source to the file sent, to find the link where the value changes, and I look for what changed on the start date. I check my cause by predicting which other rows must be affected. And I warn the right people early with one sentence of impact, without waiting to understand everything."

**Read next**: [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause), [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Exercise 4](exercices.md#exercise-4-investigating-a-failing-check)

### "How do you find the root cause, and how do you know it is the right one?"

**In plain words.** 3,400 swaps are reported a thousand times too small. ada traces it back: the notional is divided by a thousand in `report-builder`, because the unit mapping table was changed on June 2, because nobody reviews changes to that table [example]. The root cause is the link a team can fix so the error does not come back.

- I put the cause in a family: sourcing, mapping, transformation, reference data, timing, manual entry.
- I ask why until I reach a cause a team can fix (the "5 whys"), and I also write down what let the error through.
- A cause is confirmed when it predicts correctly: every row it explains is affected, the others are not.
- I do not stop at "someone keyed it wrong": I look for why the system allowed it.

**The answer to avoid**: "Someone keyed it in wrong." I stop at a culprit instead of a cause: nothing prevents the same error tomorrow, and the team starts hiding its mistakes.

**My 30-second answer**:

> "I first put the cause in a family: data sourcing, mapping, transformation, reference data, timing or manual entry. Then I ask why, several times, until I reach a cause a team can fix, that is the five whys, and I also write down what let the error through. I know it is the right cause when it predicts correctly: every row it explains is affected, and the others are not. For example, if I think it is a currency mapping, every row in that currency must be wrong, and no other. And if someone keyed something wrong, I look for why the system allowed it."

**Read next**: [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause), [Finding the cause](../../knowledge/incidents.md#finding-the-cause-debugging-methodically), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem)

### "How do you assess the impact of a data issue? How do you prioritise?"

**In plain words.** ada has two open issues: 3,000 trades with a time rounded to the minute, and 3 trades never reported. By volume, the first looks worse. Yet three deals completely invisible to the regulator are a heavier breach than an imprecise time: severity is not read from the row count.

- Six questions: which obligation, which field, how many rows, since when, already sent, is the cause still going?
- I do not judge by volume: three trades never reported come before 3,000 rounded timestamps.
- I write one sentence of impact for a non-specialist: "since June 2, the regulator sees our swaps a thousand times smaller".
- I leave the decision to notify the authority to compliance, with my written assessment.

**The answer to avoid**: "I handle the issue that touches the most rows first." I leave the issue that really matters to the regulator waiting, and I make IT teams believe everything is about volume.

**My 30-second answer**:

> "I assess each issue with six questions: which obligation, which field, how many rows, since when, has it already been sent, and is the cause still going? I do not judge by volume: three trades never reported come before 3,000 timestamps rounded to the minute. Then I write one sentence of impact a non-specialist understands, for example: since June 2, the regulator sees our swaps a thousand times smaller. Finally, the decision to notify the authority is not mine: I leave it to compliance, with my written assessment."

**Read next**: [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Exercise 7](exercices.md#exercise-7-prioritising-a-backlog-of-data-issues-and-tracking-the-action-plan)

## Regulatory reporting

### "What are EMIR, MiFIR, SFTR? What is the difference?"

**In plain words.** `my-bank` signs an interest rate swap with another bank, buys a share for a client, and lends bonds against cash. Those are three different deals, reported under three regimes (three European regulations): EMIR for the swap, MiFIR for the share purchase, SFTR for the securities loan. All three are reported the next day, on T+1.

- EMIR: derivatives, reported on T+1 to a trade repository, by both counterparties, and tracked over their whole life.
- MiFIR: transactions in financial instruments, reported on T+1 to the authority, often through an ARM, by the executing firm.
- SFTR: securities financing (repos, securities lending), reported on T+1 to a trade repository.
- I also mention MMSR (money market, for the ECB) and the UK equivalents since Brexit, saying what I still need to check.

**The answer to avoid**: "They are three European reporting regulations." True but empty: I say neither what each one covers, nor who reports, nor to whom.

**My 30-second answer**:

> "They are three reporting regimes, each for one kind of deal, all reported the next day, on T+1. EMIR covers derivatives, like an interest rate swap: both counterparties report to a trade repository and track the trade over its whole life. MiFIR covers transactions in financial instruments, like buying a share: the executing firm reports to the authority, often through an ARM, an approved firm that passes these reports on. SFTR covers securities financing, like repos and securities lending, reported to a trade repository. I also mention MMSR for the money market, sent to the ECB, and the UK equivalents since Brexit, saying what I still need to check."

**Read next**: [The main regimes](../../knowledge/reporting-reglementaire.md#the-main-regimes), [The path of a transaction report](../../knowledge/reporting-reglementaire.md#the-path-of-a-transaction-report)

### "What is a LEI, a UTI? Why does a report get rejected?"

**In plain words.** Swap T-88213 between `my-bank` and another bank carries two identifiers: the LEI, a 20-character code that identifies each company, and the UTI, the unique trade number that both banks must report identically. If the counterparty's LEI has lapsed or the two UTIs differ, the report is rejected. These identifiers cause a large share of rejections.

- The <span class="term" data-term="lei">LEI</span> identifies a legal entity (20 characters, ISO 17442), renewed every year; the <span class="term" data-term="uti">UTI</span> identifies a trade, shared by both counterparties.
- Common rejections: LEI missing, malformed or lapsed, UTI different from the counterparty's, unknown ISIN, empty mandatory field, date format.
- I check before sending: format and MOD 97-10 check digits of the LEI, then its status in the GLEIF public file.

**The answer to avoid**: "A report is rejected when the data is bad." Too vague: the interviewer expects the precise causes, and proof that I know how to check them before sending.

**My 30-second answer**:

> "The LEI identifies a legal entity: it is a 20-character code defined by the ISO 17442 standard, renewed every year. The UTI identifies a trade, and both counterparties must report the same one. Common rejections are a LEI missing, malformed or lapsed, a UTI different from the counterparty's, an unknown ISIN, the code of a security, an empty mandatory field, or a wrong date format. I check before sending: the LEI format and its MOD 97-10 check digits, then its status in the public file of the GLEIF, the body that runs LEIs."

**Read next**: [The identifiers that get reports rejected](../../knowledge/reporting-reglementaire.md#the-identifiers-that-get-reports-rejected)

### "Is an accepted report correct?", "You find a field has been wrong for three months, what do you do?"

**In plain words.** The trade repository sends back an "accepted" acknowledgement for swap T-88213, while its notional is 1,000 instead of 1,000,000. The acknowledgement only checks that the file is well formed: right format, fields filled in. "Accepted" does not mean "correct".

- The acknowledgement validates the format, not the truth: a notional a thousand times too small goes through.
- I assess, get the source fixed, then send the corrections of the history in small batches, checking the acknowledgements.
- I have compliance decide on notifying the authority.
- I add the accuracy check that would have seen the error on day one.

**The answer to avoid**: "If it is accepted, it is fine." I let months of wrong amounts go out unseen, and the error is found by the regulator instead of being reported by the bank.

**My 30-second answer**:

> "No, the acknowledgement validates the format, not the truth: a notional a thousand times too small goes through without a problem. If I find a field has been wrong for three months, I first assess the issue in writing: how many rows, since when, what impact. I get the cause fixed at the source, then I send the corrections of the history in small batches, checking each acknowledgement. The decision to notify the authority belongs to compliance, so I bring it to them. And I add the accuracy check that would have caught the error on day one."

**Read next**: [Rejections, corrections and late reports](../../knowledge/reporting-reglementaire.md#rejections-corrections-and-late-reports), [The control framework](../../knowledge/reporting-reglementaire.md#the-control-framework)

## Python and automation

### "How do you compare two files in Python?"

**In plain words.** ada compares two CSV exports of 200,000 rows with pandas, the Python library for data tables. On reading, the ID `00123` becomes the number `123` on one side only, and 5,000 rows look missing while they are there. The trap is not the comparison, it is the reading.

- pandas: read with explicit types (identifiers as text, otherwise `00123` becomes `123`).
- `merge(how="outer", indicator=True, validate="one_to_one")`: the outer join sees what is missing, `validate` fails on a duplicate key instead of multiplying rows.
- A tolerance on amounts, and `NaN` handled separately, because `NaN == NaN` is false.
- Beyond a few gigabytes, I filter in SQL first, or I use Polars or DuckDB.

**The answer to avoid**: "I loop over the rows of both files." It is slow, it does not see duplicate keys, and it compares different types without saying so.

**My 30-second answer**:

> "I use pandas, and I read the files with explicit types: IDs as text, otherwise 00123 becomes 123 and no longer matches. Then I do an outer merge with indicator, which tells me for each row whether it is on both sides or only one, and validate one_to_one, which fails on a duplicate key instead of silently multiplying rows. For amounts, I apply a tolerance, and I handle NaN separately, because NaN equals NaN returns false. Beyond a few gigabytes, I filter in SQL first, or I switch to Polars or DuckDB."

**Read next**: [Analysing and automating with pandas](../../knowledge/donnees-decision.md#analysing-and-automating-with-pandas), [Exercise 3](exercices.md#exercise-3-writing-a-data-quality-check-in-python)

### "Which check have you automated, and how do you make it reliable?"

**In plain words.** Every morning, ada spent an hour running a query, pasting the result into a spreadsheet and emailing it. She turns it into a scheduled script, tested and stored in Git, that produces the same result on its own at 7 am [example]. An automated check is only reliable once it no longer depends on her.

- I tell the story of a check run by hand that I turned into a scheduled script, with the time saved [example numbers].
- The script lives in a Git repository, with tests on a small dataset that holds the broken cases.
- It runs in the control tool or the orchestrator, not on my laptop, and it has an owner.
- It produces a readable output: a total per status and the list of rows that break.

**The answer to avoid**: "I wrote a script that runs on my laptop every morning." The day I am on leave or my laptop is off, the check stops running, and nobody notices.

**My 30-second answer**:

> "Fictional example, to replace with my own story: every morning, I spent an hour running a LEI check by hand and pasting the result into a spreadsheet. I turned it into a scheduled script, stored in a Git repository, with tests on a small dataset that holds the broken cases on purpose. It runs in the team's control tool, not on my laptop, and it has a named owner. It produces a readable output: a total per status and the list of rows that break. The result was five hours saved a week [example numbers], and the check runs even when I am away."

**Read next**: [Analysing and automating with pandas](../../knowledge/donnees-decision.md#analysing-and-automating-with-pandas), [Orchestrating jobs](../../knowledge/donnees-decision.md#orchestrating-jobs), [Testing data quality](../../knowledge/donnees-decision.md#testing-data-quality)

## Business requirements and UAT

### "How do you write a business requirement for an IT team?"

**In plain words.** A business requirement is the document that tells IT what is wrong and what result is expected. ada writes: "since June 2, 3,400 swaps are reported a thousand times too small, for example T-88213; I expect the reported notional to equal the one in `trade-store`" [example]. She describes the result, not the table to change.

- A finding with numbers and a verifiable example, the impact in one sentence, the cause if I know it.
- The need written as an expected result, not as a technical solution.
- The out of scope, the <span class="term" data-term="acceptance-criteria">acceptance criteria</span> (non-regression included) and a justified deadline.
- I have it read by someone who does not know the issue: if they do not understand it in two minutes, I rewrite it.

**The answer to avoid**: "Change the unit column in the mapping table." I impose a technical solution, I become accountable for it, and IT does not suggest anything better.

**My 30-second answer**:

> "I start with a finding with numbers and a verifiable example, for example 3,400 wrong swaps since June 2 including trade T-88213, then the impact in one sentence, and the cause if I know it. I write the need as an expected result, not as a technical solution: the reported notional must equal the one in the source. I add what is out of scope, the acceptance criteria, meaning the conditions to call it done, non-regression included, and a justified deadline. Before sending it, I have it read by someone who does not know the issue: if they do not understand it in two minutes, I rewrite it."

**Read next**: [Writing a business requirement](../../knowledge/conception-tests.md#writing-a-business-requirement), [Exercise 5](exercices.md#exercise-5-writing-the-business-requirement-for-a-remediation)

### "How do you acceptance test a fix or a new check?"

**In plain words.** IT delivers the notional fix. Acceptance testing means checking it works before it goes live. ada checks that T-88213 is now right, but also that the 50,000 other rows of the day have not moved: a fix that breaks something else is worse than no fix.

- Positive cases: the case from the ticket is fixed, or caught by the check.
- Negative cases: nothing else changes, and the check stays green on a clean day.
- Boundaries (zero amount, midnight UTC, currency without decimals) and a full real day compared before and after, row by row.
- I sign off or refuse in writing, with the evidence.

**The answer to avoid**: "I check that the case from the ticket is fixed." I miss the regression: the fix repairs swaps and may break currencies without decimals.

**My 30-second answer**:

> "I test four things. Positive cases: the case from the ticket is fixed, or caught if it is a new check. Negative cases: nothing else changes, and the check stays green on a clean day. Boundaries: a zero amount, a trade at midnight UTC, a currency without decimals like the yen. And a full real day, compared before and after the fix, row by row. At the end, I sign off or refuse in writing, with the evidence."

**Read next**: [Acceptance testing a fix or a check](../../knowledge/conception-tests.md#acceptance-testing-a-fix-or-a-check), [Characterization tests and golden master](../../knowledge/conception-tests.md#characterization-tests-and-golden-master), [Exercise 6](exercices.md#exercise-6-designing-and-acceptance-testing-a-new-check)

## Stakeholders and follow-up

### "The IT team does not prioritise your fix, what do you do?"

**In plain words.** ada sent her fix request three weeks ago, and the `report-builder` IT team has other emergencies. Every day of delay adds 170 wrong reports to the backlog that will have to be resent [example numbers]. That number, more than a reminder, is what moves priorities.

- I check that my request is clear and that the impact is written for a non-specialist.
- I put a number on the cost of delay: how many wrong reports are added each day to the backlog to correct.
- I offer a controlled temporary workaround if one exists, and I document the <span class="term" data-term="accepted-risk">accepted risk</span> if not.
- I escalate through the agreed channel (follow-up committee, regime owner), with facts, not against a person.

**The answer to avoid**: "I chase them every day until they deal with it." I become a nuisance without giving an argument, and I turn priority into a matter of people.

**My 30-second answer**:

> "First I check that my request is clear and that the impact is written for a non-specialist, because the problem sometimes comes from there. Then I put a number on the cost of delay: for example, how many wrong reports are added each day to the backlog to correct. I offer a controlled temporary workaround if one exists; if not, I get the accepted risk documented, meaning a manager decides in writing to wait, knowing the cost. If nothing moves, I escalate through the agreed channel, like the follow-up committee or the regime owner, with facts, never against a person."

**Read next**: [Mapping and aligning stakeholders](../../knowledge/product-management.md#mapping-and-aligning-stakeholders), [Communicating a trade-off](../../knowledge/product-management.md#communicating-a-trade-off), [Time-limited waivers and risk acceptance](../../knowledge/qualite.md#time-limited-waivers-and-risk-acceptance)

### "How do you coordinate IT, front office, middle office and compliance?", "How do you track an action plan?"

**In plain words.** For the swap issue, four teams are involved: IT fixes `report-builder`, alan in middle office (the team that checks deals after they are signed) validates the amounts, katherine in compliance decides whether to notify the authority. If each thinks it is someone else's job, nothing moves. My role is that everyone knows what they do and by when.

- I name who does what for each issue (a <span class="term" data-term="raci">RACI</span> matrix): IT fixes, middle office validates the data, compliance decides on notification.
- One action plan per serious issue: action, owner, date, closing criterion.
- A short regular check-in, and a shared board everyone can read without me.
- I only close after checking the effect in production: the check stays green several days in a row.

**The answer to avoid**: "I set up a big meeting with everyone." With no owner per action and no date, the meeting ends with no decision and the issue stays open for months.

**My 30-second answer**:

> "For each issue, I name who does what with a RACI matrix, a table that says who does the work, who decides, who is consulted and who is informed: IT fixes, middle office validates the data, compliance decides on notification. For each serious issue, I write an action plan with the action, the owner, the date and the closing criterion. I run a short regular check-in, and keep a shared board everyone can read without me. And I only close an action after checking the effect in production, for example the check staying green several days in a row."

**Read next**: [RACI](../../knowledge/culture-entreprise.md#raci), [Following up on actions](../../knowledge/incidents.md#following-up-on-actions), [Exercise 7](exercices.md#exercise-7-prioritising-a-backlog-of-data-issues-and-tracking-the-action-plan)

### "How do you present your results to a busy manager?"

**In plain words.** grace has two minutes between meetings. If ada starts with her method, grace leaves without knowing what to decide. If she starts with "the serious issue backlog has halved, I need a go-ahead to correct the history" [example], grace decides on the spot.

- The conclusion first, in one sentence, then the number that proves it, then what I need from them.
- A simple chart: the trend of the issue backlog, or issues by cause.
- I say what I do not know yet and when I will know it.

**The answer to avoid**: "I present my approach in order, then the results." The manager tunes out before the conclusion and does not know what I need from them.

**My 30-second answer**:

> "I give the conclusion first, in one sentence, then the number that proves it, then what I need from the person. For example: the serious issue backlog halved in a month, the main cause is fixed, and I need a go-ahead to resend the history. If a chart helps, I show a single simple one, like the trend of the issue backlog or issues by cause. I also say what I do not know yet and when I will know it. I keep the method for the questions."

**Read next**: [Visualising data](../../knowledge/donnees-decision.md#visualising-data), [Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data)

## Behavioural questions

### "Tell me about a hard data issue you solved"

**In plain words.** The interviewer is not looking for the most technical issue: they want to see my approach on a real case, from the first signal to the check that stops it coming back. The STAR method (situation, task, action, result) gives the order of the story. I always end with what I learned.

- I use the <span class="term" data-term="star-method">STAR method</span>: situation, task, action, result, then what I learned.
- I show my approach: assessment, narrowing down, one row followed end to end, the cause checked with a prediction.
- I end with the permanent fix and the check I added, with a number: "the issue never came back, the check caught two similar cases the next quarter" [example numbers].

**The answer to avoid**: "I have solved lots of data issues, I am quite good at it." With no specific story, the interviewer has no evidence, and moves on to the next candidate who has one.

**My 30-second answer**:

> "Fictional example, to replace with my own story: one Monday, the accuracy check flagged 3,400 swaps reported a thousand times too small. My task was to find the cause and get it fixed before the error grew. I assessed the issue, narrowed it to a single source system, followed one trade end to end and found a mapping table changed on June 2, then checked that this cause predicted exactly the affected rows. IT fixed the table and the history was resent; I added an accuracy check, the issue never came back and the check caught two similar cases the next quarter [example numbers]. I learned that an unreviewed reference table is a risk in its own right."

**Read next**: [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method), [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause)

### "Tell me about a mistake you made"

**In plain words.** The interviewer is not looking for someone who is never wrong, but for someone who sees their mistake, reports it and changes how they work. Example: ada had written a check with an `INNER JOIN`, which could not see trades missing from the report. What she did next matters more than the mistake.

- A real case, for example a control query with an `INNER JOIN` that did not see missing rows.
- How I found it, what I did right away (warn, fix), and what I changed in how I work (an acceptance test with an injected missing case).
- No fake flaw: the interviewer is looking for someone who reports their mistakes, not someone who never makes any.

**The answer to avoid**: "My weakness is that I am too much of a perfectionist." It is a fake flaw every interviewer recognises: they conclude I am hiding my real mistakes.

**My 30-second answer**:

> "Fictional example, to replace with my own story: I had written a control query with an INNER JOIN, and for two weeks it did not see trades missing from the report. I noticed while comparing totals by hand for another reason. I warned my manager right away, fixed the query with an outer join and reran the check over the two weeks: three trades were missing [example numbers]. Since then, every check I write goes through an acceptance test with a missing case injected on purpose. I learned that a check that never fires needs checking too."

**Read next**: [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method), [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources)

### "You found an error in a report already sent, and your manager tells you to wait. What do you do?"

**In plain words.** ada finds that wrong amounts have been going to the regulator for two months, and her manager tells her to wait until the end of the quarter. Waiting grows the backlog to correct, and an error found by the regulator costs more than an error reported by the bank. It is not for ada or her manager to decide alone: that is compliance's role.

- I document the issue and my assessment in writing, with the numbers.
- I explain the risk of waiting: the backlog to correct grows, and an error found by the regulator costs more than an error reported.
- I suggest that compliance, who owns the decision, makes it.
- I do not hide the issue and I do not fix it quietly.

**The answer to avoid**: "If my manager says wait, I wait." Or the opposite: "I fix it myself without telling anyone." Either way, the bank carries a risk that no accountable person decided on.

**My 30-second answer**:

> "I first document the issue and my assessment in writing, with the numbers: how many reports, since when, what impact. I explain to my manager the risk of waiting: the backlog to correct grows every day, and an error found by the regulator costs more than an error reported. I suggest taking the decision to compliance, who owns it, and I stay open to my manager's reasons. I do not hide the issue, and I do not fix it quietly either. My role is to make sure the right person decides, knowing the facts."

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
