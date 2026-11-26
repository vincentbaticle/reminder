# Data Analyst interview: the exercises

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: data analyst, data quality analyst, regulatory reporting control analyst, business analyst moving towards data.
    - **Uses**: I practise a live exercise, like "write the query that finds the trades missing from the report"; I want a reference answer for an investigation into a failing check; I redo a pandas script by hand to see its traps; I check with the final checklist that my answer forgets neither the qualification nor the cause.

This page gathers exercises with detailed worked answers. It complements [Data Analyst interview: the questions](questions.md). There is no single right answer: what I have here are **concrete reference answers** (queries, scripts, documents, checklists) and an oral phrasing.

The job is often tested through an exercise: a SQL query to write on a whiteboard or a shared screen, a file to analyse in Python, a data issue described in a few lines to investigate out loud, a document to write. The bank `my-bank`, its applications (`trade-store`, the trade database; `report-builder`, which builds the reports; `ctrl-hub`, the control tool), the people (ada the analyst, grace the IT lead, alan from middle office, katherine from compliance) and all numbers are made up.

## How to use these exercises

In an interview, the interviewer mostly watches **how** I reason, not only where I land. For each exercise:

1. I read the statement without looking at the answer.
2. **I ask two or three questions before answering**: "what is the matching key?", "can a trade have several versions?", "what tolerance on amounts?". This shows I look for the traps before writing.
3. **I announce my approach** in one sentence, then follow it.
4. **I say how many rows I expect** before running a query, then compare with the result.
5. I end with the limit of my answer and with what I would automate.
6. **I tie it to a lived example**: "in my current job, a reconciliation made me find...". The answers are theoretical; my own experience with numbers is what makes the difference.

Queries are in SQL (PostgreSQL), scripts in Python with pandas, documents in Markdown. The numbers are examples, to replace with those of the real case.

## Exercise 1. Reconciling the source and the report in SQL

### Statement

Two tables. `source_trades` holds the `trade-store` trades eligible for EMIR reporting; `reported_trades` holds the reports sent to the trade repository, with their return status (`ACK` or `NACK`). For June 2, 2026, I must produce: the trades missing from the report, the reports with no source trade, the notional and counterparty LEI breaks, then a total per category.

**What I am asked for**, in 30 minutes, in SQL (PostgreSQL):

1. The query that gives one status per trade (missing, extra, notional break, LEI break, ok), then the total per status.
2. Orally, what I look at next for each status.

``` { .sql .ex-illus title="Illustration · the two tables" }
-- Example: the source of truth, one row per trade
CREATE TABLE source_trades (
    trade_id          text PRIMARY KEY,
    trade_date        date NOT NULL,
    product_code      text NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2) NOT NULL,
    currency          char(3) NOT NULL
);

-- Example: what was sent, one row per report
CREATE TABLE reported_trades (
    trade_id          text,
    uti               text NOT NULL,
    trade_date        date NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2),
    ack_status        text NOT NULL CHECK (ack_status IN ('ACK', 'NACK')),
    received_at       timestamptz NOT NULL
);
```

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Is `trade_id` unique in `reported_trades`? Can a trade have been reported twice (a rejected report, then the same one sent again)? (No, it is not unique: a report rejected with `NACK` then sent again leaves two rows for the same `trade_id`.)
- Does a `NACK` report count as reported? (No: for the regulator, it does not exist.)
- What tolerance on the notional? Are both tables in the same currency? (One cent. Both tables are in the trade currency, the same on both sides.)

#### 1. Check the key before joining

``` { .sql .ex-good title="Recommended" }
-- Good: the matching key is unique in the reports table, otherwise the join multiplies rows
SELECT trade_id, COUNT(*) AS reports
FROM reported_trades
WHERE trade_date = DATE '2026-06-02'
GROUP BY trade_id
HAVING COUNT(*) > 1;
```

If the query returns rows (a report in `NACK` then the same one in `ACK`), I keep only the latest accepted report of each trade before matching, otherwise a trade will count twice.

#### 2. What not to do

Avoid: the inner join. It keeps only the trades present on both sides: the trades missing from the report, the most serious issue, never show up. It also counts `NACK` reports as reported.

``` { .sql .ex-bad title="Avoid" }
-- Avoid: inner join, NACKs counted as reported, strict comparison
SELECT s.trade_id
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.notional <> r.notional OR s.counterparty_lei <> r.counterparty_lei;
```

This `<>` has a second flaw: if one of the two LEIs is `NULL`, the comparison returns `NULL`, and the row disappears from the result although it is a break.

#### 3. The full reconciliation

