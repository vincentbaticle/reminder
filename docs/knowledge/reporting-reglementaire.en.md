# Regulatory reporting

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: data analyst in regulatory data control, regulatory reporting analyst, business analyst in capital markets, data engineer who feeds the reports, QA of a reporting application, compliance officer.
    - **Uses**: I prepare an interview for an EMIR or MiFIR reporting control team and I want the vocabulary and the orders of magnitude; a check is failing this morning and I must say whether the issue is serious for the regulator; I receive rejections from the trade repository and I want to understand where they come from; I must explain to an IT team why a badly filled field matters as much as a missing report.

A bank that buys or sells financial products must report it to its supervisors, trade by trade, often by the next day. This page explains why these reports exist, what the main European regimes are, how a report travels from the trading system to the regulator, what gets it rejected, and how to judge how serious a data issue is. The bank `my-bank`, its applications (`trade-store`, the trade database; `report-builder`, which builds the reports; `ctrl-hub`, the control tool) and all figures are made-up examples. The checks themselves (quality dimensions, reconciliation, root cause, pandas) are in [Checking data quality](donnees-decision.md#checking-data-quality).

!!! info "State as of November 2026"
    Reporting regimes change often (reviews, new technical standards, new formats). The dates, field counts and deadlines on this page are those I noted in November 2026, several are marked "to check": I always check the text in force and the authority's questions and answers before relying on them.

## Terminology

**<span class="term" data-term="regulatory-reporting">Regulatory reporting</span>**: the reports a financial firm must send to its supervisors. **Transaction reporting** is its largest part: one line per trade (a swap, a bond bought, a securities loan), with dozens of fields.

**<span class="term" data-term="competent-authority">Competent authority</span>**: the public body that supervises a firm and receives some reports. In France, the AMF (Autorité des marchés financiers) for markets, the ACPR and the Banque de France for banks; in the United Kingdom, the FCA; at European level, ESMA (European Securities and Markets Authority) coordinates and writes the technical standards, and the ECB collects some statistics.

**<span class="term" data-term="trade-repository">Trade repository</span>** (TR): an authorised company that receives derivatives or securities financing reports, checks them, and makes them available to regulators. Public examples: DTCC, REGIS-TR (list of registered repositories to check on the ESMA website).

**ARM** (Approved Reporting Mechanism): an authorised intermediary that sends MiFIR transaction reports to the authority on behalf of the bank.

**<span class="term" data-term="lei">LEI</span>** (Legal Entity Identifier, ISO 17442 standard): a 20-character code that identifies a legal entity (the bank, its client, a fund) worldwide. It must be renewed every year: a "lapsed" LEI (status LAPSED) gets reports rejected.

**<span class="term" data-term="uti">UTI</span>** (Unique Transaction Identifier): the unique identifier of a reported trade, shared by both counterparties so the regulator can pair their two reports. **UPI** (Unique Product Identifier, ISO 4914 standard): the identifier of the derivative product type. **ISIN** (ISO 6166): the identifier of a security or listed instrument.

**ACK / NACK**: the acknowledgement returned by the repository or the authority. ACK, the report is accepted; NACK, it is rejected, with an error code. A rejected report does not exist for the regulator: it counts as unreported until it is fixed and sent again.

**T+1**: the business day after the trade. "Reporting at T+1" means sending at the latest the day after the trade was concluded.

**<span class="term" data-term="sli">SLI</span>** (Service Level Indicator): the indicator I actually measure, for example the share of trades reported on time and accepted first time. **<span class="term" data-term="slo">SLO</span>** (Service Level Objective): the internal target the team sets on that indicator, for example 99.5%. **<span class="term" data-term="sla">SLA</span>** (Service Level Agreement): the promise written in a contract, with a penalty. Here the obligation comes from the law, not from a contract: an SLA only exists between the bank and a provider (an ARM, a vendor) or a client it reports for.

!!! noob "As noob"
    Transaction reporting is like every shop sending the tax office its till receipts every evening, line by line, with each customer's name. If a line is missing, a price is wrong or a customer is badly identified, the tax office does not see the shop's real activity. The takeaway: **the regulator only sees the market through these lines, so a wrong line is a hole in its view, not a mere detail.**

## Why these reports exist

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

In 2008, when Lehman Brothers went bankrupt, regulators did not know who owed what to whom on over-the-counter derivatives markets: these contracts were negotiated directly between banks, with no central register. In September 2009, the G20 in Pittsburgh decided that all over-the-counter derivatives must be reported to trade repositories. Europe translated it into EMIR (2012), then extended the logic to other markets: securities transactions (MiFIR), securities financing (SFTR), the money market (MMSR).

**Why it helps the regulator**: spotting a build-up of risk at one player, detecting market abuse (insider dealing shows in the trades just before an announcement), computing statistics for monetary policy. **What it costs the bank**: teams, applications, checks, and fines when reports are wrong, incomplete or late.

**Risks.** When a bank reports badly, the regulator can open an investigation, require years of trades to be re-reported and impose a fine; in 2019, the FCA fined a large investment bank more than 34 million pounds for wrong or missing MiFID reports on about 220 million transactions [Take with caution: figures read in the press and in the FCA press release of March 2019, to check at the source]. The cost of a mass re-report often exceeds the fine itself: I would rather find the error the next day than at the regulator's inspection.

:material-book-open-variant: Reference docs: [ESMA, EMIR Reporting](https://www.esma.europa.eu/data-reporting/emir-reporting) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | the team knows which regimes the bank is subject to and who owns them, even if the list lives in a spreadsheet |
    | N2 | each regime has an owner, an inventory of the feeds that supply it and automated daily checks |
    | N3 | a serious issue triggers the alert, the ticket and the notification to the owner on its own, without waiting for an analyst to spot it |
    | N4 | the team tracks the acceptance rate and the backlog of issues per regime, and invests first where errors cost the most |

    **I measure**: the first-time acceptance rate per regime, from the repository's feedback; the number of issues open for more than 30 days, from the tracking tool.

## The main regimes

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026; dates and field counts to check in the texts in force">Current · 11/2026</span>

For each regime, I need to know what to report, to whom, within which deadline, and who reports: this tells me whether an issue touches a legal obligation.

| Regime | What is reported | To whom | Deadline | Since |
|---|---|---|---|---|
| EMIR (EU Regulation 648/2012) and EMIR Refit | derivative contracts, OTC and listed, and their updates (valuation, margins) | a trade repository | T+1 | 2014; new technical standards and ISO 20022 format since 29 April 2024 (to check) |
| MiFID II / MiFIR (EU Regulation 600/2014, article 26) | transactions in financial instruments admitted to trading (shares, bonds, listed derivatives) | the competent authority, often through an ARM | T+1 | 3 January 2018 |
| SFTR (EU Regulation 2015/2365) | securities financing transactions: repos, securities lending and borrowing, buy-sell backs | a trade repository | T+1 | 2020 for banks (to check) |
| MMSR (ECB Regulation 1333/2014) | money market transactions of the largest euro area banks (borrowing, lending, short FX swaps) | the national central bank, for the ECB | every day, the next morning | 2016 (to check) |
| UK EMIR, UK MiFIR, SMMD | the British equivalents since Brexit, and sterling money market data | the FCA, the Bank of England | T+1 in general | UK EMIR Refit since 30 September 2024 (to check) |
| Dodd-Frank (United States), Canadian rules | swaps, reported to US repositories (SDR) or under the Canadian provinces' rules | CFTC, SEC, provincial authorities | depends on the rule, often near real time | around 2012 (to check) |

Three differences that come up in interviews:

- **dual or single-sided reporting**: under EMIR and SFTR, both counterparties report (or one for the other, through delegation), and the repositories pair the two reports through the UTI; under MiFIR, each investment firm reports its own execution;
- **event or living contract**: MiFIR reports executions (an event), EMIR follows a living contract over its whole life (conclusion, modifications, daily valuation, end);
- **recipient**: an authorised private repository (EMIR, SFTR) or the authority directly (MiFIR, MMSR).

:material-book-open-variant: Reference docs: [ESMA, MiFIR Reporting](https://www.esma.europa.eu/data-reporting/mifir-reporting) (accessed November 2026); [ESMA, SFTR Reporting](https://www.esma.europa.eu/data-reporting/sftr-reporting) (accessed November 2026); [ECB, Money market statistics](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/money_market/html/index.en.html) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | each analyst knows which regimes they work on and where to read the reference text |
    | N2 | a table links each reported field to its regime, its validation rule and its source in the bank's systems |
    | N3 | a new technical standard published by ESMA automatically triggers the impact analysis of the affected fields |
    | N4 | the team compares its rejection rates per regime from one quarter to the next and prioritises the regimes where they rise |

    **I measure**: the share of reported fields with a documented source and rule, from the data dictionary; the delay between the publication of a new standard and the finished impact analysis.

## The path of a transaction report

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

When a check fails, I need to know at which link the error was born. A report goes through five steps, and each one has its typical errors:

```mermaid
flowchart LR
    FO["Front office<br/>the trader books the swap"] --> TS[("trade-store<br/>trade database")]
    REF[("Reference data<br/>LEI, ISIN, clients")] --> RB
    TS --> RB["report-builder<br/>enrichment and mapping"]
    RB --> VAL{"Internal validation<br/>regulator's rules"}
    VAL -- "ok" --> TR["Trade repository<br/>or ARM"]
    VAL -- "internal rejection" --> Q["Issue queue"]
    TR -- "ACK" --> REG["Regulator"]
    TR -- "NACK" --> Q
    TR -- "reconciliation report" --> RECON["Reconciliation<br/>with the other counterparty"]
    RECON --> Q
```

| Step | What happens | Typical error | What the check sees |
|---|---|---|---|
| capture (sourcing) | the trader or a trading system records the trade | a trade booked in a system the reporting does not read | a trade present in the source and absent from the report |
| enrichment | reference data is added: client LEI, ISIN, currency | the client has no LEI, or its LEI has lapsed | an empty mandatory field, a repository rejection |
| mapping | each internal field is translated into a regulatory field | a new internal value (a new product type) falls into a default value | an abnormal distribution of a field's values |
| transformation | calculations: notional, currency conversion, UTC timestamp | an amount multiplied twice, a local time taken as UTC | an amount or timestamp gap with the source |
| sending and feedback | file sent, acknowledgement received | a file not sent, a NACK not handled | a gap between sent and accepted |

A sample day, for a swap traded on Monday:

``` { .text .ex-illus title="Illustration" }
Monday   15:42  the trader concludes an interest rate swap with client "fonds-alpha"
Monday   15:43  trade-store records trade T-88213
Monday   22:00  report-builder enriches (LEI, UPI) and builds the EMIR report
Monday   23:30  ctrl-hub runs the checks: completeness, formats, allowed values
Tuesday  01:00  the file is sent to the trade repository
Tuesday  06:00  feedback: 12,480 ACK, 37 NACK (21 of them "counterparty LEI lapsed")
Tuesday  09:00  the analyst opens the issues, fixes what can be fixed and resends before T+1 ends
```

**When** I read this path: at every failing check, to go back from where the error shows to where it was born. **Why**: fixing the report by hand saves the day, fixing the faulty link saves all the following days. **How**: I take one trade in error and compare its value at each step (source, after enrichment, after mapping, file sent), as in [Investigating a data issue](donnees-decision.md#investigating-a-data-issue-the-root-cause).

**Risks.** If each link belongs to a different team with no documented <span class="term" data-term="data-lineage">lineage</span>, an investigation takes days: I keep an up-to-date map of the feeds, with the owner of each step.

:material-book-open-variant: Reference docs: [ESMA, EMIR Reporting](https://www.esma.europa.eu/data-reporting/emir-reporting) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | the team can draw the path on the whiteboard and name the owner of each step |
    | N2 | the lineage of each reported field is documented and automated checks run after each step |
    | N3 | a failing step blocks the sending of the affected lines and opens the issue with the owner, without manual triage |
    | N4 | the team counts issues per originating step and fixes first the step that produces the most |

    **I measure**: the month's issues broken down by originating step (sourcing, enrichment, mapping, transformation, sending), from the tracking tool; the average time to find the faulty step.

## The identifiers that get reports rejected

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

A large share of rejections comes from identifiers: a missing, malformed or lapsed LEI, a UTI different from the counterparty's, an unknown ISIN. I check them before sending rather than waiting for the NACK.

The LEI has a verifiable shape: 20 characters, the last two are check digits computed with ISO 7064 (MOD 97-10, the same method as the IBAN). I convert letters into numbers (A = 10, B = 11, up to Z = 35) and the large number obtained must leave a remainder of 1 when divided by 97.

Avoid: checking only the length. A LEI with one mistyped character passes this check, the report leaves and comes back as a NACK the next day, which eats into the T+1 deadline.

``` { .python .ex-bad title="Avoid" }
# Avoid: the length alone lets a typo through
def is_valid_lei(lei: str) -> bool:
    return len(lei) == 20
```

``` { .python .ex-good title="Recommended · lei.py" }
"""Check the format and the ISO 7064 MOD 97-10 check digits of a LEI."""

import re

LEI_PATTERN = re.compile(r"^[A-Z0-9]{18}[0-9]{2}$")
MOD = 97
EXPECTED_REMAINDER = 1


# Good: format, then check digits, as the repository does
def is_valid_lei(lei: str) -> bool:
    """Return True when the LEI has the right shape and valid check digits."""
    if not LEI_PATTERN.match(lei):
        return False
    digits = "".join(str(int(char, 36)) for char in lei)
    return int(digits) % MOD == EXPECTED_REMAINDER
```

The check digits do not say that the LEI exists or is valid today: I also cross-check with the public file of GLEIF (the foundation that runs LEIs), updated several times a day, to check the status (ISSUED or LAPSED).

| Identifier | What gets it rejected | Check before sending |
|---|---|---|
| LEI | missing, malformed, lapsed, or the parent company's instead of the subsidiary's | format and check digits, status in the GLEIF file, match with the client record |
| UTI | different from the counterparty's, or reused for another trade | uniqueness in the stock, generation rule shared with the counterparty |
| ISIN, UPI | unknown to ESMA's reference data or to the ANNA DSB (which assigns UPIs) | presence in the day's reference data |
| timestamp | local time reported as UTC, insufficient precision | explicit time zone, comparison with the source time |

:material-book-open-variant: Reference docs: [GLEIF, Introducing the Legal Entity Identifier](https://www.gleif.org/en/about-lei/introducing-the-legal-entity-identifier-lei) (accessed November 2026); [GLEIF, Golden Copy](https://www.gleif.org/en/lei-data/gleif-golden-copy) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | an analyst checks the LEIs of the day's rejections by hand |
    | N2 | LEI format, check digits and status are checked automatically before every sending |
    | N3 | a LEI expiring within 30 days triggers on its own a reminder to the client by the team in charge of client data |
    | N4 | the team tracks the number of rejections due to identifiers and the share of clients with a lapsed LEI, and brings both down every quarter |

    **I measure**: the share of NACKs due to an identifier, from the repository's feedback; the number of active clients with a lapsed LEI, from the reference data cross-checked with the GLEIF file.

## Rejections, corrections and late reports

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026; action types to check in the technical standards">Current · 11/2026</span>

An error found is not fixed by changing a line in a database: I must send the regulator a new message saying what to do with the old one. Under EMIR Refit, each report carries an **action type**: for example `NEWT` (new trade), `MODI` (modification of the contract), `CORR` (correction of a reporting error), `TERM` (early termination), `EROR` (report made by mistake), `REVI` (revival), `VALU` (valuation) (full list and rules in the 2022 technical standards, to check). Under MiFIR, the faulty report is cancelled and a new one is sent.

| Situation | What I do | Why |
|---|---|---|
| a NACK received this morning for yesterday's trade | I fix the data at the source if possible, then resend before the deadline | a rejected report counts as unreported |
| a field error found on reports accepted for three months | I fix it at the source, then send corrections (`CORR` under EMIR, cancellation and new report under MiFIR) for the whole affected history | the regulator must see the right value, including in the past |
| a whole population never reported | I report it late, and assess with compliance whether the authority must be notified | the omission is often more serious than a field error |
| a report sent for a trade that does not exist | I cancel it (`EROR` under EMIR) | a fake trade distorts the regulator's view |

Under EMIR Refit, a counterparty must notify its competent authority of significant errors and omissions, with a standard form provided by ESMA (thresholds and terms to check in ESMA's guidelines on EMIR reporting). The analyst does not decide alone: they qualify the issue, compliance decides on the notification.

!!! noob "As noob"
    Correcting a report is like correcting an invoice already sent: I do not erase the old one, I send a credit note and a new invoice, so the customer keeps track of both. The takeaway: **you do not rewrite history at the regulator, you send a message that corrects the old one.**

**Risks.** Fixing the report without fixing the source brings the error back the next day, and each new day adds to the stock to re-report. Mass-correcting without a check can create a second error, bigger than the first: I test the correction on a small batch, check the ACKs, then widen.

:material-book-open-variant: Reference docs: [ESMA, Questions and Answers](https://www.esma.europa.eu/questions-and-answers) (accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | NACKs are read every morning and resent by hand |
    | N2 | each NACK opens an issue classified by error code, and historical corrections follow a written procedure |
    | N3 | rejections with a known cause (lapsed LEI, default value) are fixed and resent with no human action |
    | N4 | the team tracks the time to fix rejections and the volume re-reported per quarter, and aims to bring both down |

    **I measure**: the share of NACKs fixed and resent within the deadline, from the repository's feedback; the number of trades re-reported over the quarter.

## Assessing the impact of a data issue

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

In the morning, I often have more issues than time. I must say quickly which ones matter for the regulator and which can wait. I do not judge by the number of lines: 3 trades never reported can matter more than 3,000 with a rounded time.

I qualify each issue with six questions:

| Question | Less serious | More serious |
|---|---|---|
| which obligation? | an optional field | a mandatory field, or a missing trade |
| which field? | a descriptive field | a field that changes how risk is read: notional, counterparty, direction (buy or sell), price |
| how many? | a few lines | a whole population, a product, a client |
| since when? | since yesterday | for months, so a history to re-report |
| already sent? | blocked before sending | accepted by the regulator with a wrong value |
| still going on? | isolated case, cause fixed | active cause, the stock grows every day |

Then I rank:

``` { .text .ex-illus title="Illustration · qualifying three issues of the day" }
A-1041  21 NACKs "LEI lapsed" on fonds-alpha, since yesterday, known cause
        impact: medium, T+1 deadline still reachable   priority: today, chase the client
A-1042  3,400 swaps with a notional in thousands instead of units, since 2 June
        impact: high, key field, accepted, history     priority: immediate, compliance informed
A-1043  execution time rounded to the second instead of the millisecond, 800 lines
        impact: low to medium depending on the regime  priority: action plan, this week
```

**When**: for each new issue, before looking for the cause in detail. **Why**: without a grid, I handle issues in order of arrival, and the most serious one waits behind the noisiest. **How**: the six questions, a priority, and one impact sentence written for a non-specialist ("since 2 June, the regulator sees our swaps a thousand times smaller than they are").

**Risks.** Under-qualifying an issue to avoid a notification exposes the bank far more than a notification made in time. Over-qualifying everything as "critical" wears out IT teams, who no longer know what to handle first: I keep the top priority for what touches a key field already sent.

:material-book-open-variant: Reference docs: [BCBS 239, Principles for effective risk data aggregation and risk reporting](https://www.bis.org/publ/bcbs239.htm) (Basel Committee, January 2013)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | each analyst judges severity their own way, from experience |
    | N2 | a written grid qualifies each issue, and the qualification is recorded in the ticket |
    | N3 | the control tool suggests the qualification from the field, the volume and the age, and the analyst validates it |
    | N4 | the team checks afterwards whether its qualifications were right (underestimated issues) and adjusts the grid |

    **I measure**: the delay between detecting a serious issue and informing compliance, from the tickets; the number of issues upgraded after investigation.

## The control framework

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

The regulator expects the bank to prove the quality of its reports, not just to send them. The Basel Committee's BCBS 239 principles (January 2013) require accurate, complete, timely and adaptable risk data, and a governance that demonstrates it; ESMA's guidelines on EMIR also require quality checks on reported data (to check in the text in force).

In practice, a regulatory data control team runs three kinds of checks:

| Kind | Question | Example |
|---|---|---|
| completeness | was everything that had to be reported reported? | each eligible trade in `trade-store` has an accepted report |
| accuracy | is what is reported right? | the reported notional equals the source notional, within rounding tolerance |
| timeliness | did it arrive on time? | the report is accepted before the end of T+1 |

On top of these come format and consistency checks (an end date after the start date), and reconciliation with the counterparty under EMIR and SFTR. How to design, write and test these checks: [Checking data quality](donnees-decision.md#checking-data-quality) and [Business requirements and UAT](conception-tests.md#business-requirements-and-uat).

**Risks.** A framework that piles up hundreds of noisy checks drowns the real issues: I remove or rewrite a check that only produces false positives. A framework where the control team fixes the data by hand itself hides the cause: the permanent fix belongs to the team that owns the faulty link.

:material-book-open-variant: Reference docs: [BCBS 239](https://www.bis.org/publ/bcbs239.htm) (Basel Committee, January 2013)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I observe in the team |
    |---|---|
    | N1 | control queries exist and an analyst runs them every morning |
    | N2 | checks run on their own every day in a tool, with an owner, a threshold and a severity |
    | N3 | a failing serious check blocks the sending of the affected lines or puts them on hold |
    | N4 | the team tracks for each check its false positive rate and the issues it found, and removes those that are useless |

    **I measure**: the share of issues found by our checks rather than by the repository or the regulator, from the tracking tool; the false positive rate per check.

## Exact computations and replayable reports

A regulatory report is deterministic twice over: every amount must be **exact** to the cent under a written rounding rule, and a report sent a year ago must be **recomputable identically** when an auditor asks. The core (seed, clock, order) is in [Determinism](determinisme.md); here is what is specific to regulatory figures.

### Exact amounts: decimals and the rounding rule

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

I compute a position's notional amount with floats: `0.1 + 0.2` is `0.30000000000000004`, and a sum of thousands of transactions ends up one cent away from the value the counterparty computes. The two reports no longer match, and the trade repository's reconciliation flags a break. A floating-point number is stored in base 2: most decimal amounts have no exact representation. A <span class="term" data-term="decimal-arithmetic">decimal number</span> (`Decimal` in Python, `BigDecimal` in Java, `NUMERIC` in SQL) stores the amount in base 10, exactly as it is written.

``` { .python .ex-bad title="Avoid" }
# Avoid: floats and implicit rounding, 2.675 becomes 2.67 because 2.675 does not exist in base 2
fee = 2.675
print(round(fee, 2))  # 2.67
```

``` { .python .ex-good title="Recommended" }
# Good: amount as a decimal built from a string, rounding rule named and applied only once
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
fee = Decimal("2.675")
print(fee.quantize(CENT, rounding=ROUND_HALF_UP))  # 2.68
```

The rounding rule is not a technical detail: "round half up" (`ROUND_HALF_UP`) or "round half to even", known as banker's rounding (`ROUND_HALF_EVEN`, which gives `2.66` for `2.665`), and when I round (each line then the sum, or the sum only) change the total. I take the rule from the regime's text or the validation specification, write it in the code under an explicit name, and test it on its boundary values.

**Risks.** A `Decimal(2.675)` built from a float keeps the float's error: I always build from a string or an integer. A hidden conversion to float (a dataframe library, a JSON export) brings the difference back: I test the amount at the file output, not only in the computation.

:material-book-open-variant: Reference docs: [Python, decimal, Decimal fixed-point and floating-point arithmetic](https://docs.python.org/3/library/decimal.html) (accessed November 2026)
{ .doc-ref }

### Recomputing a past report identically

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

In November, an auditor asks me to justify the March 31 report, sent on April 1. If I rerun the computation today, it reads today's reference data: an LEI changed status in June, an exchange rate was corrected in May. The total no longer matches the file sent, and I can no longer prove where it came from. The recomputation needs two dates: the date **on which** the facts apply (March 31) and the date **at which** I knew them (April 1). This is the <span class="term" data-term="bitemporal-data">bitemporal</span> model.

``` { .sql .ex-bad title="Avoid" }
-- Avoid: today's reference data, the recomputed March report changes over time
SELECT t.uti, t.notional, c.lei_status
FROM trades t JOIN counterparties c ON c.lei = t.counterparty_lei
WHERE t.trade_date <= DATE '2026-03-31';
```

``` { .sql .ex-good title="Recommended" }
-- Good: the reference data version valid on March 31, as it was known when the report was sent on April 1
SELECT t.uti, t.notional, c.lei_status
FROM trades t JOIN counterparties_history c
  ON c.lei = t.counterparty_lei
 AND c.valid_from <= DATE '2026-03-31' AND DATE '2026-03-31' < c.valid_to
 AND c.recorded_at <= TIMESTAMP '2026-04-01 06:00:00'
 AND (c.superseded_at IS NULL OR c.superseded_at > TIMESTAMP '2026-04-01 06:00:00')
WHERE t.trade_date <= DATE '2026-03-31';
```

With every report sent, I also keep the version of the code that produced it and a hash (SHA-256) of the file. The file itself is generated deterministically: rows sorted on a unique key (the UTI), number and date formats fixed, no generation time in the content. The recomputation is validated when it gives the same hash again.

**When.** Any report a regulator or an auditor may ask me to justify, and any correction of a past report. **Why.** I can prove where every declared figure comes from, and a later correction is computed on the right basis. **Risks.** Bitemporal history costs storage and complicates every query: I keep it for the reference data that feeds a report, and hide the complexity in tested "as-of" views.

:material-book-open-variant: Reference docs: [Martin Fowler, Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html) (2021); [Basel Committee, BCBS 239, Principles for effective risk data aggregation and risk reporting](https://www.bis.org/publ/bcbs239.htm) (January 2013)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | amounts are decimals and the rounding rule is known, but a past report is recomputed by hand, with no guarantee |
    | N2 | the rounding rule is written in the code and tested; reference data used in reports is historized; every report sent keeps its code version and its hash |
    | N3 | a job regularly recomputes a sample of past reports and compares the hash with the file sent, with no intervention |
    | N4 | the team tracks rounding breaks reported by counterparties or the trade repository and recomputations that do not give the same hash, and aims for zero |

    **I measure**: the share of past reports whose recomputation gives the same hash, read in the control job; the number of rounding breaks at reconciliation, per month.

## Measuring success

I know the framework works when errors are found by us, early, and fixed at the source. Before changing something (a new check, a mapping fix), I record a **baseline** over a month: for example the first-time acceptance rate and the number of issues found by the repository rather than by our checks. I take **the same measure** the following month. The **guardrail metric** is the false positive rate: a check that finds more issues by crying wolf every day is not progress.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| exact amounts and replayable reports ([Exact computations and replayable reports](#exact-computations-and-replayable-reports)) | share of past reports whose recomputation gives the same hash | 100% on the checked sample | n/a between the bank and the regulator: the obligation is regulatory, not contractual |
| checks before sending | share of reports accepted first time | at least 99.5% [Take with caution: example value, depends on the regime and the volume] | not applicable: the obligation comes from the law, not from a contract |
| completeness check | share of eligible trades reported and accepted at T+1 | at least 99.9% [Take with caution: example value] | not applicable: no external contract |
| NACK handling | share of rejections fixed and resent within the deadline | at least 95% [Take with caution: example value] | not applicable: no external contract |
| delegated reporting for a client | share of the client's reports sent on time | at least 99.5% | per the delegation contract signed with the client |
| ARM or transmission provider | availability of the transmission service | at least 99.9% | per the provider's contract, with penalties |
| remediation plans | serious issues open for more than 30 days | none [Take with caution: example value] | not applicable: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Fixing the report, not the source**: I change the value in the file before sending. | The error comes back the next day, and nobody fixes the faulty link. | I go back up the path to the faulty step and get it fixed there ([The path of a report](#the-path-of-a-transaction-report)). |
| **Forgetting what is missing**: I check the fields of sent reports, never what was not sent. | A whole population is missing for months without any check going red. | A completeness check starts from the source, not from the report ([The control framework](#the-control-framework)). |
| **Trusting the ACK**: an accepted report looks right to me. | The repository checks the format, not the truth: a notional a thousand times too small passes. | I check accuracy against the source, on top of rejections ([The control framework](#the-control-framework)). |
| **Judging by volume**: I handle first the issue that touches the most lines. | Three trades never reported wait behind a rounded time. | The six qualification questions ([Assessing the impact](#assessing-the-impact-of-a-data-issue)). |
| **Deciding alone on notification**: I judge that an old error "is not serious". | The bank finds out later that it should have notified the authority. | I qualify and document, compliance decides ([Rejections, corrections](#rejections-corrections-and-late-reports)). |
| **Checking the length of a LEI**: I check 20 characters and nothing else. | A typo leaves and comes back as a NACK the next day. | Format, check digits and GLEIF status ([The identifiers](#the-identifiers-that-get-reports-rejected)). |
| **Mass-correcting in one go**: I send 50,000 corrections without a trial. | An error in the correction creates a second, bigger issue. | A small batch, check the ACKs, then the rest ([Rejections, corrections](#rejections-corrections-and-late-reports)). |

## What interviews ask

Typical questions:

- "An auditor asks you to justify a report sent six months ago: what do you do?" How to answer: I recompute with the reference data as it was known on the sending date (bitemporal), with the code version of the time, and compare the hash with the file sent; amounts are decimals with a written rounding rule ([Exact computations and replayable reports](#exact-computations-and-replayable-reports)).
- "Why must banks report their transactions?" How to answer: the 2008 crisis, the 2009 G20, what the regulator does with the data (risk, market abuse, statistics) ([Why these reports exist](#why-these-reports-exist)).
- "What is the difference between EMIR and MiFIR?", "What are SFTR, MMSR?" How to answer: what, to whom, which deadline, dual or single-sided, event or living contract ([The main regimes](#the-main-regimes)).
- "What is a LEI, a UTI? Why does a report get rejected?" How to answer: I define each identifier, I cite the most frequent rejections and the MOD 97-10 check digit test ([The identifiers](#the-identifiers-that-get-reports-rejected)).
- "You find out a field has been wrong for three months, what do you do?" How to answer: qualify, fix at the source, correct the history in batches, have compliance decide on notification ([Rejections, corrections](#rejections-corrections-and-late-reports), [Assessing the impact](#assessing-the-impact-of-a-data-issue)).
- "How do you prioritise the morning's issues?" How to answer: the six qualification questions, with an example where few lines go before many ([Assessing the impact](#assessing-the-impact-of-a-data-issue)).
- "Is an accepted report necessarily right?" How to answer: no, the ACK validates the format; I describe completeness and accuracy checks against the source ([The control framework](#the-control-framework)).

What makes a good answer: starting from what the regulator does not see because of the error, then from the step that produced it, before citing a tool or an article of law.

Questions by role, with more detailed answers and worked exercises: [Data Analyst](../entretiens/data-analyst/questions.md).

## What to use in which situation

| Situation | I use |
|---|---|
| an auditor asks to recompute the March 31 report, and reference data has changed since | bitemporal query, code version and hash kept with every report |
| I receive 37 NACKs this morning and I want to know which ones to handle before the deadline | the error code of each rejection, then the qualification grid |
| a check flags strange notionals on part of the swaps | the report's path, step by step, on one trade in error |
| I must prove that everything that had to be reported was reported | a completeness check that starts from the source |
| I find out a field has been wrong for months | fix at the source, historical corrections in batches, compliance informed |
| a client complains that its reports are rejected because of a LEI | format, check digits and GLEIF status of the LEI, then a reminder to the client |
| I must explain to an IT team why fixing this field is urgent | an impact sentence for the regulator, with the volume and the age |

## Sources

- [ESMA, EMIR Reporting (accessed November 2026)](https://www.esma.europa.eu/data-reporting/emir-reporting)
- [ESMA, MiFIR Reporting (accessed November 2026)](https://www.esma.europa.eu/data-reporting/mifir-reporting)
- [ESMA, SFTR Reporting (accessed November 2026)](https://www.esma.europa.eu/data-reporting/sftr-reporting)
- [ESMA, Questions and Answers (accessed November 2026)](https://www.esma.europa.eu/questions-and-answers)
- [Regulation (EU) No 648/2012, EMIR (2012)](https://eur-lex.europa.eu/eli/reg/2012/648/oj)
- [Regulation (EU) No 600/2014, MiFIR (2014)](https://eur-lex.europa.eu/eli/reg/2014/600/oj)
- [Regulation (EU) 2015/2365, SFTR (2015)](https://eur-lex.europa.eu/eli/reg/2015/2365/oj)
- [ECB, Money market statistics (accessed November 2026)](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/money_market/html/index.en.html)
- [FCA, Transaction reporting (accessed November 2026)](https://www.fca.org.uk/markets/transaction-reporting)
- [Basel Committee, BCBS 239, Principles for effective risk data aggregation and risk reporting (January 2013)](https://www.bis.org/publ/bcbs239.htm)
- [GLEIF, Introducing the Legal Entity Identifier (accessed November 2026)](https://www.gleif.org/en/about-lei/introducing-the-legal-entity-identifier-lei)
- [Python, decimal (accessed November 2026)](https://docs.python.org/3/library/decimal.html)
- [Martin Fowler, Bitemporal History (2021)](https://martinfowler.com/articles/bitemporal-history.html)

