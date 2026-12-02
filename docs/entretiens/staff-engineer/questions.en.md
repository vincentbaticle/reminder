# Staff Engineer interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: senior developer aiming for a Staff role, Staff or Principal Engineer, tech lead, software architect, quality or platform engineer working with several teams.
    - **Uses**: I prepare a Staff interview and want the list of questions asked, theme by theme; the day before an interview, I reread the answer outline of a question like "what do you do if a team ignores your recommendations?"; I look for the Knowledge section to reread for a precise technical question, like the idempotency of a payment; I check that I have a lived story for each theme.

This page lists the questions asked in a Staff Engineer interview, grouped by theme, as the interviewer phrases them. For each one, I give a short first-person answer outline, then the Knowledge sections that hold the full answer.

How I use it:

1. I read the answer outline, without trying to recite it.
2. I open the section linked in **Read next** when a notion is missing.
3. I prepare a lived story for each theme: the situation, what I did myself, the result with a number. Many Staff questions are really "tell me about a time when you...", and the interviewer expects "I did", not "I would".
4. I then practice on the [live exercises](exercices.md), which ask for code, a design or a case study in front of the interviewer.

The role overlaps with the software architect one: technical decisions, <span class="term" data-term="adr">ADRs</span>, consistency between services, reliability. The [Software Architect](../software-architect/questions.md) page goes further on design trade-offs and distributed systems.

## Architecture and technical decisions

### "How do you choose between two technically viable architectures?"

**In plain words.** At acme.example, team-core hesitates between showing the bank balance from a fast cache or always reading the database. Both work, but not for the same use: the displayed balance can be a few seconds late, the balance checked before a transfer cannot. I do not choose by taste, I choose on a scenario with numbers and I write down why.

*Also asked as: "How do you document an architecture decision?", "The business wants a 'fast and reliable' system, what do you do?"*

