# Software Engineer interview: live exercises

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: back-end developer, full-stack developer, developer aiming for a Software Engineer position, QA engineer moving to development, tech lead who runs interviews.
    - **Uses**: I practice a live coding exercise against the clock (refactoring, TDD, N+1); I prepare a design exercise (REST endpoint, rate limiter) and want a reference answer; I rehearse out loud the oral answer of an exercise; I run an interview and look for an exercise with its answer and its traps.

Hands-on exercises with detailed answers. This page complements the [questions](questions.md) page. There is no single answer: these are **concrete reference answers**, with the code, the tests, the API contracts, the slicing and the oral phrasing.

Each exercise starts with an **In plain words** part: the situation told simply, the words to know before reading the statement, an everyday picture, and what the interviewer is really looking for. If the topic is new to me, I read that part first.

The target position is a developer who writes, tests, reviews and ships their own code, within a team. The exercises are therefore mostly hands-on: refactoring, tests, database, API, concurrency, code review and slicing the work.

## How to use this page

In a live interview (live coding, pair programming, whiteboard exercise), the interviewer mostly watches **how** I work, not only whether the final code compiles. For each exercise:

1. I read the statement without looking at the answer, and I time myself (20 to 40 minutes depending on the exercise).
2. **I ask two or three questions before coding**: "which inputs are possible?", "what should happen on error?", "what volume?". I show I do not rush in head down.
3. **I think out loud**: I say what I am going to do before doing it, and why.
4. **I start with a test or an example**: it pins down what "correct" means, and it saves me if I go astray.
5. I first give a simple solution that works, then I improve it. An unfinished optimal solution is worth less than a simple one that is finished and tested.
6. **I finish with the limits**: unhandled cases, performance, what I would do with more time.

The code examples are deliberately small so they fit in an interview. When the same code is shown in several languages, `PHP`, `Python` and `Java` tabs let me pick mine: the choice is kept from one exercise to the next and across the whole site. The other exercises are in Python, easy to translate.

## Exercise 1. Refactor a long function without changing its behavior

### In plain words

**The situation.** A function computes the total price of an order. It works, but it is so confusing that nobody dares to change it. I must make it readable without changing a single result, and prove that I broke nothing.

**Words to know.**

- **Refactor**: change the shape of the code without changing what it does. Same input, same result.
- **Characterization test**: a test that records what the code returns today, even if it is questionable, to notice the slightest change.
- **Magic number**: a number written as is in the code, with no name, like `1.2` instead of `VAT_RATE`.
- **Guard clause**: an `if` at the top of the function that returns right away in a special case (missing order, empty list), so the `if`s are not nested.
- **Floating-point number**: a decimal number the computer stores approximately: `0.1 + 0.2` gives `0.30000000000000004`.

!!! noob "As noob"
    It is like tidying a cluttered workshop without changing what it makes. Before moving anything, I take a photo of every object made today (the tests). After each small tidy-up, I make the objects again and compare them with the photos. **I first freeze what the code does, then I change its shape in small steps, checking at every step.**

**What the interviewer looks at.** That I write the tests before touching the code, that I move in small steps, and that I refuse to slip a behavior change (like switching to cents) into the cleanup.

### Statement

The interviewer shows me a function that computes an order total. It works, but nobody dares to touch it. They ask me to make it readable without changing its behavior, then to explain how I make sure I broke nothing.

=== "PHP"

    ``` { .php .ex-bad title="Avoid" }
    // Avoid: meaningless names, three levels of nesting, magic numbers
    function calc($o, $t) {
        if ($o !== null) {
            if (count($o['items']) > 0) {
                $s = 0;
                foreach ($o['items'] as $i) {
                    $s = $s + $i['price'] * $i['qty'];
                }
                if ($t === 'gold') {
                    $s = $s - $s * 0.2;
                } elseif ($t === 'silver') {
                    $s = $s - $s * 0.1;
                }
                if ($s < 50) {
                    $s = $s + 4.9;
                }
                $s = $s * 1.2;
                return round($s, 2);
            } else {
                return 0;
            }
        } else {
            throw new Exception('error');
        }
    }
    ```

=== "Python"

    ``` { .python .ex-bad title="Avoid" }
    # Avoid: meaningless names, three levels of nesting, magic numbers
    def calc(o, t):
        if o is not None:
            if len(o["items"]) > 0:
                s = 0
                for i in o["items"]:
                    s = s + i["price"] * i["qty"]
                if t == "gold":
                    s = s - s * 0.2
                elif t == "silver":
                    s = s - s * 0.1
                if s < 50:
                    s = s + 4.9
                s = s * 1.2
                return round(s, 2)
            else:
                return 0
        else:
            raise Exception("error")
    ```

=== "Java"

    ``` { .java .ex-bad title="Avoid" }
    // Avoid: meaningless names, three levels of nesting, magic numbers
    static double calc(Map<String, Object> o, String t) {
        if (o != null) {
            List<Map<String, Number>> items = (List<Map<String, Number>>) o.get("items");
            if (items.size() > 0) {
                double s = 0;
                for (Map<String, Number> i : items) {
                    s = s + i.get("price").doubleValue() * i.get("qty").intValue();
                }
                if ("gold".equals(t)) {
                    s = s - s * 0.2;
                } else if ("silver".equals(t)) {
                    s = s - s * 0.1;
                }
                if (s < 50) {
                    s = s + 4.9;
                }
                s = s * 1.2;
                return Math.round(s * 100) / 100.0;
            } else {
                return 0;
            }
        } else {
            throw new RuntimeException("error");
        }
    }
    ```

**What I am asked for**, in 30 minutes, in my choice of PHP, Python or Java:

1. The tests that prove the behavior does not change.
2. The refactored function, which gives the same result for every input.
3. The list of problems I see, and what I leave for another MR.

### Expected answer

#### Problems to point out

- **Meaningless names**: `calc`, `o`, `t`, `s`, `i` force me to read all the code to understand.
- **Nesting**: three levels of `if` for a simple flow. <span class="term" data-term="guard-clause">Guard clauses</span> flatten it.
- **<span class="term" data-term="magic-number">Magic numbers</span>**: `0.2`, `0.1`, `50`, `4.9`, `1.2` do not say what they stand for (discount, free shipping threshold, fee, VAT).
- **Several responsibilities**: subtotal, discount, shipping and VAT in a single block.
- **Generic exception**: `Exception("error")` tells the caller nothing.
- **Money as floating point numbers**: a source of rounding errors. It is a real problem, but fixing it **changes the behavior**: it will be a separate commit, not part of the refactoring.

#### Step 1: freeze the current behavior

Before touching the code, <span class="term" data-term="characterization-test">characterization tests</span> record what the function returns today:

``` { .python .ex-good title="Recommended · test_characterization.py" }
--8<-- "software-engineer/01-refactor-order-total/en/test_characterization.py"
```

The cases cover every branch: each discount tier, an unknown tier, below and above the free shipping threshold, the empty list, the missing order.

#### Step 2: refactor in small steps

Order of the transformations, with the tests run after each one: rename, replace the numbers with constants, flatten with guard clauses, extract the subtotal and the shipping fee.

=== "PHP"

    ``` { .php .ex-good title="Recommended" }
    <?php

    declare(strict_types=1);

    // Good: each number carries a business name
    const DISCOUNT_BY_TIER = ['gold' => 0.20, 'silver' => 0.10];
    const FREE_SHIPPING_THRESHOLD = 50;
    const SHIPPING_FEE = 4.90;
    const VAT_RATE = 0.20;

    // Good: guard clauses, then a calculation that reads like the business rule
    function orderTotal(?array $order, ?string $tier): float
    {
        if ($order === null) {
            throw new InvalidArgumentException('Order is required.');
        }
        if ($order['items'] === []) {
            return 0;
        }

        $subtotal = itemsSubtotal($order['items']);
        $discounted = $subtotal * (1 - (DISCOUNT_BY_TIER[$tier] ?? 0));
        $withShipping = $discounted + shippingFee($discounted);

        return round($withShipping * (1 + VAT_RATE), 2);
    }

    // Good: the subtotal extracted into its own function
    function itemsSubtotal(array $items): float
    {
        return array_sum(array_map(fn (array $item) => $item['price'] * $item['qty'], $items));
    }

    // Good: the shipping fee rule, isolated and named
    function shippingFee(float $amount): float
    {
        return $amount < FREE_SHIPPING_THRESHOLD ? SHIPPING_FEE : 0;
    }
    ```

=== "Python"

    ``` { .python .ex-good title="Recommended · order_total.py" }
    --8<-- "software-engineer/01-refactor-order-total/en/order_total.py"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommended" }
    // Good: a class that groups the named constants and the steps of the calculation
    final class OrderPricing {
        private static final Map<String, Double> DISCOUNT_BY_TIER = Map.of("gold", 0.20, "silver", 0.10);
        private static final double FREE_SHIPPING_THRESHOLD = 50;
        private static final double SHIPPING_FEE = 4.90;
        private static final double VAT_RATE = 0.20;

        record Item(double price, int qty) {}

        // Good: guard clauses, then a calculation that reads like the business rule
        static double orderTotal(List<Item> items, String tier) {
            if (items == null) {
                throw new IllegalArgumentException("Order is required.");
            }
            if (items.isEmpty()) {
                return 0;
            }

            double subtotal = itemsSubtotal(items);
            double discounted = subtotal * (1 - discountRate(tier));
            double withShipping = discounted + shippingFee(discounted);

            return Math.round(withShipping * (1 + VAT_RATE) * 100) / 100.0;
        }

        // Good: an unknown or missing tier gives no discount
        private static double discountRate(String tier) {
            return tier == null ? 0.0 : DISCOUNT_BY_TIER.getOrDefault(tier, 0.0);
        }

        // Good: the subtotal extracted into its own method
        private static double itemsSubtotal(List<Item> items) {
            return items.stream().mapToDouble(item -> item.price() * item.qty()).sum();
        }

        // Good: the shipping fee rule, isolated and named
        private static double shippingFee(double amount) {
            return amount < FREE_SHIPPING_THRESHOLD ? SHIPPING_FEE : 0;
        }
    }
    ```

The new exceptions (`InvalidArgumentException` in PHP, `ValueError` in Python, `IllegalArgumentException` in Java) are more precise, but they all inherit from the original generic exception. So a caller that caught `Exception` still catches them, and keeps working. The characterization tests, adapted to the new function name, stay green.

#### Step 3: prove the equivalence more broadly

For a calculation function, I can compare the old and the new version on many random inputs, for the duration of the refactoring:

``` { .python .ex-good title="Recommended · test_equivalence.py" }
--8<-- "software-engineer/01-refactor-order-total/en/test_equivalence.py"
```

Once the refactoring is merged, I delete `calc` and this test.

#### What I add on top

- I make **one `refactor:` commit per transformation**, or at least a refactoring commit separate from the next one.
- I flag the business questions I discovered, without fixing them on the sly: does VAT apply to the shipping fee? Is the free shipping threshold computed before or after the discount?
- I then propose, in a separate MR with its own tests, switching amounts to integer cents: it is a **behavior change** (roundings move), it must be visible and approved.