``` { .sql .ex-good title="Recommended · reconciliation_2026_06_02.sql" }
-- Good: only accepted reports are matched, one per trade
WITH accepted AS (
    SELECT DISTINCT ON (trade_id) trade_id, trade_date, counterparty_lei, notional
    FROM reported_trades
    WHERE trade_date = DATE '2026-06-02' AND ack_status = 'ACK'
    ORDER BY trade_id, received_at DESC
),
source_day AS (
    SELECT trade_id, trade_date, counterparty_lei, notional
    FROM source_trades
    WHERE trade_date = DATE '2026-06-02'
),
-- Good: outer join, one status per row, a one-cent tolerance
classified AS (
    SELECT
        COALESCE(s.trade_id, a.trade_id) AS trade_id,
        CASE
            WHEN a.trade_id IS NULL THEN 'missing'
            WHEN s.trade_id IS NULL THEN 'extra'
            WHEN ABS(s.notional - a.notional) > 0.01 THEN 'notional break'
            WHEN s.counterparty_lei IS DISTINCT FROM a.counterparty_lei THEN 'LEI break'
            ELSE 'ok'
        END AS status,
        s.notional AS source_notional,
        a.notional AS reported_notional
    FROM source_day s
    FULL OUTER JOIN accepted a ON a.trade_id = s.trade_id
)
-- Example: the total per status, the first thing I show
SELECT status, COUNT(*) AS trades
FROM classified
GROUP BY status
ORDER BY trades DESC;
```

The date filters sit in both CTEs, before the join: a `WHERE s.trade_date = ...` after the join would drop the "extra" rows, whose `s.trade_date` is `NULL`.

``` { .text .ex-illus title="Illustration · result" }
status            trades
ok                12,391
notional break        52
missing               40
LEI break             21
extra                  3
```

#### 4. Read the result

| Status | What I do next |
|---|---|
| missing (40) | I look at the split by `product_code` and by source system: if all 40 come from the same product, it is probably sourcing; I also check how many are in `NACK` |
| notional break (52) | I compute the ratio `reported_notional / source_notional`: a constant ratio (0.001) points to a unit error, varied ratios to a currency conversion error |
| LEI break (21) | I compare with the client record: parent company instead of the subsidiary, or a lapsed LEI replaced |
| extra (3) | I check whether the trade was cancelled in `trade-store` without a cancellation message to the repository |

#### What an analyst adds