I first clarify the need and the real constraints, then I compare the options on shared criteria (security, performance, cost, maintainability) rather than on my preferences. I turn vague adjectives into scenarios with numbers, the way <span class="term" data-term="atam">ATAM</span> does (Software Engineering Institute, 2000). If an uncertainty can change the decision, I remove it with a measurement or a <span class="term" data-term="prototype">prototype</span>. I decide fast on what is reversible and slowly on what is not (type 1 and type 2 decisions, Amazon's 2015 shareholder letter). I write an ADR (Michael Nygard, 2011) with the rejected options, the <span class="term" data-term="accepted-risk">accepted risks</span> and the condition that would reopen the choice. Example: for a bank balance, a short cache for display, but a read from the <span class="term" data-term="source-of-truth">source of truth</span> before any transfer.

**The answer to avoid**: "I pick the architecture I know best." The interviewer hears a decision made out of habit, which nobody will be able to reread or challenge in six months.

**My 30-second answer**:

> "Example: for a bank balance, two options hold up, a fast cache or a direct read of the database. I first turn vague words into numbers, for instance 'the displayed balance can be 5 seconds late, the one for a transfer not at all' (example numbers). If an uncertainty can change the choice, I run a small prototype or a measurement. Here, I keep the cache for display and I read the database again before any transfer. I write it all in an ADR, a short decision record, with the rejected options and the condition that would reopen the choice. I decide fast when a choice is easy to undo, and I take more time when it is not."

**Read next**: [Architecture: ADR](../../knowledge/architecture.md#adr), [Architecture: Quality scenarios, utility tree and ATAM](../../knowledge/architecture.md#quality-scenarios-utility-tree-and-atam), [Company culture: Type 1 and type 2 decisions](../../knowledge/culture-entreprise.md#type-1-and-type-2-decisions), [Architecture: Fitness functions](../../knowledge/architecture.md#fitness-functions), [Architecture: Where to put a cache](../../knowledge/architecture.md#where-to-put-a-cache)

### "How do you trade off an elegant solution against a fast delivery?"

**In plain words.** A shop's refund calculation is copied in three controllers, and a release is planned for Friday. Redoing it all cleanly would take two weeks. I ask what the date protects, I ship what is essential, and I write down the shortcut and its cost, unless it touches security or data.

I ask what the date protects (a customer commitment, a regulatory constraint, a preference) and what a delay would cost. I separate what is essential from the <span class="term" data-term="structural-improvement">structural improvement</span> that can wait. A shortcut is acceptable if it is tested, bounded and its future cost is written down, never at the cost of security or <span class="term" data-term="data-integrity">data integrity</span>. Example: a refund calculation copied in three controllers; I first write <span class="term" data-term="characterization-test">characterization tests</span> (Michael Feathers, "Working Effectively with Legacy Code", 2004) that compare the three, and if the amounts already differ, it is a production bug to fix before the release. Martin Fowler's technical debt quadrant (2009) helps me say whether the debt is prudent and deliberate.

**The answer to avoid**: "We ship first, we will clean up later." With no test and no written trace, "later" never comes, and a gap between the three copies may already be refunding customers the wrong amount.

**My 30-second answer**:

> "Example: a shop's refund calculation exists in three copies, and the release is on Friday. I first ask what the date protects: a customer commitment, a legal obligation, or just a preference. I write tests that compare the three copies on the same orders; if the amounts already differ, it is a production bug and I fix it before shipping. Otherwise, I ship, and I write the shortcut and its future cost in the backlog. I never accept a shortcut that touches security or the correctness of data."

**Read next**: [Designing tests: Characterization tests and golden master](../../knowledge/conception-tests.md#characterization-tests-and-golden-master), [Design principles: Technical debt](../../knowledge/principes-conception.md#technical-debt), [Design principles: YAGNI and rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three)

### "When should you create a library shared by several teams?"

**In plain words.** team-core and team-pay each have a function that formats an address, and they look alike. Sharing them forces both teams to coordinate on every change. I only share code when the business rule and its pace of change are really the same, often from the third case on.

I do not share code because it looks alike: I check that the business rules and their pace of change are really common. I often wait for the third case, the <span class="term" data-term="rule-of-three">rule of three</span> (Don Roberts, quoted in "Refactoring", 1999). If I share, I set a stable interface, <span class="term" data-term="semantic-versioning">SemVer</span> versioning (specification 2.0.0, 2013), an owner and an <span class="term" data-term="innersource">InnerSource</span> contribution model. Otherwise, a bounded duplication costs less than a shared dependency nobody dares to change.

**The answer to avoid**: "As soon as two pieces of code look alike, I create a shared library." The result is a dependency nobody dares to change, because every change breaks another team.

**My 30-second answer**:

> "Example: team-core and team-pay have two almost identical address formatting functions. Before merging them, I check that the rule is really the same and that it changes at the same pace for both teams. I often wait for a third case, the rule of three. If I share, I give the library a stable interface, version numbers that signal breaking changes, a named owner and a way for other teams to contribute. If those conditions are not met, I keep the duplication, which costs less than a frozen dependency."

**Read next**: [Design principles: Component principles](../../knowledge/principes-conception.md#component-principles), [Design principles: DRY, WET and AHA](../../knowledge/principes-conception.md#dry-wet-and-aha), [DevX: SemVer: the contract of an internal library, CLI or component](../../knowledge/devx.md#semver-the-contract-of-an-internal-library-cli-or-component), [Company culture: InnerSource](../../knowledge/culture-entreprise.md#innersource)

### "How do you apply design principles at the level of components and services?"

**In plain words.** In a shop, the orders service and the payment service call each other and must ship on the same day. That is a distributed monolith: separate services still stuck together like a single block. The design rules of a class also hold for services: each does one thing and only knows the other one's contract.

The principles of a class hold for a module or a service, at another scale: high <span class="term" data-term="cohesion">cohesion</span>, low <span class="term" data-term="coupling">coupling</span>, and a module only knows the other one's contract. For libraries, I rely on Robert C. Martin's component principles ("Clean Architecture", 2017): no dependency cycle, and dependencies point towards what is more stable. Between services, dependency inversion takes the form of a published contract or an event. The warning sign I watch for is the <span class="term" data-term="distributed-monolith">distributed monolith</span>: two services that call each other and must ship on the same day.

**The answer to avoid**: "SOLID is for classes, it has nothing to do with architecture." The interviewer concludes that I do not see the same flaws when they show up between services, where they cost the most.

**My 30-second answer**:

> "Example: the orders service calls payment, and payment calls orders back; I cannot ship one without the other. For me, the principles of a class hold for a service, at another scale: each service has one clear responsibility, and it only knows the other one's published contract, an API or an event. For libraries, I forbid dependency cycles and I make dependencies point towards what changes least. The signal I watch for is two services that always have to ship together. In that case, I publish an 'order paid' event instead of the call back."

**Read next**: [Design principles: Component principles](../../knowledge/principes-conception.md#component-principles), [Design principles: Separation of concerns, cohesion and coupling](../../knowledge/principes-conception.md#separation-of-concerns-cohesion-and-coupling), [Architecture: Bounded context and ubiquitous language](../../knowledge/architecture.md#bounded-context-and-ubiquitous-language), [Quality: Contract tests and API mocks](../../knowledge/qualite.md#contract-tests-and-api-mocks)

### "How do you deal with technical debt that slows down several teams?"

**In plain words.** Four teams at acme.example each patch an old authentication library by hand at every security flaw. Technical debt is that extra work caused by a past choice. I do not talk about code beauty, I show what the debt costs in time and incidents, and I propose to pay it back in small slices.

*Also asked as: "How do you talk about technical debt to the Product Owner?", "How do you convince management to fund a redesign?"*

I measure the impact before judging the design: which changes the debt slows down, which incidents it causes, how many teams it touches. I only bring up debt in areas that change often, and I prioritize with the <span class="term" data-term="cost-of-delay">cost of delay</span> (Don Reinertsen, 2009). In front of management, I give the conclusion first, the cost of "doing nothing" and a repayment in slices, not a big-bang redesign. Example: four teams patch an old authentication library by hand; a <span class="term" data-term="golden-path">golden path</span> and a dependency update bot remove that repeated work.

**The answer to avoid**: "We need to rewrite everything, the code is awful." Management hears a cost with no measured gain, and rightly says no.

**My 30-second answer**:

> "Example: four teams patch the same old authentication library by hand at every flaw. I first measure what it costs: the days spent, the incidents, the number of teams affected. I only bring up debt in code we change often, the rest can wait. In front of management, I give the conclusion first, then the cost of doing nothing, then a repayment in steps, for example a shared project template and a bot that updates dependencies. I do not propose a big-bang redesign."

**Read next**: [Design principles: Technical debt](../../knowledge/principes-conception.md#technical-debt), [Company culture: Cost of delay](../../knowledge/culture-entreprise.md#cost-of-delay), [Company culture: Presenting a technical trade-off in business terms](../../knowledge/culture-entreprise.md#presenting-a-technical-trade-off-in-business-terms), [Package managers: Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies)

### "How do you evolve an architecture without blocking development?"

**In plain words.** The shop wants to move billing out of an old monolith without stopping the team's releases. I put a facade in front of the old code, then I move the features one by one to the new code, that is the strangler fig. Each step can be undone, and the old code goes only when nobody calls it any more.

*Also asked as: "Full rewrite or progressive redesign?"*

I clarify why the architecture has to change, the target state and who depends on what exists. I move in steps compatible with the ongoing releases: a facade, then a progressive move of features with the <span class="term" data-term="strangler-fig">strangler fig</span> (Martin Fowler, 2004) or <span class="term" data-term="branch-by-abstraction">branch by abstraction</span> (Paul Hammant, 2007). Each step is testable, observable and reversible. I remove the old system only once its last usages are measured and migrated.

**The answer to avoid**: "We freeze changes for six months and rewrite everything." For six months the company ships nothing, and the rewrite often ends late with bugs already fixed in the old code.

**My 30-second answer**:

> "Example: I have to move billing out of an old monolith while the team keeps shipping. I first clarify why we change, the target state, and who depends on what exists. Then I put a facade in front of the old code and I move features one by one to the new service, that is the strangler fig. Each step is tested, observed and can be rolled back. I only remove the old code once I can measure that it gets no more calls."

**Read next**: [Architecture: Rewrite or redesign progressively](../../knowledge/architecture.md#rewrite-or-redesign-progressively), [Architecture: Strangler fig](../../knowledge/architecture.md#strangler-fig), [Delivery: Trunk-based development](../../knowledge/livraison.md#trunk-based-development)

### "Monolith or microservices for a new product?"

**In plain words.** A start-up with two teams launches a shop and wants ten microservices right away. With so few people, it would pay for network calls and multiple deployments without any gain. I start with a modular monolith: a single application, split into modules whose boundaries the CI checks.

*Also asked as: "What is a distributed monolith?"*

I start from the number of teams and the stability of business boundaries, not from fashion. By default, I start with a <span class="term" data-term="modular-monolith">modular monolith</span> whose boundaries the CI checks. I extract a service when independent deployment, scaling or data ownership brings a measurable gain, and a team can run it. Exercise 11 on the [exercises](exercices.md) page walks through this case.

**The answer to avoid**: "Microservices, because that is what big web companies do." With two teams, I get the complexity of a distributed system without the need that justifies it.

**My 30-second answer**:

> "Example: a shop launched by two teams. I start from the number of teams and the stability of business boundaries, not from fashion. By default, I build a modular monolith: one application, separate modules, and a CI that rejects a forbidden call between two modules. I extract a service when a measurable need justifies it, for instance a module that must handle ten times more load, and a team can run it. I do not split while the business boundaries still move every month."

**Read next**: [Architecture: Which style to choose](../../knowledge/architecture.md#which-style-to-choose), [Architecture: Modular monolith](../../knowledge/architecture.md#modular-monolith), [Architecture: Conway's law](../../knowledge/architecture.md#conways-law)

## Cross-team influence and technical leadership

### "How do you get a team to adopt a standard it does not want to use?"

**In plain words.** team-pay refuses a quality gate, an automatic check that blocks a merge if the code does not meet some thresholds. It fears the gate will block its releases. I first turn it on in report-only mode, on new code only, with a volunteer team, and I show the results.

I first look for why the team resists: migration cost, lack of time, a bad experience or a real disagreement. I start from a concrete problem the standard solves, I propose a limited trial with a volunteer team, then I publish the results, false positives included. Example: a team refuses a <span class="term" data-term="quality-gate">quality gate</span> for fear of blocking its releases; I first turn it on in report-only mode and on new code only. Everett Rogers' diffusion of innovations (1962) reminds me to convince the volunteers first.

**The answer to avoid**: "I ask the manager to enforce it." The team follows the rule reluctantly, works around it whenever it can, and I lose its trust.

**My 30-second answer**:

> "Example: team-pay refuses a quality gate because it fears blocking its releases. I start by understanding the reason: migration cost, lack of time, a bad past experience or a real disagreement. Then I propose a limited trial: the check shows its results without blocking, and only on new code. I publish the results, false positives included, and I let the volunteer teams convince the others. If the trial shows the check costs more than it protects, I adjust it instead of forcing it."

**Read next**: [DevX: Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Quality: Two gates are enough](../../knowledge/qualite.md#two-gates-are-enough), [DevX: Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Company culture: Influence without authority and communities of practice](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice)

### "What do you do if two teams defend incompatible solutions?"

**In plain words.** The web team wants a simple REST API, the mobile team wants GraphQL to gather several sources in one call. Often, each is right for its own use. I get the needs written down, I compare on shared criteria, and I look for a solution that serves both, like a BFF, a small API dedicated to each kind of screen.

*Also asked as: "How do you make an important technical decision as a team?"*

I get each team to state its needs, then I compare on weighted shared criteria. I check whether the disagreement is real or comes from different assumptions. If the constraints really differ, I do not force an artificial uniformity: I look for consistency where it serves everyone. Example: one team wants REST, the other GraphQL to aggregate several sources; depending on the consumers, a <span class="term" data-term="bff">BFF</span> can satisfy both. The decision goes through an <span class="term" data-term="advice-process">advice process</span> (Andrew Harmel-Law, 2021) and ends in an ADR.

**The answer to avoid**: "I decide myself to save time." The decision goes through, but the losing team does not commit, and the debate comes back at the first difficulty.

**My 30-second answer**:

> "Example: the web team defends REST, the mobile team GraphQL. I first get each team to write down its needs, then I compare on shared, weighted criteria, like the number of calls per screen or the maintenance cost. Often, the disagreement comes from different assumptions, not from a real conflict. Here, a BFF, a small API dedicated to the mobile app, can satisfy both. The decision goes through a consultation of the people affected and ends in an ADR. I only enforce a single solution when the difference really costs everyone."

**Read next**: [Company culture: Advice process](../../knowledge/culture-entreprise.md#advice-process), [Company culture: RFCs and design documents](../../knowledge/culture-entreprise.md#rfcs-and-design-documents), [API: REST or GraphQL?](../../knowledge/api-rest-async.md#rest-or-graphql)

### "What do you do if a team ignores your recommendations?"

**In plain words.** I recommended that team-core remove an API key from its repository, and it answers that the repository is private. If the risk only touches the team, I accept that it chooses differently. If it touches security or other teams, I get the right person to decide, in writing.

I first check that my recommendation really answers the problem, then I look for the reasons of the refusal and I explain the concrete consequences. If the risk stays within the team's scope, I accept a different choice. If it touches security, compliance or other teams, I clarify who can accept that risk, and I get it written down with a review date. Example: an API secret in a "private" repository is not a local choice; I get the secret revoked and escalate if needed.

**The answer to avoid**: "It does not matter, it is their choice." For a leaked secret, the whole company carries the risk, and nobody formally accepted it.

**My 30-second answer**:

> "Example: an API key stayed in a 'private' repository, and the team does not want to change it. I first check that my recommendation really answers the problem, then I listen to why the team refuses and I explain the concrete consequence: anyone with access to the repository can use the key. If the risk stayed within the team's scope, I would accept a different choice. But an exposed secret is not a local choice: I get the key revoked, and I escalate if needed. When a risk is accepted, I get it written down with who accepts it and a review date."

**Read next**: [Security: Secrets](../../knowledge/securite.md#secrets), [Company culture: Risk register](../../knowledge/culture-entreprise.md#risk-register), [Company culture: Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Architecture: Waivers and the target architecture](../../knowledge/architecture.md#waivers-and-the-target-architecture)

### "How do you avoid becoming a mandatory checkpoint for every technical decision?"

**In plain words.** Every week, three teams ask me whether they can add a column or pick a library. If everything goes through me, I become the bottleneck that slows everyone down. I write which decisions each team makes alone, which need advice, and which are cross-team.

I look at which decisions come up to me and why: a missing rule, fear of being wrong, or a real cross-team topic. I write a framework: local decisions, decisions with consultation, cross-team decisions that need arbitration. The advice process lets anyone decide after consulting the people affected. If I am always asked about the same case, it is a gap in the framework or in knowledge sharing, which I fix like an <span class="term" data-term="enabling-team">enabling team</span> ("Team Topologies", 2019).

**The answer to avoid**: "I am available, I do not mind being consulted." Teams wait for my answer, never learn to decide, and everything stops when I am on holiday.

**My 30-second answer**:

> "Example: I am asked every week whether a team can pick some date library. I first look at why these questions reach me: a missing rule, fear of being wrong, or a real cross-team topic. I write a simple framework: local decisions, decisions after consulting the people affected, cross-team decisions that need arbitration. Anyone can then decide, as long as they asked those it affects for advice. If I keep getting the same question, it means I have to write down or pass on something."

**Read next**: [Company culture: Advice process](../../knowledge/culture-entreprise.md#advice-process), [Company culture: Team Topologies](../../knowledge/culture-entreprise.md#team-topologies), [Architecture: Company tech radar](../../knowledge/architecture.md#company-tech-radar)

## Cross-team collaboration

### "How do you coordinate several teams that depend on each other?"

**In plain words.** To launch pay-in-three, team-front waits for team-pay's API, which waits for data from team-core. Each team blocks the next one. I set the contracts between them early and I test them, so they move in parallel instead of waiting.

*Also asked as: "What is Conway's law, and what do you do with it?"*

I map the dependencies and spot the ones that really block. I stabilize the interfaces so the teams can move in parallel, with consumer-driven contract tests (Ian Robinson, 2006). I make owners and risks visible, and I reduce mandatory synchronizations. <span class="term" data-term="conway-law">Conway's law</span> (1968) reminds me that the architecture follows the organization: sometimes it is the team split that has to change.

**The answer to avoid**: "I set up a daily sync meeting with the three teams." A lot of time goes into meetings, and the teams stay blocked by each other.

**My 30-second answer**:

> "Example: pay-in-three needs the work of three teams that depend on each other. I draw the dependencies and spot the ones that really block. Then I set the interfaces early, with contract tests written from the needs of the team that consumes the API, so each team can move on its own. I make owners and risks visible. And if the same dependencies block every project, maybe the team split itself has to change, that is Conway's law."

**Read next**: [Quality: Contract tests and API mocks](../../knowledge/qualite.md#contract-tests-and-api-mocks), [Laws and principles: Conway's law](../../knowledge/lois-et-principes.md#conways-law), [Company culture: Team Topologies](../../knowledge/culture-entreprise.md#team-topologies)

### "How do you handle a disagreement about responsibilities between teams?"

**In plain words.** Order confirmation emails no longer arrive, and the orders team and the notifications team each say it is on the other side. I follow the order's path step by step to find the link with no owner. During the incident, we fix it together first; who owns what comes after.

I start from the result the user expects and I trace the path between components to find the step with no owner, or with two. I separate business, technical and operational responsibility. I get the empowered person to decide and I write the outcome where everyone looks, like a service catalog. During an incident, I first get everyone to restore the service together, and I deal with responsibilities right after, in a blameless <span class="term" data-term="postmortem">postmortem</span>.

**The answer to avoid**: "I look for the team that made the mistake." Meanwhile, customers still receive nothing, and teams hide problems next time.

**My 30-second answer**:

> "Example: order confirmation emails no longer arrive and two teams pass the problem back and forth. During the incident, I first get everyone to restore the service together. Then I follow the path end to end to find the step with no owner, or with two. I separate business, technical and operational responsibility, and I get the person with the authority to decide. I write the outcome where everyone looks, like the service catalog, and I run a postmortem without looking for a culprit."

**Read next**: [DevX: Developer portal and catalogue](../../knowledge/devx.md#developer-portal-and-catalogue), [Company culture: RACI](../../knowledge/culture-entreprise.md#raci), [Incidents: The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem)

### "How do you prioritize when several teams ask for help at the same time?"

**In plain words.** The same morning, team-pay has a production bug, team-core wants help with its slow CI, and team-front a design review. I do not handle requests in arrival order. I compare what each day of waiting costs, and I start with what costs the most for the least effort.

I compare impact, urgency, risk and the number of teams affected. A production incident or an exploitable flaw comes before a comfort improvement. I take leverage into account: fixing a shared problem unblocks several teams. To decide, I divide the cost of delay by the duration, and I limit my own work in progress. I communicate my trade-offs and revisit them if the situation changes.

**The answer to avoid**: "I handle requests in the order they come in." A production outage waits behind a developer comfort item, and the company loses money in the meantime.

**My 30-second answer**:

> "Example: a production bug at team-pay, a slow CI at team-core and a design review at team-front arrive the same morning. I compare impact, urgency, risk and the number of teams affected; production and exploitable flaws come first. I also look at leverage: fixing the shared CI can unblock five teams at once. To break ties, I divide what each week of waiting costs by the length of the work. I limit the number of topics I lead at the same time, and I say clearly what I postpone."

**Read next**: [Company culture: Cost of delay](../../knowledge/culture-entreprise.md#cost-of-delay), [Company culture: Little's law and WIP limits](../../knowledge/culture-entreprise.md#littles-law-and-wip-limits), [Incidents: Severity levels](../../knowledge/incidents.md#severity-levels)

### "How do you get teams with different goals to work together?"

**In plain words.** The backend team limits the number of calls to protect its servers, the front-end team makes many small calls, and the order screen is slow. Each team meets its own indicators, but the customer waits. I bring everyone back to the customer's full journey, and I show where work waits.

*Also asked as: "Our team ships slowly, how do you find out why?"*

I bring the discussion back to the common goal, the user's full journey, rather than local indicators. I make the trade-offs visible, often with a <span class="term" data-term="value-stream-mapping">value stream map</span> (Rother and Shook, "Learning to See", 1998) that shows where work waits. Example: the backend limits calls, the front end makes many small calls, and the screen is slow; an aggregation endpoint or a BFF fixes the real problem. I then check that the full journey improves.

**The answer to avoid**: "Each team has its own goals, I will not get involved." Each team hits its numbers, and the product stays slow for the customer.

**My 30-second answer**:

> "Example: the backend limits calls, the front end makes many small calls, and the order screen takes five seconds to show (example number). I bring the discussion back to the common goal, the customer's full journey, instead of each team's indicators. I draw the flow end to end to show where the work or the request waits. Here, an API endpoint that gathers the data in a single call fixes the real problem. Then I check that the full journey improved, not just a local indicator."

**Read next**: [Company culture: Value stream mapping](../../knowledge/culture-entreprise.md#value-stream-mapping), [Company culture: Theory of constraints](../../knowledge/culture-entreprise.md#theory-of-constraints), [Company culture: OKR](../../knowledge/culture-entreprise.md#okr)

## Software quality and technical excellence

### "How do you define a test strategy for a complex project?"

**In plain words.** A shop has little time before launching its new checkout. I do not aim for a coverage percentage: with the product team, I list what would cost the most if it broke, like a customer charged twice. Then I test each risk at the lowest level that is enough to protect it.

*Also asked as: "Pyramid or testing trophy?", "Time is short before a release, what do you test first?"*

I list with the product the scenarios whose failure would cost the most and rank them by impact and probability: this is <span class="term" data-term="risk-based-testing">risk-based testing</span> (ISTQB Foundation syllabus, version 4.0 from 2023). That list drives the strategy, not a coverage percentage. For each scenario, I pick the lowest test level that protects it: calculation rules in unit tests, the database and external services in integration tests, a few journeys end to end. I watch the suite's duration and stability, because a slow or flaky suite ends up bypassed.

**The answer to avoid**: "I aim for 80% coverage and end-to-end tests on everything." The suite becomes slow and flaky, people bypass it, and the real risks are not necessarily covered.

**My 30-second answer**:

> "Example: a shop launches a new checkout. With the product team, I list the failures that would cost the most, like a double charge or a wrongly computed discount, and I rank them by impact and probability. That list drives the strategy, not a coverage percentage. For each risk, I pick the lowest level that protects it: the discount calculation in a unit test, the database and the bank in integration tests, two or three journeys end to end. I also watch the suite's duration and stability, because a slow suite ends up bypassed."

**Read next**: [Designing tests: Risk-based testing](../../knowledge/conception-tests.md#risk-based-testing), [Quality: Choosing the right test level](../../knowledge/qualite.md#choosing-the-right-test-level), [Quality: Pyramid, trophy, honeycomb: the shape of a suite](../../knowledge/qualite.md#pyramid-trophy-honeycomb-the-shape-of-a-suite)

### "How do you improve quality without slowing down releases?"

**In plain words.** team-core's CI takes 30 minutes, and developers merge while complaining. Before adding or removing checks, I look at where bugs really slip through and where the pipeline loses time. Often, simple settings save minutes without removing a single check.

*Also asked as: "Our CI takes 30 minutes, where do you start?"*

I start from real defects, found in acceptance and in production, to know where quality leaks. I move checks as close as possible to the moment the mistake is made, and I make blocking only those that protect from a significant risk. I measure the defects caught, the <span class="term" data-term="escaped-defect">escaped defects</span> and the pipeline feedback time (p50, p95, runner wait). The first gains often come from settings that remove no check: `needs`, a cache keyed on the lockfile, cancelling outdated pipelines.

**The answer to avoid**: "To go faster, I disable the slowest tests." The pipeline speeds up, but the bugs those tests caught go to production.

**My 30-second answer**:

> "Example: team-core's CI takes 30 minutes. I start from real defects found in acceptance and in production, to know where quality leaks. I measure pipeline time, the median and the slow cases, and the wait for a build machine. The first gains often come from settings that remove nothing: running steps in parallel, caching dependencies, cancelling pipelines made outdated by a new commit. I make blocking only the checks that protect from a significant risk, and I place each one as close as possible to the moment the mistake is made."

**Read next**: [DevX: A fast and reliable CI](../../knowledge/devx.md#a-fast-and-reliable-ci), [Quality: CI and delivery](../../knowledge/qualite.md#ci-and-delivery), [Quality: Shift-left and shift-right: when to test](../../knowledge/qualite.md#shift-left-and-shift-right-when-to-test)

### "Which checks should be automated in CI/CD?"

**In plain words.** A team keeps adding check after check to its CI, and nobody knows any more which ones matter. I rank each check by speed, reliability and the risk it covers. Fast ones give early feedback, and only those that protect security or data block a release.

I rank checks by speed, reliability and the risk they cover. Fast and reliable ones (lint, unit tests) give early feedback; those that protect security, critical business rules and data integrity block a dangerous release. I add static security analysis (<span class="term" data-term="sast">SAST</span>), dependency analysis (<span class="term" data-term="sca">SCA</span>) and an <span class="term" data-term="sbom">SBOM</span>, aiming at the SLSA levels (2021) for the build chain. I track false positives and intermittent failures, because trust in the pipeline is what makes it useful.

**The answer to avoid**: "I automate everything that exists and make it all blocking." False positives pile up, the team reruns until green, and nobody trusts the pipeline any more.

**My 30-second answer**:

> "Example: I take over the CI of a payment application. I rank checks by speed, reliability and the risk they cover. Lint and unit tests run first, because they are fast. Those that protect security, critical business rules and data block the release: code analysis for flaws, checks for dependencies known to be vulnerable, and a list of the components shipped. I track false positives and random failures, because a pipeline nobody believes in protects nothing."

**Read next**: [Delivery: Automated checks before merging](../../knowledge/livraison.md#automated-checks-before-merging), [Security: Security testing tools](../../knowledge/securite.md#security-testing-tools), [Package managers: Securing installation](../../knowledge/gestionnaires-paquets.md#securing-installation)

### "Why is code coverage not enough to measure the quality of tests?"

**In plain words.** A shop's refund calculation has 95% coverage, but no test checks that the refund stays below the price paid. Coverage says which line ran, not which result was checked. To know whether tests really catch bugs, I insert some on purpose and see whether the tests fail.

*Also asked as: "Is 100% coverage enough?", "Which threshold should we enforce?"*

Coverage says which code ran, not which behavior was checked. Example: 95% coverage on a refund calculation, but no test checks that the amount stays below the price paid. I complete it with business scenarios, edge cases and escaped defects, and on critical code with <span class="term" data-term="mutation-testing">mutation testing</span> (DeMillo, Lipton and Sayward, 1978) or property-based testing. If I enforce a threshold, it is on new code only.

**The answer to avoid**: "100% coverage, so the code is well tested." A test with no assertion runs every line, and an amount bug still reaches production.

**My 30-second answer**:

> "Example: a refund calculation with 95% coverage, while no test checks that the amount stays below the price paid. Coverage tells me which code ran, not which behavior was checked. I complete it with business scenarios, edge cases, and the bugs that escaped the tests. On critical code, I use mutation testing: a tool changes the code, for instance a plus into a minus, and if no test fails, my tests are too weak. If I enforce a threshold, it is only on new code."

**Read next**: [Quality: What it says and what it does not](../../knowledge/qualite.md#what-it-says-and-what-it-does-not), [Quality: Mutation testing: testing the tests](../../knowledge/qualite.md#mutation-testing-testing-the-tests), [Designing tests: Property-based testing](../../knowledge/conception-tests.md#property-based-testing)

### "How do you improve the maintainability of code that is hard to change?"

**In plain words.** An 800-line controller checks rights, calculates, writes to the database, calls the bank and sends an email. Nobody dares touch it. I first pin its behavior with tests, then I move out one responsibility at a time, starting with the calculation.

*Also asked as: "How do you change legacy code without tests?"*

I look for why the code is hard to change and which changes cost the most. I pin the behavior with tests, I create a <span class="term" data-term="seam">seam</span>, then I gradually split the responsibilities that change for different reasons. Example: a controller that checks rights, calculates, writes to the database, calls the bank and sends an email; I first move the calculation into a tested function. I prefer targeted, measured refactorings (Martin Fowler's catalog, 1999, 2nd edition 2018) to a rewrite.

**The answer to avoid**: "This code is beyond repair, I rewrite it from scratch." The rewrite loses hidden rules nobody had written down, and bugs already fixed come back.

**My 30-second answer**:

> "Example: a controller does everything, rights, calculation, database, bank and email, and every change breaks something else. I first look at which changes cost the most, to know where to start. I pin the current behavior with tests, then I create a seam, for instance by passing the bank call as a parameter so I can replace it in tests. Then I move the calculation into a tested function, then the rest, in small steps. I prefer these targeted refactorings to a rewrite."

**Read next**: [Design principles: Changing legacy code](../../knowledge/principes-conception.md#changing-legacy-code), [Design principles: Refactoring in small steps](../../knowledge/principes-conception.md#refactoring-in-small-steps), [Architecture: Hexagonal and clean architecture](../../knowledge/architecture.md#hexagonal-and-clean-architecture)

### "SOLID, STUPID, DRY: should they be a team standard, and how do you use them in review without dogma?"

**In plain words.** In review, ada comments "this violates the open/closed principle" on grace's MR, and grace does not see the concrete problem. These principles are a useful vocabulary, not a blocking rule. I replace the principle's name with the real cost, and I only automate what can be measured without debate.

I do not make them a rule that blocks an MR, but a shared vocabulary. In review, each comment states a concrete cost ("adding a payment method forces a change to this file and its 40 tests"), not "this violates open/closed". I automate what can be measured without debate: cognitive complexity per function, direction of dependencies between modules with architecture rules in CI. The rest stays a judgment: a two-line duplication is not a fault, and the <span class="term" data-term="wrong-abstraction">wrong abstraction</span> costs more than a copy (Sandi Metz, 2016).

**The answer to avoid**: "Any MR that does not follow SOLID is rejected." Reviews turn into doctrine debates, and teams create useless abstractions to tick the box.

**My 30-second answer**:

> "Example: in review, instead of writing 'this violates open/closed', I write 'adding a payment method forces a change to this file and its 40 tests'. I keep SOLID, STUPID and DRY as a shared vocabulary, not as a rule that blocks an MR. I automate what can be measured without debate, like a function's complexity or the direction of dependencies between modules, checked in CI. The rest stays a judgment: two duplicated lines are not a fault. A wrong abstraction costs more than a copy, so I do not factor code out just to follow DRY."

**Read next**: [Design principles: SOLID](../../knowledge/principes-conception.md#solid), [Design principles: STUPID: the six smells to avoid](../../knowledge/principes-conception.md#stupid-the-six-smells-to-avoid), [Quality: Proving every comment](../../knowledge/qualite.md#proving-every-comment), [Architecture: Fitness functions](../../knowledge/architecture.md#fitness-functions)

### "How do you improve the observability and reliability of a service?"

**In plain words.** Transfers stay "in progress" for hours, and yet every CPU graph is green. I measure what the customer experiences, for instance the time for a transfer to go through, and I set a target with the business, the SLO. I alert when that target is at risk, not on every technical counter.

*Also asked as: "SLI, SLO, SLA: what is the difference?", "What makes a good alert?"*

I start from the critical journeys and set with the business a reliability goal for each: a measured <span class="term" data-term="sli">SLI</span>, an internal <span class="term" data-term="slo">SLO</span> and its <span class="term" data-term="error-budget">error budget</span> (Google's "Site Reliability Engineering" book, 2016). I link services with a propagated trace ID (W3C Trace Context, 2020) and I alert on symptoms the user sees, at the rate the budget burns, not on every cause. Example: transfers stay "in progress"; the age of the oldest message in the queue tells more than the service's CPU.

**The answer to avoid**: "I add alerts on the CPU, memory and disk of every server." On-call gets dozens of useless alerts, and misses the only problem the customer sees.

**My 30-second answer**:

> "Example: transfers stay 'in progress' while the service's CPU looks normal. I start from the critical journeys and set a target with the business for each, for instance 99.9% of transfers processed in under a minute (example number). The gap that target tolerates is the error budget, and I alert when it burns too fast. I link services with a trace ID passed from one call to the next, to follow a transfer end to end. Here, the age of the oldest message in the queue tells me more than the CPU."

**Read next**: [Observability: SLI, SLO, error budget](../../knowledge/observabilite.md#sli-slo-error-budget), [Observability: Alert on symptoms, not on causes](../../knowledge/observabilite.md#alert-on-symptoms-not-on-causes), [Observability: Propagation across services](../../knowledge/observabilite.md#propagation-across-services), [Tools: Observing a queue's health](../../knowledge/outils.md#observing-a-queues-health)

## Measuring and improving engineering

### "How do you measure the effectiveness of a quality initiative?"

**In plain words.** team-core made two-person code reviews mandatory, and everyone says quality went up. With no starting figure, I cannot prove it. I measure before, I measure after over a period of the same length, and I watch a guard metric that must not get worse.

*Also asked as: "Which quality indicators do you track?", "How do you know a practice really worked?"*

I define the problem, then a baseline, with the Goal-Question-Metric method (Victor Basili, 1984). I pick a few outcome and cost indicators, I run a trial, then I compare over a window of the same length, with a guard metric. I do not conclude that an initiative works because the tool is deployed or the rule is followed. <span class="term" data-term="goodhart-law">Goodhart's law</span> (1975) reminds me that an indicator turned into a target gets inflated.

**The answer to avoid**: "The initiative works, everyone follows the new rule." Following a rule does not prove it reduced bugs, and I may be investing in something useless.

**My 30-second answer**:

> "Example: team-core moves to two reviewers per MR. I start from the problem, too many bugs in production, then I write the question I want to answer, and only then I pick the indicator, for instance escaped bugs per month. I record the baseline, I run the trial, and I compare over a period of the same length. I add a guard metric, for instance time to merge, to check that I did not slow everything down. And I keep in mind that a number turned into a target ends up inflated, that is Goodhart's law."

**Read next**: [Quality: Choosing indicators with GQM](../../knowledge/qualite.md#choosing-indicators-with-gqm), [Laws and principles: Goodhart's law](../../knowledge/lois-et-principes.md#goodharts-law), [Quality: Defect Detection Percentage](../../knowledge/qualite.md#defect-detection-percentage)

### "What are the DORA metrics and how do you use them?"

**In plain words.** The CTO of acme.example wants to know whether the teams deliver well. The four DORA metrics measure delivery: the time from commit to production, how often teams deploy, the share of deployments that break, and the time to recover. I read them together, over time, and never to rate a person.

*Also asked as: "How do you measure a team's productivity?"*

The four <span class="term" data-term="dora-metrics">DORA metrics</span> (research program since 2014, "Accelerate" book, 2018) measure the delivery flow: lead time for changes, deployment frequency, change failure rate, recovery time. I read them together and as trends: deploying more often is no progress if failures go up. I do not compare teams with different contexts and I never measure individuals. I complete them with SPACE (2021) and DevEx (2023) for developer experience.

**The answer to avoid**: "I rank teams by deployment frequency." Teams deploy empty changes to climb the ranking, and those with a hard context are punished unfairly.

**My 30-second answer**:

> "Example: a CTO asks me to measure his teams' productivity. I propose the four DORA metrics: lead time for changes, deployment frequency, change failure rate and recovery time. I read them together and as trends: deploying more often is no progress if failures go up. I do not compare teams with different contexts, and I never measure individuals. I complete them with what developers experience, for instance a short survey on what slows them down."

**Read next**: [Delivery: Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Delivery: Measuring developer experience: SPACE and DevEx](../../knowledge/livraison.md#measuring-developer-experience-space-and-devex), [DevX: Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people)

### "How do you demonstrate the value of a tool or a standard?"

**In plain words.** I automated PHPUnit tests in the pipelines of three teams, and I have to prove it was worth the cost. Before starting, I write what the tool must improve, I try it on a small group, and I compare with teams that do not have it. If the gain is not there, I adjust or stop.

*Also asked as: "How do you know your DevX work paid off?"*

I write down the hypothesis the tool must confirm and the problem it must solve. I run a <span class="term" data-term="pilot">pilot</span> on a representative scope, ideally with a <span class="term" data-term="comparison-group">comparison group</span>, measuring gains and adoption costs ("The Lean Startup", Eric Ries, 2011). I decide on the results, and I am ready to adjust or drop it. Example: automating PHPUnit in pipelines; I compare the escaped defects and pipeline duration of the pilot teams before and after.

**The answer to avoid**: "The tool is installed in every team, it is a success." Installed does not mean useful, and management sees no gain for the time invested.

**My 30-second answer**:

> "Example: I want to automate PHPUnit in the pipelines. Before starting, I write the hypothesis: fewer escaped bugs without making the pipeline more than two minutes longer (example numbers). I run a pilot on three representative teams and keep similar teams as a comparison group. I measure the gains and also the adoption cost, the time spent configuring and training. Then I decide on the results, including dropping it if the gain is not there."

**Read next**: [DevX: Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Data and decisions: Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data), [DevX: Measuring without monitoring people](../../knowledge/devx.md#measuring-without-monitoring-people), [DevX: Proving a tool's value with a pilot](../../knowledge/devx.md#proving-a-tools-value-with-a-pilot)

## Pragmatism, incidents and trade-offs

### "What do you do when a quality check blocks an important release?"

**In plain words.** The day before a big sale, the security scan blocks the shop's release. I first look at why: a real defect gets fixed, while a false alarm or an old unrelated issue can go through with a written waiver that has an owner and an end date. Either way, I fix the cause afterwards.

I do not remove the check without understanding why it blocks. If it is a serious defect, I fix it before releasing. If it is a false positive or a pre-existing issue unrelated to the change, I accept a visible, justified <span class="term" data-term="waiver">waiver</span>, with an owner and an expiry date (formal risk acceptance, ISO 31000, 2009, revised in 2018). Either way, I fix the cause so the block does not come back, for example a gate that only looks at new code.

**The answer to avoid**: "I disable the check just this once." The check stays disabled, nobody remembers it, and the next real flaw goes through.

**My 30-second answer**:

> "Example: the day before a sale, the security check blocks the release. I do not remove it without understanding why it blocks. If it is a serious defect, I fix it before shipping, even if that means shipping late. If it is a false alarm or an old issue unrelated to the change, I accept a visible, justified waiver, with an owner and an expiry date. Then I fix the cause, for instance a check that only looks at new code, so the block does not come back."

**Read next**: [Quality: Never weaken a gate](../../knowledge/qualite.md#never-weaken-a-gate), [Quality: Two gates are enough](../../knowledge/qualite.md#two-gates-are-enough), [Company culture: Risk register](../../knowledge/culture-entreprise.md#risk-register), [Quality: Time-limited waivers and risk acceptance](../../knowledge/qualite.md#time-limited-waivers-and-risk-acceptance)

### "How do you react to an incident that affects several teams?"

**In plain words.** The shop's payment goes down on a Friday evening, and three teams end up in the same channel searching at the same time. I name one person who coordinates without debugging, one who communicates, and we first try to stop the impact, before finding the cause. The analysis comes later, without looking for a culprit.

*Also asked as: "Tell me about an incident you handled. What did you do first?", "Who does what during an incident?"*

I separate immediate handling from analysis. First the impact, an <span class="term" data-term="incident-commander">incident commander</span> who coordinates without debugging, someone who communicates, and mitigation before searching for the cause (Incident Command System, born among US firefighters in the 1970s). Then the facts, the contributing factors and actions with an owner and a deadline. I talk about the system that allowed the mistake, never about a culprit (John Allspaw, 2012).

**The answer to avoid**: "I dive into the logs to find the cause as fast as possible." While everyone searches, nobody coordinates, nobody informs customers, and the impact lasts.

**My 30-second answer**:

> "Example: payment goes down and three teams are involved. I separate immediate handling from analysis. First, I measure the impact and I name an incident commander who coordinates without debugging, and someone who communicates. We reduce the impact before looking for the cause, for instance by rolling back to the previous version. Then I rebuild the facts, the contributing factors, and actions with an owner and a deadline. I talk about the system that allowed the mistake, never about a culprit."

**Read next**: [Incidents: The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [Incidents: Roles during the incident](../../knowledge/incidents.md#roles-during-the-incident), [Incidents: The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem)

### "How do you set up an incident analysis practice that really makes teams improve?"

**In plain words.** team-core writes a postmortem after every outage, but the same outages keep coming back. A postmortem is the written analysis of an incident; it only helps if its actions get done. I track the actions like normal work, and every quarter I look at the themes that come back.

*Also asked as: "Is MTTR a good indicator?", "How do you make sure actions get done?", "How do you make on-call sustainable?"*

I write a severity grid with product and support, with verifiable criteria and, for each level, who is paged, who coordinates and how often the status page changes. After a severe incident, a short postmortem looks for contributing factors. Actions go into the backlog, with an owner and a deadline, and I follow them until closed. I review incidents together every quarter for recurring themes. Average <span class="term" data-term="mttr">MTTR</span> is skewed by a single long incident: I prefer the median, the worst case, recurring incidents and on-call load.

**The answer to avoid**: "We track average MTTR and bring it down." A single two-day incident skews the average, and the number hides the small outages that come back every week.

**My 30-second answer**:

> "Example: team-core writes postmortems, but the same database outage comes back every month. I first write a severity grid with product and support: for each level, who is paged, who coordinates, and how often the status page is updated. After a severe incident, a short postmortem looks for causes, and its actions go into the backlog with an owner and a deadline, which I follow until they are closed. Every quarter, I review incidents together to spot what comes back. To measure, I prefer the median recovery time, the worst case and the on-call load to a plain average."

**Read next**: [Incidents: Severity levels](../../knowledge/incidents.md#severity-levels), [Incidents: Following up on actions](../../knowledge/incidents.md#following-up-on-actions), [Incidents: Metrics and their limits](../../knowledge/incidents.md#metrics-and-their-limits), [Incidents: Sustainable on-call](../../knowledge/incidents.md#sustainable-on-call), [Incidents: Learning from incidents at scale](../../knowledge/incidents.md#learning-from-incidents-at-scale)

### "When should you fix right away and when should you refactor?"

**In plain words.** The shop has been applying the wrong VAT since this morning. I first fix it in the simplest and safest way, with a test that reproduces the bug. Once things are calm, I refactor the code that made the mistake possible, in small steps.

I weigh the urgency, the impact and the risk of the fix. During an incident, I pick a safe fix that restores the expected behavior, covered by a test that reproduces the bug. Once things are stable, I check whether the code structure makes a relapse likely, and I refactor in small steps. Kent Beck (2012) sums it up: "make the change easy, then make the easy change". Example: a VAT error in production; a targeted fix the same day, preparatory refactoring in the following weeks.

**The answer to avoid**: "While I am at it, I redo the whole VAT module during the incident." A big change in the middle of a crisis adds the risk of a new bug when everyone is under pressure.

**My 30-second answer**:

> "Example: a VAT error reaches production one morning. I weigh the urgency, the impact and the risk of the fix. The same day, I ship a targeted fix, covered by a test that reproduces the bug. Once things are stable, I check whether the code structure makes a relapse likely, for instance a rate hard-coded in three places. If so, I refactor in small steps in the following weeks: I make the change easy, then I make the easy change."

**Read next**: [Design principles: Refactoring in small steps](../../knowledge/principes-conception.md#refactoring-in-small-steps), [Designing tests: Characterization tests and golden master](../../knowledge/conception-tests.md#characterization-tests-and-golden-master), [Incidents: Finding the cause: debugging methodically](../../knowledge/incidents.md#finding-the-cause-debugging-methodically)

### "What do you do if a team wants to bypass a quality gate?"

**In plain words.** team-front's end-to-end tests fail one time in ten for no reason, and the team reruns until it is green. A flaky test is a test that passes or fails with no change to the code. I put it in quarantine with a ticket and an owner, then I fix it, instead of disabling the check.

*Also asked as: "What do you do with a flaky test?"*

I look for why it bypasses it. If the check is reliable and protects from a significant risk, I do not disable it to go faster. If the problem comes from false positives or <span class="term" data-term="flaky-test">flaky tests</span>, I fix that defect: quarantine with a ticket and an owner (Google, "Flaky Tests at Google and How We Mitigate Them", 2016), then repair. Example: E2E tests fail one time in ten and the team reruns until green; the rerun also hides real bugs.

**The answer to avoid**: "We rerun the pipeline until it passes." The rerun also hides real bugs, and the team learns to ignore failures.

**My 30-second answer**:

> "Example: team-front reruns its end-to-end tests until green, because they fail one time in ten. I first look for why the team bypasses the check. If the check is reliable and protects from a significant risk, I do not disable it to go faster. If the problem comes from flaky tests, I fix that defect: I take the test out of the blocking path, with a ticket and an owner, then it gets repaired and comes back. A quarantine with no end date, on the other hand, is a test silently deleted."

**Read next**: [Quality: Strategy for a flaky test](../../knowledge/qualite.md#strategy-for-a-flaky-test), [Quality: Never weaken a gate](../../knowledge/qualite.md#never-weaken-a-gate), [Quality: Causes of flakiness that are not test bugs](../../knowledge/qualite.md#causes-of-flakiness-that-are-not-test-bugs), [Quality: Quarantining without blocking](../../knowledge/qualite.md#quarantining-without-blocking), [Quality: Time-limited waivers and risk acceptance](../../knowledge/qualite.md#time-limited-waivers-and-risk-acceptance)

## Knowledge sharing and coaching

### "How do you help several teams improve their testing practices?"

**In plain words.** Five teams write few tests, each for its own reasons. A catalog of best practices would change nothing. I start from their real difficulties, I build an example they can copy, and I train a relay person in each team.

I start from the teams' real difficulties, not from a catalog of best practices. I build a concrete example they can copy, then a reusable template and short documentation. I grow relays in each team, the way a community of practice works (Lave and Wenger, 1991). I then look at where they stay stuck to improve support, rather than doing the work for them.

**The answer to avoid**: "I organize a general testing training for everyone." Teams find it interesting, then go back to their habits, for lack of an example in their own code.

**My 30-second answer**:

> "Example: five teams write few tests, each for a different reason. I start from their real difficulties, for instance 'we do not know how to test a call to the bank', not from a catalog of best practices. I build a concrete example in their code, then a reusable template and short documentation. I train a relay in each team, and these relays meet regularly to share. I then look at where they stay stuck to improve support, without doing the work for them."

**Read next**: [DevX: Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [DevX: Documentation](../../knowledge/devx.md#documentation), [Company culture: Team Topologies](../../knowledge/culture-entreprise.md#team-topologies), [Quality: Choosing the right test level](../../knowledge/qualite.md#choosing-the-right-test-level)

### "How do you turn a good practice into a shared standard?"

**In plain words.** team-core has a well-tuned CI that other teams copy by hand, each with its own variants. I turn it into a paved road, or golden path: a versioned CI component the teams include in one line. They can leave it, as long as they own their difference.

*Also asked as: "Golden path or enforced rule?", "How do you move 300 repositories to a new version without spending a year on it?"*

I check that the need is shared and that the practice works in several contexts. I separate common principles from details specific to each language, then I provide a paved road: a versioned CI component the teams include, which they can leave by owning their difference. I plan how the standard evolves from feedback. For a mass migration, I combine a <span class="term" data-term="codemod">codemod</span>, MRs in waves, an update bot and a campaign dashboard.

**The answer to avoid**: "I write a mandatory rule and publish it on the wiki." The rule is not followed, because nothing makes the good practice easier than the old one.

**My 30-second answer**:

> "Example: team-core's CI works well and three teams copy it by hand. I first check that the need is shared and that the practice works in several contexts. Then I separate the common principles from the details specific to each language, and I provide a versioned CI component the teams include. They can leave it if they own their difference. To move hundreds of repositories at once, I combine a script that changes the code automatically, MRs in waves and a tracking dashboard."

**Read next**: [DevX: Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [DevX: Shared, versioned CI component](../../knowledge/devx.md#shared-versioned-ci-component), [DevX: Large-scale migrations](../../knowledge/devx.md#large-scale-migrations), [DevX: Platform engineering: the platform as a product](../../knowledge/devx.md#platform-engineering-the-platform-as-a-product)

### "How do you build influence without formal authority?"

**In plain words.** My test data generation tool is used by only three teams out of twenty. I have no line authority to impose it, and that would not be a good idea anyway. I understand what holds the others back, I show a concrete gain, and I get my proposals reviewed one on one before presenting them.

*Also asked as: "Your tool is only used by three teams out of twenty, what do you do?"*

I understand the team's constraints before proposing. I rely on facts, an example or a prototype that makes the gain visible, I listen to objections and adapt. I write a short RFC for heavy proposals, and I get it reviewed one on one before the decision meeting. My goal is for teams to make a good decision and know how to repeat it without me. "Influence Without Authority" (Cohen and Bradford, 1990) gives the principle: understand what the other side values and offer an exchange.

**The answer to avoid**: "If they do not use it, they have not understood it." The interviewer hears someone who does not listen, and who will never get twenty teams to move.

**My 30-second answer**:

> "Example: my tool is used by only three teams out of twenty. I go and see the others to understand their constraints before proposing anything. I rely on facts, or on a prototype in their own code that makes the gain visible, and I adapt to their objections. For a heavy proposal, I write a short proposal document and I get it reviewed one on one before the decision meeting. My goal is for teams to make a good decision and know how to make it again without me."

**Read next**: [Company culture: RFCs and design documents](../../knowledge/culture-entreprise.md#rfcs-and-design-documents), [DevX: Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it), [Company culture: Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Company culture: Influence without authority and communities of practice](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice)

## Vision of the Staff Engineer role

### "What is the difference between a Senior Engineer and a Staff Engineer?"

**In plain words.** grace, a Senior, fixes a badly configured HTTP client in her application. ada, a Staff, notices that five applications use the same client with the same flaw, and fixes the problem for all of them. The difference is the reach of the impact, not the technical difficulty.

The main difference is the reach of the impact. A Senior solves complex problems in their team; a Staff spots problems common to several teams, eases cross-team decisions and improves practices for good. Example: the Senior fixes a badly configured HTTP client in their app, the Staff sees that five apps use it. I quote Will Larson's four <span class="term" data-term="staff-archetype">archetypes</span> ("Staff Engineer", 2021), I say which one I aim for and why it meets the company's need.

**The answer to avoid**: "A Staff is a Senior with more years of experience." The interviewer concludes that I do not know what the role expects from me.

**My 30-second answer**:

> "Example: a Senior fixes a badly configured HTTP client in their application; a Staff sees that five applications use it and fixes the problem for all of them. For me, the main difference is the reach of the impact. A Senior solves complex problems in their team; a Staff spots problems common to several teams, eases cross-team decisions and improves practices for good. Will Larson describes four Staff profiles, and I say which one I aim for and why it meets the company's need."

**Read next**: [Company culture: Staff+ archetypes](../../knowledge/culture-entreprise.md#staff-archetypes), [Company culture: Two tracks: expertise and management](../../knowledge/culture-entreprise.md#two-tracks-expertise-and-management)

### "What would you do in your first three months?"

**In plain words.** I join acme.example as a Staff, and the temptation is to change the tools right away. I start by listening and mapping, I deliver a small visible win, then I run one or two trials with the teams. In the third month, I compare with the starting figures.

First month: I listen to the teams, I map the systems and the delivery flow, I deliver a small visible win, and I get my diagnosis reviewed by asking "what did I get wrong?". Second month: I pick with the teams one or two cross-team problems, a baseline and a reversible trial. Third month: I compare with the baseline and decide with the stakeholders to generalize, adapt or stop. "The First 90 Days" (Michael Watkins, 2003) gives the frame. Exercise 13 on the [exercises](exercices.md) page details it.

**The answer to avoid**: "In the first month, I propose a new architecture." I propose solutions before understanding the problems, and I lose the teams' trust.

**My 30-second answer**:

> "Example: I join acme.example as a Staff. In the first month, I listen to the teams, I map the systems and the delivery flow, I deliver a small visible win, and I get my diagnosis reviewed by asking 'what did I get wrong?'. In the second month, I pick with the teams one or two cross-team problems, a baseline and a trial that can be undone. In the third month, I compare with the baseline. Then I decide with the stakeholders to generalize, adapt or stop."

**Read next**: [Company culture: Value stream mapping](../../knowledge/culture-entreprise.md#value-stream-mapping), [Delivery: Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Company culture: Staff+ archetypes](../../knowledge/culture-entreprise.md#staff-archetypes), [Company culture: The first 90 days in a new role](../../knowledge/culture-entreprise.md#the-first-90-days-in-a-new-role)

### "How do you split your time between code, design and coaching?"

**In plain words.** If I take a task that team-core's release depends on, and an emergency elsewhere keeps me busy for three days, the whole team waits. I keep coding in my week, but on topics where I block nobody: a prototype, a tool, a shared fix. And I make visible the linking work between teams, which otherwise goes unseen.

I keep coding time to stay close to real difficulties, but on topics where my input has the most value: a prototype that settles an architecture question, a tool, a shared fix. I do not take a task a team's release directly depends on: if an emergency elsewhere keeps me busy for three days, the whole team waits (Will Larson, 2021, "stay off the <span class="term" data-term="critical-path">critical path</span>"). I make visible the linking work between teams that Tanya Reilly calls "Being Glue" (2019). I measure my collective impact, not my volume of code.

**The answer to avoid**: "I code 80% of the time, that is where I am most useful." The interviewer hears a very productive Senior, not someone who makes several teams better.

**My 30-second answer**:

> "Example: I do not take team-core's urgent feature, because if an incident elsewhere keeps me busy for three days, the whole team waits. I keep coding time to stay close to real difficulties, but on topics where my input is worth the most: a prototype that settles an architecture question, a tool, a shared fix. I make visible the linking work between teams, which is often forgotten in reviews. And I measure my impact on the group, not my volume of code."

**Read next**: [Company culture: Staff+ archetypes](../../knowledge/culture-entreprise.md#staff-archetypes), [DevX: Inner loop and outer loop](../../knowledge/devx.md#inner-loop-and-outer-loop), [Company culture: Splitting my time and showing impact](../../knowledge/culture-entreprise.md#splitting-my-time-and-showing-impact)

### "How do you see the Staff Engineer role with the rise of AI?"

**In plain words.** An AI assistant generates an API for the shop: it compiles, the tests pass, and yet any customer can read someone else's account. AI writes fast, but guarantees neither the right requirements nor security. I keep the same reviews and the same CI, and I measure the effect on lead time and defects.

*Also asked as: "How would you roll out an AI coding assistant across teams?"*

AI speeds up writing code, but guarantees neither correct requirements nor security. Example: a generated API compiles, its tests pass, and it lets a user read someone else's account. I set a written framework, I keep the same reviews and the same CI, and I measure the effect on lead time and defects rather than on the amount of generated code. I quote the OWASP Top 10 for LLM Applications (2025 edition) and the EU AI Act (2024 regulation) for risks and obligations.

**The answer to avoid**: "AI writes the code, developers only have to approve it." Flaws and wrong requirements reach production, and I measure code produced instead of value delivered.

**My 30-second answer**:

> "Example: an API generated by an assistant compiles and passes its tests, but lets a customer read someone else's account. For me, AI speeds up writing code, but guarantees neither correct requirements nor security. I set a written framework on what can be handed to the tool and which data it may receive. I keep the same reviews and the same CI for generated code. And I measure the effect on lead time and defects, not on the amount of generated code."

**Read next**: [DevX: AI coding assistants](../../knowledge/devx.md#ai-coding-assistants), [AI at work: Measuring AI assistant usage in a team](../../knowledge/ia-entreprise.md#measuring-ai-assistant-usage-in-a-team), [AI at work: What it changes for a dev and QA team](../../knowledge/ia-entreprise.md#what-it-changes-for-a-dev-and-qa-team), [AI and agents: Closing the loop: giving a way to verify](../../knowledge/ia-agents.md#closing-the-loop-giving-a-way-to-verify)

### "How do you recognize a healthy team culture?"

**In plain words.** In a healthy team, a junior developer comments on a senior's MR, and someone can say "I don't know" without being judged. Psychological safety means being able to raise a problem without fear of punishment, which does not prevent high standards. I look at these concrete signs rather than at speeches.

I look at concrete signs: juniors comment on seniors' MRs, "I don't know" is accepted, an incident leads to learning, not punishment. I quote Westrum's typology (2004) and <span class="term" data-term="psychological-safety">psychological safety</span>, adding that it is not kindness without standards. As a Staff, I model it: I say when I am wrong and I thank whoever corrects me.

**The answer to avoid**: "A healthy culture is a team where everyone gets along." Getting along can hide the lack of useful disagreement, and problems never come up.

**My 30-second answer**:

> "Example: in a healthy team, juniors comment on seniors' MRs, and an incident leads to learning, not punishment. Those concrete signs are what I look at, more than speeches. I talk about psychological safety: being able to say 'I don't know' or 'I was wrong' without risk, while keeping high standards. As a Staff, I model it: I say when I am wrong and I thank whoever corrects me."

**Read next**: [Company culture: Westrum typology](../../knowledge/culture-entreprise.md#westrum-typology), [Company culture: Psychological safety](../../knowledge/culture-entreprise.md#psychological-safety), [Company culture: Just culture](../../knowledge/culture-entreprise.md#just-culture)

## Precise technical questions

### "How do you evolve an API without breaking its consumers?"

**In plain words.** The shop's API returns customer_id, and the team wants to rename it account_id. If I replace the field at once, the mobile app of customers who have not updated breaks. I add the new field next to the old one, I announce the end of the old one, I check who still uses it, then I remove it.

*Also asked as: "Offset or cursor for pagination?", "Should your API accept a slightly malformed request?"*

I list who consumes the API and which guarantees they expect; <span class="term" data-term="hyrum-law">Hyrum's law</span> reminds me that every visible behavior is used by someone. I favor compatible changes. For a breaking change, I do an <span class="term" data-term="expand-contract">expand / contract</span> (Danilo Sato, 2014): I add `account_id` next to `customer_id`, I announce the removal with the `Deprecation` and `Sunset` headers, I track usage of the old field, then I remove it. Contract tests and a SemVer major frame the break; on the client side, I read as a Tolerant Reader (Martin Fowler, 2011).

**The answer to avoid**: "I publish a v2 and warn the teams by email." Some consumers miss the email or depend on an undocumented detail, and their app breaks on the day of the change.

**My 30-second answer**:

> "Example: I want to rename customer_id to account_id in the shop's API. I first list who consumes the API, knowing that every visible behavior ends up used by someone. I add account_id next to customer_id, I announce the removal of the old field with a date in the response headers, and I track its usage. When nobody calls it any more, I remove it, with a major version. On the client side, I only read the fields I need, so that an added field does not break me."

**Read next**: [API: Versioning](../../knowledge/api-rest-async.md#versioning), [API: Tolerant Reader: a client that does not break](../../knowledge/api-rest-async.md#tolerant-reader-a-client-that-does-not-break), [Laws and principles: Hyrum's law](../../knowledge/lois-et-principes.md#hyrums-law), [API: Pagination](../../knowledge/api-rest-async.md#pagination)

### "How do you migrate authentication to OAuth 2.0 or OpenID Connect?"

**In plain words.** Every application at acme.example has its own login form with its own passwords. OAuth 2.0 is for giving an application limited access, OpenID Connect adds the answer to "who is logged in?". I pick the right flow for each type of application, and I migrate one application at a time with a possible rollback.

I separate the two questions: OAuth 2.0 (RFC 6749, 2012) delegates access, OpenID Connect says who is logged in. I list the applications that authenticate today, and I pick the flow per client type: Authorization Code with <span class="term" data-term="pkce">PKCE</span> (RFC 7636, 2015) for a person, Client Credentials between services. Each API validates `iss`, `aud`, `exp` and the signature of the <span class="term" data-term="jwt">JWT</span>. I migrate progressively, with security tests and a rollback, following RFC 9700 (January 2025).

**The answer to avoid**: "OAuth is a login protocol." OAuth alone does not say who the user is, and an application that uses it as proof of identity opens a flaw.

**My 30-second answer**:

> "Example: I migrate about ten applications that each have their own login. I separate two questions: OAuth 2.0 delegates access, OpenID Connect says who is logged in. I list the applications and pick the flow per type: Authorization Code with PKCE for a person who logs in, Client Credentials when a service calls another service. Each API checks in the token who issued it, who it is meant for, its expiry date and its signature. I migrate one application at a time, with security tests and a planned rollback."

**Read next**: [Security: OAuth and OpenID Connect](../../knowledge/securite.md#oauth-and-openid-connect), [Security: Which flow for which client](../../knowledge/securite.md#which-flow-for-which-client), [Security: JWT: what a token looks like](../../knowledge/securite.md#jwt-what-a-token-looks-like), [Tools: Authentication: Auth0, Keycloak](../../knowledge/outils.md#authentication-auth0-keycloak)

### "How do you avoid duplicates when an API receives the same request several times?"

**In plain words.** A customer clicks "Pay", the response takes too long, and the app sends the request again: the customer may be charged twice. A timeout does not mean the server did nothing. The client sends an idempotency key, a unique ID for its request, and the server refuses to process the same key twice.

*Also asked as: "How do you make a `POST` safe to retry?", "What happens if a message arrives twice?"*

A timeout does not mean the server did nothing. For a non-repeatable operation like a payment, I use an <span class="term" data-term="idempotency-key">idempotency key</span> provided by the client, unique per client, stored with a fingerprint of the request and the response. The <span class="term" data-term="unique-constraint">unique constraint</span> in the database decides between two simultaneous requests, not a "look up then insert". For messages, I make the consumer idempotent (Chris Richardson, "Microservices Patterns", 2018). Exercise 4 on the [exercises](exercices.md) page gives the code.

**The answer to avoid**: "I check in the database whether the payment exists, and insert it if not." Two simultaneous requests both pass the check, and the customer is charged twice.

**My 30-second answer**:

> "Example: a customer clicks 'Pay', the response is slow, and the app sends the request again. A timeout does not mean the server did nothing, so I must accept the same request twice without charging twice. The client sends a unique idempotency key, which I store with a fingerprint of the request and the response given. A unique constraint in the database settles two simultaneous requests, not a 'look up then insert'. For messages, I make the consumer able to receive the same message twice with no double effect."

**Read next**: [API: HTTP methods](../../knowledge/api-rest-async.md#http-methods), [Architecture: Idempotency](../../knowledge/architecture.md#idempotency), [API: Delivery guarantees](../../knowledge/api-rest-async.md#delivery-guarantees)

### "How do you keep data consistent across several services?"

**In plain words.** In a shop, the payment succeeds but the stock reservation fails in another service. There is no shared transaction across two databases, so I describe the steps and what to do if one fails: here, refund. That is a saga, and the outbox makes sure the event is published once the database has saved.

*Also asked as: "Explain the CAP theorem", "How do you publish an event without losing it once the database has written?"*

I clarify the business guarantees and the system that is authoritative for each piece of data. I check whether immediate consistency is required or whether <span class="term" data-term="eventual-consistency">eventual consistency</span> is enough. For a distributed operation, I write a <span class="term" data-term="saga-pattern">saga</span> (Garcia-Molina and Salem, 1987) with its states, retries and compensations, and I store the event with the data thanks to the outbox. Example: the payment succeeds but the stock reservation fails; the saga refunds. The CAP theorem (Brewer, 2000, proven in 2002) only applies during a network partition.

**The answer to avoid**: "I use a distributed transaction across both databases." The two services lock each other, and an outage in one stops the other.

**My 30-second answer**:

> "Example: the payment goes through, but the stock reservation fails in another service. I first clarify which system is authoritative for each piece of data, and whether consistency must be immediate or can arrive a few seconds later. For an operation across several services, I write a saga: a sequence of steps with, for each one, the action that undoes it, here the refund. I store the event in the same transaction as the data, that is the outbox, so I do not lose it if the service crashes right after the write. The CAP theorem only forces me to choose between consistency and availability during a network partition."

**Read next**: [Architecture: Orchestrated or choreographed saga](../../knowledge/architecture.md#orchestrated-or-choreographed-saga), [Architecture: Outbox](../../knowledge/architecture.md#outbox), [Architecture: CAP and PACELC](../../knowledge/architecture.md#cap-and-pacelc), [API: The write-then-publish trap](../../knowledge/api-rest-async.md#the-write-then-publish-trap), [Architecture: Payment authorization and capture](../../knowledge/architecture.md#payment-authorization-and-capture)

### "How do you secure an API that exposes sensitive data?"

**In plain words.** A logged-in customer calls /accounts/12345, replaces the number with 12346 and reads someone else's account. Being logged in does not mean being allowed to see everything: that is the BOLA flaw, number one for APIs according to OWASP. I check on the server, for each resource, that the user has the right to it, and I deny by default.

*Also asked as: "What is BOLA?", "RBAC or ABAC?", "A key leaked, what do you do?"*

I identify the sensitive data and who should access it. I separate authentication from authorization: being logged in does not grant access to every resource. Example: `/accounts/12345` where the ID is replaced by another customer's, the <span class="term" data-term="bola">BOLA</span> flaw at the top of the OWASP API Security Top 10 (2023 edition). I check rights on the server side, deny by default, limit the exposed fields, protect secrets and add denial tests. I also review the logs, which often leak more than the API.

**The answer to avoid**: "The API is protected, a valid token is required to call it." The token proves who is calling, not what that person may access, so other customers' accounts stay readable.

**My 30-second answer**:

> "Example: a logged-in customer changes the ID in /accounts/12345 and reads someone else's account. I first identify the sensitive data and who should access it. I separate authentication, knowing who calls, from authorization, knowing what they may access. I check rights on the server for each resource, denying by default, I limit the fields returned, and I write tests that check the denials. I also review the logs, which often leak more data than the API itself."

**Read next**: [Security: The most common API vulnerabilities](../../knowledge/securite.md#the-most-common-api-vulnerabilities), [Security: Where to enforce checks](../../knowledge/securite.md#where-to-enforce-checks), [Security: Modeling permissions: RBAC, ABAC, ReBAC](../../knowledge/securite.md#modeling-permissions-rbac-abac-rebac), [Security: Secrets](../../knowledge/securite.md#secrets)

### "A scanner reports hundreds of flaws in our dependencies: how do you prioritize?"

**In plain words.** The shop's dependency scanner reports 400 alerts, and the team does not know where to start. The severity score alone is not enough: a severe flaw in code that is never called is less urgent than a medium flaw already being exploited. I combine severity, probability of attack and real exposure.

*Also asked as: "What are CVSS, EPSS, KEV?"*

I combine severity (<span class="term" data-term="cvss">CVSS</span>, version 4.0 published in 2023), probability of exploitation (<span class="term" data-term="epss">EPSS</span>, published by FIRST since 2021), reachability of the vulnerable code and real exposure. A CVSS 9 flaw in code that is never called can wait longer than a CVSS 7 flaw with an exploit in the wild. Each action has an owner and a deadline; an ignored alert is written in the scanner configuration with an expiry date. Exercise 10 on the [exercises](exercices.md) page walks through the case.

**The answer to avoid**: "I fix all critical flaws first, by score." The team spends weeks on code that never runs, while a flaw already exploited waits.

**My 30-second answer**:

> "Example: a scanner reports 400 alerts on the shop's dependencies (example number). I combine severity, with the CVSS score, the probability of exploitation, with the EPSS score, whether the vulnerable code is actually called, and real exposure, for instance a service open to the Internet. A flaw scored 9 in code that is never called can wait longer than a flaw scored 7 with an exploit in the wild. Each action has an owner and a deadline. And when I ignore an alert, I write it in the scanner configuration with an expiry date."

**Read next**: [Cybersecurity: Scoring and triaging a vulnerability](../../knowledge/cybersecurite.md#scoring-and-triaging-a-vulnerability), [Package managers: Updating dependencies](../../knowledge/gestionnaires-paquets.md#updating-dependencies), [Cybersecurity: Supply chain attacks](../../knowledge/cybersecurite.md#supply-chain-attacks), [Quality: Time-limited waivers and risk acceptance](../../knowledge/qualite.md#time-limited-waivers-and-risk-acceptance)

### "How do you diagnose an API that becomes slow in production?"

**In plain words.** Every morning, the shop's customers wait three seconds to see their orders. The average looks fine, because it hides slow requests; the p95, the time under which 95% of requests complete, shows them. I find the slow component with metrics and a trace, I change one thing only, and I compare.

*Also asked as: "Why p95 rather than the average?", "A page is slow because of the database, what do you do?"*

I characterize the degradation: since when, on which requests, with which impact, looking at the <span class="term" data-term="p95">p95</span> and not the average. I read the metrics with the RED method (Tom Wilkie, 2015) on the service side and USE (Brendan Gregg, 2012) on the resource side, then a trace to locate the component. I form a hypothesis, check it (`EXPLAIN ANALYZE`, flame graph), change one thing only and compare before and after. Example: three-second requests in the morning, caused by an export that saturates the database.

**The answer to avoid**: "I add servers." If the slowness comes from a database saturated by an export, more servers just send more queries to the same database.

**My 30-second answer**:

> "Example: three-second requests every morning on the order list. I first characterize the degradation: since when, on which requests, with which impact, looking at the p95 and not the average. I look at throughput, errors and duration on the service side, then resource usage, then a trace to find the slow component. I form a hypothesis, check it, for instance with the query's execution plan, and I change one thing at a time. Here, it was an export started in the morning that saturated the database."

**Read next**: [Observability: A dashboard for one service: RED and USE](../../knowledge/observabilite.md#a-dashboard-for-one-service-red-and-use), [Observability: p95 latency](../../knowledge/observabilite.md#p95-latency), [Observability: Finding the cause of a slowdown: profiler and flame graph](../../knowledge/observabilite.md#finding-the-cause-of-a-slowdown-profiler-and-flame-graph), [SQL: Performance](../../knowledge/sql.md#performance), [SQL: Composite index: column order and covering index](../../knowledge/sql.md#composite-index-column-order-and-covering-index)

### "The main database is saturated: should you scale it up (vertical) or spread it out (horizontal)?"

**In plain words.** The shop's database is at 95% CPU, and the team wants to split it into several databases right away. Often, three badly written queries do all the work. I measure first, then I go from the cheapest solution to the most expensive.

I do not choose before measuring: a saturated database is often the victim of a few queries. I look at `pg_stat_statements`, the plans of the most expensive queries, missing indexes, <span class="term" data-term="n-plus-one">N+1</span>, connections and locks. Then I climb the ladder from cheapest to most expensive: fix the queries, a pooler, a cache, a bigger machine, read replicas, partitioning and archiving. <span class="term" data-term="sharding">Sharding</span> comes last, when writes exceed one machine (Martin Kleppmann, "Designing Data-Intensive Applications", 2017).

**The answer to avoid**: "We move to sharding right away." Splitting data across several databases costs months and complicates every query, when a missing index might have been enough.

**My 30-second answer**:

> "Example: the shop's main database saturates at peak hours. I do not choose before measuring: I look at the most expensive queries, their plans, missing indexes, loops that run one query per row, connections and locks. Then I climb from cheapest to most expensive: fix the queries, add a connection pooler, a cache, a bigger machine, read replicas, then archive old data. Sharding, splitting data across several databases, comes last, when writes exceed what a single machine can handle."

**Read next**: [SQL: Scaling a database](../../knowledge/sql.md#scaling-a-database), [SQL: The ladder, from cheapest to most expensive](../../knowledge/sql.md#the-ladder-from-cheapest-to-most-expensive), [SQL: Finding slow queries](../../knowledge/sql.md#finding-slow-queries), [SQL: The N+1 problem](../../knowledge/sql.md#the-n1-problem)

### "How do you deploy a risky change while limiting its impact?"

**In plain words.** acme.example's bank changes its transfer fee calculation. I deploy the new code switched off behind a feature flag, a switch in the configuration, then I turn it on for 1% of customers. If the indicators get worse, I switch it off in seconds.

*Also asked as: "Canary, blue-green or feature flag: which one?", "How do you rename a column in production?"*

I reduce the <span class="term" data-term="blast-radius">blast radius</span>. I separate deploying from enabling with a <span class="term" data-term="feature-flag">feature flag</span> (Pete Hodgson, 2017), then I open in canary steps. I write in advance the indicators to watch, the stop criteria and the rollback procedure. For data, I keep the old and new versions compatible with expand / contract, otherwise the rollback breaks. Example: a new transfer fee calculation, enabled for 1% of customers, compared with the current calculation.

**The answer to avoid**: "We tested it well in staging, we deploy for everyone." A bug staging did not catch hits every customer at once.

**My 30-second answer**:

> "Example: a new transfer fee calculation. I reduce the number of customers affected if things go wrong. I separate deploying from enabling: the code goes to production switched off behind a feature flag, then I turn it on for 1% of customers and compare with the old calculation. I write in advance the indicators to watch, the stop threshold and the rollback procedure. For the database, I keep the old and new schemas compatible during the transition, otherwise the rollback breaks."

**Read next**: [Delivery: Progressive deployment](../../knowledge/livraison.md#progressive-deployment), [Architecture: Separating deploy from release](../../knowledge/architecture.md#separating-deploy-from-release), [SQL: Zero-downtime schema migrations](../../knowledge/sql.md#zero-downtime-schema-migrations), [Quality: Testing a canary deployment](../../knowledge/qualite.md#testing-a-canary-deployment)

## Tool choices

### "How do you choose between RabbitMQ and Kafka, and should you keep both?"

**In plain words.** The shop has to send confirmation emails, and several services need to know that an order was paid. The first case is a task to spread across workers, as in RabbitMQ; the second, a fact several services read, even later, as in Kafka. Both tools can live side by side if the choice rule is written down.

*Also asked as: "Queue or topic?", "How do you know a consumer is lagging?"*

I start from the question the message answers. A task to spread across workers, with retry and an error queue, goes into a queue like RabbitMQ; a fact several services need to know, even later, goes into a log like Kafka (Jay Kreps, "The Log", 2013). I also compare volume, expected ordering and operating cost. Keeping both is reasonable if they serve two needs, provided the choice rule is written in an ADR. I watch the <span class="term" data-term="consumer-lag">consumer lag</span> and the age of the oldest message.

**The answer to avoid**: "Kafka is more modern, we replace RabbitMQ everywhere." I pay for a migration and a heavier tool to run, for simple tasks a queue handled very well.

**My 30-second answer**:

> "Example: the shop sends confirmation emails and publishes 'order paid' for several services. I start from the question the message answers. A task to spread across workers, with retries and an error queue, goes into a queue like RabbitMQ. A fact several services need to know, even later, goes into a log like Kafka. Keeping both is reasonable if they serve two needs, provided the choice rule is written in an ADR, and I watch consumer lag."

**Read next**: [Tools: Why keep both](../../knowledge/outils.md#why-keep-both), [API: Queue or topic](../../knowledge/api-rest-async.md#queue-or-topic), [Tools: Observing a queue's health](../../knowledge/outils.md#observing-a-queues-health)

### "Should you pick a managed service or self-host the tool?"

**In plain words.** The team wants to replace Auth0, which is paid, with Keycloak hosted in its own cluster, because it is free. But a free self-hosted tool costs engineer days in upgrades, on-call and incidents. I compare the total cost over several years, not just the bill.

I compare the <span class="term" data-term="total-cost-ownership">total cost of ownership</span>, not only the bill: a free self-hosted tool costs engineer days in upgrades, on-call and incidents. I ask whether running it sets us apart; if not, a <span class="term" data-term="managed-service">managed service</span> frees the team (Wardley maps, Simon Wardley, 2005). I look at <span class="term" data-term="vendor-lock-in">vendor lock-in</span>, data constraints, and I keep an exit door through a standard. Example: replacing Auth0 with Keycloak in the cluster; I price both over three years, on-call included.

**The answer to avoid**: "Keycloak is free, we save the license." The team then finds out it has to handle security updates and on-call for a critical service, which costs more than the license.

**My 30-second answer**:

> "Example: I am asked to replace Auth0 with Keycloak in our cluster to save the license. I compare the total cost over three years, on-call, upgrades and incidents included, not just the bill. I ask whether running this tool sets us apart from competitors; if not, a managed service frees the team. I also look at the risk of vendor lock-in and data constraints. And I keep an exit door by relying on a standard like OpenID Connect."

**Read next**: [Company culture: Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership), [Company culture: Build, buy or partner](../../knowledge/culture-entreprise.md#build-buy-or-partner), [Company culture: Wardley maps](../../knowledge/culture-entreprise.md#wardley-maps), [Tools: Authentication: Auth0, Keycloak](../../knowledge/outils.md#authentication-auth0-keycloak), [Company culture: Vendor lock-in, a cost to price](../../knowledge/culture-entreprise.md#vendor-lock-in-a-cost-to-price)

### "How do you replace a test tool in place without rewriting everything?"

**In plain words.** The shop has 300 Cypress tests that take 40 minutes and fail one time in five (example numbers). Rewriting everything in Playwright at once would block the team for months. I write new tests in the new tool, migrate old ones by priority, and set an end date for the old tool.

I first measure the current tool's problem (duration, flakiness, maintenance cost) and check on a pilot that the new tool fixes it. Then I migrate progressively: all new tests in the new tool, old ones by priority, the most expensive first. I set an end criterion, because two tools living side by side with no date double the maintenance. Example: 300 Cypress tests taking 40 minutes and failing one time in five, migrated to Playwright with a tracking dashboard.

**The answer to avoid**: "We rewrite the 300 tests before shipping anything." During the rewrite, no new test gets written, and the project drags on.

**My 30-second answer**:

> "Example: 300 Cypress tests that take 40 minutes and fail one time in five (example numbers). I first measure the problem, then I check on a pilot that Playwright really fixes it. Then I migrate progressively: all new tests in the new tool, old ones by priority, the most expensive first. I track progress on a dashboard. I set an end date, because two tools living side by side with no limit double the maintenance."

**Read next**: [Tools: Playwright, Cypress, Selenium](../../knowledge/outils.md#playwright-cypress-selenium), [DevX: Large-scale migrations](../../knowledge/devx.md#large-scale-migrations), [Architecture: Strangler fig](../../knowledge/architecture.md#strangler-fig), [DevX: Proving a tool's value with a pilot](../../knowledge/devx.md#proving-a-tools-value-with-a-pilot)

### "When should you add a cache like Redis, and which risks should you consider?"

**In plain words.** The shop's product page reads the same prices from the database thousands of times a minute. A cache keeps those answers in memory, but it can serve a stale price. The business decides how long a stale price is acceptable, and I plan what happens when the cache goes down.

I only add a cache after measuring an expensive, repeated read, and checking that an index is not enough. The business validates how long stale data is acceptable, which gives the <span class="term" data-term="ttl">TTL</span>. I start from the <span class="term" data-term="cache-aside">cache-aside</span> pattern, I define invalidation, and I test two failures: Redis down, where the service reads the source, and the expiry of a popular key, which triggers a <span class="term" data-term="cache-stampede">cache stampede</span> (Vattani et al., 2015).

**The answer to avoid**: "I add Redis, it will be faster." With no lifetime and no invalidation defined, customers see an old price, and if Redis goes down the service may go down with it.

**My 30-second answer**:

> "Example: the product page reads the same prices thousands of times a minute. I first check that the read is really expensive and repeated, and that an index is not enough. The business validates how long a stale price is acceptable, which gives the lifetime of the cached data. I read the cache first, otherwise the database, then I fill the cache, and I decide how to invalidate it when a price changes. I test two failures: Redis down, where the service reads the database, and the expiry of a very popular key, where a thousand requests hit the database at once."

**Read next**: [Architecture: Where to put a cache](../../knowledge/architecture.md#where-to-put-a-cache), [Architecture: Invalidation and cache stampede](../../knowledge/architecture.md#invalidation-and-cache-stampede), [Tools: Cache: Redis](../../knowledge/outils.md#cache-redis)

### "A team wants to build its dashboards directly on the production database: what do you suggest?"

**In plain words.** The marketing team wants to plug its dashboards directly into the shop's production database. A big analytics query can slow down customers' orders. Depending on the freshness needed, I suggest a read replica, a scheduled export or a stream into a data warehouse.

I understand the need: which indicators, how fresh. A production database is built for <span class="term" data-term="oltp">OLTP</span>, and a big analytics query slows it down for every user. Depending on freshness, I suggest a read-only replica, a scheduled export, or a <span class="term" data-term="cdc">CDC</span> stream into a data warehouse. I pick the simplest option, and I get each indicator defined once, so two dashboards do not show two numbers.

**The answer to avoid**: "I give them read-only access to the production database." Read-only does not mean harmless: a heavy query slows the whole shop down at peak time.

**My 30-second answer**:

> "Example: marketing wants its dashboards on the production database. I first ask which indicators and how fresh: real time, one hour, yesterday. A production database is built for many small transactions, and a big analytics query slows it down for every customer. Depending on freshness, I suggest a read-only replica, a scheduled export, or a stream of changes into a data warehouse. I pick the simplest, and I get each indicator defined once so two dashboards do not show two numbers."

**Read next**: [Data and decisions: Warehouse, lake or lakehouse](../../knowledge/donnees-decision.md#warehouse-lake-or-lakehouse), [Data and decisions: Integrating data: ETL or ELT](../../knowledge/donnees-decision.md#integrating-data-etl-or-elt), [SQL: Read replicas](../../knowledge/sql.md#read-replicas), [Architecture: CQRS](../../knowledge/architecture.md#cqrs)

### "How do you choose an observability tool without getting locked in with a vendor?"

**In plain words.** The shop pays a lot for its monitoring tool, but changing tools would mean changing the code of every service. I separate the two: the code sends its measurements with OpenTelemetry, an open standard, and the tool can change without touching the code. A collector between the two can send to two tools during the transition.

I separate two decisions. Instrumentation lives in the code: I do it with <span class="term" data-term="opentelemetry">OpenTelemetry</span> (CNCF, 2019), so I do not redo it if the tool changes. Storage and display are the tool: I choose it on real usage and on the cost per ingested volume. A collector between the two sends data to two tools during a transition and filters what costs without serving.

**The answer to avoid**: "I pick the most complete tool and use its library everywhere." The day the price goes up, leaving means re-instrumenting every service.

**My 30-second answer**:

> "Example: our observability bill doubles, but every service uses the tool's proprietary library. I separate two decisions. Instrumentation lives in the code: I do it with OpenTelemetry, an open standard, so I do not redo it if the tool changes. Storage and display are the tool, which I choose on real usage and on the cost per volume sent. A collector between the two sends data to two tools during a transition, and filters what costs without serving."

**Read next**: [Observability: OpenTelemetry (OTel)](../../knowledge/observabilite.md#opentelemetry-otel), [Observability: Collector (OTel Collector)](../../knowledge/observabilite.md#collector-otel-collector), [Tools: Observability: Datadog, Prometheus and Grafana, OpenTelemetry](../../knowledge/outils.md#observability-datadog-prometheus-and-grafana-opentelemetry), [Company culture: Vendor lock-in, a cost to price](../../knowledge/culture-entreprise.md#vendor-lock-in-a-cost-to-price)

### "How do you frame technology choices across several teams?"

**In plain words.** At acme.example, each team picks its own tools, and we end up with four different test libraries. I propose a technology radar: a list of tools sorted into rings, like "adopt" or "trial", with written criteria. Any team can propose a tool, and a regular review decides.

*Also asked as: "Who decides a tool is adopted?", "How do you decide a tool is mature enough?"*

I describe a company radar inspired by Thoughtworks' Technology Radar (published since 2010): rings with written criteria, proposals open to every team, a review at a fixed pace. For a tool, I look at the project's age, its maintainers and who runs it in production. I link each entry to an ADR and to the golden paths, so that "adopted" means "supported and tooled".

**The answer to avoid**: "I set the list of allowed tools myself." Teams work around it, and the list ages without anyone challenging it.

**My 30-second answer**:

> "Example: four teams use four different test libraries. I propose a company radar, inspired by Thoughtworks' one: rings like 'adopt', 'trial' or 'hold', with written criteria for each ring. Any team can propose a tool, and a review at a fixed pace decides. To judge maturity, I look at the project's age, its maintainers and who runs it in production. Each entry links to an ADR and to a ready-to-use template, so that 'adopted' means 'supported and tooled'."

**Read next**: [Architecture: Company tech radar](../../knowledge/architecture.md#company-tech-radar), [Tools: Tech radar: Thoughtworks, BYOR, Zalando, AOE, CNCF](../../knowledge/outils.md#tech-radar-thoughtworks-byor-zalando-aoe-cncf), [Tech watch: Why, when and how](../../knowledge/veille.md#why-when-and-how)

## Disqualifying criteria: the mistakes to avoid

These questions test posture more than technique. A single answer on the wrong side is often enough to rule out a Staff candidate.

| Question | Answer that disqualifies | What I say instead | Read next |
|---|---|---|---|
| "What do you do if a team refuses an architecture decision?" | "I am Staff, so the decision must be applied." | I check my assumptions, I make the risks explicit, I get the right person to arbitrate if several teams are affected, then everyone applies the decision, me included ("disagree and commit", Jeff Bezos, 2016), and I write it in an ADR. | [Company culture: Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Architecture: ADR](../../knowledge/architecture.md#adr) |
| "How do you react if you do not know the technical answer?" | Making up an answer, or presenting an assumption as a fact. | I separate what I know from what I assume, and I propose a way to reduce the uncertainty: a measurement, the documentation, a time-boxed <span class="term" data-term="spike">spike</span> (Kent Beck, 1999), a specialist. | [Company culture: Estimating and slicing a feature](../../knowledge/culture-entreprise.md#estimating-and-slicing-a-feature) |
| "How do you handle a technical recommendation that turns out to be wrong?", "Tell me about a failure" | Defending the decision because I made it. | I review it from the facts, I say which assumption was wrong, I correct course and mark the old ADR as superseded. Before a big project, a <span class="term" data-term="pre-mortem">pre-mortem</span> (Gary Klein, 2007) limits this case. I tell the failure with the STAR method and what I have done differently since. | [Incidents: The pre-mortem: imagining failure before starting](../../knowledge/incidents.md#the-pre-mortem-imagining-failure-before-starting), [Architecture: ADR](../../knowledge/architecture.md#adr) |
| "How do you avoid piling up standards and processes?" | One more rule or tool for every problem, without looking at the overall cost. | I ask which risk each rule reduces, I automate objective checks, I keep human processes short, and I remove what no longer serves, after understanding why it was there (Chesterton's fence, 1929). | [Laws and principles: Chesterton's fence](../../knowledge/lois-et-principes.md#chestertons-fence), [DevX: Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates) |
| "How do you show you have Staff-level impact?" | Counting lines of code, meetings or documents. | I start from an initial problem with numbers, explain the decisions and their adoption by the teams, then the measured results, kept apart from expected benefits. I keep a log of my achievements ("brag document", Julia Evans, 2019). | [Delivery: Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora), [Company culture: Staff+ archetypes](../../knowledge/culture-entreprise.md#staff-archetypes) |

## The 3 things a Staff Engineer does all the time

1. **Clarify problems and make the right technical decisions**: before adding a cache to display a balance, I check how fresh the business needs it and what a stale amount costs. Teams keep an explicit reasoning they can reuse.
2. **Help several teams progress without becoming their mandatory checkpoint**: rather than approving each pipeline, I provide a common template, clear criteria and reusable tests.
3. **Check that changes really create value**: after quality gates arrive, I look at whether major defects go down, and whether pipeline duration and false positives stay acceptable.

## A simple structure for answering out loud

For almost every question, I follow this thread:

1. **Problem**: who faces which difficulty, with which impact?
2. **Constraints**: security, deadline, reliability, cost, dependencies.
3. **Options**: which solutions, with which trade-offs?
4. **Decision**: why this option?
5. **Execution**: how to test, deploy, support or roll back?
6. **Result**: how do I check the situation improved?
7. **Wider benefits**: what the approach improves beyond the immediate problem.

When the question asks for a story ("tell me about a time when..."), I tell it with the <span class="term" data-term="star-method">STAR method</span>: the situation, the task that was mine, the action I took myself, the result with a number. I favor cases I lived; if I have none, I present the scenario as hypothetical and explain my reasoning.

**Read next**: [Company culture: Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Company culture: Pyramid principle](../../knowledge/culture-entreprise.md#pyramid-principle)

## Measuring success

I know my preparation works when my answers become concrete, not when I have read the whole page. Before starting, I write down a baseline: I record myself answering ten random questions, and I count how many answers contain a lived story and a number. I take the same measure, on ten other questions, two weeks later. The guard metric is duration: an answer longer than three minutes loses the interviewer, even if it is right.

| Solution | Success indicator (<span class="term" data-term="sli">SLI</span>) | Likely <span class="term" data-term="slo">SLO</span> | Likely <span class="term" data-term="sla">SLA</span> |
|---|---|---|---|
| one lived story prepared per theme | share of this page's themes for which I have a written STAR story | at least 9 themes out of 11 | n/a: no external contract |
| answering with the oral structure | share of recorded answers that give a result with a number | at least 7 answers out of 10 | n/a: no external contract |
| rereading the linked Knowledge section | share of technical questions where I name the mechanism and its cost without my notes | at least 8 out of 10 | n/a: no external contract |
| practicing the live exercises | number of exercises done out loud, timed | all 13 exercises at least once before the interview | n/a: no external contract |
| keeping answers short | median duration of a recorded answer | between 1 min 30 and 3 min | n/a: no external contract |

[Take with caution: example orders of magnitude, to adjust to the interview format]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Reciting the method**: I answer in the conditional ("I would") to a question that asks for a story. | The interviewer hears no proof that I have done it before. | I prepare one lived story per theme and tell it with STAR ([oral structure](#a-simple-structure-for-answering-out-loud)). |
| **Saying "we"**: I tell what the team did without saying my part. | My personal impact stays invisible. | I say what I decided, did or unblocked myself, then the collective result ([Staff impact](#disqualifying-criteria-the-mistakes-to-avoid)). |
| **Imposing through the title**: I answer that as a Staff, my decision applies. | It is a disqualifying criterion: the role relies on influence, not authority. | I show how I get decisions made and how I commit even when I am not followed ([influence](#how-do-you-build-influence-without-formal-authority)). |
| **Quoting without explaining**: I name Conway, Goodhart or DORA without saying what it changes. | The quote sounds like a learned answer. | I give the idea in one sentence, an example, then its limit ([decisions](#how-do-you-choose-between-two-technically-viable-architectures)). |
| **Promising without a baseline**: I announce "we gained 30%" with no starting measure. | The first follow-up question brings the number down. | I quote a baseline, the same measure after and a guard metric ([measuring](#how-do-you-measure-the-effectiveness-of-a-quality-initiative)). |
| **Becoming the mandatory checkpoint**: I describe a role where every decision goes through me. | The interviewer hears a bottleneck, not a Staff. | I describe the framework that lets teams decide on their own ([autonomy](#how-do-you-avoid-becoming-a-mandatory-checkpoint-for-every-technical-decision)). |
| **Skipping framing questions**: in an exercise, I propose a solution right after the statement. | I answer a problem the interviewer did not ask. | I ask two or three questions (volume, teams, what exists) before proposing ([exercises](exercices.md)). |