#### Possible oral answer

> "I do not touch the code before I have tests that freeze its current behavior, one branch per case. Then I make small transformations, running the tests each time: rename, name the constants, flatten with guard clauses, extract the subtotal and the shipping fee. I do not fix the use of floats in this refactoring, because it changes the roundings: I flag it and propose it in a separate MR. And I write down the business questions I found, like VAT on the shipping fee."

<div class="exec-run" data-exercise="software-engineer/01-refactor-order-total"></div>

**Read next**: [Refactoring in small steps](../../knowledge/principes-conception.md#refactoring-in-small-steps), [Guard clauses](../../knowledge/principes-conception.md#guard-clauses), [Characterization tests and golden master](../../knowledge/conception-tests.md#characterization-tests-and-golden-master), [No magic value](../../knowledge/qualite.md#no-magic-value), [Money in integer cents](../../knowledge/qualite.md#money-in-integer-cents), [Naming by intent](../../knowledge/principes-conception.md#naming-by-intent).

## Exercise 2. Fix a bug from a failing test

### In plain words

**The situation.** A function splits a bill between friends. For 10 € between three people, the shares add up to 9.99 €: one cent disappears. A colleague wrote the test that shows it. I fix the function and add the missing tests.

**Words to know.**

- **Integer division** (`//` in Python): a division that keeps only the whole part: `1000 // 3` gives `333`, and the remainder is thrown away.
- **Remainder**: what is left after the integer division. `divmod(1000, 3)` gives both at once: `(333, 1)`.
- **Integer cents**: storing 10 € as `1000`, to avoid the rounding errors of decimal numbers.
- **Invariant**: a rule that is always true, whatever the inputs. Here: the sum of the shares equals the total.
- **Property-based test**: a test that generates hundreds of inputs (with Hypothesis) and checks the invariant on each one.

!!! noob "As noob"
    Three friends share 1,000 one-cent coins. If each takes 333, one coin stays on the table. Someone must decide who takes it, and check that no coin gets lost, whatever the amount. **The shared total must always add back up to the starting total exactly.**

**What the interviewer looks at.** That I read the failure before coding, that I ask the business question (who pays the extra cent), and that I test the general rule, not only the colleague's example.

### Statement

A customer reports that splitting a bill between friends "loses cents". A colleague wrote the test that reproduces the problem, and it fails. The interviewer asks me to fix the function.

``` { .python .ex-bad title="Avoid" }
# Avoid: integer division loses the remainder
def split_bill(total_cents: int, people: int) -> list[int]:
    share = total_cents // people
    return [share] * people


# Example: the colleague's test, which reproduces the bug
def test_split_keeps_the_total():
    shares = split_bill(1000, 3)
    assert sum(shares) == 1000
```

``` { .text .ex-ref title="Reference · pytest output" }
FAILED test_split_keeps_the_total - assert 999 == 1000
```

**What I am asked for**, in 20 minutes, in Python with pytest (Hypothesis is already installed in the project):

1. The fix of `split_bill`, with the colleague's test green.
2. The tests that were missing, edge cases included.
3. The business questions I ask before picking a rule.

### Expected answer

#### 1. Read the failure before coding

`1000 // 3` is `333`, and `333 x 3` is `999`. The remaining cent is lost. The test is right: the sum of the shares must always equal the total. It is an <span class="term" data-term="invariant">invariant</span> of the function.

#### 2. Ask the business questions

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Who pays the extra cent?" (The first people in the list, by convention.)
- "What to do with `people = 0` or a negative total?" (Reject with a clear error.)
- "Must the shares differ by at most one cent?" (Yes, otherwise the split is not fair.)

#### 3. Fix with the minimal change

``` { .python .ex-good title="Recommended · split_bill.py" }
--8<-- "software-engineer/02-split-bill/en/split_bill.py"
```

`divmod(1000, 3)` gives `(333, 1)`: the first person pays 334, the other two 333.

#### 4. Add the missing tests

``` { .python .ex-good title="Recommended · test_split_bill.py" }
--8<-- "software-engineer/02-split-bill/en/test_split_bill.py"
```

#### 5. Test the invariant on many cases

A property-based test checks the rule on hundreds of generated inputs, instead of a few hand-picked examples:

``` { .python .ex-good title="Recommended · test_split_invariants.py" }
--8<-- "software-engineer/02-split-bill/en/test_split_invariants.py"
```

#### What I add on top

- I check whether the same mistake exists elsewhere: any split of an amount (partial refund, payment in installments) has the same risk.
- I check whether data already stored is wrong (bills split with a lost cent), and I propose a fix if the gap has an impact.
- I put the failing test in the same commit as the fix: `fix(bill): keep the total when splitting`.

#### Possible oral answer

> "I read the failure first: 999 instead of 1000, the remainder of the integer division is lost. I ask the business question of who pays the cent, then make the minimal fix with `divmod`. I add the edge cases, zero people and exact division, and a property-based test that checks the invariant: the sum of the shares always equals the total, and the shares differ by at most one cent. Finally, I look for the same pattern in the other amount calculations."

<div class="exec-run" data-exercise="software-engineer/02-split-bill"></div>

**Read next**: [Property-based testing](../../knowledge/conception-tests.md#property-based-testing), [Equivalence partitions and boundary values](../../knowledge/conception-tests.md#equivalence-partitioning-and-boundary-values), [Money in integer cents](../../knowledge/qualite.md#money-in-integer-cents), [Finding the cause: debugging methodically](../../knowledge/incidents.md#finding-the-cause-debugging-methodically).

## Exercise 3. Write a pure function with TDD

### In plain words

**The situation.** A library wants to compute late fees: 50 cents per day, capped at 10 €, and nothing for premium members. I write the function with TDD, that is, each test before the code that makes it pass, and I show every step.

**Words to know.**

- **TDD** (test-driven development): I write a failing test, then the minimal code that makes it pass, then I clean up. And I start again.
- **Red, green, refactor**: the three beats of a cycle. The test fails (red), it passes (green), then I improve the code without breaking the tests.
- **Pure function**: a function whose result depends only on its parameters. It reads neither the clock nor the database, so the same call always gives the same result.
- **Boundary value**: the value right on the edge of a rule, like 20 days, which give exactly the 10 € cap. That is where a `<` instead of `<=` hides.
- **Parameterized test**: a single test that runs on a list of cases, each with its inputs and expected result.

!!! noob "As noob"
    It is like assembling a piece of furniture and checking each step before moving to the next. I do not drive in every screw and only then see if it holds: I check after each screw. **One small test, one small piece of code, and again, from the simplest case to the richest.**

**What the interviewer looks at.** That I really write the test before the code, in small cycles, that I test the value right at the cap, and that the function stays pure.

### Statement

A city library wants to compute late fees:

- returned on time or early: 0;
- 50 cents per day late;
- a cap of 10 € per loan;
- premium members never pay a fee.

The interviewer asks me to write the function with TDD, showing the steps.

**What I am asked for**, in 30 minutes, in my choice of PHP, Python or Java:

1. The function, which takes the number of days late (already computed elsewhere) and whether the member is premium, and returns the fee.
2. Its tests, written before the code, one cycle at a time, commenting each step out loud.

### Expected answer

#### 1. Write the list of tests before the first test

<span class="term" data-term="tdd">TDD</span> starts with a list of scenarios, from the simplest to the richest:

1. 0 days late: 0.
2. 1 day: 50.
3. 3 days: 150.
4. 20 days: 1,000 (exactly the cap).
5. 30 days: 1,000 (capped).
6. Returned early (negative days): 0.
7. Premium member, 30 days: 0.

#### 2. Make the tests pass one by one

Each round follows the same beat: a failing test, then the minimal code that makes it pass.

- **Round 1**: the "0 days" test fails, because the function does not exist yet. I write `return 0`.
- **Round 2**: the "1 day" test fails. I write `return days_late * 50`, and the "0 days" test stays green.
- **Rounds 3 and 4**: the "3 days" and "20 days" tests pass without any change.
- **Round 5**: the "30 days" test fails, because the fee goes over 10 €. I add the cap.
- **Round 6**: the "returned early" test fails, because negative days give a negative fee. I add `max(0, ...)`.
- **Round 7**: the "premium member" test fails. I add the premium rule.

Each time everything is green, I check whether the code deserves a cleanup, for example naming the constants.

#### 3. Result: the code and its tests

=== "PHP"

    ``` { .php .ex-good title="Recommended" }
    <?php

    declare(strict_types=1);

    // Good: a pure function, amounts in integer cents, named constants
    final class LateFee
    {
        private const CENTS_PER_DAY = 50;
        private const CAP_CENTS = 1000;

        // Good: premium and on-time return first, then the cap
        public static function cents(int $daysLate, bool $isPremium): int
        {
            if ($isPremium || $daysLate <= 0) {
                return 0;
            }

            return min($daysLate * self::CENTS_PER_DAY, self::CAP_CENTS);
        }
    }
    ```

    ``` { .php .ex-good title="Recommended" }
    <?php

    use PHPUnit\Framework\Attributes\DataProvider;
    use PHPUnit\Framework\TestCase;

    // Good: the list of scenarios becomes a readable data provider
    final class LateFeeTest extends TestCase
    {
        // Good: one named case per scenario, including the exact edge of the cap
        public static function cases(): array
        {
            return [
                'on time' => [0, false, 0],
                'one day' => [1, false, 50],
                'three days' => [3, false, 150],
                'exactly the cap' => [20, false, 1000],
                'above the cap' => [30, false, 1000],
                'returned early' => [-2, false, 0],
                'premium member' => [30, true, 0],
            ];
        }

        // Good: a single parameterized test
        #[DataProvider('cases')]
        public function testLateFee(int $daysLate, bool $isPremium, int $expected): void
        {
            self::assertSame($expected, LateFee::cents($daysLate, $isPremium));
        }
    }
    ```

=== "Python"

    ``` { .python .ex-good title="Recommended · late_fee.py" }
    --8<-- "software-engineer/03-late-fee/en/late_fee.py"
    ```

    ``` { .python .ex-good title="Recommended · test_late_fee.py" }
    --8<-- "software-engineer/03-late-fee/en/test_late_fee.py"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommended" }
    // Good: a pure function, amounts in integer cents, named constants
    final class LateFee {
        private static final int CENTS_PER_DAY = 50;
        private static final int CAP_CENTS = 1000;

        // Good: premium and on-time return first, then the cap
        static int cents(int daysLate, boolean isPremium) {
            if (isPremium || daysLate <= 0) {
                return 0;
            }
            return Math.min(daysLate * CENTS_PER_DAY, CAP_CENTS);
        }
    }
    ```

    ``` { .java .ex-good title="Recommended" }
    import static org.junit.jupiter.api.Assertions.assertEquals;

    import org.junit.jupiter.params.ParameterizedTest;
    import org.junit.jupiter.params.provider.CsvSource;

    // Good: the list of scenarios becomes a parameterized test
    class LateFeeTest {
        // Good: one case per row, including the exact edge of the cap
        @ParameterizedTest(name = "{0} days, premium={1}: {2} cents")
        @CsvSource({
            "0, false, 0",
            "1, false, 50",
            "3, false, 150",
            "20, false, 1000",
            "30, false, 1000",
            "-2, false, 0",
            "30, true, 0"
        })
        void lateFee(int daysLate, boolean isPremium, int expected) {
            assertEquals(expected, LateFee.cents(daysLate, isPremium));
        }
    }
    ```

#### 4. The choices to explain

- **Amounts in integer cents**: no floating point rounding.
- **<span class="term" data-term="pure-function">Pure function</span>**: it receives the number of days, it does not read the clock. Computing the number of days (with time zones and closing days) is another function, tested separately.
- **One test per edge**: 20 days lands exactly on the cap, the <span class="term" data-term="edge-case">boundary value</span> where a `<` instead of `<=` mistake hides.

#### What I add on top

- I ask for the missing rules: is there also a cap per member, across all loans? Do closing days count?
- I show the list of tests to the Product Owner: it reads like a specification.

#### Possible oral answer

> "I first write the list of cases, from the simplest to the richest, then turn them one by one into a failing test, with the minimal code to make it pass. Amounts are in cents, and the function does not read the clock so it stays pure and easy to test. I test the exact value of the cap, because that is where a comparison mistake hides. In the end, the list of tests is the specification, and I have the business review it."

<div class="exec-run" data-exercise="software-engineer/03-late-fee"></div>

**Read next**: [TDD in practice](../../knowledge/conception-tests.md#tdd-in-practice), [Equivalence partitions and boundary values](../../knowledge/conception-tests.md#equivalence-partitioning-and-boundary-values), [Money in integer cents](../../knowledge/qualite.md#money-in-integer-cents).

## Exercise 4. Fix an N+1 query

### In plain words

**The situation.** An admin page shows 50 orders and takes 3 seconds to open. The code asks the database for the customer name and the item count order by order, inside a loop. I find the problem, fix it, and write a test that keeps it from coming back.

**Words to know.**

- **Query**: a question sent to the database, in SQL.
- **Round trip**: the trip of a query to the database, then of the answer back to the program. Each one costs a few milliseconds, even for a simple query.
- **N+1 problem**: 1 query for the list, then 1 more query for each of the N rows. For 50 orders, 51 queries instead of one.
- **Join** (`JOIN`): a query that combines two tables at once, for example each order with its customer's name.
- **Index**: a table of contents the database keeps up to date on a column, to find rows without scanning everything.
- **Execution plan**: how the database plans to read the data, shown by `EXPLAIN`.

!!! noob "As noob"
    It is like shopping for 50 recipes by going back to the store for each ingredient, instead of going once with a list. Each trip is short, but 101 trips take time. **I group the requests so that the number of trips no longer depends on the number of rows.**

**What the interviewer looks at.** That I spot the query inside the loop, that I count the queries, and that I protect the fix with a test that counts queries.

### Statement

The order admin page takes 3 seconds to load. The interviewer shows me the function that prepares the data and asks me to find the problem, fix it, and prevent it from coming back.

``` { .python .ex-bad title="Avoid" }
# Avoid: two queries per order inside the loop
def orders_page(conn, limit: int = 50) -> list[dict]:
    orders = conn.execute(
        "SELECT id, customer_id, total_cents FROM orders ORDER BY id DESC LIMIT %s",
        (limit,),
    ).fetchall()
    result = []
    for order in orders:
        customer = conn.execute(
            "SELECT name FROM customers WHERE id = %s", (order.customer_id,)
        ).fetchone()
        item_count = conn.execute(
            "SELECT COUNT(*) FROM order_items WHERE order_id = %s", (order.id,)
        ).fetchone()[0]
        result.append(
            {"id": order.id, "customer": customer.name,
             "total_cents": order.total_cents, "items": item_count}
        )
    return result
```

The project's tests already have a pytest fixture `db` (a throwaway database) and a function `create_orders(db, count, items_per_order)` that fills the tables.

**What I am asked for**, in 30 minutes, in Python:

1. The name of the problem and the number of queries it costs.
2. The fixed function, which returns the same result.
3. A test that fails if the problem comes back.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Which database, and does the project use an ORM?" (PostgreSQL, with hand-written SQL, no ORM.)
- "How many orders does the page show?" (50, the default value of `limit`.)
- "Do we know where the 3 seconds go?" (No, nobody measured: SQL logs can be turned on in development.)
- "Is there an index on `order_items.order_id`?" (The interviewer does not know: I will check it with the execution plan.)

### Expected answer

#### 1. Name the problem and put a number on it

I count the queries for a page of 50 orders:

- 1 query for the list of orders;
- 50 queries for the customer name, one per order;
- 50 queries for the item count, one per order.

That is 101 <span class="term" data-term="round-trip">round trips</span> to the database. It is a double <span class="term" data-term="n-plus-one">N+1 problem</span>: 1 query for the list, then N more queries, one per row, and here twice. Each query is fast, but each network round trip costs a few milliseconds, and their number grows with the page size. So the bigger the page, the slower it is.

First thing to do in the interview: say it, then propose to measure it (SQL logs, or a query counter in a test).

#### 2. Option A: a single query

``` { .python .ex-good title="Recommended · orders_page_join.py" }
--8<-- "software-engineer/04-n-plus-one/en/orders_page_join.py"
```

Points to explain:

- I pick the 50 orders of the page **first** (`WITH page`), then I do the join. So I only count the items of these 50 orders, not those of the whole table.
- `LEFT JOIN` and `COUNT(i.id)`: an order with no item shows 0 instead of disappearing.
- An index on `order_items(order_id)` is essential. Without it, each count scans the whole table to find the items of one order. I check that it is used with the <span class="term" data-term="execution-plan">execution plan</span>.

#### 3. Option B: two or three batched queries

If the single query gets too complex, I keep simple queries but **in a fixed number**, with `IN` or `ANY`:

``` { .python .ex-good title="Recommended · orders_page_batched.py" }
--8<-- "software-engineer/04-n-plus-one/en/orders_page_batched.py"
```

Three queries, whatever the page size. It is also what an ORM does with batched <span class="term" data-term="eager-loading">eager loading</span> (`selectinload` in SQLAlchemy).

#### 4. Prevent the problem from coming back

``` { .python .ex-good title="Recommended · test_query_count.py" }
--8<-- "software-engineer/04-n-plus-one/en/test_query_count.py"
```

The test fails with the old version (11 then 101 queries) and stays green as long as the number of queries does not depend on the number of rows.

#### What I add on top

- I measure before and after on realistic data, and give the number in the MR (for example "101 queries, 3 s; 1 query, 40 ms", example figures).
- I look for other loops that run one query per item in the same module.
- If the project uses an ORM, I turn on SQL logs in development to see these loops right away.

#### Possible oral answer

> "I see a query inside a loop: 101 queries for 50 orders, a double N+1. I would pick the page of orders first, then a join for the customers and a grouped `COUNT` for the items, in a single query, with an index on `order_items.order_id`. If the query gets too complex, three batched queries with `ANY` are fine too: what matters is that their number no longer depends on the number of rows. And I add a test that counts the queries with 5 and 50 orders, so the problem does not come back."

<div class="exec-run" data-exercise="software-engineer/04-n-plus-one"></div>

**Read next**: [The N+1 problem](../../knowledge/sql.md#the-n1-problem), [Lazy or eager loading](../../knowledge/sql.md#lazy-or-eager-loading), [EXPLAIN](../../knowledge/sql.md#explain), [When an index helps](../../knowledge/sql.md#when-an-index-helps), [Subquery and CTE](../../knowledge/sql.md#subquery-and-cte-with).

## Exercise 5. Design a small REST endpoint with errors and pagination

### In plain words

**The situation.** The mobile app must show a customer's order history, newest first, and some customers have tens of thousands of orders. I first describe what the app sends and what it gets back (the contract), then I write the code.

**Words to know.**

- **Endpoint**: an API address that answers one specific request, like `GET /customers/42/orders`.
- **API contract**: the description of what is sent and what comes back, error codes included, that the mobile team and I agree on.
- **Cursor pagination**: instead of "page 37", the response gives a marker, the cursor, which means "resume after this order". The app sends it back to get the next part.
- **HTTP status code**: the number that sums up the response: `200` all good, `404` not found, `422` badly filled request.
- **Problem Details**: a standard format to describe an error in JSON, the same across the whole API.
- **Composite index**: an index on several columns at once, here the customer, the date and the id, in the order the query reads them.

!!! noob "As noob"
    The cursor is a bookmark. With "page 37", if ten orders arrive while I read, everything shifts and I see rows I already read. With a bookmark on the last order read, I resume right after it. Limit of the picture: I cannot jump straight to page 37, which is fine here, since the mobile app only does "load more". **I resume after the last row seen, not at a page number.**

**What the interviewer looks at.** That I think about authorization (a customer only sees their own orders), clear errors, and a pagination that stays correct and fast on a large history.

### Statement

The mobile app must show a customer's order history, newest first, with an optional filter by status. A B2B customer can have tens of thousands of orders. The interviewer asks me to propose the API contract, then code the endpoint.

The database is PostgreSQL. The possible statuses are `pending`, `paid`, `shipped` and `cancelled`. Authentication already exists: a function `current_customer_id(request)` returns the customer of the verified token, and an `order_repository` runs the SQL queries.

**What I am asked for**, in 40 minutes:

1. The contract: the request, the response and the error codes.
2. The SQL query and the index it needs.
3. The endpoint code, in Python with FastAPI.
4. The list of tests I would write.

### Expected answer

#### 1. Questions to ask

The interviewer's answers are in parentheses: the worked answer relies on them.

- Does the customer only see their own orders? (Yes: <span class="term" data-term="authorization">authorization</span> is mandatory.)
- Does the mobile app need to jump straight to page 37, or only to "load more"? (Load more: <span class="term" data-term="cursor-pagination">cursor pagination</span> fits.)
- Which fields are shown in the list? (The id, the status, the total and the creation date: not the item details.)

#### 2. The contract

``` { .http .ex-ref title="Reference · HTTP request" }
GET /customers/42/orders?status=shipped&limit=20&cursor=eyJjIjoi...
Authorization: Bearer <token>
```

| Situation | Code | Body |
|---|---|---|
| Success | `200` | `{"items": [...], "next_cursor": "..."}`, `next_cursor` set to `null` on the last page |
| No token or invalid token | `401` | Problem Details |
| Customer 42 differs from the caller | `404` | Problem Details (do not confirm the customer exists) |
| `limit` outside 1 to 200, unknown `status` | `422` | Problem Details with the fields in error |
| Unreadable cursor | `400` | Problem Details |

Choices to justify:

- **Cursor pagination**, sorted by `(created_at, id)` (the `id` breaks the tie between two orders created at the same instant). Two gains. If new orders arrive while the user scrolls, the next part does not shift, so the user sees no duplicate and no gap. And the database jumps straight past the cursor thanks to the index, so it is as fast far back in the history as at the start.
- **Server-side maximum limit** (200), even if the client asks for more.
- **Errors in <span class="term" data-term="problem-details">Problem Details</span> format** (RFC 9457, 2023) for the whole API.

#### 3. The SQL query

``` { .sql .ex-good title="Recommended · orders_page.sql" }
--8<-- "software-engineer/05-orders-endpoint/en/orders_page.sql"
```

The query relies on a <span class="term" data-term="composite-index">composite index</span> on `(customer_id, created_at DESC, id DESC)`. This index already stores each customer's orders in display order, so the database reads them in order, without sorting. To know whether there is a next page, I ask for `limit + 1` rows: if one more than the limit comes back, there is more. No extra `COUNT` query needed.

#### 4. The code (example with FastAPI)

``` { .python .ex-good title="Recommended · app.py" }
--8<-- "software-engineer/05-orders-endpoint/en/app.py"
```

Three details of this code:

- `current_customer_id` reads the identity from the token, already checked by authentication.
- `decode_cursor` also checks the date with `datetime.fromisoformat`. Why? A cursor can be well formed but hold an unreadable date. Without this check, the date would reach PostgreSQL, which would reject it, and the API would answer `500` (server error) instead of `400` (invalid request).
- FastAPI's own validation errors (`limit=500`) have their own default format. In production, I would add a handler to convert them into Problem Details too.

#### 5. Tests to plan

1. Three successive pages return all the orders, with no duplicate and no gap, even if an order is created between two calls.
2. The last page returns `next_cursor: null`.
3. Customer A asking for customer B's orders gets `404`.
4. `limit=500` is rejected, a missing `limit` defaults to 20.
5. A cursor edited by hand returns `400` with `application/problem+json`.
6. The `status=shipped` filter only returns shipped orders.

#### What I add on top

- I write the contract (OpenAPI) before the code and share it with the mobile team: they can move forward with a fake server meanwhile.
- I keep the cursor **opaque**: the mobile app must not build it itself, so I can change its content later.

#### Possible oral answer

> "I start with authorization: a customer only sees their own orders, otherwise `404`. For pagination, the mobile app does 'load more', so I take a cursor sorted by date and identifier, with a composite index: it is stable when new orders arrive and fast even far back in the history. I ask for one row more than the limit to know whether more follows, without a `COUNT`. The limit is capped on the server side. All errors follow Problem Details, and the OpenAPI contract is written before the code for the mobile team."

<div class="exec-run" data-exercise="software-engineer/05-orders-endpoint"></div>

**Read next**: [Pagination](../../knowledge/api-rest-async.md#pagination), [Error format](../../knowledge/api-rest-async.md#error-format), [Response codes](../../knowledge/api-rest-async.md#response-codes), [OpenAPI](../../knowledge/api-rest-async.md#openapi), [API first](../../knowledge/api-rest-async.md#api-first), [Testing a REST API](../../knowledge/api-rest-async.md#testing-a-rest-api), [The most common API flaws](../../knowledge/securite.md#the-most-common-api-vulnerabilities), [Composite index: column order and covering index](../../knowledge/sql.md#composite-index-column-order-and-covering-index).

## Exercise 6. Code an LRU cache

### In plain words

**The situation.** I code a cache: a small memory that keeps a limited number of values so they need not be computed again. When it is full, it throws away the one unused for the longest time. Reading and writing must take the same time, whatever the size of the cache.

**Words to know.**

- **Cache**: a copy, kept close at hand, of data that is costly to get.
- **LRU** (Least Recently Used): the rule that picks what to throw away: the value read or written the longest time ago.
- **Eviction**: removing a value from the cache to make room.
- **O(1), constant time**: the operation takes the same time with 10 items or with a million.
- **Hash table**: a structure that finds a value directly by its key, like a `dict` in Python.
- **Doubly linked list**: a list where each item knows its previous and next neighbors. So I can remove or move one without walking through the list.

!!! noob "As noob"
    It is a three-slot shelf for the books I am reading. When I reread a book, I put it back on the far right. When I add a fourth one, I remove the one on the far left, the least recently read. A map on the wall tells me where each book is, with no searching. **The map finds fast, the shelf order says what to throw away.**

**What the interviewer looks at.** That I find the two structures and why both are needed, that I say clearly whether I use the language's own one, and that I test the eviction scenario.

### Statement

The interviewer asks me to implement a cache of limited size that, when full, removes the least recently used item (LRU). `get` and `put` must run in constant time.

**What I am asked for**, in 30 minutes, in my choice of PHP, Python or Java: a class with `get(key)` and `put(key, value)` and a capacity set at creation, its tests, and the complexity of each operation.

### Expected answer

#### 1. Clarify before coding

The interviewer's answers are in parentheses: the worked answer relies on them.

- What does `get` return for a missing key? (`null` or `None`.)
- Does a `put` on an existing key count as a use? (Yes.)
- Is the cache used by several threads? (Not for this exercise: I mention the lock without coding it.)

#### 2. The idea

Two things are needed: find a value by its key in constant time (a hash table), and know the order of use to remove the oldest (a doubly linked list). All three languages have a structure that combines both: `OrderedDict` in Python, `LinkedHashMap` in Java, and PHP arrays, which keep insertion order.

The picture, with a capacity of 3, after `put("a", 1)`, `put("b", 2)`, `put("c", 3)`:

``` { .text .ex-illus title="Illustration" }
hash table (key -> list node)
  "a" -> node a     "b" -> node b     "c" -> node c

doubly linked list, from least recent (after the head) to most recent (before the tail)
  [head] <-> [a:1] <-> [b:2] <-> [c:3] <-> [tail]
```

What `get("a")` does:

1. The table gives the node `a` directly, without walking the list.
2. I unlink `a` by connecting its two neighbors: `head.next = b`, `b.prev = head`.
3. I link it back just before the tail: `[head] <-> [b:2] <-> [c:3] <-> [a:1] <-> [tail]`.
4. I return `1`. A `put("d", 4)` would now evict `b`, the node after the head, and remove `"b"` from the table.

Each step changes a fixed number of pointers, whatever the cache size.

The expected <span class="term" data-term="time-complexity">complexity</span>: `get` and `put` in O(1).

#### 3. Implementation

=== "PHP"

    ``` { .php .ex-good title="Recommended" }
    <?php

    declare(strict_types=1);

    // Good: a PHP array keeps insertion order, the first item is the least recent
    final class LruCache
    {
        private array $items = [];

        // Good: an invalid capacity is rejected at construction
        public function __construct(private readonly int $capacity)
        {
            if ($capacity <= 0) {
                throw new InvalidArgumentException('Capacity must be positive.');
            }
        }

        // Good: reading a key moves it to the end, as the most recent
        public function get(string $key): mixed
        {
            if (!array_key_exists($key, $this->items)) {
                return null;
            }
            $value = $this->items[$key];
            unset($this->items[$key]);
            $this->items[$key] = $value;

            return $value;
        }

        // Good: writing moves the key to the end, then evicts the oldest if needed
        public function put(string $key, mixed $value): void
        {
            unset($this->items[$key]);
            $this->items[$key] = $value;
            if (count($this->items) > $this->capacity) {
                unset($this->items[array_key_first($this->items)]);
            }
        }
    }
    ```

    A PHP array keeps insertion order: removing then reinserting a key puts it at the end. The first item is therefore always the least recently used.

=== "Python"

    ``` { .python .ex-good title="Recommended · lru_cache.py" }
    --8<-- "software-engineer/06-lru-cache/en/lru_cache.py"
    ```

    `move_to_end` and `popitem(last=False)` run in constant time. For a function cache, `functools.lru_cache` already exists: in the interview, I say so, then code the requested version.

=== "Java"

    ``` { .java .ex-good title="Recommended" }
    import java.util.LinkedHashMap;
    import java.util.Map;

    // Good: the class wraps a LinkedHashMap instead of inheriting from it, and only exposes get and put
    final class LruCache<K, V> {
        private final Map<K, V> items;

        // Good: access order (true) and automatic eviction of the eldest entry
        LruCache(int capacity) {
            if (capacity <= 0) {
                throw new IllegalArgumentException("Capacity must be positive.");
            }
            this.items = new LinkedHashMap<>(16, 0.75f, true) {
                // Good: called after each insert, removes the least recent entry beyond the capacity
                @Override
                protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                    return size() > capacity;
                }
            };
        }

        // Good: reading updates the access order
        V get(K key) {
            return items.get(key);
        }

        // Good: writing may trigger the eviction
        void put(K key, V value) {
            items.put(key, value);
        }
    }
    ```

    The third argument `true` orders entries by access, and `removeEldestEntry` removes the eldest after each insert. The class wraps the `LinkedHashMap` instead of inheriting from it, so it only exposes `get` and `put`.

#### 4. Tests

=== "PHP"

    ``` { .php .ex-good title="Recommended" }
    // Good: the eviction scenario, a is read again so b is evicted
    public function testEvictsTheLeastRecentlyUsedKey(): void
    {
        $cache = new LruCache(2);
        $cache->put('a', 1);
        $cache->put('b', 2);
        $cache->get('a');
        $cache->put('c', 3);

        self::assertNull($cache->get('b'));
        self::assertSame(1, $cache->get('a'));
        self::assertSame(3, $cache->get('c'));
    }
    ```

=== "Python"

    ``` { .python .ex-good title="Recommended · test_lru_cache.py" }
    --8<-- "software-engineer/06-lru-cache/en/test_lru_cache.py"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommended" }
    // Good: the eviction scenario, a is read again so b is evicted
    @Test
    void evictsTheLeastRecentlyUsedKey() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.get("a");
        cache.put("c", 3);

        assertNull(cache.get("b"));
        assertEquals(1, cache.get("a"));
        assertEquals(3, cache.get("c"));
    }
    ```

Other cases to test: updating an existing key (no eviction, new value), capacity 1, capacity 0 rejected.

#### What I add on top

- If the interviewer forbids `OrderedDict` or `LinkedHashMap`, I explain the structure by hand: a hash table pointing to the nodes of a doubly linked list, with two sentinel nodes at head and tail to avoid special cases.
- I talk about concurrency: these implementations are not thread-safe. A lock around `get` and `put` is enough to start with.
- I recall that in production, a <span class="term" data-term="cache-data">cache</span> shared between several instances rather goes into Redis, which offers an approximate LRU eviction policy.

#### Possible oral answer

> "I need constant-time access by key and the order of use: a hash table plus a doubly linked list. The language gives me both with `OrderedDict` or `LinkedHashMap`, so I use it and say so. `get` moves the key to the end of the list, `put` too, then removes the head if we go over capacity. I test the eviction scenario, updating an existing key and the invalid capacity. I point out that it is not thread-safe, and I can code the linked list by hand if asked."

<div class="exec-run" data-exercise="software-engineer/06-lru-cache"></div>

**Read next**: [Where to put a cache](../../knowledge/architecture.md#where-to-put-a-cache), [Cache: Redis](../../knowledge/outils.md#cache-redis), [Composition over inheritance](../../knowledge/principes-conception.md#composition-over-inheritance), [Algorithmic complexity (Big O)](../../knowledge/lois-et-principes.md#algorithmic-complexity-big-o).

## Exercise 7. Debug a double payment

### In plain words

**The situation.** Some customers are charged twice for the same order. Two payment requests arrive almost at the same time (a double click, or the app resending the request), and the code lets both through. I find how, fix it, and prove it with a test.

**Words to know.**

- **Race condition**: a bug that only shows up when two processes run at the same time and step on each other.
- **Check then act**: read a state ("not paid yet"), then act on it (charge). In between, another request can read the same thing.
- **Atomic operation**: an operation the database does in one piece: nobody can slip in the middle.
- **Transaction** and **lock**: the transaction groups writes in the database; the lock stops another transaction from changing the same row until the first one is done.
- **Idempotency key**: a unique id sent with the payment. If the same key comes back, the provider understands it is the same request and does not charge a second time.
- **Reconciliation**: a job that later compares my state with the provider's, to settle the cases left uncertain.

!!! noob "As noob"
    Two cashiers look at the same ticket marked "not paid" at the same time, and each one charges the customer. The fix: the first one stamps "in progress" on the ticket in one move nobody can interrupt, and the second sees the stamp and stops. **Only one request can move the order from "pending" to "in progress", and the database guarantees it.**

**What the interviewer looks at.** That I rebuild the scenario step by step in time, that I fix it in the database and not only in the UI, and that I think about crashes in the middle of the payment and about customers already charged twice.

### Statement

Support reports that some customers are charged twice for the same order. The payment provider's logs show two charges 120 ms apart. The interviewer shows me the code and asks me to find the cause, fix it, and prove the fix.

``` { .python .ex-bad title="Avoid" }
# Avoid: check then act, two simultaneous requests both read pending
def pay_order(conn, gateway, order_id: int) -> None:
    order = conn.execute(
        "SELECT id, status, amount_cents, card_token FROM orders WHERE id = %s",
        (order_id,),
    ).fetchone()
    if order.status == "paid":
        return
    gateway.charge(order.card_token, order.amount_cents)
    conn.execute("UPDATE orders SET status = 'paid' WHERE id = %s", (order_id,))
```

The provider is called through `gateway.charge(card_token, amount_cents)` and raises `gateway.DeclinedError` when the card is declined. The project's tests already have a connection factory `db_factory` on a throwaway database, and a fixture `pending_order_id` that creates a pending order.

**What I am asked for**, in 40 minutes, in Python:

1. The scenario that produces the double charge, step by step.
2. The fixed function.
3. A test that fails with the old code and passes with the new one.

### Questions I ask first

The interviewer's answers are in parentheses: the worked answer relies on them.

- "Where do the two requests come from?" (A double click, or the app resending the request after a timeout.)
- "Which database?" (PostgreSQL.)
- "Does the provider accept an idempotency key?" (Yes, an optional `idempotency_key` parameter of `charge`.)
- "After a declined card, can the customer try again?" (Yes, with another card.)
- "What about the customers already charged twice?" (Support is waiting for the list to refund them.)

### Expected answer

#### 1. Rebuild the scenario

Two requests arrive almost at the same time: a double click, or the app resending the request after a timeout.

| Time | Request A | Request B |
|---|---|---|
| 0 ms | reads the order: `pending` | |
| 5 ms | | reads the order: `pending` |
| 10 ms | calls `gateway.charge` | |
| 15 ms | | calls `gateway.charge` |
| 300 ms | writes `paid` | |
| 310 ms | | writes `paid` |

Both requests read `pending` before either of them wrote `paid`. So each one thinks it is alone, and each one charges. It is a "check then act" <span class="term" data-term="race-condition">race condition</span>: between the check (the `if`) and the action (the charge), there is a gap where another request can get through. The `if` protects against a second click a minute later, not against two simultaneous requests. A disabled button in the UI is not enough either: the network or the app can resend the request on their own.

#### 2. Fix: claim the order atomically

``` { .python .ex-good title="Recommended · pay_order.py" }
--8<-- "software-engineer/07-double-payment/en/pay_order.py"
```

The same two requests, sessions A and B, with the fix:

| Time | Session A | Session B |
|---|---|---|
| 0 ms | `UPDATE ... WHERE id = 42 AND status IN (...)`: locks the row and sets it to `paying` | |
| 5 ms | | same `UPDATE`: waits for the lock on row 42 |
| 8 ms | end of the transaction: `paying` is written, the lock is released | |
| 9 ms | | rechecks the row: `paying` no longer matches the `WHERE`, 0 rows changed |
| 10 ms | calls `gateway.charge` | `fetchone()` returns `None`: `PaymentInProgress`, no charge |

`RETURNING` makes the `UPDATE` return the columns of the rows it just changed, in the same statement. So:

- A gets `amount_cents` and `card_token` without a separate `SELECT`. A separate `SELECT` would reopen a gap between read and write, which is the original bug.
- B gets an empty result, since it changed no row.

PostgreSQL and SQLite (since version 3.35, 2021) support it, MySQL does not: to check for the engine in use.

What changed:

- **The `UPDATE ... WHERE status IN (...)` is <span class="term" data-term="atomic-operation">atomic</span>**: the database lets only one request go from `pending` to `paying`. The second changes no row, and stops before calling the provider.
- **The transaction is short**: it ends before the HTTP call to the provider, so as not to hold a lock during a network call.
- **An <span class="term" data-term="idempotency-key">idempotency key</span> is sent to the provider** (if its API allows it, to check in its documentation): if the process dies after the charge but before writing `paid`, a retry with the same key does not charge a second time.
- **A decline puts the order back to `payment_failed`**, which allows a retry with another card.
- **A timeout leaves the order in `paying`**: I do not know whether the charge happened. A <span class="term" data-term="reconciliation">reconciliation</span> job asks the provider about orders stuck in `paying` for more than a few minutes.

#### 3. Prove the fix with a concurrent test

``` { .python .ex-good title="Recommended · test_concurrent_payment.py" }
--8<-- "software-engineer/07-double-payment/en/test_concurrent_payment.py"
```

Three choices make this test reliable:

- The fake provider waits 50 ms before answering. This widens the window where the two payments overlap, so the old code gets caught every time.
- Its idempotency key is optional, as in the provider's API. The old version, which sends none, therefore runs through the same test, and the fake provider sees two charges.
- Each thread uses its own connection (`db_factory`) on a real disposable database. A fake object would not reproduce the behavior of the concurrent `UPDATE`, since it is the database that makes the second request wait.

#### What I add on top

- I find the customers already charged twice (by matching the provider's charges with the orders) and start the refunds with support.
- I add an alert on orders stuck in `paying` for too long.
- On the client side, I generate the idempotency key once per intent to pay, and resend it on every retry.

#### Possible oral answer

> "Two requests read `pending` at the same time, each one charges: a non-atomic 'check then act'. I replace the read with a conditional `UPDATE` that moves the order from `pending` to `paying`: the database lets only one through. The transaction ends before the provider call, and I send an idempotency key so a retry after a crash does not charge twice. I prove it with a test that fires two payments in parallel on a real database, and I do not forget to refund the customers already affected."

<div class="exec-run" data-exercise="software-engineer/07-double-payment"></div>

**Read next**: [Race condition and lost update](../../knowledge/sql.md#race-condition-and-lost-update), [Pessimistic lock](../../knowledge/sql.md#pessimistic-lock-for-update), [Idempotency](../../knowledge/architecture.md#idempotency), [HTTP methods](../../knowledge/api-rest-async.md#http-methods), [Integration tests with Testcontainers](../../knowledge/qualite.md#integration-tests-with-testcontainers), [State](../../knowledge/design-patterns-comportement.md#state).

## Exercise 8. Design: a rate limiter for an API

### In plain words

**The situation.** A partner overloaded the API with a script that sent too many requests. I limit each partner to 100 requests per minute. The trap: the API runs on four servers, and each one must know the partner's total.

**Words to know.**

- **Rate limiter**: the check that counts a client's requests and rejects those over the limit.
- **API key**: the secret code that identifies each partner in its requests.
- **Fixed window**: one counter per clock minute (10:01, 10:02...), which starts again from zero each new minute.
- **Token bucket**: a bucket that fills with tokens at a fixed rate. Each request takes a token; when none is left, the request is rejected.
- **Redis**: a very fast in-memory database, shared here by the four servers. `INCR` increases a counter there in one piece.
- **429**: the "too many requests" HTTP code, sent with `Retry-After`, the number of seconds to wait before trying again.

!!! noob "As noob"
    It is a bouncer counting how many people of a group come in. With four doors and four bouncers each counting on their own, the group can get in four times more than planned. They need one shared notebook. **The counter must be shared between the servers, otherwise the limit is multiplied by their number.**

**What the interviewer looks at.** That I ask the questions (strict or approximate limit, what to do if Redis goes down), that I justify the algorithm, and that I see the four-instance trap.

### Statement

`my-api` is exposed to partners, each with an API key. Yesterday a partner saturated the service with a badly written script. The interviewer asks me to limit each key to 100 requests per minute. The API runs on four instances behind a load balancer.

**What I am asked for**, in 40 minutes: the choice of algorithm and why, a diagram of the architecture, the limiter code in Python with its tests, and the response sent to the blocked client.

### Expected answer

#### 1. Questions to ask

The interviewer's answers are in parentheses: the worked answer relies on them.

- Is the limit strict (never 101 requests in a sliding minute) or approximate? (Approximate: an occasional overshoot around the change of minute is acceptable.)
- What to do beyond it: reject (`429`) or slow down? (Reject, with the time of the next possible attempt.)
- If the counter storage goes down, do I let traffic through or block everything? (Let it through, with an alert: cutting the API off for every partner would be worse.)
- Should short bursts be allowed? (Not at first.)
- Is there already a storage shared by the instances? (Yes, a Redis reachable from all four instances.)

#### 2. Choose the algorithm

| Algorithm | Principle | Advantage | Limit |
|---|---|---|---|
| Fixed window | One counter per key and per calendar minute | Very simple, one `INCR` | Up to 200 requests around the minute change |
| Sliding window (log) | Keep the time of each request | Exact | Memory proportional to the number of requests |
| Sliding window (counter) | Weight the previous and the current minute | Good compromise | Approximate |
| <span class="term" data-term="token-bucket">Token bucket</span> | A bucket fills at a fixed rate, each request takes a token | Allows small bursts, smooths the rate | A bit more computation, state to store |

To start, a fixed window in Redis is often enough. The token bucket is the right choice if I want to allow short bursts.

#### 3. The token bucket, in memory, with an injected clock

``` { .python .ex-good title="Recommended · test_token_bucket.py" }
--8<-- "software-engineer/08-rate-limiter/en/test_token_bucket.py"
```

The injected clock makes the test deterministic: no real waiting.

#### 4. Share the counter between the four instances

An in-memory bucket only works for one instance: with four instances, a partner would get 400 requests. The counter must be shared, for example in Redis:

``` { .python .ex-good title="Recommended · rate_limit.py" }
--8<-- "software-engineer/08-rate-limiter/en/rate_limit.py"
```

Why this works with four instances:

- `INCR` is atomic in Redis, which runs commands one at a time. So two instances incrementing at the same time get two different values (for example 57 and 58), never the same one twice.
- The expiry deletes the counter of a past minute on its own: no cleanup to write.
- A shared token bucket needs several reads and writes. I would write it as a Lua script run by Redis, which plays it in one piece, so it stays atomic.

```mermaid
flowchart LR
    P["Partner (API key)"] --> LB["Load balancer"]
    LB --> A1["my-api instance 1"]
    LB --> A2["my-api instance 2"]
    LB --> A3["my-api instances 3 and 4"]
    A1 -- "INCR ratelimit:key:minute" --> R["Redis"]
    A2 --> R
    A3 --> R
```

#### 5. The response to the client

``` { .http .ex-ref title="Reference · HTTP 429 response" }
HTTP/1.1 429 Too Many Requests
Retry-After: 23
Content-Type: application/problem+json

{
  "type": "https://my-api.example.com/problems/rate-limited",
  "title": "Too many requests",
  "status": 429,
  "detail": "Limit is 100 requests per minute for this API key."
}
```

`Retry-After` is defined by RFC 9110 (2022). Standard `RateLimit` headers (limit, remaining, reset) are being standardized at the IETF (draft, status to check).

#### What I add on top

- I decide and write down the behavior if Redis goes down: let traffic through (the service stays available, unprotected) or reject (protection, but a visible outage). For a partner API, letting through with an alert is often preferred.
- I measure the number of `429` per key, to spot a misconfigured partner before they complain.
- I check whether the API gateway or the reverse proxy already does it: a <span class="term" data-term="rate-limit">rate limit</span> configured in front of the application avoids writing code.

#### Possible oral answer

> "I start with the questions: strict or approximate limit, and what to do if the storage goes down. With four instances, the counter must be shared: a fixed window in Redis with `INCR` and an expiry is enough to start, it is atomic and simple. If we want to tolerate bursts, I switch to the token bucket, written in Lua on the Redis side. Beyond the limit, I return `429` with `Retry-After` and a Problem Details body. And I first check whether the API gateway can already do it."

<div class="exec-run" data-exercise="software-engineer/08-rate-limiter"></div>

**Read next**: [Rate limiting](../../knowledge/architecture.md#rate-limiting), [Response codes](../../knowledge/api-rest-async.md#response-codes), [API gateway](../../knowledge/outils.md#api-gateway-krakend-nginx), [Cache: Redis](../../knowledge/outils.md#cache-redis), [Graceful degradation](../../knowledge/architecture.md#graceful-degradation).

## Exercise 9. Code review of a junior developer's MR

### In plain words

**The situation.** A developer who joined a month ago opens their first merge request (MR): the user sign-up code. It contains serious security holes. I review it, rank the problems, and say how I talk about it with the person without discouraging them.

**Words to know.**

- **MR** (merge request): the request to add a change to the shared code, reviewed by a colleague before it is accepted.
- **SQL injection**: an attacker types SQL into a form field; since the code pastes that text into the query, the database runs it.
- **Prepared statement**: the query and the values go to the database separately, so a value is never read as SQL.
- **Password hashing**: turning the password into a fingerprint that cannot be reversed. MD5 is too fast for this: an attacker tries a huge number of passwords per second.
- **Unique constraint**: a database rule that rejects two rows with the same e-mail, even when two sign-ups arrive at the same time.
- **Account enumeration**: guessing who has an account by checking whether the site answers "e-mail already used".

!!! noob "As noob"
    It is like reading a new colleague's first report: I do not hand back a page covered in red. I separate what must be fixed first (the door left open) from what can wait (the decoration), I explain why, and I talk about it face to face. **I rank by severity, I explain the concrete risk, and I help the person grow.**

**What the interviewer looks at.** That I find the serious holes, that I rank them, and above all how I communicate with a junior developer.

### Statement

A developer who joined a month ago opens their first MR: a sign-up endpoint. The interviewer asks me to review it, then explain how I communicate the review.

``` { .php .ex-bad title="Avoid" }
// Avoid: SQL injection, MD5, hardcoded credentials, exceptions returned to the client
public function register(Request $request)
{
    try {
        $email = $_POST['email'];
        $password = $_POST['password'];
        $db = new PDO('mysql:host=localhost;dbname=shop', 'root', 'root');
        $exists = $db->query("SELECT id FROM users WHERE email = '$email'")->fetch();
        if ($exists) {
            return new Response('Email already used', 200);
        }
        $db->exec("INSERT INTO users (email, password) VALUES ('$email', '" . md5($password) . "')");
        mail($email, 'Welcome', 'Welcome to the shop!');
        return new Response('OK', 200);
    } catch (Exception $e) {
        return new Response($e->getMessage(), 500);
    }
}
```

In the rest of the project, controllers receive the database connection through their constructor, configured through environment variables (like `OrderController`), and order confirmation e-mails go through a message queue.

**What I am asked for**, in 30 minutes: the problems ranked by severity, the review comments as I would write them in the MR, a fixed version as an example, and how I tell the person about the review.

### Expected answer

#### 1. Rank the problems by severity

| Severity | Problem | Why it matters |
|---|---|---|
| Blocking | <span class="term" data-term="sql-injection">SQL injection</span> in both queries | `email = ' OR '1'='1` reads or changes the database |
| Blocking | Password hashed with MD5 | MD5 is very fast to compute, so if the database leaks, an attacker tries huge numbers of passwords with common hardware and recovers the weak ones. A slow algorithm made for passwords is needed |
| Blocking | Database credentials hardcoded (`root` / `root`) | The secret ends up in the Git history |
| Important | No validation of the e-mail nor of the password length | Invalid data in the database |
| Important | Check then insert: two simultaneous sign-ups go through | A unique constraint in the database is needed |
| Important | `200` for "e-mail already used", `500` with the exception message | The client cannot tell the cases apart; the message may reveal internal details |
| Suggestion | `mail()` inside the request | Slow, and if sending fails after the insert, the user sees an error while being signed up |
| Suggestion | `new PDO` in the controller | Impossible to test without a real database; inject the connection |
| Question | Saying "e-mail already used" reveals who has an account | Product choice to confirm (<span class="term" data-term="account-enumeration">account enumeration</span>) |
| Missing | No test | At least: success, invalid e-mail, e-mail already taken |

#### 2. The review comments

``` { .text .ex-illus title="Illustration · review comments" }
issue (blocking): both queries concatenate $email.
With email = "' OR '1'='1", the first one returns a random user.
Proposal: prepared statement, $db->prepare('... WHERE email = :email').
Link: Security page of our wiki, injection section.

issue (blocking): md5() is not meant for passwords, it computes
too fast. password_hash($password, PASSWORD_DEFAULT) makes the
right choice (and password_verify at login).

issue (blocking): hardcoded root/root credentials. They will be in
the Git history even if removed later. We inject the connection
configured through environment variables, like in OrderController.

issue: "check then insert" lets two simultaneous sign-ups through.
A UNIQUE constraint on users.email fixes that, and the database
error becomes our 409.

suggestion (non-blocking): the e-mail could go through the message
queue, like order confirmations. Shall we talk about it live?

question: answering "e-mail already used" tells anyone whether an
address has an account. A script can test a list of e-mails and keep
those that exist (account enumeration), then target them with
phishing or password guessing. The usual fix: always answer "Check
your inbox" with the same code and the same delay, and send the
already registered address an e-mail "You already have an account,
forgot your password?". Product choice: shall we discuss it with the PO?

praise: checking for an e-mail already taken is a good idea, many
forget it. Only the safety net in the database is missing.
```

#### 3. The fixed version, to propose as an example

``` { .php .ex-good title="Recommended · RegisterController.php" }
--8<-- "software-engineer/09-signup-review/en/RegisterController.php"
```

The connection `$this->db` and `$this->mailer` are <span class="term" data-term="dependency-injection">injected through the constructor</span>. An unexpected error bubbles up to the global handler, which logs it and returns a generic error, with no internal detail. `PASSWORD_ARGON2ID` is an alternative to `PASSWORD_DEFAULT` if the extension is available.

#### 4. Communicate the review

- **I call or go and see the person** for a first MR with three blockers, rather than leaving fifteen written comments without context.
- **I start with what is good**, then the three blockers, explaining the why (the concrete risk) and a link to learn.
- **I offer to fix the first set together**, in <span class="term" data-term="pair-programming">pair programming</span>, then let them do the rest alone.
- **I separate the essential from the optional**: suggestions can wait for another MR.
- **I ask myself why it happened**: if the person did not know prepared statements, maybe an example is missing from the team guide, or an automated check (<span class="term" data-term="sast">SAST</span>) from the CI.

#### What I add on top

- I check whether the mistake exists elsewhere in the code (a `query(` with a variable between quotes): it may have been copied from an existing example.
- I propose an automated analysis rule that blocks concatenation in queries, so the next review does not have to spot it by hand.

#### Possible oral answer

> "I rank first: three security blockers (SQL injection, MD5, hardcoded credentials), then the important problems (validation, uniqueness, HTTP codes), then the suggestions. I write each comment with the concrete risk and a proposal, labelled blocking or not. For a first MR with that many points, I go and talk about it live, I start with what is good, and I offer to fix the first point together. And I look for why it happened: often, an example or a CI check is missing."

<div class="exec-run" data-exercise="software-engineer/09-signup-review"></div>

**Read next**: [Code review](../../knowledge/qualite.md#code-review), [Prove every comment](../../knowledge/qualite.md#proving-every-comment), [Injection](../../knowledge/securite.md#injection), [Storing a password](../../knowledge/securite.md#storing-a-password), [Secrets](../../knowledge/securite.md#secrets), [Security: SQL injection](../../knowledge/sql.md#security-sql-injection), [Dependency injection](../../knowledge/design-patterns.md#dependency-injection), [Preparing my MR and receiving a review](../../knowledge/qualite.md#preparing-my-mr-and-receiving-a-review), [Constraints: the database keeps the rules](../../knowledge/sql.md#constraints-the-database-keeps-the-rules), [Account enumeration](../../knowledge/securite.md#account-enumeration).

## Exercise 10. Estimate and split a feature

### In plain words

**The situation.** The Product Owner wants customers to find their cart on all their devices, and asks how long it will take. Today, the cart only lives in the browser. I ask the questions that change the size of the work, split it into deliverable steps, and give an honest estimate.

**Words to know.**

- **Product Owner (PO)**: the person who decides what to build and in which order.
- **`localStorage`**: a small storage space in the browser. What is stored there stays on that device.
- **Vertical slice**: a small but complete piece of a feature, from the database to the screen, that users can already use.
- **Estimate range**: a duration like "4 to 6 days" rather than a single number, wider when unknowns remain.
- **Spike**: a short exploration task (one day) to remove an unknown before estimating.
- **Acceptance criterion**: a sentence that says when a slice is done, written here in Gherkin (`Given`, `When`, `Then`).

!!! noob "As noob"
    It is like renovating a house while living in it. I do not do all the plumbing, then all the wiring, then all the painting, with no usable room until the end. I finish the kitchen completely, then the bathroom. **Each step delivers something usable, and the estimate is a range that states its unknowns.**

**What the interviewer looks at.** That I ask the right questions before giving numbers, that I split into vertical slices, and that I show the uncertainty instead of hiding it.

### Statement

The Product Owner wants customers to find their cart on all their devices (computer, mobile): "a synced cart". They ask for an estimate to plan the quarter. Today, the cart is stored in the browser (`localStorage`) and does not exist on the server side.

**What I am asked for**, in 30 minutes, out loud with a whiteboard: the questions I ask, a split into deliverable steps with an estimate range for each, the acceptance criteria of the first step, and what I tell the PO.

### Expected answer

#### 1. Questions before estimating

The interviewer's answers are in parentheses: the worked answer relies on them.

- Only for logged-in customers, or also for anonymous visitors? (Both: a visitor who logs in to pay must find their cart. The merge rules are not written yet.)
- What if the same product is added on two devices at the same time: add up the quantities, or keep the last change? (Not decided yet, the PO wants to discuss it.)
- How long is an abandoned cart kept? (Not decided yet.)
- Is the price of an item in the cart frozen or recomputed? (Recomputed on display; a product removed from the catalog stays shown as unavailable.)
- Which apps are involved: web only, or also the mobile app? (Both. The mobile app ships on its own release schedule.)

#### 2. Split into vertical slices

A <span class="term" data-term="vertical-slice">vertical slice</span> goes through every layer (database, API, screen) to deliver a small usable piece. Horizontal slicing, layer by layer, delivers nothing usable before the last task:

| Horizontal slicing (avoid) | Vertical slicing (kept below) |
|---|---|
| 1. Cart tables in the database | 1. Server-side cart for logged-in customers on the web: table, API and screen |
| 2. All the cart API routes | 2. Mobile app plugged into this cart |
| 3. Web and mobile screens | 3. Merging the anonymous cart at login |
| Nothing to show or measure before the end of step 3 | Each row ships, demos and gets measured on its own |

| Slice | What the user gets | Estimate | Risk or unknown |
|---|---|---|---|
| 1. Server-side cart for logged-in customers, on the web | The cart survives a change of browser | 4 to 6 d | Migrating the existing `localStorage` cart at first login |
| 2. Mobile app plugged into the same cart | Finding on mobile what was put in on the web | 3 to 5 d | App release schedule |
| 3. Merging the anonymous cart at login | Losing nothing when logging in at checkout | 3 to 8 d | Merge rules to define with the PO: a one-day <span class="term" data-term="spike">spike</span> |
| 4. Live update between open devices | Seeing the cart change without reloading | 5 to 10 d | Probably useless: to validate with usage data |
| 5. Cleaning up abandoned carts | A database that does not grow forever | 1 d | Retention period to decide |

These estimates are examples. Wide ranges signal the unknowns, and each slice can be shipped and measured on its own.

#### 3. Acceptance criteria of the first slice

<span class="term" data-term="gherkin">Gherkin</span> is a text format that describes a behavior as `Given` (the context), `When` (the action) and `Then` (the expected result): the PO can read it, and tools like Cucumber or pytest-bdd can run it as a test.

``` { .gherkin .ex-illus title="Illustration" }
# Example: the acceptance criteria of slice 1, readable by the PO
Feature: cart kept on the server side

  Scenario: find my cart on another browser
    Given ada is logged in on her computer
    And she adds 2 "Mechanical keyboard" to her cart
    When she logs in on another browser
    Then her cart contains 2 "Mechanical keyboard"

  Scenario: a product removed from the catalog
    Given a product in ada's cart is no longer for sale
    When she opens her cart
    Then the product is shown as unavailable
    And it is not counted in the total
```

#### 4. Communicate the estimate

- I give a **range per slice**, not a single number for everything: "slice 1 in about a week, the whole thing between three and six weeks depending on the merge rules".
- I **name what would move the estimate**: merging the carts, the mobile app release.
- I **propose to ship slice 1 first** and measure how many customers really use several devices before investing in slice 4.
- I **re-estimate** after the spike on merging, and warn as soon as an assumption falls.

#### What I add on top

- I think about what is not in the request but takes time: migrating existing carts, load tests if the cart is read on every page, data cleanup, updating the personal data policy.
- I think about <span class="term" data-term="feature-flag">feature flags</span>: ship the server-side cart disabled, then turn it on progressively.

#### Possible oral answer

> "Before estimating, I ask the questions that change the size: anonymous visitors or logged-in only, the rule when the cart changes on two devices, mobile app involved or not. Then I split into vertical slices: first the server-side cart for logged-in customers on the web, shippable alone in about a week, then mobile, then merging the anonymous cart, which deserves a spike because its rules are unclear. I give a range per slice, I say what could move it, and I propose to measure usage before building live sync."

**Read next**: [Estimating and splitting a feature](../../knowledge/culture-entreprise.md#estimating-and-slicing-a-feature), [Gherkin with a "Goal"](../../knowledge/conception-tests.md#gherkin-with-a-goal), [Planning fallacy](../../knowledge/lois-et-principes.md#planning-fallacy), [Separating deploy and release](../../knowledge/architecture.md#separating-deploy-from-release), [Feature flags: Unleash](../../knowledge/outils.md#feature-flags-unleash).

## Exercise 11. Spot the design flaws of a class and refactor it

### In plain words

**The situation.** An order module works, but every change breaks something and nobody can test it. I name its flaws with two classic lists, SOLID and STUPID, propose an order to repair it, show the result, and say what I would not change.

**Words to know.**

- **SOLID**: five design principles to aim for, for example "a class has only one reason to change".
- **STUPID**: six flaws to avoid, for example the Singleton or duplication.
- **Singleton**: a class with only one object, reachable from everywhere, like a disguised global variable. It cannot be replaced by a fake in tests.
- **Tight coupling**: the code creates its own tools (the database, the e-mail server), so they cannot be swapped without changing that code.
- **Dependency injection**: the code receives its tools through its constructor instead of creating them, so a test can pass it fakes.
- **Liskov substitution**: any subclass must be able to replace its parent class without the caller noticing.

!!! noob "As noob"
    It is a cook who builds his own oven before each dish. No way to try a recipe with a test oven. If I hand him the oven, I can try the recipe with a fake oven, and change ovens without touching the recipe. **The business code receives its tools instead of building them, and that is what makes it testable.**

**What the interviewer looks at.** That I name each flaw precisely, that I repair in a safe order with tests, and that I add no useless abstractions.

### Statement

The interviewer shows me the order module of a small online shop. It works, but every change breaks something and nobody manages to test it. They ask me to list the design flaws I see, naming them with <span class="term" data-term="solid">SOLID</span> and <span class="term" data-term="stupid-code">STUPID</span>, to propose a refactoring order, then show the resulting code, and to say what I would not change. I have 40 minutes, in Python.

``` { .python .ex-bad title="Avoid" }
import smtplib
import sqlite3


# Avoid: a Singleton that hides a global connection shared by all the code
class Database:
    _instance = None

    # Avoid: the connection is created on first call, impossible to replace in tests
    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = sqlite3.connect("shop.db")
        return cls._instance


# Avoid: a base class one of whose subclasses does not honor the signature
class Discount:
    def apply(self, total, order):
        return total


# Avoid: 10 and 0.9 are magic numbers
class LoyaltyDiscount(Discount):
    def apply(self, total, order):
        if order["customer"]["orders_count"] > 10:
            return total * 0.9
        return total


# Avoid: one more argument than the parent, the caller has to check the type
class CouponDiscount(Discount):
    def apply(self, total, order, code):
        if code == "ETE10":
            return total * 0.9
        return total


# Avoid: a class that checks stock, computes, saves and sends an e-mail
class OrderManager:
    # Avoid: four responsibilities, an isinstance, a database and an SMTP server created here
    def process(self, order, discount, code=None):
        db = Database.get()
        for item in order["items"]:
            row = db.execute(
                "SELECT stock FROM products WHERE id = ?", (item["id"],)
            ).fetchone()
            if row[0] < item["qty"]:
                raise Exception("stock")
        total = 0
        for item in order["items"]:
            total += item["price"] * item["qty"]
        if isinstance(discount, CouponDiscount):
            total = discount.apply(total, order, code)
        else:
            total = discount.apply(total, order)
        total = round(total * 1.2, 2)
        db.execute(
            "INSERT INTO orders (customer_id, total) VALUES (?, ?)",
            (order["customer"]["id"], total),
        )
        db.commit()
        server = smtplib.SMTP("smtp.example.com")
        server.sendmail("shop@example.com", order["customer"]["email"], f"Total : {total} EUR")
        return total

    # Avoid: the VAT-inclusive calculation duplicated from process
    def quote(self, order):
        total = 0
        for item in order["items"]:
            total += item["price"] * item["qty"]
        return round(total * 1.2, 2)
```

### Expected answer

#### 1. Questions before touching the code

The interviewer's answers are in parentheses: the worked answer relies on them.

- Are there any tests, even end-to-end? (Here no: an entry point will have to be created to write some.)
- Should the quote (`quote`) really ignore discounts, or is it an oversight? (The interviewer does not know: it is for the business to decide, so I do not change this behavior without an answer.)
- Do other modules use `Database.get()` or `OrderManager`? (`Database.get()` is called in other modules; `OrderManager` is only called by the orders controller.)
- How many discount types are planned? (Only these two, no other is planned.)

#### 2. Name the flaws

Both acronyms, letter by letter, with an example taken from this code:

| SOLID (to aim for) | Example | STUPID (to avoid) | Example |
|---|---|---|---|
| **S**: <span class="term" data-term="single-responsibility">single responsibility</span> | `price_with_vat` computes, it does not send e-mails | **S**: Singleton | `Database.get()` hands the same connection to everyone |
| **O**: open/closed | A new discount is a new class, `process` does not change | **T**: <span class="term" data-term="tight-coupling">tight coupling</span> | `process` creates `smtplib.SMTP(...)` itself |
| **L**: Liskov substitution | Every discount is called with `apply(subtotal, order)` | **U**: untestable | No test possible without a real SMTP server |
| **I**: <span class="term" data-term="interface-segregation">interface segregation</span> | `Notifier` only exposes `order_confirmed` | **P**: <span class="term" data-term="premature-optimization">premature optimization</span> | A cache added without measuring |
| **D**: dependency inversion | `PlaceOrder` receives an `OrderStore`, not `sqlite3` | **I**: indescriptive naming | `OrderManager`, `1.2` |
| | | **D**: duplication | The VAT-inclusive calculation written in `process` and in `quote` |

| Flaw spotted | Principle at stake | Where | Fix |
|---|---|---|---|
| A hidden global connection, shared by all the tests | STUPID: Singleton | `Database.get()` | Create the connection once at startup and pass it to the constructor |
| The business code builds the database and the SMTP server itself | STUPID: tight coupling; SOLID: <span class="term" data-term="dependency-inversion">dependency inversion</span> | `Database.get()` and `smtplib.SMTP(...)` in `process` | Receive an `OrderStore` and a `Notifier` through the constructor |
| Impossible to test without a `shop.db` file and an SMTP server | STUPID: untestable | the whole `process` method | Consequence of the two rows above: fakes in tests |
| `CouponDiscount.apply` requires one more argument than its parent, the caller checks the type | SOLID: <span class="term" data-term="liskov-substitution">Liskov</span> substitution | `isinstance(discount, CouponDiscount)` | Pass the code to the `CouponDiscount` constructor, same signature for every discount |
| Adding a discount forces a change to `process` | SOLID: <span class="term" data-term="open-closed">open/closed</span> | the `isinstance` branch | Disappears with the Liskov fix |
| One method checks stock, computes, saves and sends an e-mail | SOLID: single responsibility | `OrderManager.process` | Extract the price calculation into a pure function, keep a short orchestration |
| The subtotal and VAT are written twice | STUPID: duplication; DRY | `process` and `quote` | A single `price_with_vat` function |
| `OrderManager`, `process`, `Exception("stock")`, `1.2`, `10`, `0.9` | STUPID: indescriptive naming | everywhere | `PlaceOrder`, `OutOfStockError`, named constants |
| Premature optimization | STUPID: nothing to report | | Do not add any: no cache, no batched query without measuring |

#### 3. Refactoring order

1. **Extract `price_with_vat` as a pure function** and test it right away: it is the only piece testable without changing anything else, and it removes the duplication.
2. **Fix the coupon discount** (code in the constructor): removes the `isinstance` and the latent bug if someone passes a coupon without a code.
3. **Inject the storage and the e-mail sending** through the constructor, which removes the Singleton: `process` becomes testable with fakes.
4. **Rename and name the constants**, once the tests are in place.

Each step is a small MR, the tests stay green in between. The visible behavior does not change: same total, same row in the database, same e-mail. `OutOfStockError` inherits from `Exception`, so a caller that caught `Exception` keeps working.

#### 4. The code after refactoring

Two words to read this code:

- A **<span class="term" data-term="port-adapter">port</span>** is an interface described by the business code, in its own words (`OrderStore`, `Notifier`). It says what the business needs ("save an order"), not how it is done.
- An **adapter** is the class that plugs this port into a real technology: `SqliteOrderStore` on SQLite in production, `FakeStore` in tests.

In Python, a port is written with a `Protocol`: any class with the right methods fits, without inheriting from it. Constructor injection means passing these adapters to `PlaceOrder(store, notifier)` instead of creating them inside. So in tests, I pass the fakes, and in production, the real ones. It is the vocabulary of <span class="term" data-term="hexagonal-architecture">hexagonal architecture</span>.

``` { .text .ex-illus title="Illustration" }
PlaceOrder --calls--> OrderStore (port) <--implements-- SqliteOrderStore (prod), FakeStore (test)
PlaceOrder --calls--> Notifier (port)   <--implements-- SmtpNotifier (prod), FakeNotifier (test)
```

``` { .python .ex-good title="Recommended · place_order.py" }
--8<-- "software-engineer/11-place-order/en/place_order.py"
```

The old `quote(order)` becomes `price_with_vat(order, NoDiscount())`, identically. `SmtpNotifier` follows the same model as `SqliteOrderStore`: it receives the SMTP host through its constructor. The real objects are wired once, at application startup:

``` { .python .ex-good title="Recommended · composition.py" }
--8<-- "software-engineer/11-place-order/en/composition.py"
```

And the test needs neither a database nor a server:

``` { .python .ex-good title="Recommended · test_place_order.py" }
--8<-- "software-engineer/11-place-order/en/test_place_order.py"
```

#### 5. What I would not change

- **No interface in front of the discounts beyond the `Protocol`**, no discount factory, no plugin registry: three ten-line classes are enough until there is a tenth discount type (<span class="term" data-term="yagni">YAGNI</span>).
- **No interface in front of `price_with_vat`**: it is a pure function, testable directly.
- **No split into eight files nor abstract layers** (`AbstractRepository`, `BaseService`): two ports, `OrderStore` and `Notifier`, justified by the tests and by the external dependencies.
- **No fix of floats for money in this refactoring**: switching to integer cents changes the roundings, hence the behavior. I flag it and propose it in a separate MR, like the business question about discounts on the quote.

#### What I add on top

- I look for the other calls to `Database.get()` in the code: the Singleton only really disappears once the last call is migrated.
- I send the e-mail after the transaction commits, ideally through a queue, so a slow SMTP server does not block the order. It is an evolution, not a refactoring: separate MR.

#### Possible oral answer

> "I see four families of problems. A Singleton and two `new` hidden in the method: that is tight coupling, and it is why nothing is testable. A coupon discount that does not honor the contract of the other discounts, hence the `isinstance`: a Liskov violation, and every new discount will force a change to `process`. A method that does four things. And the VAT-inclusive calculation written twice. I start by extracting the price calculation as a pure function, tested right away, then I fix the discount signature, then I inject the storage and the e-mail sending so I can test `process` with fakes. I do not add a factory nor an interface for every class: two ports are enough, because they are the two external dependencies."

<div class="exec-run" data-exercise="software-engineer/11-place-order"></div>

**Read next**: [SOLID](../../knowledge/principes-conception.md#solid), [STUPID: the six smells to avoid](../../knowledge/principes-conception.md#stupid-the-six-smells-to-avoid), [L: Liskov substitution](../../knowledge/principes-conception.md#l-liskov-substitution), [YAGNI and the rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three), [Singleton](../../knowledge/design-patterns.md#singleton), [Dependency injection](../../knowledge/design-patterns.md#dependency-injection), [Strategy](../../knowledge/design-patterns-comportement.md#strategy), [Hexagonal architecture and clean architecture](../../knowledge/architecture.md#hexagonal-and-clean-architecture), [Naming by intent](../../knowledge/principes-conception.md#naming-by-intent).

## Preparation grid for a live exercise

Before wrapping up an answer, I check that I covered:

- [ ] **Clarification**: did I ask about inputs, errors and volume?
- [ ] **Example or test first**: did I pin down what "correct" means before coding?
- [ ] **Simple solution**: do I have a working version before optimizing?
- [ ] **Edge cases**: empty list, zero, negative value, exact boundary, duplicate?
- [ ] **Errors**: what happens if a dependency fails or answers slowly?
- [ ] **Concurrency**: can two simultaneous requests break a rule?
- [ ] **Security**: inputs validated, queries parameterized, rights checked?
- [ ] **Readability**: names, short functions, named constants?
- [ ] **Limits and next steps**: did I say what I would do with more time?

### If I get stuck during the interview

I can say out loud:

> "I will first write a simple example by hand to make sure I understand what is expected, then a naive version that works. Then I will look at the edge cases, and only after that at performance."

It is better than silence or a rushed answer. Going back to a concrete example often unblocks the situation. Asking for a hint is not a failure: most interviewers also assess how I use help.

### Revision priority if I am short on time

1. Safe refactoring and characterization tests (exercise 1).
2. Design flaws named with SOLID and STUPID (exercise 11, and the [Readable code and design](questions.md#readable-code-and-design) theme).
3. Tests and TDD on a pure function (exercises 2 and 3).
4. N+1, indexes and transactions (exercise 4, and the [APIs and databases](questions.md#apis-and-databases) theme).
5. Race condition and double payment (exercise 7).
6. REST endpoint design, errors and pagination (exercise 5).
7. Code review (exercise 9).
8. Classic data structures: LRU, token bucket (exercises 6 and 8).
9. Slicing and estimating (exercise 10).

The goal is not to recite these answers word for word. I use them as structures, I practice redoing them out loud against the clock, then I connect them to my own experience: a refactoring I led, a bug I found, a review that made me improve.

## Measuring success

My practice works when I finish an unknown exercise, tested, within the time limit, while thinking out loud. Before starting, I record a baseline: out of three exercises drawn at random, how many I finish with green tests in 30 minutes, and how many questions I ask before coding. I take the same measure again, on three other exercises, two weeks later. The guard metric is the number of forgotten edge cases (empty list, zero, exact boundary, concurrency): finishing faster while forgetting them is not progress.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| timed exercises | share of exercises finished with green tests within the time limit | at least 3 out of 4, between 20 and 40 minutes depending on the exercise | not applicable: no external contract |
| questions before coding | number of clarifying questions asked in the first five minutes | at least two per exercise | not applicable: no external contract |
| test or example first | share of exercises where the first code written is a test or an example | 100% of the coding exercises | not applicable: no external contract |
| preparation grid | number of grid boxes ticked at the end of the exercise | at least 7 out of 9 | not applicable: no external contract |
| rehearsed oral answer | length of the final oral answer | between 45 seconds and 1 minute 30 | not applicable: no external contract |

[Take with caution: example orders of magnitude, to adapt to the announced interview format]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Coding in silence**: I write the code without saying anything. | The interviewer does not see my reasoning and cannot help when I go astray. | I say what I am going to do before doing it ([How to use this page](#how-to-use-this-page)). |
| **Rewriting in one go**: I redo the whole function without a test. | I change a rounding or an edge case without noticing. | I freeze the behavior with characterization tests, then refactor in small steps ([exercise 1](#exercise-1-refactor-a-long-function-without-changing-its-behavior)). |
| **Aiming for optimal first**: I look for the best complexity before having a working version. | Time runs out and I hand in an unfinished solution. | I deliver a simple, tested version, then improve it ([Preparation grid](#preparation-grid-for-a-live-exercise)). |
| **Forgetting concurrency**: I protect a payment with a plain `if`. | Two simultaneous requests go through and the customer is charged twice. | I make the operation atomic in the database and prove it with a concurrent test ([exercise 7](#exercise-7-debug-a-double-payment)). |
| **Mixing refactoring and behavior change**: I switch to cents during the cleanup. | Roundings move in an MR that claims to change nothing, and the review misses it. | I flag it and propose it in a separate MR ([Money in integer cents](../../knowledge/qualite.md#money-in-integer-cents)). |
| **A review in fifteen written comments**: I leave everything in writing on a junior's first MR. | The person gets discouraged and does not see the priorities. | I rank by severity, start with what is good and talk about it live ([exercise 9](#exercise-9-code-review-of-a-junior-developers-mr)). |
| **Over-designing**: I add a factory and an interface for every class. | The code gets longer to read, with no second use. | I only add the ports justified by the tests and the external dependencies ([YAGNI and the rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three)). |
