# Software Engineer interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: back-end developer, full-stack developer, developer aiming for a Software Engineer position, QA engineer moving to development, tech lead who runs interviews.
    - **Uses**: I prepare a technical interview and want to see on one page the questions that keep coming back (SOLID, N+1, race condition, code review); the evening before the interview, I reread the answer outline of each theme; I look for the page of the site that explains in detail a notion I was asked about; I prepare a lived story for each theme; I run an interview and look for questions that tell a learned answer from an experienced one.

This page lists, theme by theme, the questions asked in a Software Engineer interview, as the interviewer phrases them. The position is individual and concrete: it is about my code, my feature, my team, not company-wide strategy.

How I use it:

1. I read the answer outline of the question, a few lines in the first person;
2. I open the **Read next** sections, which hold the full answer with its examples;
3. I prepare a lived story for each theme: the interviewer often expects "I did", with a true situation and a checkable result (a bug avoided, a response time halved, a faster review);
4. I practice the live exercises (refactoring, TDD, N+1, REST endpoint, LRU cache, double payment) on the [exercises](exercices.md) page.

The sources quoted in the outlines are dated: quoting them shows I know the state of the art, without reinventing it. The figures given are examples.

## Readable code and design

### "What is readable code, and how do you recognize it?"

**In plain words.** grace opens the function `calc(d, t)` that ada wrote six months ago and has to call her to learn that `t` is the VAT rate. Readable code is code a colleague understands alone, without the author explaining it.

- I start from the reader: a colleague (or me in six months) must understand without the author explaining.
- I look for names that state the business intent, functions that do one thing, a flow flattened by <span class="term" data-term="guard-clause">guard clauses</span>.
- I replace <span class="term" data-term="magic-number">magic numbers</span> with named constants and only comment the "why".
- My simple test: if a reviewer has to ask me a question to understand a function, it is not clear enough yet ("Clean Code", Robert C. Martin, 2008; four rules of simple design, Kent Beck, late 1990s).

**The answer to avoid**: "Readable code is well-commented code." The interviewer hears someone who makes up for vague names with comments that age badly, instead of making the code itself clear.

**My 30-second answer**:

> "To me, code is readable when a colleague understands it without asking me a question. For example, a function `calc(d, t)` becomes `price_with_vat(amount, vat_rate)`, and I replace the `0.2` hidden in the middle with a named constant. I flatten nested `if`s with guard clauses, meaning early exits at the top of the function for the invalid cases. I only comment the why, never what the code already says. My simple test: if a reviewer has to ask me what a function does, it is not clear enough yet."