- Control totals before the detail: row count and sum of notionals per product, on both sides. If the totals match, the detail goes fast.
- I turn the query into a daily check, with a threshold per status ([Designing a check](../../knowledge/donnees-decision.md#designing-a-check)).

#### Possible oral answer

> "I first check the key is unique on the reports side, and I keep only accepted reports, because a rejection does not exist for the regulator. Then an outer join between the source and the report, with one status per row: missing, extra, notional break with a one-cent tolerance, LEI break with IS DISTINCT FROM so I don't lose the NULLs. I filter the date before the join, otherwise I lose the extra rows. I show the total per status first, then I tackle the missing ones, which are the most serious."

**Read next**: [Reconciling two sources](../../knowledge/donnees-decision.md#reconciling-two-sources), [Finding what is missing](../../knowledge/sql.md#finding-what-is-missing-left-join-is-null), [NULL is not compared with =](../../knowledge/sql.md#null-is-not-compared-with)

## Exercise 2. Keeping the latest version of each trade and finding duplicates

### Statement

The `trade_events` table holds every event in a contract's life: conclusion, modification, termination. A trade therefore has several rows. I must (a) get the current state of each trade, (b) find the UTIs used by more than one trade, a frequent cause of rejection.

**What I am asked for**, in 20 minutes, in SQL (PostgreSQL): both queries, and the number of rows I expect on the extract, stated before running them.

``` { .text .ex-illus title="Illustration · extract of trade_events" }
trade_id  version  event_ts             event   notional     uti
T-1001    1        2026-06-01 10:02:11  NEWT    10,000,000   UTI-AAA-1001
T-1001    2        2026-06-03 15:40:00  MODI    12,000,000   UTI-AAA-1001
T-1002    1        2026-06-01 11:15:30  NEWT     5,000,000   UTI-AAA-1002
T-1003    1        2026-06-02 09:00:00  NEWT     7,500,000   UTI-AAA-1002
T-1002    2        2026-06-04 08:00:00  TERM     5,000,000   UTI-AAA-1002
```

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Is the version always increasing, or should I sort by timestamp? Can two events share the same timestamp? (The version always increases for a given trade; two events can share a timestamp.)
- Is a terminated trade (`TERM`) part of the "current state"? (No: the current state means the outstanding trades, a terminated trade leaves it.)

#### 1. What not to do

Avoid: `MAX(version)` then a join on the version alone. If two trades have a version 2, the join mixes their rows, and the result contains duplicates.

``` { .sql .ex-bad title="Avoid" }
-- Avoid: joining on the version alone mixes the trades
SELECT e.*
FROM trade_events e
JOIN (SELECT MAX(version) AS v FROM trade_events GROUP BY trade_id) last
  ON e.version = last.v;
```

#### 2. The latest version with a window function

``` { .sql .ex-good title="Recommended" }
-- Good: one rank per trade, stable sort by version then timestamp
WITH ranked AS (
    SELECT
        e.*,
        ROW_NUMBER() OVER (
            PARTITION BY trade_id
            ORDER BY version DESC, event_ts DESC
        ) AS rn
    FROM trade_events e
)
SELECT trade_id, version, event, notional, uti
FROM ranked
WHERE rn = 1
  AND event <> 'TERM';
```

On the extract: T-1001 at version 2 (12,000,000), T-1003 at version 1; T-1002 is excluded because it is terminated. Three trades in, two rows out, and I say so before running it.

#### 3. UTIs shared by several trades

``` { .sql .ex-good title="Recommended" }
-- Good: a UTI must point to a single trade, so we count distinct trades
SELECT uti, COUNT(DISTINCT trade_id) AS trades, STRING_AGG(DISTINCT trade_id, ', ') AS trade_ids
FROM trade_events
GROUP BY uti
HAVING COUNT(DISTINCT trade_id) > 1;
```

``` { .text .ex-illus title="Illustration · result" }
uti            trades  trade_ids
UTI-AAA-1002   2       T-1002, T-1003
```

`COUNT(*)` would have counted the versions of T-1001 as duplicates: I count distinct trades, not rows.

#### What an analyst adds

- The likely cause: the UTI generation rule reuses a counter, or a trade was replayed under a new ID. I look at when T-1003 was created and by which system.
- The risk: the repository rejects the second report, or worse, accepts it as a modification of the first.

#### Possible oral answer

> "For the current state, I number each trade's versions with ROW_NUMBER, partitioned by trade_id, sorted by version then timestamp for a stable result, and I keep rank 1 in an outer query, because WHERE cannot see the rank. I exclude terminated trades if we are talking about the live book. For UTIs, I count distinct trades per UTI, not rows, otherwise every modification looks like a duplicate."

**Read next**: [Window functions](../../knowledge/sql.md#window-functions), [Finding duplicates](../../knowledge/sql.md#finding-duplicates), [COUNT(*) or COUNT(column)](../../knowledge/sql.md#count-or-countcolumn), [The identifiers that get reports rejected](../../knowledge/reporting-reglementaire.md#the-identifiers-that-get-reports-rejected)

## Exercise 3. Writing a data quality check in Python

### Statement

Every day the trade repository rejects about twenty reports for badly filled fields. I am given a CSV export of the day's reports (`trade_id`, `counterparty_lei`, `currency`, `notional`, `trade_date`, `maturity_date`) and asked for a script that flags, before submission, every row that breaks a rule, with the rule it breaks.

Rules: LEI present and valid; currency in the allowed list (`EUR`, `USD`, `GBP`, `JPY`, `CHF`); notional strictly positive; maturity date after the trade date. Dates use the `YYYY-MM-DD` format, the file is named `declarations.csv`.

**What I am asked for**, in 30 minutes, in Python with pandas:

1. The script that outputs one row per pair of trade and broken rule, in `breaks.csv`.
2. A test that proves each rule catches its case and lets a clean row through.
3. Orally, what would need to be added for production.

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Does the script block submission, or only produce a list? Who receives the list? (Only a list, sent to the team that owns the data.)
- For the LEI, does "valid" mean the format only, or the check digits too? (The format and the check digits; the issued or lapsed status is not asked here.)
- How many rows per day? (A few tens of thousands: pandas is enough.)
- Can a row break several rules? (Yes: I want every broken rule, not the first one.)

#### 1. What not to do

Avoid: a row-by-row loop with guessed types. IDs lose their leading zeros, an empty cell becomes `NaN` and slips past the rules, and the script stops at the first broken rule.

``` { .python .ex-bad title="Avoid" }
import pandas as pd

# Avoid: guessed types, row-by-row loop, one error per row, LEI checked by its length
df = pd.read_csv("declarations.csv")
for _, row in df.iterrows():
    if len(str(row["counterparty_lei"])) != 20:
        print(row["trade_id"], "invalid LEI")
    elif row["notional"] < 0:
        print(row["trade_id"], "negative notional")
```

Here, an empty LEI becomes `nan`, of length 3, so it is flagged by luck; but an empty notional (`NaN < 0` is false) and a zero notional both pass.

#### 2. One check per rule, vectorised, testable

``` { .python .ex-good title="Recommended · checks.py" }
"""Pre-submission data quality checks on the daily declarations file."""

import re

import pandas as pd

ALLOWED_CURRENCIES = frozenset({"EUR", "USD", "GBP", "JPY", "CHF"})
LEI_PATTERN = re.compile(r"^[A-Z0-9]{18}[0-9]{2}$")
LEI_MOD = 97
LEI_REMAINDER = 1


# Good: the LEI check digits, not only its length
def lei_is_valid(lei: object) -> bool:
    """Return True when the value is a LEI with valid ISO 7064 check digits."""
    if not isinstance(lei, str) or not LEI_PATTERN.match(lei):
        return False
    return int("".join(str(int(char, 36)) for char in lei)) % LEI_MOD == LEI_REMAINDER


# Good: explicit types on read, dates and amounts converted with a visible error
def load(path: str) -> pd.DataFrame:
    """Read the declarations with explicit types."""
    frame = pd.read_csv(path, dtype={"trade_id": "string", "counterparty_lei": "string", "currency": "string"})
    frame["notional"] = pd.to_numeric(frame["notional"], errors="coerce")
    frame["trade_date"] = pd.to_datetime(frame["trade_date"], format="%Y-%m-%d", errors="coerce")
    frame["maturity_date"] = pd.to_datetime(frame["maturity_date"], format="%Y-%m-%d", errors="coerce")
    return frame


# Good: one rule per entry, each rule returns the mask of breaking rows
def run_checks(frame: pd.DataFrame) -> pd.DataFrame:
    """Return one row per (trade_id, broken rule)."""
    rules = {
        "LEI missing or invalid": ~frame["counterparty_lei"].map(lei_is_valid, na_action=None).astype(bool),
        "currency not allowed": ~frame["currency"].isin(ALLOWED_CURRENCIES).fillna(False),
        "notional missing or not positive": ~(frame["notional"] > 0),
        "dates missing or inconsistent": ~(frame["maturity_date"] > frame["trade_date"]),
    }
    breaks = [
        pd.DataFrame({"trade_id": frame.loc[mask, "trade_id"], "rule": name})
        for name, mask in rules.items()
    ]
    return pd.concat(breaks, ignore_index=True)


if __name__ == "__main__":
    result = run_checks(load("declarations.csv"))
    print(result["rule"].value_counts())
    result.to_csv("breaks.csv", index=False)
```

Each rule is written as "the row is correct if...", then inverted with `~`. That is what catches empty values: `NaN > 0` is false, so `~(NaN > 0)` is true, and the empty notional is flagged. An unreadable date becomes `NaT` thanks to `errors="coerce"`, and the comparison is false, so it is flagged too.

#### 3. The test that proves the check works

``` { .python .ex-good title="Recommended · test_checks.py" }
"""Each rule catches its broken case and stays silent on a clean row."""

import pandas as pd

from checks import run_checks

VALID_LEI = "506700GE1G29325QX363"


# Good: one clean row and one broken row per rule, the expected result written by hand
def test_each_rule_catches_its_case() -> None:
    frame = pd.DataFrame({
        "trade_id": pd.array(["ok", "bad-lei", "bad-ccy", "bad-notional", "bad-dates"], dtype="string"),
        "counterparty_lei": pd.array([VALID_LEI, "506700GE1G29325QX364", VALID_LEI, VALID_LEI, VALID_LEI], dtype="string"),
        "currency": pd.array(["EUR", "EUR", "EURO", "EUR", "EUR"], dtype="string"),
        "notional": [1_000_000.0, 1_000_000.0, 1_000_000.0, None, 1_000_000.0],
        "trade_date": pd.to_datetime(["2026-06-02"] * 5),
        "maturity_date": pd.to_datetime(["2031-06-02"] * 4 + ["2026-06-01"]),
    })
    result = run_checks(frame)
    assert set(zip(result["trade_id"], result["rule"])) == {
        ("bad-lei", "LEI missing or invalid"),
        ("bad-ccy", "currency not allowed"),
        ("bad-notional", "notional missing or not positive"),
        ("bad-dates", "dates missing or inconsistent"),
    }
```

#### What an analyst adds

- The list of allowed currencies comes from a reference (ISO 4217), not a hard-coded constant, as soon as the check goes live.
- The LEI status (issued or lapsed) is checked against the public GLEIF file, on top of the check digits.
- The script lives in a repository, runs in the control tool, and its output goes to the team that owns the data.

#### Possible oral answer

> "I read the file with explicit types: IDs as text, amounts and dates converted with a visible error. I write one rule per check, as 'the row is correct if', then I invert it: that way an empty value is always flagged, since NaN meets no condition. Each row can break several rules, so I output one row per trade and rule pair. I check the LEI by its MOD 97 check digits, not its length. And I write a test with one broken row per rule and one clean row."

**Read next**: [Analysing and automating with pandas](../../knowledge/donnees-decision.md#analysing-and-automating-with-pandas), [The identifiers that get reports rejected](../../knowledge/reporting-reglementaire.md#the-identifiers-that-get-reports-rejected), [Testing data quality](../../knowledge/donnees-decision.md#testing-data-quality)

## Exercise 4. Investigating a failing check

### Statement

Monday morning, the EMIR notional accuracy check (reported against source) is red: 3,412 breaks, against 0 to 5 usually. The interviewer asks me to tell, out loud, what I do in the first hour, then up to closure. They answer my questions as I go.

**What I am asked for**, in 30 minutes, orally: the first hour (qualify, narrow down, find the cause and check it), then the actions up to closure. I can write queries on the `source_trades` and `reported_trades` tables of exercise 1: the interviewer gives me their result, the value of a trade at each step of the chain (`trade-store`, enrichment, `report-builder` mapping, file sent) and the change history of the mapping table when I ask for it.

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Since when has the check been red? (Answer: since June 3, it went from 4 to about 700 breaks, then about 700 more each day; nobody looked.)
- Were the affected reports accepted by the repository? (Yes, all in `ACK`.)
- Were there recent releases or new products? (I don't know, your job to find out.)

#### 1. Qualify (10 minutes)

``` { .text .ex-illus title="Illustration · first qualification" }
what          reported notional differs from the source
how many      3,412 reports
since         June 2 (trades), visible in the June 3 check
already sent  yes, all accepted (ACK)
ongoing?      yes, about 700 more per day
field         key for the regulator (size of the exposure)
first call    high impact; I tell my manager now, before the cause
```

#### 2. Narrow down (20 minutes)

``` { .sql .ex-good title="Recommended" }
-- Good: the split of breaks by product and by ratio between the two amounts
SELECT
    s.product_code,
    ROUND(r.notional / NULLIF(s.notional, 0), 6) AS ratio,
    COUNT(*) AS breaks
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id AND r.ack_status = 'ACK'
WHERE s.trade_date >= DATE '2026-06-02'
  AND ABS(s.notional - r.notional) > 0.01
GROUP BY s.product_code, ratio
ORDER BY breaks DESC;
```

``` { .text .ex-illus title="Illustration · result" }
product_code  ratio      breaks
IRS-K         0.001000   3,409
FXF-STD       0.998700       3
```

Two findings: the breaks are almost all on one product code, with a constant ratio of 1/1,000 (a unit error, not a calculation error); the 3 `FXF-STD` rows have another signature (an FX rounding), I handle them separately. Here the inner join is deliberate: I am looking for breaks between rows present on both sides, missing rows are another check's job.

#### 3. Follow one row (20 minutes)

I take T-88213 and read its value at each step:

| Step | Value | Finding |
|---|---|---|
| `trade-store` | 25,000,000 EUR | correct |
| after enrichment | 25,000,000 EUR | correct |
| after mapping (`report-builder`) | 25,000 EUR | the value changes here |
| file sent | 25,000 EUR | consequence |

The faulty step is the mapping. I look for what changed on June 2: the `IRS-K` code was created that day for a new desk, and added to the mapping table in the group of products expressed in thousands.

#### 4. Check with a prediction

If the cause is right, **all** `IRS-K` trades since June 2 are wrong by a factor of 1,000, and **no** other trade has that ratio. I count: 3,409 `IRS-K` trades since June 2, 3,409 breaks; no other product at ratio 0.001. The cause is confirmed.

#### 5. The 5 whys and the contributing factors

``` { .text .ex-illus title="Illustration" }
why?       report-builder divides the IRS-K notional by 1,000
why?       IRS-K sits in the "expressed in thousands" group of the mapping table
why?       the row was added by hand on June 2, by copying a neighbouring row
why?       the table does not require a unit, and no check reviews an addition
factor     the check had been red for 5 days and nobody read it: it does not alert
```

#### 6. Act and close

| Action | Who | When |
|---|---|---|
| tell my manager and compliance, with the qualification | me | as soon as it is qualified |
| fix the `IRS-K` row of the mapping table | `report-builder` IT team (grace) | today, through a business requirement |
| fix the history: 3,409 corrections, first a batch of 50, check the ACKs, then the rest | me, with IT | after the source is fixed |
| decide on notifying the authority | compliance (katherine) | based on my qualification |
| prevent next time: unit mandatory in the table, alert when the check exceeds 20 breaks | IT and me | within 2 weeks |
| close | me | when the check is green 5 days in a row and the 3,409 corrections are in ACK |

#### Possible oral answer

> "First I qualify, in ten minutes: 3,412 breaks on a key field, already accepted, since June 2, and still growing. It's serious, so I tell my manager right away, without waiting for the cause. Then I narrow down by product and by ratio between the two amounts: almost everything is on IRS-K, with a constant ratio of one thousandth, so a unit error. I follow one trade step by step: the value changes at the mapping. I look for what changed on June 2: the IRS-K code was created and filed with the products in thousands. I check with a prediction: every IRS-K since June 2 is hit, nothing else. Then a business requirement for IT, history corrections in small batches, compliance decides on the notification, and a check that really alerts."

**Read next**: [Investigating a data issue](../../knowledge/donnees-decision.md#investigating-a-data-issue-the-root-cause), [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Rejections, corrections and late reports](../../knowledge/reporting-reglementaire.md#rejections-corrections-and-late-reports)

## Exercise 5. Writing the business requirement for a remediation

### Statement

Following exercise 4, I must write, in 20 minutes, the fix request for the `report-builder` IT team. The interviewer will read the document as grace would, with ten other requests waiting.

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Which tool receives the request (a ticket, a shared document), and is there a mandatory template? (A ticket, with no mandatory template; I can attach files to it.)
- Who decides the priority on the IT side? (grace, every week, across all the waiting requests, based on impact and deadline.)
- Does the issue already have a number? (Yes: A-1042 in the issue register followed by compliance, which is informed; the 3 `FXF-STD` breaks are opened separately as A-1044.)

#### 1. What not to do

Avoid: the one-line request. It gives a solution ("fix the IRS-K row") without the problem: IT fixes the row, but nothing prevents the next error, and nobody knows how to check.

``` { .markdown .ex-bad title="Avoid" }
Title: URGENT notional bug
The notional is wrong for IRS-K, please fix the mapping table asap.
```

#### 2. The full request

Good: each section answers a question grace would ask.

``` { .markdown .ex-good title="Recommended · business requirement" }
# IRS-K swap notional reported 1,000 times too small (EMIR)

## Finding
Since June 2, 2026, the 3,409 swaps with product code IRS-K are reported with a
notional divided by 1,000. Verifiable example: T-88213, 25,000,000 EUR in
trade-store, 25,000 EUR in the report accepted on June 3. Check query and full
list attached.

## Impact
The notional is a key field for the regulator. The reports were accepted:
the history will have to be corrected. About 700 wrong reports are added every
day. Compliance is informed (issue A-1042).

## Identified cause
The IRS-K row of the mapping table, added on June 2, is in the "expressed in
thousands" group. Checked: every IRS-K since June 2 is affected, no other product.

## Need
1. IRS-K swaps are reported with the trade-store notional, without conversion.
2. A product code can no longer be added to the mapping without an explicit unit.

## Out of scope
- Corrections of past reports: prepared by the control team, sent once point 1
  is live.
- The 3 FXF-STD breaks (FX rounding): separate issue A-1044.

## Acceptance criteria
- Given an IRS-K swap of 25,000,000 EUR, the report contains 25000000.
- On the replayed June 3 data, only the IRS-K rows change (non-regression).
- Adding a product code without a unit is refused by the mapping tool.

## Acceptance testing
By the control team, on the full June 3 data, comparing before and after row by
row.

## Requested deadline
Point 1 before June 12 (each day adds about 700 corrections).
Point 2 before June 30.
```

#### What an analyst adds

- Two separate needs, because they do not have the same urgency: fix today, protect next.
- The deadline is justified by a cost of delay, not by an "urgent" in capitals.
- I offer grace a ten-minute call rather than waiting for written questions.

#### Possible oral answer

> "I put the finding with an example grace can check with one query, the impact in one sentence, the cause and how I verified it. The need is written as an outcome, not a solution, and there are two: fix now, and prevent next time. I say what is out of scope, especially the history, which I take on. The acceptance criteria include non-regression on a real day, and I justify the deadline by the 200 extra wrong reports every day."

**Read next**: [Writing a business requirement](../../knowledge/conception-tests.md#writing-a-business-requirement), [Acceptance criteria](../../knowledge/product-management.md#acceptance-criteria)

## Exercise 6. Designing and acceptance testing a new check

### Statement

After exercise 4, the manager asks for a new check that would have caught the issue on day one, without flooding the team with alerts. I must design it (spec sheet), say how I acceptance test it, and how I decide to switch it on.

The day's reports to send are in the `declarations_to_send` table (`trade_id`, `action_type`, `notional`, `currency`); the source is `source_trades`, the one from exercise 1.

**What I am asked for**, in 40 minutes:

1. The check's spec sheet.
2. Its query, in SQL (PostgreSQL).
3. The acceptance test cases.
4. The criterion that decides when it is switched on.

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- How many reports per day, and which breaks are normal (FX rounding, valuations)? (About 12,500 a day. Both amounts are in the trade currency, so only a one-cent rounding is normal; valuations do not go through this check.)
- Which report types go out every day? (Mostly `NEWT`, `MODI` and `CORR`, which carry a notional; contract terminations are out of scope here.)
- Can the check block submission, or only alert? (It can hold back the breaking rows, as long as the others go out.)

#### 1. The check's spec sheet

| Question | Answer |
|---|---|
| rule and dimension | accuracy: the reported notional equals the `trade-store` notional, to 0.01, in the same currency |
| population | the day's EMIR reports to send, action types `NEWT`, `MODI`, `CORR` |
| source of truth | `trade-store` |
| threshold | alert from one breaking row for `NEWT` and `CORR`; above 20 rows, alert the manager |
| severity | blocking: breaking rows are held back, the others go out |
| issue owner | the `report-builder` IT team for a mapping break; middle office for an input break |
| proof it works | it catches an injected IRS-K case, it stays green on three clean days |

The second threshold (20 rows) answers the contributing factor of exercise 4: a check red for five days that nobody read.

#### 2. The check's query

``` { .sql .ex-good title="Recommended · ctrl_emir_notional_accuracy.sql" }
-- Good: the population is today's outgoing reports, the output carries what the investigation needs without another query
SELECT
    d.trade_id,
    d.action_type,
    s.product_code,
    s.notional AS source_notional,
    d.notional AS declared_notional,
    ROUND(d.notional / NULLIF(s.notional, 0), 6) AS ratio
FROM declarations_to_send d
JOIN source_trades s ON s.trade_id = d.trade_id
WHERE d.action_type IN ('NEWT', 'MODI', 'CORR')
  AND (s.currency <> d.currency OR ABS(s.notional - d.notional) > 0.01);
```

The `ratio` column is in the output because it steers the investigation straight away (a constant ratio points to a unit error). Reports with no source trade belong to the completeness check, not this one.

#### 3. Acceptance testing

| Case | Data | Expected |
|---|---|---|
| positive: unit error | a test day with one IRS-K divided by 1,000 | 1 breaking row, ratio 0.001 |
| positive: different currency | a swap reported in USD, source in EUR | 1 breaking row |
| negative: clean day | June 1, before the issue | 0 rows |
| boundary: one-cent gap | notional 1,000,000.00 against 1,000,000.01 | 0 rows (within tolerance) |
| boundary: two-cent gap | 1,000,000.00 against 1,000,000.02 | 1 row |
| boundary: zero source notional | a trade with notional 0 | no division error, row flagged if the reported value differs |
| real volume | June 2 to June 6 | 3,409 IRS-K rows, the 3 FXF-STD outside tolerance, nothing else |

#### 4. Shadow run, then switch on

- Two weeks in parallel: the check runs on real data, without alerting or blocking; I read the results every day.
- Switch-on criterion written beforehand: under 5% false positives over the period, and every real issue it found confirmed.
- If the criterion is not met, I go back to the spec sheet (population, tolerance), not to a random threshold.
- Once live, a review every six months: false positives, issues found, rule still in force.

#### Possible oral answer

> "I first write the spec sheet: an accuracy rule against trade-store, the outgoing population, a one-cent tolerance, blocking for the breaking rows, and a second threshold that warns the manager above 20 rows, because last time the check stayed red for five days. The output includes the ratio between the amounts to steer the investigation. I acceptance test with positive cases, a clean day, the tolerance boundaries and a real week. Then two weeks of shadow run, with a switch-on criterion written beforehand."

**Read next**: [Designing a check](../../knowledge/donnees-decision.md#designing-a-check), [The lifecycle of a check](../../knowledge/donnees-decision.md#the-lifecycle-of-a-check), [Acceptance testing a fix or a check](../../knowledge/conception-tests.md#acceptance-testing-a-fix-or-a-check), [Equivalence partitioning and boundary values](../../knowledge/conception-tests.md#equivalence-partitioning-and-boundary-values)

## Exercise 7. Prioritising a backlog of data issues and tracking the action plan

### Statement

I join the team. The backlog holds 8 open issues, and the monthly committee with IT, middle office and compliance is on Friday. Today is Monday, June 8, 2026, the committee meets on Friday, June 12.

| Id | Description | Rows | Since | Already sent |
|---|---|---|---|---|
| A-1 | MiFIR execution time rounded to the second | 8,000 / day | 6 months | yes |
| A-2 | 12 securities loans never reported (SFTR), new lending system | 12 | 3 weeks | no |
| A-3 | lapsed LEI for 2 clients, NACK every day | 30 / day | 10 days | rejected |
| A-4 | product label truncated in an optional field | 2,000 | 1 year | yes |
| A-5 | direction (buy or sell) inverted on one swap type | 140 | 2 months | yes |
| A-6 | 3 duplicate reports | 3 | 1 day | yes |
| A-7 | MMSR completeness check failing on Mondays only | 50 on Mondays | 4 weeks | yes |
| A-8 | false positives of the currency check (code `CNH`) | 60 / day | 2 months | not applicable |

**What I am asked for**, in 30 minutes:

1. The ranking of the 8 issues into three priority levels, with the reasons.
2. The page and the action plan I present at the committee.
3. How I track the actions until closure.

### Expected answer

#### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- Has compliance already been informed about some of them? Are there commitments made to an authority? (It only knows about A-3 and A-6; no commitment has been made to an authority.)
- How much capacity does IT have this month? (Enough for two large topics; the committee chooses which ones.)

#### 1. Qualify with the six questions

``` { .text .ex-illus title="Illustration · ranking" }
priority 1, this week
  A-5  inverted direction: key field (the regulator reads the opposite of our position), sent, 2 months
  A-2  trades never reported: missed obligation, active cause (new system)
  A-3  lapsed LEI: rejected every day, so not reported; quick fix (chase the client)

priority 2, this month
  A-7  MMSR completeness on Mondays: probably a timing issue (weekend), to confirm
  A-1  rounded timestamp: large volume, field required at a given precision, 6 months of history
  A-6  duplicates: 3 rows, simple cancellation, but cause to understand before it grows

priority 3, planned
  A-8  CNH false positives: costs the team time, no regulatory impact; fix the list
  A-4  truncated label: optional field, low impact
```

Volume does not decide: A-1 (8,000 rows a day) comes after A-2 (12 rows), because a missing trade is a missed obligation, and after A-5 (140 rows), because an inverted direction distorts how the risk is read.

#### 2. What I present at the committee

- One page: the backlog by priority, the three priority 1 issues with their impact sentence, what I expect from each attendee.
- For each priority 1 issue, an action plan line:

| Issue | Action | Owner | Date | Closed when |
|---|---|---|---|---|
| A-5 | fix the direction rule in the mapping, then correct 2 months of history | `report-builder` IT | June 20 | check green 5 days, corrections in ACK |
| A-5 | decide on notifying the authority | compliance | June 15 | written decision |
| A-2 | add the new lending system to SFTR sourcing, backload the 12 | IT and middle office | June 16 | 12 reports in ACK, completeness check green |
| A-3 | chase the 2 clients to renew their LEI | client data team | June 11 | NACKs at zero |

- The decision I expect from the committee: IT capacity for A-5 and A-2 this month.

#### 3. Track until closure

- A shared table (one row per action, owner, date, status), readable without me.
- A 15-minute weekly check-in with the owners of late actions, not with everyone.
- I close an issue only after checking the effect: the check is green several days in a row and the history is corrected.
- Every closed issue leaves a check that would have caught it: I note it in the closure.

#### Possible oral answer

> "I qualify all eight with the same six questions, and I don't rank by volume. At the top: the inverted direction, because the regulator has been reading the opposite of our position for two months; the securities loans never reported, because it's a missed obligation with a cause still active; the lapsed LEIs, because the reports are rejected every day and it's quick to fix. At the committee, I present one page with those three, an action plan with an owner and a date per line, and the decision I expect: IT capacity. Then I follow late actions every week and I close only after seeing the check green for several days."

**Read next**: [Assessing the impact of a data issue](../../knowledge/reporting-reglementaire.md#assessing-the-impact-of-a-data-issue), [Following up on actions](../../knowledge/incidents.md#following-up-on-actions), [RACI](../../knowledge/culture-entreprise.md#raci)

## Preparation checklist for a live exercise

Before wrapping up an answer, I check that I covered:

- [ ] **Clarification**: did I ask one or two questions about the key, the versions, the tolerance or the population?
- [ ] **Announcement**: did I say how many rows I expected before running?
- [ ] **SQL traps**: outer join when looking for what is missing, `NULL`, unique key, date filter before the join?
- [ ] **Types**: IDs as text, amounts with a tolerance, dates with their time zone?
- [ ] **Qualification**: how many, since when, which field, already sent, still ongoing?
- [ ] **Cause**: did I trace back to the faulty step and check it with a prediction?
- [ ] **Fix**: at the source, on the history, by whom, with which acceptance criteria?
- [ ] **Prevention**: which check would have caught the error on day one?

### If I get stuck during the interview

I can say out loud:

> "I will first qualify the issue and narrow down which products it hits, then follow one row end to end to find the step where the value changes, and check my cause against the other rows."

That beats a rushed answer. For a data control analyst, the method and the proof count as much as the query itself.

### Revision priority if I am short of time

1. Reconciling the source and the report ([exercise 1](#exercise-1-reconciling-the-source-and-the-report-in-sql)).
2. Investigating a failing check ([exercise 4](#exercise-4-investigating-a-failing-check)).
3. Prioritising a backlog of issues ([exercise 7](#exercise-7-prioritising-a-backlog-of-data-issues-and-tracking-the-action-plan)).
4. Latest version and duplicates ([exercise 2](#exercise-2-keeping-the-latest-version-of-each-trade-and-finding-duplicates)).
5. A check in Python ([exercise 3](#exercise-3-writing-a-data-quality-check-in-python)).
6. Designing and acceptance testing a check ([exercise 6](#exercise-6-designing-and-acceptance-testing-a-new-check)).
7. Writing a business requirement ([exercise 5](#exercise-5-writing-the-business-requirement-for-a-remediation)).

I do not recite these answers word for word. I use them as structures, then tie them to my own experience: an issue whose cause I found, a check I automated, a fix I got prioritised, with my numbers.

## Measuring success

I know my practice works when I solve an exercise in limited time without forgetting the qualification or the cause, not when I have read every answer. Before starting, I record a **baseline**: I do three exercises cold, timed, and count the checklist boxes I covered. I take **the same measurement** a week later on three other exercises. The **guardrail metric** is the share of my answers that rest on a lived story: if it drops while my speed rises, I am reciting the answers.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| SQL query written unaided | minutes for a reconciliation right the first time | 15 minutes at most [Take with caution: example duration, depending on the interview format] | not applicable: no external contract |
| row count announced before running | share of queries whose result I announced correctly | four out of five [Take with caution: example value] | not applicable: no external contract |
| checklist reviewed at the end of the answer | checklist boxes covered, out of 8 | at least 7 out of 8 [Take with caution: example threshold] | not applicable: no external contract |
| out-loud investigation | minutes to reach a verified cause | 20 minutes at most [Take with caution: example duration] | not applicable: no external contract |
| lived story as a conclusion | share of exercises ending with a lived example with numbers | 100% of the top three priorities | not applicable: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Joining without checking the key**: I match on `trade_id` without knowing whether it is unique. | A trade reported twice counts double, and the totals are wrong. | I check uniqueness before joining ([Exercise 1](#exercise-1-reconciling-the-source-and-the-report-in-sql)). |
| **Filtering after the outer join**: I put the date filter on the source after the `FULL OUTER JOIN`. | The "extra" rows disappear from the result. | I filter each side before the join ([Exercise 1](#exercise-1-reconciling-the-source-and-the-report-in-sql)). |
| **Counting rows instead of trades**: `COUNT(*)` to find shared UTIs. | Every modification looks like a duplicate. | `COUNT(DISTINCT trade_id)` ([Exercise 2](#exercise-2-keeping-the-latest-version-of-each-trade-and-finding-duplicates)). |
| **Letting pandas guess types**: I read the CSV without `dtype`. | IDs lose their leading zeros and no longer match; empty values pass the rules. | Explicit types and rules written as "correct if", then inverted ([Exercise 3](#exercise-3-writing-a-data-quality-check-in-python)). |
| **Looking for the cause before qualifying**: I dive into the code as soon as the alert fires. | A serious issue waits an hour before anyone is told. | Qualify in ten minutes, warn, then investigate ([Exercise 4](#exercise-4-investigating-a-failing-check)). |
| **Switching on a check without a shadow run**: I switch it on the day of acceptance testing. | Hundreds of alerts on day one, and the team ignores the check. | Two weeks in parallel with a written switch-on criterion ([Exercise 6](#exercise-6-designing-and-acceptance-testing-a-new-check)). |
| **Ranking by volume**: I put the 8,000-rows-a-day issue first. | Twelve trades never reported wait. | The six qualification questions ([Exercise 7](#exercise-7-prioritising-a-backlog-of-data-issues-and-tracking-the-action-plan)). |