**Read next**: [Guard clauses](../../knowledge/principes-conception.md#guard-clauses), [The four rules of simple design](../../knowledge/principes-conception.md#the-four-rules-of-simple-design), [Deep modules](../../knowledge/principes-conception.md#deep-modules), [No magic value](../../knowledge/qualite.md#no-magic-value), [Naming by intent](../../knowledge/principes-conception.md#naming-by-intent), and [exercise 1](exercices.md#exercise-1-refactor-a-long-function-without-changing-its-behavior).

### "Explain SOLID, with an example for each letter. How do you apply it without falling into over-engineering?"

**In plain words.** In team-core's shop, the `Order` class computes the price, sends the e-mail and writes to the database: it changes whenever marketing, accounting or the database team asks for something. SOLID is five principles that treat this kind of pain, applied when the pain exists, not in advance.

- For each letter, I give the symptom it treats: a class that changes for three reasons (S), a subclass that breaks the caller (L), a database dependency in the middle of a business rule (D).
- I use <span class="term" data-term="solid">SOLID</span> to react to real pain, not as a checklist.
- I add an interface only for a real second implementation or a fake in tests: otherwise it is <span class="term" data-term="over-engineering">over-engineering</span>.
- In review, I spot the opposite, the flaws of <span class="term" data-term="stupid-code">STUPID</span> code (William Durand, 2013, date to check): Singleton, tight coupling, duplication.

**The answer to avoid**: "I apply SOLID everywhere, every class gets its interface." The code fills up with interfaces that have a single implementation, harder to read, with no gain at all.

**My 30-second answer**:

> "I present each letter through the symptom it treats. S: an `Order` class that changes for three reasons, price, e-mail and database, so I split it. O and I: I add a new payment method without editing existing code, and I do not force a class to implement methods it does not need. L: a subclass that breaks its caller means I revisit the inheritance; D: the business rule does not depend on the database directly, it receives a repository I can replace in tests. I only add an interface for a real second implementation or a fake in tests, otherwise it is over-engineering. So SOLID helps me react to real pain, it is not a checklist to tick."

**Read next**: [SOLID](../../knowledge/principes-conception.md#solid), [STUPID: the six smells to avoid](../../knowledge/principes-conception.md#stupid-the-six-smells-to-avoid), [D: dependency inversion](../../knowledge/principes-conception.md#d-dependency-inversion), and [exercise 11](exercices.md#exercise-11-spot-the-design-flaws-of-a-class-and-refactor-it).

### "Can you explain the Liskov substitution principle, and how do people break it without noticing?"

**In plain words.** In the shop, `GiftCard` inherits from `PaymentMethod` to reuse its code, but its `refund` method raises 'not supported': the first return of an order paid by gift card crashes. A subclass must be able to replace its parent without the caller noticing.

- A subclass honors the contract of its parent: it does not demand more as input, it does not promise less as output (Barbara Liskov, 1987, then with Jeannette Wing, 1994).
- It gets broken when one inherits to reuse code: an overridden method that raises "not supported", or a caller that checks the type with `isinstance`.
- My example: a `GiftCard` that inherits `refund` without being able to refund, and crashes on the first order return.
- I fix it by splitting capabilities (`Chargeable`, `Refundable`) or by composing, and I run the same contract tests on every subclass.

**The answer to avoid**: "Liskov just means a subclass inherits all the methods." Inheriting the methods is not enough, the promised behavior is what counts, and this answer lets exactly the gift card bug through.

**My 30-second answer**:

> "The Liskov principle says a subclass must be able to replace its parent with no surprise for the caller: it does not demand more as input and does not promise less as output. My example: a `GiftCard` that inherits from `PaymentMethod` but cannot refund, and crashes on the first order return. People break it without noticing when they inherit just to reuse code. Two warning signs: an overridden method that raises 'not supported', or a caller that checks the type with `isinstance`. I fix it by splitting capabilities, `Chargeable` and `Refundable`, and I run the same contract tests on every subclass."

**Read next**: [L: Liskov substitution](../../knowledge/principes-conception.md#l-liskov-substitution), [I: interface segregation](../../knowledge/principes-conception.md#i-interface-segregation), [Design by contract](../../knowledge/principes-conception.md#design-by-contract).

### "DRY, KISS, YAGNI: when is duplication better than an abstraction?"

**In plain words.** ada sees that the shipping fee and packaging fee calculations share three identical lines and merges them; a month later, the shared function has five boolean parameters. DRY means a business rule written in one place, not zero lines that look alike.

- To me, <span class="term" data-term="dry">DRY</span> means "a business rule written in one place" (Hunt and Thomas, "The Pragmatic Programmer", 1999), not "never two identical lines".
- Two pieces of code that look alike but will change for different reasons stay separate.
- I apply the <span class="term" data-term="rule-of-three">rule of three</span>: I factor out at the third real case, when I see what varies.
- A shared function that has grown five booleans is a <span class="term" data-term="wrong-abstraction">wrong abstraction</span>: I reintroduce the duplication, then refactor (Sandi Metz, "The Wrong Abstraction", 2016).

**The answer to avoid**: "DRY means never duplicating a line." I merge code that will evolve differently, and the shared function ends up full of `if`s nobody dares to touch.

**My 30-second answer**:

> "To me, DRY means a business rule is written in one place, like the VAT rate, not that no line is ever duplicated. If shipping fees and packaging fees look alike today but will change for different reasons, I keep them separate. I apply the rule of three: I wait for the third real case before factoring out, because then I see what really varies. When a shared function has grown five booleans, it is a wrong abstraction: I put the duplication back, then refactor properly. On the other hand, the same business rule copied in two places gets factored out right away."

**Read next**: [DRY, WET and AHA](../../knowledge/principes-conception.md#dry-wet-and-aha), [YAGNI and the rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three), [KISS](../../knowledge/principes-conception.md#kiss).

### "Composition or inheritance: how do you choose? When do you prefer Strategy to Template Method?"

**In plain words.** The shop computes standard and express shipping fees; instead of two subclasses of `Order`, the order receives a fee calculator and calls it. By default I compose, meaning I give the object a collaborator, and I keep inheritance for a true 'is a' relation.

- By default I compose: the object receives a collaborator and delegates to it, which is tested with a fake and combines freely ("Design Patterns", Gamma and co-authors, 1994).
- I inherit for a true "is a" relation that honors Liskov, one level deep, or when the framework requires it.
- I switch to Strategy as soon as inheritance goes beyond one level or a variant changes many steps.
- I apply the <span class="term" data-term="law-of-demeter">law of Demeter</span>: no `order.customer.address.city` to decide on behalf of neighboring objects.

**The answer to avoid**: "I use inheritance to reuse code." Three levels later, changing the base class breaks distant subclasses, and nothing can be tested in isolation.

**My 30-second answer**:

> "By default, I compose: for example, an order receives a shipping fee calculator and delegates the calculation to it. That is tested with a fake calculator, and I combine variants freely. I inherit only for a true 'is a' relation that honors Liskov, one level deep, or when the framework requires it. Template Method is a parent class that fixes the steps and subclasses that fill in some of them; Strategy is a swappable object passed as a parameter. I switch to Strategy as soon as inheritance goes beyond one level or a variant changes many steps."

**Read next**: [Composition over inheritance](../../knowledge/principes-conception.md#composition-over-inheritance), [Law of Demeter and Tell, don't ask](../../knowledge/principes-conception.md#law-of-demeter-and-tell-dont-ask), [Strategy](../../knowledge/design-patterns-comportement.md#strategy), [Template Method](../../knowledge/design-patterns-comportement.md#template-method).

### "Which design patterns do you use every day? Why is the Singleton called an anti-pattern?"

**In plain words.** In the shop, a `Config` Singleton holds the VAT rate: one test sets it to 0%, and the next test, which does not expect it, fails at random. A pattern is a known solution to a common problem; the Singleton is a problem because it creates global state that cannot be replaced in tests.

- I start from a real case: Strategy for standard and express shipping fees, Builder for readable test data (`an_order().paid().build()`), Adapter in front of a third-party API.
- The Singleton creates global state shared between tests and impossible to replace with a double: I let the <span class="term" data-term="dependency-injection">dependency injection</span> container keep the single instance.
- I always say when I would not use the pattern: an `if` is enough as long as there are only two stable cases.

**The answer to avoid**: "I use a Singleton for the config and the database connection, it is handy." Tests contaminate each other and I cannot substitute a fake, so the suite becomes flaky.

**My 30-second answer**:

> "I use patterns when a real case calls for them. For example, Strategy for standard and express shipping fees, Builder to write readable test data like `an_order().paid().build()`, and Adapter in front of a third-party API so its format does not spread through my code. The Singleton is seen as an anti-pattern because it creates global state shared between tests, impossible to replace with a fake. I prefer letting the dependency injection container keep the single instance, and each class receives it as a parameter. And I add no pattern when a plain `if` is enough, as long as there are only two stable cases."

**Read next**: [Singleton](../../knowledge/design-patterns.md#singleton), [Dependency injection](../../knowledge/design-patterns.md#dependency-injection), [Builder](../../knowledge/design-patterns.md#builder), [Adapter](../../knowledge/design-patterns.md#adapter).

### "Observer or direct calls? What is a middleware?"

**In plain words.** When an order is paid, orders-service publishes an event and three subscribers react: invoice, e-mail, loyalty points. Adding a subscriber becomes easy, but if the e-mail goes out before the invoice succeeded, nothing in the code prevents it.

- With Observer, the emitter no longer knows its subscribers: adding a handler is easy, but the order and the error handling are no longer written anywhere.
- When billing must succeed before the e-mail, I keep direct calls.
- A middleware is a chain of responsibility: each link handles what concerns it then passes on or cuts short, and the order of the chain is tested.

**The answer to avoid**: "Observer is always better, it decouples." I lose the order and the error handling, and a customer gets a confirmation e-mail for an invoice that failed.

**My 30-second answer**:

> "With Observer, the emitter publishes an event without knowing its subscribers: adding a handler is easy. The price is that the execution order and the error handling are written nowhere. For example, when billing must succeed before the e-mail is sent, I keep direct calls, in that order. A middleware is a chain of links, like authentication, then logging, then the controller: each link handles its part, then passes on or cuts short. I test the order of the chain, because a misplaced link can let an unauthenticated request through."

**Read next**: [Observer](../../knowledge/design-patterns-comportement.md#observer), [Chain of Responsibility](../../knowledge/design-patterns-comportement.md#chain-of-responsibility).

### "How do you prevent a shipped order from being paid a second time?"

**In plain words.** In the shop, order 42 is already shipped when grace double-clicks 'Pay', and two requests arrive at the same time. A table of allowed transitions says what is permitted, and the database enforces it even when two requests cross.

- I model the statuses as a state machine: a table of allowed transitions, tested row by row.
- I back the rule in the database (conditional update on the status), because two simultaneous requests slip through a plain `if`.
- For an action replayed from a queue, I keep an identifier of the actions already processed.

**The answer to avoid**: "I put an `if` that checks the status before charging." Two simultaneous requests both read the old status, pass the `if`, and the customer is charged twice.

**My 30-second answer**:

> "I model the statuses as a state machine: a table that says, for example, an order goes from 'created' to 'paid' then to 'shipped', but never from 'shipped' to 'paid'. I test this table row by row. Since two simultaneous requests slip through a plain `if`, I back the rule in the database with a conditional update: `UPDATE orders SET status = 'paid' WHERE id = 42 AND status = 'created'`. If no row is updated, I reject the payment. And for an action replayed from a message queue, I keep the identifiers of actions already processed so I do not run them again."

**Read next**: [State](../../knowledge/design-patterns-comportement.md#state), [Command](../../knowledge/design-patterns-comportement.md#command), and [exercise 7](exercices.md#exercise-7-debug-a-double-payment).

### "How do you handle errors in your code? Exceptions or a result type?"

**In plain words.** In orders-service, 'insufficient stock' is a normal answer shown to the customer, while 'database unreachable' is a failure. I treat them differently: the first is part of the contract, the second bubbles up and triggers an alert.

- I separate expected business errors (insufficient stock), which are part of the contract, from failures (database unreachable), which I let bubble up.
- I apply <span class="term" data-term="fail-fast">fail fast</span>: an invalid input is rejected at the entrance of the function (Jim Shore, IEEE Software, 2004).
- I never swallow an exception; at the boundary, I translate into an HTTP code or a useful message, without leaking information.
- I log once, with a <span class="term" data-term="correlation-id">correlation ID</span>.

**The answer to avoid**: "I wrap everything in a `try/except` so the application never crashes." The error is swallowed, the customer sees a confirmed order that does not exist, and nobody has a trace to understand why.

**My 30-second answer**:

> "I separate two families of errors. Expected business errors, like insufficient stock, are part of the contract: I return them clearly, with a dedicated exception or a result type, depending on the project's conventions. Failures, like an unreachable database, I let bubble up to the boundary. I reject an invalid input at the very start of the function, that is fail fast. I never swallow an exception: at the boundary, I translate it into an HTTP code or a useful message, without leaking information, and I log it once with a correlation ID, a number that follows the request from one service to the next."

**Read next**: [Error handling](../../knowledge/principes-conception.md#error-handling), [No fallback value that hides a gap](../../knowledge/qualite.md#no-fallback-value-that-hides-a-gap), [Error format](../../knowledge/api-rest-async.md#error-format).

### "How do you design an internal library or CLI that evolves without breaking its users?"

**In plain words.** team-core publishes a `money-utils` library used by six teams; ada renames a function in a minor version, and three builds break the next day. The version number must warn users: a breaking change means an announced major version.

- I publish each version with a SemVer number and a changelog: a breaking change, a major version.
- I assume every visible behavior will end up being used by someone (Hyrum's law).
- I deprecate before removing, and I keep dependencies acyclic and pointing toward more stable than me.

**The answer to avoid**: "I am careful not to break anything." With no version number that announces it and no deprecation period, each team discovers the break when its build fails.

**My 30-second answer**:

> "I publish each version with a SemVer number and a changelog: fix, compatible addition or breaking change, and a breaking change means a major version. For example, to rename a function in `money-utils`, I keep the old name calling the new one, mark it deprecated with a warning, and only remove it in the next major version. I assume every visible behavior will end up being used by someone, even an error message: that is Hyrum's law. I also keep dependencies acyclic, pointing toward modules more stable than mine. For a throwaway script only I use, I skip all this process."

**Read next**: [Component principles](../../knowledge/principes-conception.md#component-principles), [Principle of least surprise](../../knowledge/principes-conception.md#principle-of-least-astonishment), [Hyrum's law](../../knowledge/lois-et-principes.md#hyrums-law), [SemVer](../../knowledge/api-rest-async.md#semver-what-the-version-number-says), [Extension points through plugins](../../knowledge/principes-conception.md#extension-points-through-plugins).

## Testing my own code

### "How do you decide what to test, and at which level? Pyramid or trophy?"

**In plain words.** In the shop, a bug in the discount calculation costs money on every order, while a misaligned footer costs almost nothing. I test first what would be expensive if it broke, at the lowest level that can prove it.

- I start from risk: what would cost a lot if it broke?
- Business logic (prices, validation) goes into many <span class="term" data-term="unit-test">unit tests</span>, with the edge cases; SQL queries and transactions into <span class="term" data-term="integration-test">integration tests</span> on a real disposable database; a few end-to-end tests for the critical journeys.
- The shape depends on the context (Mike Cohn's pyramid, 2009; Kent C. Dodds' trophy, 2018): my rule, a real request as soon as it can prove the behavior.
- I test what the code does, not how it does it, so I can refactor without rewriting the tests.

**The answer to avoid**: "I aim for 100% unit tests everywhere." I write lots of tests on risk-free code and miss the wrong SQL query that no unit test sees.

**My 30-second answer**:

> "I start from risk: what would cost a lot if it broke? For example, the discount calculation gets many unit tests, with edge cases like a 0% or a 100% discount. SQL queries and transactions I test at integration level on a real disposable database, because a fake would not catch a wrong join. I keep a few end-to-end tests for the critical journeys, like placing an order. Pyramid or trophy, the shape depends on the project; my rule is to test what the code does, not how it does it, so I can refactor without rewriting the tests."

**Read next**: [Pyramid, trophy, honeycomb](../../knowledge/qualite.md#pyramid-trophy-honeycomb-the-shape-of-a-suite), [Choosing the right test level](../../knowledge/qualite.md#choosing-the-right-test-level), [Risk-based testing](../../knowledge/conception-tests.md#risk-based-testing), [Equivalence partitions and boundary values](../../knowledge/conception-tests.md#equivalence-partitioning-and-boundary-values).

### "Do you practice TDD, and when do you not?"

**In plain words.** ada has to write the function that computes shipping fees from weight and country: the rule is clear, so she first writes a failing test, then the code that makes it pass. TDD means writing the test before the code; it works well when I know what I want, less when I am exploring.

- I use <span class="term" data-term="tdd">TDD</span> when the rule is clear and the logic rich: calculation, validation, parser, bug fix (Kent Beck, 2002; "Canon TDD", 2023).
- I start with the list of scenarios, then turn them one by one into a failing test.
- When I do not know yet what I am building, I do a throwaway <span class="term" data-term="spike">spike</span>, then start again properly with tests.
- For a bug, I always write first the test that reproduces it.

**The answer to avoid**: "I always do TDD, no exceptions." The interviewer hears dogma: on a prototype where I am still discovering the need, I write tests I will throw away the next day.

**My 30-second answer**:

> "I use TDD, meaning I write the test before the code, when the rule is clear and the logic rich: a calculation, a validation, a parser. For example, for shipping fees, I first list the scenarios, light parcel in France, heavy parcel abroad, zero weight, then turn them one by one into a failing test before writing the code. For a bug, I always write first the test that reproduces it. I do not do TDD when I do not know yet what I am building: I do a spike, a throwaway prototype, then start again properly with tests."

**Read next**: [TDD in practice](../../knowledge/conception-tests.md#tdd-in-practice), and [exercise 3](exercices.md#exercise-3-write-a-pure-function-with-tdd).

### "When do you use a mock, and when a real dependency? What is the difference between a mock, a stub and a fake?"

**In plain words.** orders-service calls an external payment API and its own PostgreSQL database: in tests, I replace the external API with a fake, but I keep a real database. I double what I do not control, and I test for real what I own.

- I double what is outside my control: third-party API, e-mail, clock, randomness.
- I prefer a simple <span class="term" data-term="fake-object">fake</span> to a <span class="term" data-term="mock">mock</span> that checks every call: the fake tests the result, not the way (Martin Fowler, "Mocks Aren't Stubs", 2007).
- I do not mock my own database: a wrong query or a forgotten constraint only show up with a real database, started by <span class="term" data-term="testcontainers">Testcontainers</span>.
- I choose per neighbor: Detroit school by default, a mock when the exchange is the behavior; "don't mock what you don't own" (Freeman and Pryce, 2009).

**The answer to avoid**: "I mock every dependency, database included, to get fast tests." The tests pass while an SQL query is wrong or a constraint is missing, and the bug only shows up in production.

**My 30-second answer**:

> "I replace with a double what is outside my control: a third-party API, sending e-mail, the clock, randomness. A stub returns a prepared answer, a fake is a small implementation that really works, like an in-memory repository, and a mock checks the calls it receives. I prefer a fake, because it tests the result and not the way, so it survives a refactoring. I do not mock my own database: I start a real disposable database with Testcontainers, otherwise a forgotten constraint goes unnoticed. I use a mock only when the exchange is the behavior under test, for example checking that an e-mail is sent exactly once."

**Read next**: [Test double](../../knowledge/qualite.md#test-double-mock-stub-fake), [London and Detroit schools](../../knowledge/qualite.md#london-and-detroit-schools-isolating-the-unit-or-not), [Integration tests with Testcontainers](../../knowledge/qualite.md#integration-tests-with-testcontainers), [Contract tests and API mocks](../../knowledge/qualite.md#contract-tests-and-api-mocks).

### "How do you make a test reliable and readable? What do you do with a flaky test?"

**In plain words.** The test 'rejects an expired promo code' passes all day and fails every night after 11 pm, because it reads the real time. A reliable test controls everything that varies, and a flaky test is a bug to fix, not a test to rerun.

- I control everything that varies: I inject a clock instead of calling `now()`, I fix the random seed, I depend neither on order nor on another test's data.
- One test, one behavior, a name that says it ("rejects an expired promo code"), and the arrange, act, assert shape.
- I wait for a state, never a fixed delay.
- A <span class="term" data-term="flaky-test">flaky test</span> is a bug: I quarantine it with a ticket, then find out whether the test is wrong or reveals a real race in the code (FIRST principles, quoted in "Clean Code", 2008).

**The answer to avoid**: "A flaky test, I rerun it until it passes." The team learns to ignore red builds, and a real race condition in the code reaches production.

**My 30-second answer**:

> "I make a test reliable by controlling everything that varies: I inject a clock instead of calling `now()`, I fix the random seed, and I depend neither on test order nor on another test's data. Each test checks one behavior, with a name that says it, like 'rejects an expired promo code', and the arrange, act, assert shape. I wait for a state, never a fixed delay. A flaky test is one that passes or fails with no code change: I quarantine it with a ticket. Then I find out whether the test is wrong or whether it reveals a real race in the code."

**Read next**: [Flaky test](../../knowledge/qualite.md#flaky-test), [Strategy for a flaky test](../../knowledge/qualite.md#strategy-for-a-flaky-test), [Test data](../../knowledge/conception-tests.md#test-data-builder-object-mother-isolation), [DAMP rather than DRY in tests](../../knowledge/conception-tests.md#damp-over-dry-in-tests), [Push non-determinism to the edges](../../knowledge/determinisme.md#push-non-determinism-to-the-edges), [Injected clock](../../knowledge/determinisme.md#injected-clock).

### "Is code coverage a good indicator? Is 100% enough?"

**In plain words.** grace reaches 100% coverage on the discount module with tests that call the code without checking anything. Coverage says which code was executed, not which code was checked.

- Coverage says which code was executed, not which code was checked.
- I set a gate on new code only, not a global target that pushes people to write tests without assertions.
- Mutation testing shows a mutant that survives despite 100% coverage; I keep it for critical code, because it costs computing time.

**The answer to avoid**: "Yes, we aim for 100% coverage." The target pushes people to write tests without assertions, the number goes up and the bugs stay.

**My 30-second answer**:

> "Coverage tells me which code the tests executed, not which code they checked. For example, a test that calls the discount function without looking at the result gives 100% coverage and protects nothing. So I set a threshold on new code only, not a global target that encourages cheating. To know whether tests really check things, I use mutation testing: a tool changes the code, for example a `>` into `>=`, and if no test fails, a check is missing. I keep it for critical code, because it costs a lot of computing time."

**Read next**: [What it says and what it does not](../../knowledge/qualite.md#what-it-says-and-what-it-does-not), [Mutation testing](../../knowledge/qualite.md#mutation-testing-testing-the-tests), [Two gates are enough](../../knowledge/qualite.md#two-gates-are-enough), [Goodhart's law](../../knowledge/lois-et-principes.md#goodharts-law).

### "How do you test asynchronous processing without a fixed `sleep`?"

**In plain words.** After an order, a worker sends the confirmation e-mail in the background; the test does `sleep(2)` then checks, and it fails on days when the CI is slow. I wait for a condition with a maximum delay, instead of a fixed pause.

- I wait for a condition with a maximum delay, instead of a fixed pause that is either too long or too short.
- I also test the message received twice and the message that ends up in the dead letter queue.

**The answer to avoid**: "I add a slightly longer `sleep`." The suite gets slower for everyone, and it still fails the day the CI is even slower.

**My 30-second answer**:

> "A fixed pause is either too long, and the suite slows down, or too short, and the test fails at random. So I wait for a condition, for example 'the e-mail has arrived in the test inbox', checking every 100 milliseconds, with a maximum delay of 5 seconds (example numbers). The test ends as soon as the condition is true. I also test two cases people forget: the same message received twice, which must not send two e-mails, and the message that fails and goes to the dead letter queue, the queue where messages that cannot be processed are parked."

**Read next**: [Testing asynchronous flows](../../knowledge/api-rest-async.md#testing-asynchronous-flows).

### "What is deterministic code, and where is it essential?"

**In plain words.** The shop's revenue report gives a different total every time it is recomputed, because it reads the current time and walks the data in an order that changes. Deterministic code gives the same output for the same inputs; time, randomness and network are passed to it as parameters.

- Deterministic: the same inputs give the same output; time, randomness, order and network come in as parameters instead of being read by the core of the code.
- In tests, it removes flaky tests; in some domains, it is a condition for working at all: a durable workflow's replay, state machine replication, a networked game's lockstep, recomputing a regulatory report.
- In real-time embedded work, determinism is also about time: meeting the deadline in the worst case.

**The answer to avoid**: "Deterministic means bug-free." That is a confusion: code can be wrong in a perfectly reproducible way, and the interviewer sees I do not know the notion.

**My 30-second answer**:

> "Code is deterministic when the same inputs always give the same output. To get there, I pass time, randomness, order and network in as parameters, instead of letting the core of the code read them itself. In tests, it removes a large share of flaky tests. In some domains, it is a condition for working at all: replaying a durable workflow, keeping several copies of a system in sync, running a networked game identically for every player, or recomputing a regulatory report to the cent. In real-time embedded work, determinism is also about time: meeting the deadline even in the worst case."

**Read next**: [Determinism](../../knowledge/determinisme.md), [Determinism by domain](../../knowledge/determinisme.md#determinism-by-domain), [Determinism and replay](../../knowledge/architecture.md#determinism-and-replay), [Determinism and AI](../../knowledge/determinisme-ia.md), [Embedded and real-time systems](../../knowledge/temps-reel.md).

## Existing code, refactoring and technical debt

### "How do you change legacy code that has no tests?"

**In plain words.** ada has to add a discount to a 400-line function with no tests, which calls the database and the payment API directly. I do not rewrite it all: I first freeze what the code does today, then grow the new logic next to it, tested.

- I do not rewrite: I look for the smallest place to change and a point from which to observe the behavior.
- If the code is too coupled, I create a minimal <span class="term" data-term="seam">seam</span>, for example the annoying dependency passed as a parameter with a default value.
- I write <span class="term" data-term="characterization-test">characterization tests</span> that freeze what the code does today, even if it is odd.
- I grow the new logic in a tested function (Sprout Method), called from the old code (Michael Feathers, "Working Effectively with Legacy Code", 2004).

**The answer to avoid**: "I rewrite the module cleanly." The rewrite takes weeks, loses behaviors nobody had documented, and breaks clients that depended on them.

**My 30-second answer**:

> "I do not rewrite: I look for the smallest place to change and a point from which to observe the behavior. If the code is too coupled, I create a seam, for example I pass the database connection as a parameter with a default value, so I can replace it in tests. I then write characterization tests, which freeze what the code does today, even if it is odd. Then I grow the new discount rule in a small tested function, called from the old code. A full rewrite I only consider when the code is small and well understood."

**Read next**: [Changing legacy code](../../knowledge/principes-conception.md#changing-legacy-code), [Characterization tests and golden master](../../knowledge/conception-tests.md#characterization-tests-and-golden-master).

### "When do you refactor, and how do you do it without breaking the behavior?"

**In plain words.** ada must add a delivery mode, but the fee calculation is one giant `if`; she first extracts the calculation into a clean function, then adds the mode. I refactor when I have to touch the code, in small steps, without changing behavior.

- I refactor when I have to touch the code: "make the change easy, then make the easy change" (Kent Beck, 2012).
- I deal with the <span class="term" data-term="code-smell">code smells</span> that get in the way of this precise change, not all those of the file.
- Small steps (rename, extract, move), tests run after each step, automated IDE refactorings.
- I separate a `refactor:` commit with no behavior change from the `feat:` or `fix:` commit (Martin Fowler's catalog, "Refactoring", 1999, 2nd edition 2018).

**The answer to avoid**: "I refactor the whole file while I am at it." The MR becomes huge, the reviewer no longer sees the real change, and a bug slips into the batch.

**My 30-second answer**:

> "I refactor when I have to touch the code: first I make the change easy, then I make the easy change. For example, before adding a delivery mode, I extract the fee calculation into a function, without changing its behavior. I only deal with the flaws that get in the way of this precise change, not the whole file. I move in small steps, rename, extract, move, with the IDE's automated refactorings, and I run the tests after each step. I put the refactoring in a `refactor:` commit separate from the `feat:` commit, so the reviewer clearly sees what changes behavior."

**Read next**: [Refactoring in small steps](../../knowledge/principes-conception.md#refactoring-in-small-steps), [Extract instead of piling up](../../knowledge/qualite.md#extract-instead-of-piling-up), and [exercise 1](exercices.md#exercise-1-refactor-a-long-function-without-changing-its-behavior).

### "You find a piece of code nobody understands: do you delete it?"

**In plain words.** In orders-service, grace finds a function `legacy_fix_rounding` that nobody seems to call and nobody understands. Before removing a fence, I find out why it was put up: that is Chesterton's fence.

- First I look for why it is there: Git history, linked ticket, callers.
- I remove it in reversible steps: a log or a metric to see whether it is called, then the deletion in a short MR.

**The answer to avoid**: "Yes, if nobody understands it, I delete it." That code may have fixed a rounding for one specific customer, and deleting it silently breaks their invoices.

**My 30-second answer**:

> "I do not delete it right away: first I look for why it is there. I check the Git history with `git log` and `git blame`, the ticket linked to the commit, and who calls the code, including through a name written in a configuration file. If nothing is clear, I remove it in reversible steps: I add a log or a metric to see whether it is called in production for a while. If nothing calls it, I delete it in a short MR, easy to revert. For obviously dead code, like a private function with no caller at all, I delete it directly."

**Read next**: [Chesterton's fence](../../knowledge/lois-et-principes.md#chestertons-fence), [I look for who wrote a line](../../knowledge/git.md#i-am-looking-for-who-wrote-a-line-or-when-a-bug-appeared).

### "How do you talk about technical debt to your team and to the Product Owner?"

**In plain words.** Each new pricing rule takes team-core three days instead of one, because the pricing module is a tangle (example figures). Technical debt is what a shortcut taken yesterday costs today; to the PO, I present it in lost days and bugs, not as 'dirty code'.

- I do not say "the code is dirty", I say what the <span class="term" data-term="technical-debt">technical debt</span> costs: "each new pricing rule takes three days instead of one, and two calculation bugs this quarter" (example figures).
- I only talk about the debt of often-changed areas, the hotspots (Adam Tornhill, 2015).
- I propose paying it back in slices within the features that touch the area, and I log each debt with its impact in the backlog (Ward Cunningham, OOPSLA, 1992).

**The answer to avoid**: "The code is dirty, we need a refactoring sprint." The PO hears no gain for users and says no, and the debt keeps costing.

**My 30-second answer**:

> "I do not say 'the code is dirty', I say what the debt costs. For example: 'each new pricing rule takes us three days instead of one, and we had two calculation bugs this quarter', with example figures. I only talk about debt in often-changed areas, because debt in code nobody touches costs almost nothing. I propose paying it back in slices, within the features that already touch the area, rather than a big separate project. And I log each debt with its impact in the backlog, so the PO can weigh it."

**Read next**: [Technical debt](../../knowledge/principes-conception.md#technical-debt), [Presenting a technical trade-off in business terms](../../knowledge/culture-entreprise.md#presenting-a-technical-trade-off-in-business-terms).

## Code review and Git

### "How do you do a good code review?"

**In plain words.** grace reviews ada's MR that adds a promo code: she first reads the ticket, then checks that an expired code is rejected, before looking at variable names. A good review looks for what breaks first, and proves each comment.

- I read the description and the ticket first: without the intent, I cannot judge whether the <span class="term" data-term="merge-request">MR</span> does what it wants.
- In order: correctness (edge cases, errors, concurrency), tests, security, readability; style I leave to the linter.
- I label each comment (blocking, suggestion, question, <span class="term" data-term="nit">nit</span>) and prove it with `file:line` and a breaking scenario.
- I comment on the code, not the person, I propose a solution, and I answer within the day (Google Engineering Practices, 2019).

**The answer to avoid**: "I mostly look at style and naming." The linter already does that, and the real bug, a discount applied twice, passes review.

**My 30-second answer**:

> "I read the description and the ticket first, because without the intent I cannot judge whether the MR does what it wants. Then I look, in order, at correctness, with edge cases, errors and concurrency, then tests, security, and finally readability; style I leave to the linter. I label each comment, blocking, suggestion, question or nit, and prove it with `file:line` and a breaking scenario, for example 'a promo code that expired yesterday still works'. I comment on the code, not the person, and I propose a solution. And I answer within the day, so I do not block my colleague."

**Read next**: [Code review](../../knowledge/qualite.md#code-review), [Prove every comment](../../knowledge/qualite.md#proving-every-comment), [Iterate down to zero blockers](../../knowledge/qualite.md#iterating-down-to-zero-blockers), [Preparing my MR and receiving a review](../../knowledge/qualite.md#preparing-my-mr-and-receiving-a-review), and [exercise 9](exercices.md#exercise-9-code-review-of-a-junior-developers-mr).

### "How do you react to review comments on your own code?"

**In plain words.** grace leaves on ada's MR the comment 'I do not understand this `if`'; instead of explaining in a comment, ada renames the condition to `is_eligible_for_free_shipping`. If a reviewer did not understand, the next reader will not either.

- I make the review easy: a short MR, a description that says why and how to test, a read of my own diff before asking for a reviewer.
- If the reviewer did not understand, the next reader will not either: often, I clarify the code instead of explaining in a comment.
- I answer every comment; when I disagree, I argue with a fact, and after two exchanges without agreement, we talk live.
- I am not my code (Gerald Weinberg, "The Psychology of Computer Programming", 1971).

**The answer to avoid**: "I defend my code, I have my reasons." The interviewer pictures endless reviews and a colleague who takes every comment as an attack.

**My 30-second answer**:

> "First, I make the review easy: a short MR, a description that says why and how to test, and I read my own diff before asking for a reviewer. When a comment says 'I do not understand', I often clarify the code rather than explain in a comment, because the next reader will have the same question. I answer every comment. When I disagree, I argue with a fact, a measurement or a test, and after two exchanges without agreement, we talk live. A comment is about my code, not about me."

**Read next**: [Code review](../../knowledge/qualite.md#code-review), [I want to clean up my commits before the review](../../knowledge/git.md#i-want-to-clean-up-my-commits-before-review), [Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Preparing my MR and receiving a review](../../knowledge/qualite.md#preparing-my-mr-and-receiving-a-review).

### "Which Git workflow do you use, and how do you write your commits?"

**In plain words.** ada works on the promo code in a branch that lives two days, rebased every morning on `main`, with commits like `feat(cart): reject expired promo codes`. Short branches and commits that explain why avoid big conflicts and help the reviewer.

- Short branches, one to three days, often rebased on `main`: close to <span class="term" data-term="trunk-based-development">trunk-based development</span>.
- Atomic commits that keep the tests green, with <span class="term" data-term="conventional-commits">Conventional Commits</span> messages (specification 1.0.0, 2019) and a body that explains why.
- I may clean up my local commits, never a shared branch, and I push with `--force-with-lease` rather than `--force`.

**The answer to avoid**: "I make a `wip` commit at the end of the day, and merge when everything is done." The reviewer gets three weeks of work in one block, and the history explains nothing.

**My 30-second answer**:

> "I work with short branches, one to three days, that I rebase often on `main`: that is close to trunk-based development, where everyone integrates into the main branch very often. Each commit is atomic, it keeps the tests green, and its message follows Conventional Commits, for example `fix(cart): reject expired promo codes`, with a body that explains why. I may rewrite my local commits to make them readable before review, but never a shared branch. And when I have to push after a rebase, I use `--force-with-lease`, which refuses to overwrite work a colleague pushed in the meantime."

**Read next**: [I write a good commit message](../../knowledge/git.md#i-am-writing-a-good-commit-message-conventional-commits-2019-specification-10), [Trunk-based development](../../knowledge/livraison.md#trunk-based-development), [I have to push after a rebase](../../knowledge/git.md#i-need-to-push-after-a-rebase).

### "Merge or rebase? What is the difference between `reset` and `revert`?"

**In plain words.** ada merged into `main` a commit that breaks payment; if she runs `reset` and force-pushes, her colleagues' history no longer matches. On `main`, I undo with `revert`, which adds an inverse commit without rewriting history.

- I <span class="term" data-term="git-rebase">rebase</span> my branch when I am alone on it, I merge on a shared branch.
- `reset` rewrites history and stays local; `revert` adds an inverse commit, safe on `main`, so that is what I use to undo a commit already merged.
- My rule: whatever rewrites is safe on my own branch, and dangerous as soon as it is shared.

**The answer to avoid**: "I run `git reset --hard` and force-push to `main`." Colleagues who already pulled `main` end up with ghost commits, and work can be lost.

**My 30-second answer**:

> "I rebase my branch when I am alone on it, to keep a clean history, and I merge on a shared branch. `reset` moves the branch back and rewrites history, so I only use it on my local work. `revert` adds a new commit that does the opposite of an old one, without rewriting anything. For example, if a commit already merged into `main` breaks payment, I run `git revert` and push normally. My rule: whatever rewrites history is safe on my own branch, and dangerous as soon as it is shared."

**Read next**: [My branch is behind main: merge or rebase?](../../knowledge/git.md#my-branch-is-behind-main-merge-or-rebase), [I made a mistake: which command?](../../knowledge/git.md#i-made-a-mistake-which-command), [I lost a commit](../../knowledge/git.md#i-lost-a-commit-after-a-reset-or-a-botched-rebase).

### "How do you resolve a conflict, and a conflict in a lockfile?"

**In plain words.** ada rebases her branch and Git reports a conflict in `package-lock.json`, a file of thousands of lines generated by the tool. I do not merge that file by hand: I take one version and let the package manager regenerate it.

- I read the markers and recall the meaning of "ours" and "theirs", which flips between merge and rebase.
- I do not merge a lockfile by hand: I take one of the two versions and regenerate it with the package manager.

**The answer to avoid**: "I keep both sides of the conflict in the lockfile." The file becomes inconsistent, and the install fails or installs versions nobody chose.

**My 30-second answer**:

> "For a code conflict, I read the markers, I understand what each side does before choosing or combining, then I rerun the tests. Careful: 'ours' and 'theirs' flip between merge and rebase; during a rebase, 'ours' is the branch I am replaying my commits onto, so often `main`. For a lockfile, the file that pins the exact versions of the dependencies, I never merge by hand. I take one of the two versions, check that the manifest is merged correctly, then rerun the install, for example `npm install`, which regenerates a consistent lockfile."

**Read next**: [I have a conflict](../../knowledge/git.md#i-have-a-conflict), [Manifest and lockfile](../../knowledge/gestionnaires-paquets.md#manifest-and-lockfile).

### "A password was pushed to the repository: what do you do?"

**In plain words.** ada accidentally pushes the database password in `config.py`; she removes it in the next commit, but it stays in the history and in every clone. The first action is to change the password, not to clean up Git.

- I change the secret first: it stays in the history and in every clone, even after a commit that removes it.
- `.gitignore` and `git rm --cached` only prevent what comes next; I warn the team and check the access logs.

**The answer to avoid**: "I make a commit that deletes the file, and that is it." The secret stays readable in the history, and anyone who cloned the repository can still use it.

**My 30-second answer**:

> "I change the secret first, because it stays in the history and in every clone, even after a commit that removes it. For example, if the database password is in `config.py`, I generate a new password and update the services that use it. Then I prevent it from happening again: I add the file to `.gitignore` and stop tracking it with `git rm --cached`, but that only protects what comes next. I warn the team and check the access logs to see whether the secret was used. Finally, I make the code read the secret from the environment or a secrets manager."

**Read next**: [I want to ignore a file](../../knowledge/git.md#i-want-to-ignore-a-file), [Secrets](../../knowledge/securite.md#secrets).

## APIs and databases

### "How do you design a clean REST endpoint?"

**In plain words.** The shop needs to create an order: `POST /orders` returns `201` with the address of the new order, and `422` if the cart is empty. I start from what the client wants to do, and each case gets a precise HTTP code.

- I start from what the client wants to do, not from my tables: plural resources (`/orders/42`), the action carried by the HTTP method.
- Precise <span class="term" data-term="http-status-code">HTTP codes</span>: `201` with `Location`, `404`, `422` for invalid data, `409` for a conflict (RFC 9110, 2022).
- I validate inputs at the boundary, I check rights, and I never return a database object as is.
- I describe the contract in an <span class="term" data-term="openapi">OpenAPI</span> file (3.1, 2021), and I add fields without removing any, for a Tolerant Reader client (Martin Fowler, 2011).

**The answer to avoid**: "I do `POST /createOrder` and always return `200` with an `error` field." Clients and monitoring tools cannot see the errors, and every client has to read the body to know whether it worked.

**My 30-second answer**:

> "I start from what the client wants to do, not from my tables: plural resources like `/orders/42`, and the action carried by the HTTP method. To create an order, `POST /orders` answers `201` with the `Location` header, which gives the address of the new order, `422` if the data is invalid, `409` for a conflict, and `404` if the resource does not exist. I validate inputs at the boundary, I check rights, and I never return the database object as is, so no internal field leaks. I describe the contract in an OpenAPI file. And I evolve the response by adding fields without removing any, so existing clients do not break."

**Read next**: [Resource and URL](../../knowledge/api-rest-async.md#resource-and-url), [Response codes](../../knowledge/api-rest-async.md#response-codes), [OpenAPI](../../knowledge/api-rest-async.md#openapi), [Tolerant Reader](../../knowledge/api-rest-async.md#tolerant-reader-a-client-that-does-not-break), and [exercise 5](exercices.md#exercise-5-design-a-small-rest-endpoint-with-errors-and-pagination).

### "What is the difference between `PUT` and `PATCH`? How do you make a `POST` safe to replay?"

**In plain words.** grace pays for her order, the network drops before the response, and her app resends the same `POST /payments`: without care, she is charged twice. With an idempotency key, the server recognizes the request it already handled and returns the same response.

- `PUT` replaces the whole resource and is idempotent; `PATCH` changes part of it and is not necessarily idempotent.
- For a payment `POST`, the client sends an <span class="term" data-term="idempotency-key">idempotency key</span>; the server keeps the response tied to that key and returns it if the request comes again.

**The answer to avoid**: "`PUT` is for updating, `PATCH` too, they are the same." The interviewer sees I do not know which requests can be replayed safely, and that is exactly what they are looking for.

**My 30-second answer**:

> "`PUT` replaces the whole resource: sending it twice gives the same result, so it is idempotent. `PATCH` changes part of it, and it is not necessarily idempotent, for example 'add 1 to the quantity'. A payment `POST` is not idempotent: if the network drops and the app resends the request, the customer risks being charged twice. So the client sends an idempotency key, a unique identifier it generates for this payment. The server keeps the response tied to that key, and if the same key comes back, it returns the stored response without charging again."

**Read next**: [HTTP methods](../../knowledge/api-rest-async.md#http-methods), [Idempotency](../../knowledge/architecture.md#idempotency).

### "How do you return errors and paginate a list in an API? `401` or `403`?"

**In plain words.** grace is logged in but asks for another customer's invoice: she gets `403`, while a call with no token gets `401`. I return errors in a single format, and I paginate every list with a limit set by the server.

- One single error format, <span class="term" data-term="problem-details">Problem Details</span> (RFC 9457, 2023), with a stable `type` and the list of fields in error; never an exception trace to the client.
- `401` when I do not know who calls, `403` when I know but they lack the right.
- I always paginate, with a server-side maximum limit; I switch to <span class="term" data-term="cursor-pagination">cursor pagination</span> as soon as the list is large or receives continuous inserts.

**The answer to avoid**: "`401` and `403` are the same, I return `401` whenever access is denied." The client retries login in a loop when the problem is a missing right, and support gets confusing tickets.

**My 30-second answer**:

> "I use a single error format, Problem Details, with a stable `type` the client can test and the list of fields in error, and never an exception trace sent to the client. `401` means 'I do not know who is calling', for example a missing or expired token. `403` means 'I know who is calling, but they lack the right', like grace asking for another customer's invoice. I always paginate, with a server-side maximum, for example 100 items. And I switch to cursor pagination, where the client sends back a marker of the last item seen, as soon as the list is large or receives continuous inserts."

**Read next**: [Error format](../../knowledge/api-rest-async.md#error-format), [Pagination](../../knowledge/api-rest-async.md#pagination), [Response codes](../../knowledge/api-rest-async.md#response-codes).

### "How do you evolve an API without breaking its clients?"

**In plain words.** The shop's mobile app reads the `total` field; if orders-service renames it to `amount`, phones that were not updated show an empty total. I add without removing, and a real breaking change goes through a new version announced in advance.

- I add without removing; for a breaking change, I do an expand / contract announced by the `Deprecation` and `Sunset` headers, and I bump the major version.
- I assume every visible behavior is used: I keep error codes stable.

**The answer to avoid**: "I warn clients by e-mail and change the field." Old versions of the app keep calling the API for months, and they break on the day of the change.

**My 30-second answer**:

> "My first rule: I add without removing. For example, to rename `total` to `amount`, I add `amount` and keep `total` for now. For a real breaking change, I do an expand / contract: I add the new field, announce the removal of the old one with the `Deprecation` and `Sunset` headers, which give the end date, watch who still uses it, then remove it and bump the major version. I assume every visible behavior is used by someone, so I also keep error codes stable. For an internal API with a single client deployed together with it, I can move faster."

**Read next**: [Versioning](../../knowledge/api-rest-async.md#versioning), [Hyrum's law](../../knowledge/lois-et-principes.md#hyrums-law), [Robustness principle](../../knowledge/lois-et-principes.md#robustness-principle-postels-law).

### "How do you model a table, and how do you choose your indexes?"

**In plain words.** The shop's `orders` table is mostly queried for 'customer 7's orders, newest first'; an index on `(customer_id, created_at)` serves exactly that query. I put the rules in the database, and I index from real queries, not at random.

- I model the business, I <span class="term" data-term="db-normalization">normalize</span> by default, and I put the rules in the database: primary key, `NOT NULL`, uniqueness, <span class="term" data-term="foreign-key">foreign keys</span>. The code may have a bug, the constraint always holds.
- I index from the real queries (columns of the `WHERE`, of the joins, of the `ORDER BY`), equality first then range or sort in a composite index (Markus Winand, "SQL Performance Explained", 2012).
- I check with the <span class="term" data-term="execution-plan">execution plan</span>, and I do not index everything: each index slows writes down.

**The answer to avoid**: "I put an index on every column, so it is fast." Every insert gets slower, and most of those indexes serve no query.

**My 30-second answer**:

> "I model the business and normalize by default, meaning each piece of information is stored in one place. I put the rules in the database, primary key, `NOT NULL`, uniqueness, foreign keys, because the code may have a bug but the constraint always holds. For indexes, I start from the real queries: for example, 'customer 7's orders, newest first' calls for a composite index on `customer_id` then `created_at`, equality first, then the sort. I check with the execution plan, which the database shows with `EXPLAIN`, that the index is really used. And I do not index everything, because each index slows writes down."

**Read next**: [When an index helps](../../knowledge/sql.md#when-an-index-helps), [EXPLAIN](../../knowledge/sql.md#explain), [Indexes and constraints without blocking](../../knowledge/sql.md#indexes-and-constraints-without-blocking), [Modeling a table](../../knowledge/sql.md#modeling-a-table), [Normal forms, in plain words](../../knowledge/sql.md#normal-forms-in-plain-words), [Constraints: the database keeps the rules](../../knowledge/sql.md#constraints-the-database-keeps-the-rules), [When to denormalize](../../knowledge/sql.md#when-to-denormalize), [Composite index: column order and covering index](../../knowledge/sql.md#composite-index-column-order-and-covering-index).

### "What is the difference between INNER JOIN and LEFT JOIN? How do you find the customers who never ordered?"

**In plain words.** The shop has three customers, including ada who never ordered: an `INNER JOIN` with the orders does not show her, a `LEFT JOIN` keeps her with empty order columns. To find those who never ordered, I keep exactly the rows where the order is empty.

- I give the number of rows returned on a small example: `INNER JOIN` keeps what exists on both sides, `LEFT JOIN` keeps the whole left table.
- For what is missing: `LEFT JOIN ... WHERE o.id IS NULL`.
- For the last three orders of each customer, a window function `ROW_NUMBER() OVER (PARTITION BY ...)`.

**The answer to avoid**: "I use `NOT IN (SELECT customer_id FROM orders)`." If a single order has a null `customer_id`, the query returns nothing, and I wrongly conclude every customer has ordered.

**My 30-second answer**:

> "I answer on a small example: three customers, one of whom never ordered. `INNER JOIN` between customers and orders keeps only what exists on both sides, so that customer disappears. `LEFT JOIN` keeps the whole left table, the customers, and puts empty values when there is no order. To find the customers who never ordered, I write `LEFT JOIN orders o ON o.customer_id = c.id WHERE o.id IS NULL`. And if asked for the last three orders of each customer, I use a window function, `ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC)`."

**Read next**: [Joining tables](../../knowledge/sql.md#joining-tables), [Finding what is missing](../../knowledge/sql.md#finding-what-is-missing-left-join-is-null), [Window functions](../../knowledge/sql.md#window-functions).

### "What is the N+1 problem, and how do you avoid it?"

**In plain words.** The 'my orders' page lists 50 orders and, for each one, the ORM loads the customer with a separate query: 51 queries instead of 2. Locally, with ten rows, nobody notices; in production, the page crawls.

- The <span class="term" data-term="n-plus-one">N+1 problem</span> mostly comes with an ORM: a loop over orders that reads `order.customer` runs one query per row, invisible locally with ten rows.
- I detect it by counting the queries per page, in the SQL logs or the APM.
- I fix it with <span class="term" data-term="eager-loading">eager loading</span> (a join, or a second `IN (...)` query), and I add a test that checks the number of queries stays fixed.

**The answer to avoid**: "I put a cache in front of the page." The cache hides the symptom, the 51 queries come back at every expiry, and the problem grows with the data.

**My 30-second answer**:

> "The N+1 problem is one query to load a list, then one more query for each item. For example, a loop over 50 orders that reads `order.customer` through an ORM runs 51 queries, and nobody sees it locally with ten rows. I detect it by counting queries per page, in the SQL logs or in the performance monitoring tool. I fix it with eager loading: either a join, or a second `WHERE id IN (...)` query that loads all the customers at once, which makes two queries in total. And I add a test that checks the number of queries stays fixed, whatever the size of the list."

**Read next**: [The N+1 problem](../../knowledge/sql.md#the-n1-problem), [Lazy or eager loading](../../knowledge/sql.md#lazy-or-eager-loading), and [exercise 4](exercices.md#exercise-4-fix-an-n1-query).

### "When do you use a transaction, and which isolation level do you choose?"

**In plain words.** Placing an order in the shop means creating the order and decrementing the stock: if the second write fails, the first must not remain. A transaction groups these writes into all or nothing, and I keep it short.

- I open a <span class="term" data-term="db-transaction">transaction</span> as soon as several writes form a single business operation, and I keep it short: never an HTTP call in the middle.
- I know the default <span class="term" data-term="isolation-level">isolation level</span>: `READ COMMITTED` for PostgreSQL, `REPEATABLE READ` for MySQL InnoDB.
- For a read followed by a write that depends on it, I protect: `SELECT ... FOR UPDATE`, a conditional update, or `SERIALIZABLE` with a retry against <span class="term" data-term="write-skew">write skew</span> (Kleppmann, "Designing Data-Intensive Applications", 2017).

**The answer to avoid**: "I open a transaction and call the payment API in the middle." If the provider takes 30 seconds to answer, the locks stay held and the other orders wait or fail.

**My 30-second answer**:

> "I open a transaction as soon as several writes form a single business operation, like creating the order and decrementing the stock: everything goes through or nothing does. I keep it short, never an HTTP call in the middle, otherwise the locks stay held during the wait. I know the default isolation level, meaning what a transaction sees of the others: `READ COMMITTED` for PostgreSQL, `REPEATABLE READ` for MySQL InnoDB. For a read followed by a write that depends on it, like 'I read the stock, then decrement it', I protect it with `SELECT ... FOR UPDATE`, a conditional update, or `SERIALIZABLE` with a retry on failure. I do not put everything in `SERIALIZABLE` by default, because failures and retries have a cost."

**Read next**: [What a transaction guarantees (ACID)](../../knowledge/sql.md#what-a-transaction-guarantees-acid), [Isolation levels](../../knowledge/sql.md#isolation-levels), [Pessimistic lock](../../knowledge/sql.md#pessimistic-lock-for-update).

### "How do you rename a column in production without downtime?"

**In plain words.** team-core wants to rename `orders.amount` to `orders.total_amount` while the old version of the application still runs during the deployment. A direct rename breaks those instances: I go through a period where both columns exist.

- I run expand / contract: add the new column, write to both, copy in batches, read the new one, then remove the old one in a separate release.
- Each step keeps rollback possible, and I set a `lock_timeout` so as not to block the table.

**The answer to avoid**: "I put an `ALTER TABLE ... RENAME COLUMN` in the migration." During the deployment, the old instances read a column that no longer exists and return errors to customers.

**My 30-second answer**:

> "I do not rename in one go, because during a deployment the old and the new versions of the application run at the same time. I run expand / contract: I add the new column, the application writes to both, I copy the old data in batches, then the application reads the new column. Finally, in a separate release, I remove the old one. Each step keeps rollback possible. And I set a `lock_timeout`, a maximum time to wait for a lock, so the migration gives up rather than blocking the whole table."

**Read next**: [Expand / contract](../../knowledge/sql.md#expand-contract), [Backfill in batches](../../knowledge/sql.md#batched-backfill), [Locks: lock_timeout](../../knowledge/sql.md#locks-lock_timeout).

## Concurrency, performance and caching

### "How do you avoid a race condition on shared data? Two people book the last seat at the same time."

**In plain words.** One seat is left for the concert: ada and grace click at the same time, both requests read 'stock = 1', both decrement, and the venue sells two tickets for one seat. That is a race condition: read, decide, write with no protection; the database must do all three in one step.

- I look for the read, decide, write pattern (`if stock > 0: stock -= 1`): the classic <span class="term" data-term="race-condition">race condition</span>.
- My first option is an <span class="term" data-term="atomic-operation">atomic operation</span> in the database: `UPDATE ... SET stock = stock - 1 WHERE stock > 0`.
- Otherwise, I choose an <span class="term" data-term="optimistic-locking">optimistic lock</span> (`version` column) when conflicts are rare, a pessimistic lock when they are frequent (Kung and Robinson, 1981).
- For "only once", a <span class="term" data-term="unique-constraint">unique constraint</span>, true even with ten servers; an in-memory lock only protects its own process. I prove it with a test that fires parallel calls.

**The answer to avoid**: "I put a lock in the code, with a `Lock`." That lock only protects its own process: with three servers, the double sale goes on.

**My 30-second answer**:

> "I look for the read, decide, write pattern, like `if stock > 0: stock -= 1`: between the read and the write, another request can slip in. My first option is an atomic operation in the database: `UPDATE seats SET stock = stock - 1 WHERE id = 1 AND stock > 0`, and if no row is updated, the seat is already taken. Otherwise, I use an optimistic lock, a `version` column checked on write, when conflicts are rare, or a pessimistic lock with `SELECT ... FOR UPDATE` when they are frequent. For a 'only once' rule, a unique constraint holds even with ten servers, while an in-memory lock only protects its own process. And I prove it with a test that fires parallel calls."

**Read next**: [Race condition and lost update](../../knowledge/sql.md#race-condition-and-lost-update), [Optimistic lock](../../knowledge/sql.md#optimistic-lock-version-column), [Pessimistic lock](../../knowledge/sql.md#pessimistic-lock-for-update), [Constraints: the database keeps the rules](../../knowledge/sql.md#constraints-the-database-keeps-the-rules), [Exclusion constraint: no overlapping slots](../../knowledge/sql.md#exclusion-constraint-no-overlapping-slots), and [exercise 7](exercices.md#exercise-7-debug-a-double-payment).

### "How do you find the cause of slowness in your code? An export went from 10 seconds to 4 minutes."

**In plain words.** The shop's order export goes from 10 seconds to 4 minutes after a release; a trace shows that almost all the time goes into a single SQL query. I measure where the time goes before touching the code.

- I define slowness with a number: which endpoint, which <span class="term" data-term="p95">p95</span>, since when.
- I look at a trace to see where the time goes between code, database and external calls: most often, an SQL query or a network call.
- If it is the code, I run a <span class="term" data-term="profiler">profiler</span> and read the <span class="term" data-term="flame-graph">flame graph</span> (Brendan Gregg, 2011).
- I fix one cause at a time, measure again, and stop as soon as the target is met (Knuth, 1974: optimize the critical 3%, once measured).

**The answer to avoid**: "I add a cache and some parallelism." I make the code more complex without knowing the cause, and the real problem, for example a dropped index, stays.

**My 30-second answer**:

> "I start by defining the slowness with a number: which endpoint, which response time, since when, for example since Tuesday's release. Then I look at a trace, which shows where the time goes between my code, the database and external calls; most often, it is an SQL query or a network call. If it really is my code, I run a profiler and read the flame graph, a chart where the widest functions are the ones taking the most time. I fix one cause at a time and measure again after each fix. I stop as soon as the target is met, without optimizing what I have not measured."

**Read next**: [Finding the cause of slowness](../../knowledge/observabilite.md#finding-the-cause-of-a-slowdown-profiler-and-flame-graph), [p95 latency](../../knowledge/observabilite.md#p95-latency), [Making a query fast: the loop](../../knowledge/sql.md#making-a-query-fast-the-loop).

### "When do you add a cache, and how do you invalidate it?"

**In plain words.** The shop's product page reads the price from the database on every visit; with a 60-second cache, the database breathes, but a price change can take a minute to show (example duration). A cache trades freshness for speed, and that trade is decided with the business.

- I measure first: the <span class="term" data-term="cache-data">cache</span> treats a symptom, the cause is sometimes a missing index.
- I mostly use <span class="term" data-term="cache-aside">cache-aside</span>: I read the cache, otherwise the source, then fill the cache.
- I agree with the business on the acceptable freshness, I always set a <span class="term" data-term="ttl">TTL</span>, and I delete the entry on write when I own the write.
- The key holds everything that changes the answer (language, currency, user for personal data); against a stampede on a popular key, request coalescing and jitter.

**The answer to avoid**: "I put Redis in front of the database, done." With no expiry and no invalidation, a customer sees an old price and pays an amount different from the one shown elsewhere.

**My 30-second answer**:

> "I measure first, because a cache treats a symptom and the cause is sometimes a missing index. Most often, I use cache-aside: I read the cache, otherwise the database, then fill the cache. I agree with the business on the acceptable freshness, for example a price at most 60 seconds old (example number), I always set a TTL, meaning a lifetime for the entry, and I delete the entry when I write the data myself. The key holds everything that changes the answer, like language, currency, or the user for personal data, otherwise one customer may see another's cart. Against a stampede on a popular key that expires, I coalesce simultaneous requests and add a little randomness to expiry times."

**Read next**: [Where to put a cache](../../knowledge/architecture.md#where-to-put-a-cache), [Reading and writing with a cache](../../knowledge/architecture.md#reading-and-writing-with-a-cache), [Invalidation and cache stampede](../../knowledge/architecture.md#invalidation-and-cache-stampede), [Cache: Redis](../../knowledge/outils.md#cache-redis), and [exercise 6](exercices.md#exercise-6-code-an-lru-cache).

### "Why the p95 rather than the average? What is the difference between logs, metrics and traces?"

**In plain words.** Out of 100 requests, 95 take 50 ms and 5 take 3 s: the average says about 200 ms, which nobody experienced, while the p95 shows the slowness of the unlucky customers (example). The p95 is the time under which 95% of requests complete.

- The average looks like no request at all: 95 requests at 50 ms and 5 at 3 s give an average of 200 ms (example).
- The metric shows there is a problem, the trace where it is, the log why.

**The answer to avoid**: "The average is good, so users are happy." The average hides the 5% of customers who wait 3 seconds, and they are the ones who abandon their cart or call support.

**My 30-second answer**:

> "The p95 is the time under which 95% of requests complete. I prefer it to the average, because the average looks like no real request: for example, 95 requests at 50 ms and 5 at 3 seconds give an average of about 200 ms, which nobody experienced. As for the signals, the metric, a number tracked over time, tells me there is a problem, for example the error rate going up. The trace, the path of one request through the services, tells me where it is. And the log, a line written by the code, tells me why."

**Read next**: [p95 latency](../../knowledge/observabilite.md#p95-latency), [The three signals](../../knowledge/observabilite.md#the-three-signals).

## Security, debugging and production

### "Which security habits do you apply in your code every day?"

**In plain words.** In the shop's search, ada pastes the visitor's text into the SQL query; a visitor types `' OR 1=1` and sees all the hidden products. My habits: never user text pasted into SQL or HTML, never a secret in the repository.

- Every SQL query is parameterized, never concatenated, against <span class="term" data-term="sql-injection">SQL injection</span>.
- Every displayed value goes through the template engine's escaping, against <span class="term" data-term="xss">XSS</span>.
- <span class="term" data-term="secret-credential">Secrets</span> come from the environment or a manager, never from the repository nor the logs; passwords are hashed with Argon2id or bcrypt.
- I let the CI do its part: dependency scanning and <span class="term" data-term="sast">SAST</span> (OWASP Top 10, 2021 edition, new edition to check).

**The answer to avoid**: "Security is the security team's job." The interviewer hears that my MRs may introduce an SQL injection nobody will see before the attack.

**My 30-second answer**:

> "I have a few habits on every line. Every SQL query is parameterized, never built by pasting text, otherwise a visitor can type `' OR 1=1` and read what they should not see: that is SQL injection. Every displayed value goes through the template engine's escaping, so a comment containing a script does not run in other visitors' browsers: that is XSS. Secrets come from the environment or a secrets manager, never from the repository or the logs, and passwords are hashed with Argon2id or bcrypt. Finally, I let the CI do its part, with vulnerable dependency scanning and static code analysis."

**Read next**: [Injection](../../knowledge/securite.md#injection), [XSS, CSRF, CORS](../../knowledge/securite.md#xss-csrf-cors-browser-side-vulnerabilities), [Secrets](../../knowledge/securite.md#secrets), [Storing a password](../../knowledge/securite.md#storing-a-password), [Security: SQL injection](../../knowledge/sql.md#security-sql-injection).

### "How do you check access rights in your code? What is BOLA?"

**In plain words.** grace is logged in and opens `GET /invoices/1234`, her invoice; she types 1235 and sees another customer's invoice. That is BOLA: the API checks who is calling, but not whether this precise object belongs to them.

- <span class="term" data-term="authentication">Authentication</span> says who calls, <span class="term" data-term="authorization">authorization</span> whether they may touch this precise object.
- <span class="term" data-term="bola">BOLA</span>, first risk of the OWASP API Security Top 10 (2023 edition): `GET /invoices/1234` returns the invoice to anyone who changes the number.
- I check ownership on every request on the server side, ideally in the SQL query, in a shared layer a new endpoint cannot forget, deny by default.
- I test denied access, not only allowed access.

**The answer to avoid**: "The user is authenticated, so they have access." Being logged in says nothing about who owns the invoice, and any customer can read everyone else's by changing a number.

**My 30-second answer**:

> "Authentication says who is calling, authorization says whether they may touch this precise object. BOLA is the first risk of the OWASP API Security Top 10, 2023 edition: for example, `GET /invoices/1234` returns the invoice to anyone who changes the number in the address. I check ownership on every request on the server side, ideally in the SQL query itself, with a condition like `WHERE id = 1234 AND customer_id = <the caller>`. I put that check in a shared layer a new endpoint cannot forget, and I deny by default. And I test denied access, not only allowed access."

**Read next**: [The most common API flaws](../../knowledge/securite.md#the-most-common-api-vulnerabilities), [Where to enforce the checks](../../knowledge/securite.md#where-to-enforce-checks), [Modeling rights](../../knowledge/securite.md#modeling-permissions-rbac-abac-rebac).

### "What is inside a JWT, and what must the API check?"

**In plain words.** The shop's mobile app sends a JWT signed by the authentication server; orders-service must check the signature, the issuer, the audience and the expiry date before trusting what it contains. Anyone can read a JWT; it is the verified signature that makes it trustworthy.

- I quote `iss`, `aud`, `exp`, `scope` and the signature: the API checks each one before trusting the token.
- A bearer token works for whoever holds it: I keep it short-lived and never write one to the logs.

**The answer to avoid**: "I decode the JWT and read the user ID." Decoding is not verifying: anyone can forge a token with another customer's ID.

**My 30-second answer**:

> "A JWT is a token in three parts: a header, pieces of information called claims, and a signature. The API first checks the signature with the issuer's key, otherwise anyone can forge a token. Then it checks the claims: `iss`, who issued the token, `aud`, which service it is meant for, `exp`, its expiry date, and `scope`, what it allows. It is a bearer token: it works for whoever holds it, like a concert ticket. So I keep it short-lived and I never write it to the logs."

**Read next**: [JWT](../../knowledge/securite.md#jwt-what-a-token-looks-like), [Bearer token](../../knowledge/securite.md#bearer-token-whoever-holds-it-can-use-it).

### "How do you debug a bug you do not understand, or cannot reproduce?"

**In plain words.** A customer reports a wrong total once in a hundred orders; ada cannot reproduce it until she notices it only happens with two promo codes and a discounted item. I reproduce first, then cut the problem in half again and again until I reach the cause.

- I reproduce first, ideally with a failing test.
- I read the error and the stack trace in full, then state a hypothesis and the experiment that could refute it, one variable at a time.
- If I cannot find it, I cut in half: the minimal data that triggers it, the guilty commit with <span class="term" data-term="git-bisect">git bisect</span>.
- I fix the cause, keep the test, and write down what I learned (David J. Agans, "Debugging: The 9 Indispensable Rules", 2002).

**The answer to avoid**: "I add `print`s everywhere and rerun." I change several things at once without a hypothesis, and I can spend the day learning nothing.

**My 30-second answer**:

> "I start by reproducing, ideally with a failing test. I read the error and the stack trace in full, then state a hypothesis and the experiment that could disprove it, changing one thing at a time. If I cannot find it, I cut in half: I shrink the data down to the minimal case that triggers the bug, for example two promo codes and a discounted item. If the bug appeared recently, `git bisect` has me test a commit in the middle of the history, then in the middle of the remaining half, until the guilty commit. I fix the cause, keep the test, and write down what I learned."

**Read next**: [Finding the cause: debugging methodically](../../knowledge/incidents.md#finding-the-cause-debugging-methodically), [I look for who wrote a line, or when a bug appeared](../../knowledge/git.md#i-am-looking-for-who-wrote-a-line-or-when-a-bug-appeared), and [exercise 2](exercices.md#exercise-2-fix-a-bug-from-a-failing-test).

### "Your production release breaks something: what do you do? Tell me about an incident you handled."

**In plain words.** After the 2 pm release, the shop's payment error rate goes from 0.1% to 8% (example numbers). The first thing is to restore the service, with a rollback or by turning off the feature flag, not to write a fix in a hurry.

- I warn the team right away and say what I am doing.
- I mitigate first: <span class="term" data-term="rollback">rollback</span> or turning off the <span class="term" data-term="feature-flag">feature flag</span>, not a fix written in a hurry.
- I check with the metrics that the error rate is back to normal, then look for the cause in the logs and traces.
- I fix with a test that reproduces it, and I write a short, <span class="term" data-term="blameless">blameless</span> <span class="term" data-term="postmortem">postmortem</span> ("Site Reliability Engineering", Google, 2016).

**The answer to avoid**: "I look for the cause and push a fix as fast as possible." While I search, customers cannot pay, and a fix written under pressure can break something else.

**My 30-second answer**:

> "Fictional example, to replace with my own story: one Tuesday, right after my release, the payment error rate went from 0.1% to 8% (example numbers). I was the author of the change, so I warned the team right away and said what I was doing. I turned off the feature flag of the new feature, and checked on the metrics that the error rate went back to normal within minutes. Then, in the logs and traces, I found an unhandled currency, which I fixed with a test that reproduces the case. I wrote a short, blameless postmortem, and the team added that case to the payment journey tests."

**Read next**: [The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Progressive delivery](../../knowledge/livraison.md#progressive-deployment), [From alert to cause](../../knowledge/observabilite.md#from-the-alert-to-the-cause), [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method).

## Organizing work, product and AI

### "How do you estimate and split a feature? Why do our projects always overrun?"

**In plain words.** The PO asks for 'an order export'; depending on whether it means a daily CSV or a real-time dashboard, it is two days or two months. I first ask the questions that change the size, then split into slices that can ship on their own.

- I do not estimate a vague request: I first ask the questions that change the size.
- I split into <span class="term" data-term="vertical-slice">vertical slices</span>, each deliverable and testable on its own (INVEST criteria, Bill Wake, 2003).
- I give a range per slice and name the unknowns; an unknown that is too big justifies a time-boxed spike.
- I start from the real durations of past projects rather than the sum of the tasks, and I warn as soon as an assumption falls.

**The answer to avoid**: "I give a date right away to reassure everyone." The date is wrong as soon as a forgotten question comes back, and the team looks unreliable.

**My 30-second answer**:

> "I do not estimate a vague request: I first ask the questions that change the size. For example, for 'an order export', I ask which format, how often and what volume. Then I split into vertical slices, each one deliverable and testable on its own, like a first CSV of today's orders, then filters, then automatic sending. I give a range per slice and name the unknowns; an unknown that is too big justifies a spike, a time-boxed exploration. Projects often overrun because people add up tasks instead of looking at how long past projects really took, so I start from that history, and I warn as soon as an assumption falls."

**Read next**: [Estimating and splitting a feature](../../knowledge/culture-entreprise.md#estimating-and-slicing-a-feature), [Planning fallacy](../../knowledge/lois-et-principes.md#planning-fallacy), [Hofstadter's law](../../knowledge/lois-et-principes.md#hofstadters-law), and [exercise 10](exercices.md#exercise-10-estimate-and-split-a-feature).

### "What do you think of story points? How do you answer "when will it be done?""

**In plain words.** team-core's manager asks 'when will it be done?'; instead of a single date, ada answers '85% chance within 12 weeks', based on the number of items finished each week (example numbers). Points help the team discuss; a date is forecast from real throughput.

- <span class="term" data-term="story-points">Points</span> serve the team: the planning poker vote brings forgotten risks to light when two votes diverge.
- <span class="term" data-term="velocity">Velocity</span> helps decide how much to take into the next sprint; as soon as it becomes a target, estimates inflate (Goodhart's law).
- For a date, I split into small items of comparable size, then give a probabilistic forecast drawn from the real throughput of past weeks: "85% chance within 12 weeks", rather than a single date.
- I redo the forecast when the scope or the team changes.

**The answer to avoid**: "We have a velocity of 40 points, so we will finish in sprint 6." Velocity becomes a promise, the team inflates its estimates to keep it, and the date is still wrong.

**My 30-second answer**:

> "To me, points mostly serve the team: when two people vote very differently in planning poker, the discussion brings a forgotten risk to light. Velocity, the number of points finished per sprint, helps decide how much to take into the next sprint; as soon as it becomes a target, estimates inflate. To answer 'when will it be done?', I split into small items of comparable size, then look at how many the team finishes each week. From that I draw a probabilistic forecast, for example '85% chance within 12 weeks' (example numbers), rather than a single date. And I redo the forecast when the scope or the team changes."

**Read next**: [Story points, planning poker and velocity](../../knowledge/agilite.md#story-points-planning-poker-and-velocity), [NoEstimates](../../knowledge/agilite.md#noestimates-counting-instead-of-estimating), [Forecasting with a Monte Carlo simulation](../../knowledge/agilite.md#forecasting-with-a-monte-carlo-simulation), [Goodhart's law](../../knowledge/lois-et-principes.md#goodharts-law)

### "Scrum, Kanban: what have you practiced, and what worked or not?"

**In plain words.** In team-core, the retro ends every time with 'communicate better', and nothing changes; it becomes useful the day it ends with an action that has a name and a date. I talk about the real elements of Scrum and Kanban, what really helped and what turned into ritual.

- I describe the framework with its real elements: accountabilities, events and artifacts for Scrum; board, WIP limits and flow measures for Kanban.
- I say what really helped (a sprint goal written in one sentence, a retro that ends with a dated action) and what turned into ritual.
- I name one specific anti-pattern with a fact, such as increments never released to production, and what I proposed.
- I recall that Scrum and Kanban organize the work, while XP practices (tests, continuous integration, pairing) keep the code easy to change.

**The answer to avoid**: "We did Scrum, with dailies and sprints, it worked well." The interviewer learns nothing about my judgment, and sees I cannot tell a practice from a ritual.

**My 30-second answer**:

> "For Scrum, I describe the real elements: the accountabilities, the events like the sprint and the retro, and the artifacts like the backlog. For Kanban: a board, a limit on the number of tasks in progress, and flow measures like the time a task takes to cross the board. What really helped, for example: a sprint goal written in one sentence, and a retro that ends with an action with a name and a date. One anti-pattern I name with a fact: increments finished every sprint but never released to production, and my proposal to release at the end of each sprint. Finally, Scrum and Kanban organize the work, while XP practices, tests, continuous integration, pairing, keep the code easy to change."

**Read next**: [Scrum](../../knowledge/agilite.md#scrum), [Kanban in depth](../../knowledge/agilite.md#kanban-in-depth), [Extreme Programming](../../knowledge/agilite.md#extreme-programming), [When agile goes wrong](../../knowledge/agilite.md#when-agile-goes-wrong)

### "How do you work with the Product Owner when a request seems badly framed?"

**In plain words.** The PO asks ada for an 'export to Excel' button; digging in, the real need is for accounting to check the month's refunds, and a report sent every Monday is enough. I look for the problem behind the requested solution, then propose options and let the PO decide.

- The <span class="term" data-term="product-owner">PO</span> knows the need better than me, I know the cost of the solutions better.
- I ask for the problem behind the solution: which user, which situation, what bothers them today.
- I make the discussion concrete with examples (Example Mapping, Matt Wynne, 2015), I propose costed options and let the PO decide.
- I write the agreed rules as <span class="term" data-term="acceptance-criteria">acceptance criteria</span>.

**The answer to avoid**: "I do what the PO asks, they decide." I ship a button nobody uses, when a five-minute question would have found the real need.

**My 30-second answer**:

> "The PO knows the need better than I do, and I know the cost of the solutions better, so we need both. When a request seems badly framed, I ask for the problem behind the solution: which user, which situation, what bothers them today. For example, behind 'an Excel export button', I find out that accounting wants to check the month's refunds. I make the discussion concrete with examples, propose two or three options with their cost, and let the PO decide. Then I write the agreed rules as acceptance criteria, which become the basis of the tests."

**Read next**: [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done), [Gherkin with a "Goal"](../../knowledge/conception-tests.md#gherkin-with-a-goal), [Estimating and splitting a feature](../../knowledge/culture-entreprise.md#estimating-and-slicing-a-feature).

### "How do you use an AI coding assistant responsibly?"

**In plain words.** The coding assistant offers ada a VAT calculation function that looks perfect, but it calls a library method that does not exist. The tool writes fast; I stay responsible for what I merge.

- I remain the author of the merged code: I read every proposed line like an MR, and I do not keep what I cannot explain.
- I check with tests, ideally written or reviewed by me before the generated code, because a <span class="term" data-term="hallucination">hallucination</span> passes a quick read easily.
- I give the agent a precise task and the test or lint command so it loops until green.
- No secret nor customer data in a tool the team has not approved (OWASP Top 10 for LLM Applications, 2025 edition, to check).

**The answer to avoid**: "The AI writes the code, I check that it compiles." A hallucination, plausible but wrong code, reaches production, and I cannot explain it in review.

**My 30-second answer**:

> "I remain the author of the code I merge: I read every proposed line like a colleague's MR, and I do not keep what I cannot explain. I check with tests, ideally written or reviewed by me before the generated code, because a hallucination, plausible but wrong code, easily passes a quick read. For example, I give the agent a precise task, 'reject expired promo codes', with the test and lint command, so it keeps fixing until everything is green. I put no secret and no customer data into a tool the team has not approved. And for critical code, like a payment calculation, I review even more slowly."

**Read next**: [Hallucination](../../knowledge/ia-agents.md#hallucination), [Writing a good task prompt](../../knowledge/ia-agents.md#writing-a-good-task-prompt), [Closing the loop](../../knowledge/ia-agents.md#closing-the-loop-giving-a-way-to-verify), [AI coding assistants](../../knowledge/devx.md#ai-coding-assistants).

### "How do you keep up to date technically? Which sources do you follow?"

**In plain words.** ada keeps thirty minutes on Friday morning to read three sources, writes one line per topic kept, and tries a single new thing a month on a real case. Useful tech watch is short, regular, and ends with a concrete trial.

- A short fixed slot, three sources I actually read, one line of notes per topic kept.
- I try one thing a month on a real case and share it with the team.

**The answer to avoid**: "I follow lots of newsletters and accounts on social media." The interviewer hears passive reading, with nothing that changes the way I work.

**My 30-second answer**:

> "I keep a short fixed slot, for example thirty minutes on Friday morning (example duration). I follow three sources I actually read, like my language's release notes and a well-known engineering blog, rather than twenty I skim. For each topic kept, I write one line: what it is, and whether it can help my team. Once a month, I try one thing on a real case, like a new testing tool on a small module. And I share the result with the team, even when the conclusion is 'not worth it'."

**Read next**: [Why, when and how](../../knowledge/veille.md#why-when-and-how), [Developer](../../knowledge/veille.md#developer).

## System design and behavioral questions

### "How would you design a URL shortener? How do you approach a system design exercise?"

**In plain words.** acme.example wants to turn a long address like `https://acme.example/promo/summer-shoes` into `acme.example/x7Kp2aQ`, and every click must redirect fast. In system design, I clarify the needs, do a quick volume estimate, propose the simplest design, and end with its limits.

- I clarify: links created per day, clicks, expiry, statistics.
- I do a <span class="term" data-term="back-of-envelope">back-of-the-envelope calculation</span>: 1 million links a day and 100 clicks per link make a service read a hundred times more than it is written (example).
- Simple design: `POST /links`, `GET /{code}` that returns a <span class="term" data-term="http-redirect">redirect</span>; a unique identifier encoded in <span class="term" data-term="base62">base62</span> (7 characters, about 3,500 billion codes); a cache in front of the database.
- I end with the limits: abuse, code enumeration, <span class="term" data-term="rate-limit">rate limiting</span> on creation (Alex Xu, "System Design Interview", 2020).

**The answer to avoid**: "I go with Kafka, Cassandra and microservices." I propose a heavy architecture without asking about volume, and the interviewer sees I cannot size a system.

**My 30-second answer**:

> "I start by clarifying: how many links created per day, how many clicks, do links expire, are statistics needed. Then I do a back-of-the-envelope calculation: with 1 million links a day and 100 clicks per link (example numbers), the service is read a hundred times more than it is written. Simple design: `POST /links` creates the link, `GET /{code}` returns a redirect to the long address, and a cache in front of the database serves the popular links. The code comes from a unique identifier encoded in base62, lowercase letters, uppercase letters and digits: 7 characters give about 3,500 billion codes. I end with the limits: abuse, someone trying codes one by one, and rate limiting on creation."

**Read next**: [Estimating capacity](../../knowledge/architecture.md#estimating-capacity), [Average and peak QPS](../../knowledge/architecture.md#average-and-peak-qps), [Response codes](../../knowledge/api-rest-async.md#response-codes), [Where to put a cache](../../knowledge/architecture.md#where-to-put-a-cache), [Example: a URL shortener](../../knowledge/architecture.md#example-a-url-shortener).

### "Design a rate limiter for an API open to partners."

**In plain words.** The partner `shop-partner` sends 5,000 requests per second to acme.example's API and slows down all the others; the goal is to cap it at 100 per second (example numbers). Since the API runs on several instances, the counter must be shared, here in Redis.

Context given by the interviewer: each partner has an API key, the API runs on several instances behind a load balancer, and a Redis is already available.

- I compare fixed window, sliding window and token bucket.
- With several instances, I share the counter in Redis (atomic `INCR` and expiry).
- I return `429` with `Retry-After`, and I first check whether the API gateway already does it.

**The answer to avoid**: "I count requests in each server's memory." With five instances behind the load balancer, each partner gets five times its limit, and the limit protects nothing.

**My 30-second answer**:

> "I compare three algorithms: the fixed window, simple but able to let through twice the limit where two windows meet; the sliding window, fairer; and the token bucket, which accepts small bursts. Since the API runs on several instances, I share the counter in the existing Redis, with one key per partner and per window, incremented by `INCR`, which is atomic, and an expiry. When the limit is reached, I return `429` with the `Retry-After` header, which tells the partner when to try again. But before coding, I check whether the API gateway already offers this limiting. If it does, I configure it rather than rewrite it."

**Read next**: [Rate limiting](../../knowledge/architecture.md#rate-limiting), [API gateway](../../knowledge/outils.md#api-gateway-krakend-nginx), [Multi-tenant isolation and the noisy neighbor](../../knowledge/architecture.md#multi-tenant-isolation-and-the-noisy-neighbor), and [exercise 8](exercices.md#exercise-8-design-a-rate-limiter-for-an-api).

### "A service you depend on becomes slow: what do you do? How do you prevent a retry from charging twice?"

**In plain words.** orders-service calls the payment service, which suddenly takes 30 seconds to answer; with no maximum wait, all of orders-service's requests stay stuck waiting and the whole shop goes down. I cap the wait, retry carefully, and only retry a payment if it carries an idempotency key.

- I stack a timeout, a retry with backoff and jitter, a circuit breaker, and graceful degradation.
- A retry is only safe if the call is idempotent: an idempotency key on the called side.

**The answer to avoid**: "I retry in a loop until it works." I multiply the load on an already slow service, and each new attempt can charge the customer once more.

**My 30-second answer**:

> "I stack several protections. First a timeout, a maximum waiting time, for example 2 seconds (example number). Then a retry with backoff and jitter: I wait longer and longer between attempts, with a little randomness so all clients do not retry at the same moment. Then a circuit breaker, which stops calling the service for a while when it fails too much, and graceful degradation, like showing 'payment being verified'. A retry is only safe if the call is idempotent: for a payment, I send an idempotency key, and the payment service recognizes the second attempt and does not charge twice."

**Read next**: [Resilience](../../knowledge/architecture.md#resilience), [Retry, exponential backoff and jitter](../../knowledge/architecture.md#retry-exponential-backoff-and-jitter), [Idempotency](../../knowledge/architecture.md#idempotency), [Simulating a third party that fails or is slow](../../knowledge/qualite.md#simulating-a-third-party-that-fails-or-is-slow).

### "Tell me about a mistake you made, and what you took from it."

**In plain words.** ada ran a migration that locked the orders table for ten minutes; she mostly tells how she detected it, repaired it, and what she changed afterwards (fictional example). The interviewer is not looking for someone who never makes mistakes, but for someone who learns.

- I pick a real mistake, with a real but contained impact, not a fake flaw.
- I tell it with the <span class="term" data-term="star-method">STAR method</span>, saying "I" and not "we".
- I spend little time on the mistake, more on the detection, the fix and what I changed afterwards (a test, a checklist, a habit).

**The answer to avoid**: "My biggest flaw is that I am too much of a perfectionist." The interviewer recognizes a fake mistake and concludes I cannot talk about my failures.

**My 30-second answer**:

> "Fictional example, to replace with my own story: I released a migration that added an index on the orders table, and it blocked writes for ten minutes in the middle of the day. I saw order errors rise, stopped the migration and warned the team. My mistake was not checking the table size or the lock the command takes. I redid the migration with an index creation that does not block writes, and a `lock_timeout`. Since then, I added to our review checklist the line 'does this migration lock a large table?', and it has already stopped two risky migrations."

**Read next**: [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Learning culture](../../knowledge/culture-entreprise.md#learning-culture), [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method).

### "Tell me about a technical disagreement with a colleague, and how it was resolved."

**In plain words.** ada wants a Redis cache to speed up the product page, grace thinks an index is enough; instead of arguing for an hour, they measure the query with the index, which drops from 800 ms to 40 ms (fictional example). I settle a technical disagreement with shared criteria and a fact, not with whoever talks loudest.

- I restate my colleague's position until they agree with my restatement.
- We agree on the <span class="term" data-term="decision-criteria">decision criteria</span> before the options, then look for a fact: a prototype, a measurement, a test ("Getting to Yes", Fisher and Ury, 1981).
- If the facts do not settle it, the team or the lead decides, and I commit to the decision (disagree and commit).

**The answer to avoid**: "I explained why I was right, and he ended up accepting." The interviewer hears someone who wins debates instead of looking for the best solution.

**My 30-second answer**:

> "Fictional example, to replace with my own story: a colleague wanted to add a Redis cache in front of the product page, and I thought an index was enough. I first restated his position, the page is slow at peak hours and he wants a fast result, until he agreed with my restatement. We agreed on the criteria before the options: a response time under 200 ms, and if possible no new component to operate. I tested the index on a copy of the database, the query dropped from 800 ms to 40 ms (example numbers), so we kept the index. Had the facts not settled it, I would have let the lead decide and committed to the decision."

**Read next**: [Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Type 1 and type 2 decisions](../../knowledge/culture-entreprise.md#type-1-and-type-2-decisions), [Psychological safety](../../knowledge/culture-entreprise.md#psychological-safety), [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method).

### "How do you learn a new technology, or code you do not know?"

**In plain words.** ada joins team-core and must understand orders-service; she follows the 'place an order' journey from the HTTP entry point to the database, with a debugger. I learn unknown code by following one concrete case, not by reading every file.

- I start from a concrete goal: I follow a simple feature from the entry point to the database, with a debugger or logs.
- For a library, I write <span class="term" data-term="learning-test">learning tests</span> (quoted in "Clean Code", 2008) that will warn me if an update changes its behavior.
- I note what surprised me and add it to the project documentation, and I ask my questions early.

**The answer to avoid**: "I read all the documentation before touching the code." The documentation is often incomplete or outdated, and I spend a week shipping nothing.

**My 30-second answer**:

> "I start from a concrete goal: I follow a simple feature from the entry point to the database, for example 'place an order', with a debugger or logs. That shows me the layers, the conventions and the important places quickly. For a new library, I write learning tests: small tests that check what I understood of its behavior, and that will warn me if an update changes it. I note what surprised me and add it to the project documentation, for the next newcomer. And I ask my questions early, rather than staying stuck for a day."

**Read next**: [Onboarding](../../knowledge/devx.md#onboarding), [Documentation](../../knowledge/devx.md#documentation), [Learning an unknown codebase or library](../../knowledge/devx.md#learning-an-unknown-codebase-or-library).

### "Which technical book or article has had the most impact on you?"

**In plain words.** A candidate quotes 'Working Effectively with Legacy Code' by Michael Feathers (2004) and explains that characterization tests let them change an old module without fear. I pick a text I have really read, with one precise idea that changed the way I work.

- I pick a text I have really read, I quote the author and the year, and one precise idea that changed the way I work.

**The answer to avoid**: "Clean Code, it is the basics." With no precise idea or example, the interviewer asks about one chapter and sees I have not read it.

**My 30-second answer**:

> "I pick a text I have really read, for example 'Working Effectively with Legacy Code' by Michael Feathers, published in 2004. The idea that stuck with me: before changing code with no tests, I write characterization tests that freeze what it does today. In practice, it changed the way I approach an old module: I no longer rewrite it, I protect it first, then change it in small steps. I always quote the author and the year, and a situation where I applied the idea."

**Read next**: [Where to start](../../knowledge/textes-fondateurs.md#where-to-start).

## Tool choices

### "ORM or handwritten SQL: how do you choose? Active Record or Data Mapper?"

**In plain words.** team-core uses the ORM to create and read orders, but the monthly revenue report, full of aggregations, is written in SQL by hand. I choose the tool per query, with a clear team rule.

- The <span class="term" data-term="orm">ORM</span> for everyday CRUD; parameterized SQL for reporting, aggregations and critical queries, whose plan I read.
- I turn on SQL logs in development: an ORM nobody looks at ends up generating N+1 queries.
- Active Record: the object saves itself; Data Mapper: a session saves an object that knows nothing about the database (Martin Fowler, 2002).
- What matters is a clear team rule for when to switch to SQL.

**The answer to avoid**: "ORMs are slow, I write everything in SQL." I handwrite hundreds of simple queries, with more room for error and less readability.

**My 30-second answer**:

> "I use the ORM, the tool that turns database rows into objects, for everyday CRUD: create, read, update an order. I write parameterized SQL for reporting, aggregations and critical queries, whose execution plan I read. I turn on SQL logs in development, because an ORM nobody looks at ends up generating N+1 queries. As for the two styles: with Active Record, the object saves itself, `order.save()`; with Data Mapper, a separate object saves an order that knows nothing about the database. What matters most is a clear team rule for when to switch to SQL."

**Read next**: [ORM, query builder or handwritten SQL](../../knowledge/sql.md#orm-query-builder-or-hand-written-sql), [Active Record or Data Mapper](../../knowledge/sql.md#active-record-or-data-mapper), [Repository](../../knowledge/design-patterns.md#repository).

### "Feature flag or long-lived branch: how do you deliver a feature that takes three weeks?"

**In plain words.** ada builds a new checkout flow for three weeks; instead of a separate branch, she merges code every day hidden behind a flag that is off, then turns it on for the team, then for 5% of customers (example number). A feature flag separates the moment I deploy code from the moment I turn it on.

- I merge disabled code behind a flag every day rather than keep a <span class="term" data-term="long-lived-branch">long-lived branch</span>, which piles up conflicts and hides integration problems.
- I enable it for the team, then for part of the users, and I can turn it off in a second.
- I test both positions of the flag, and I create the removal ticket together with the flag (Pete Hodgson, "Feature Toggles", 2017).

**The answer to avoid**: "I keep a branch for three weeks and merge at the end." The final merge brings dozens of conflicts and integration bugs found at the last minute.

**My 30-second answer**:

> "I merge disabled code every day behind a feature flag, a switch that decides at runtime whether the feature is visible. A long-lived branch, on the contrary, piles up conflicts and hides integration problems until the end. For example, for a new checkout flow, I turn it on first for the team, then for a small share of customers, and I can turn it off in a second if the error rate rises. I test both positions of the flag, on and off. And I create the flag removal ticket together with the flag, otherwise the code fills up with old switches nobody dares to remove."

**Read next**: [Trunk-based development](../../knowledge/livraison.md#trunk-based-development), [Separating deploy and release](../../knowledge/architecture.md#separating-deploy-from-release), [Feature flags: Unleash](../../knowledge/outils.md#feature-flags-unleash), [OpenFeature: switching flag tools without touching the code](../../knowledge/outils.md#openfeature-switching-flag-tools-without-touching-the-code).

### "How do you choose an external library to add to the project? What is a lockfile for?"

**In plain words.** ada wants to add a library to capitalize the first letter of a word, when three lines would do; on the other hand, for reading Excel files, a healthy library is worth its cost. Every dependency brings code I do not control, and the lockfile pins what is really installed.

- I ask whether the <span class="term" data-term="dependency-software">dependency</span> is worth its cost: for three lines of code, no.
- I look at its health (releases, maintainers, speed of security fixes, OpenSSF Scorecard, launched in 2020), its license and its <span class="term" data-term="transitive-dependency">transitive dependencies</span>.
- If it is at the heart of the business, I wrap it in an adapter of my own.
- I pin the version in the <span class="term" data-term="lockfile">lockfile</span> (the manifest says what I accept, the lockfile what was chosen) and a bot like Renovate proposes the updates.

**The answer to avoid**: "I pick the library with the most stars on GitHub." Popularity says nothing about security fixes or about the dozens of dependencies it pulls in.

**My 30-second answer**:

> "I first ask whether the dependency is worth its cost: for three lines of code, no. Otherwise, I look at its health, recent releases, number of maintainers, speed of security fixes, for example with OpenSSF Scorecard, then its license and its transitive dependencies, meaning everything it installs along with it. If it is at the heart of the business, I wrap it in an adapter of my own, so I can replace it. The manifest says which versions I accept, for example any version 2, and the lockfile pins the exact version chosen, so the CI and my colleagues install the same thing. A bot like Renovate then proposes updates as MRs."

**Read next**: [Choosing a dependency](../../knowledge/securite.md#choosing-a-dependency), [Manifest and lockfile](../../knowledge/gestionnaires-paquets.md#manifest-and-lockfile), [Versions and ranges](../../knowledge/gestionnaires-paquets.md#versions-and-ranges), [Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies).

## Deal-breakers

These questions test judgment more than technique. An answer on principle, one way or the other, gets a candidate eliminated.

| Interviewer's question | Avoid | What I answer | Read next |
|---|---|---|---|
| "Would you ship without tests to meet a deadline?" | "Yes, we will test later", or "never, quality is not negotiable", without looking at the context. | I start from risk: I keep the tests that protect money and data, even if it means cutting the <span class="term" data-term="feature-scope">scope</span>; a shortcut on the rest is written, visible and followed by a ticket, and the PO knows the trade-off. | [Risk-based testing](../../knowledge/conception-tests.md#risk-based-testing), [Technical debt](../../knowledge/principes-conception.md#technical-debt) |
| "A colleague broke production: how do you talk about it?" | Naming and blaming the person in public, or saying "it would not have happened with me". | I talk about the system: if one MR could break production, several safety nets were missing. I help restore service, then take part in the postmortem; in private, I remind them everyone has done it one day. | [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Just culture](../../knowledge/culture-entreprise.md#just-culture) |
| "What do you think of the code you wrote two years ago?" | "It is very good, I would do it the same way", or "it is horrible" without saying why. | I quote one or two concrete points I would do differently (tests too tied to the implementation, an abstraction added too early), then what made me change: a review, an incident, a book. | [Learning culture](../../knowledge/culture-entreprise.md#learning-culture), [YAGNI and the rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three) |

## The 3 things a Software Engineer does all the time

1. **Write code others can read, test and change**: I name by intent, I separate pure logic from side effects, and I leave tests that document the rules.
2. **Check with facts rather than assume**: I reproduce a bug with a test before fixing it, I measure before optimizing, I read the execution plan before adding an index, and I review code generated by an assistant like a colleague's.
3. **Own my code all the way to production**: I think about errors, concurrency, security and rollback before shipping, I watch my release, and I react quickly and calmly when something breaks. For example, a backward-compatible migration keeps rollback possible, and I watch the metrics in the hour following the deployment.

## A simple structure for answering out loud

For almost every question, I follow this thread, close to the STAR method (situation, task, action, result):

1. **Clarify**: what is the need, what are the constraints (volume, deadline, risk)?
2. **Propose simple**: the simplest solution that meets the need.
3. **Check**: how I prove it works (tests, measurement, review).
4. **Limits**: edge cases, errors, concurrency, security.
5. **Ship**: how I put it in production safely (small MRs, flag, rollback).
6. **Result**: what changed, with a number.
7. **Learn**: what I would do differently, what the team keeps.

I favor examples I have lived. When I have not lived a case, I present it as hypothetical and explain my reasoning: an interviewer prefers an honest method to an invented story.

## Measuring success

My preparation works when I answer correctly and quickly, with a lived story, not when I have read every page. Before starting, I record a baseline: in a 45-minute mock interview with a colleague, how many questions of this page I handle in under two minutes with a concrete example. I run the same mock again, with other questions drawn at random, two weeks later. The guard metric is correctness: a fast but wrong answer, or an invented story, counts as a failure.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| answer outline learned for each question | share of randomly drawn questions I answer in under two minutes | at least 8 questions out of 10 | not applicable: no external contract |
| one lived story per theme | number of themes for which I have a story with a measured result | 11 themes out of 11 | not applicable: no external contract |
| timed live exercises | share of exercises finished and tested within the time limit (20 to 40 minutes) | at least 3 exercises out of 4 | not applicable: no external contract |
| rereading the Read next sections | share of the notions quoted in my answers that I can define with an example | 100% of the notions I quote, since a notion quoted without being understood shows at the next question | not applicable: no external contract |
| mock interviews with a peer | number of "learned answer, not lived" remarks per mock | at most one per mock | not applicable: no external contract |

[Take with caution: example orders of magnitude, to adapt to the target position and the time available]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Reciting the definition**: I give the five letters of SOLID without an example. | The interviewer sees a learned answer and digs until I get stuck. | I give the symptom, a lived example, then the case where the principle does not apply ([SOLID](../../knowledge/principes-conception.md#solid)). |
| **Saying "we"**: I tell what the team did. | The interviewer does not know what I did myself. | I say "I", with my action and its result ([A simple structure for answering out loud](#a-simple-structure-for-answering-out-loud)). |
| **Coding right away**: I rush into the exercise without asking anything. | I solve another problem than the one asked, or I forget an edge case. | I ask two or three questions and write an example or a test first ([exercises](exercices.md)). |
| **Optimizing before measuring**: I suggest a cache as soon as slowness comes up. | I treat a symptom, and the real cause (a missing index, an N+1) stays. | I measure, find the cause, then fix one thing at a time ([Finding the cause of slowness](../../knowledge/observabilite.md#finding-the-cause-of-a-slowdown-profiler-and-flame-graph)). |
| **Answering on principle**: "never without tests", "always microservices". | I show I cannot weigh a trade-off. | I give my criteria, then what I would choose in the case at hand ([Deal-breakers](#deal-breakers)). |
| **Inventing a story**: I present a hypothetical case as lived. | One detail question is enough to bring it down, and trust with it. | I say the case is hypothetical and explain my reasoning. |
| **Blaming someone**: I tell an incident by accusing a colleague. | The interviewer imagines how I will talk about them. | I talk about the system that allowed the mistake and what changed afterwards ([The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem)). |
