# Software Architect interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: software architect, solution architect, Staff Engineer, tech lead, senior developer aiming for an architect role.
    - **Uses**: I prepare an architect interview and I want the list of recurring questions, theme by theme; I look for the outline of an answer to "monolith or microservices?" before rereading the full section; I prepare a lived decision to tell, with its rejected options and its trade-off; I review the night before a whiteboard design exercise.

This page lists, theme by theme, the questions asked to a software architect, as the interviewer phrases them. For each one, I give a short first-person answer outline, then a **Read next** line pointing to the Knowledge sections where the full answer is explained with its examples.

How I use it:

1. I read the outline out loud, without looking further;
2. I open the linked section to fill what I am missing (definitions, numbers, examples);
3. I prepare a lived story that illustrates the question: the context, the rejected options, the trade-off I accepted and what the decision gave. The interviewer expects "I did", not "I would";
4. for the whiteboard exercise (system design, ADR, C4, saga, capacity estimation, threat modeling), I practice with [the live exercises](exercices.md).

The role is about <span class="term" data-term="trade-off">trade-offs</span> between <span class="term" data-term="quality-attribute">quality attributes</span> (performance, availability, security, cost, evolvability) at the scale of several teams, not about picking a library. It overlaps with the Staff Engineer role (cross-team decisions, ADRs, influence without authority): the [Staff Engineer page](../staff-engineer/questions.md) stresses adoption and supporting teams, this one design and distributed systems.

## The architect's role and stance

### "What sets a software architect apart from a tech lead or a Staff Engineer?"

**In plain words.** At acme.example, the billing service and the customer portal each compute "active subscription" their own way, so a customer who paid sees "expired". Each team's tech lead ships their own service; the architect gets one owner decided for everyone. The architect's deliverable is a written decision that holds without them.

- I start from scope and horizon: the tech lead owns the design and delivery of one team, over the sprint; the architect owns consistency across several teams, over several years.
- The architect's deliverable is not code but explicit decisions, with their trade-offs, and rules teams apply without them.
- My example: two services compute "active subscription" differently; I get the team to settle which one is the <span class="term" data-term="source-of-truth">source of truth</span>, I write an <span class="term" data-term="adr">ADR</span>, and a <span class="term" data-term="fitness-function">fitness function</span> then checks that no service recomputes the state.
- I acknowledge the overlap: Will Larson, "Staff Engineer" (2021), makes the architect one of the Staff Engineer archetypes. I ask what the role really expects.

**The answer to avoid**: "The architect is the best developer, the one who codes the hard parts." The interviewer hears a bottleneck who decides alone, not someone who keeps several teams consistent.

**My 30-second answer**:

> "The tech lead answers for the design and delivery of one team, over a few sprints; the architect answers for consistency across several teams, over several years. For example, if two services compute 'active subscription' differently, I get the source of truth decided, I write an ADR, a short decision record, and an automated test then checks that no service recomputes that state. So my deliverable is not code but explicit decisions that teams apply without me. I also acknowledge the overlap with the Staff Engineer: Will Larson makes the architect one of the archetypes of that role. So I ask what the role really expects."

**Read next**: [Staff+ archetypes](../../knowledge/culture-entreprise.md#staff-archetypes), [Two tracks: expertise and management](../../knowledge/culture-entreprise.md#two-tracks-expertise-and-management), [ADR](../../knowledge/architecture.md#adr), [Software, solution and enterprise architects](../../knowledge/culture-entreprise.md#software-solution-and-enterprise-architects)

### "Software, solution and enterprise architect: what are the differences?"

**In plain words.** acme.example wants to offer pay-in-three-installments in its shop. The enterprise architect asks whether the company already has that capability, the solution architect chooses between a provider and an in-house build, the software architect decides how the code plugs in. Three questions, three levels, one project.

- I tell them apart by the question each one answers: how this system is built (software), how to meet this business need by assembling systems (solution), which systems the organization needs for its strategy (enterprise).
- The enterprise architect works with a <span class="term" data-term="capability-map">capability map</span> and frameworks such as TOGAF (The Open Group, 10th edition in 2022); they spot gaps and duplicates.
- I show the three levels on a single project, like pay in three installments: existing capability or not, provider or in-house build, then integration behind a single adapter.
- I say which of the three levels I practice most and who I rely on for the others.

**The answer to avoid**: "It's the same job, only the title changes with the company." I show that I don't know which level I work at, nor whom I rely on for the others.

**My 30-second answer**:

> "I tell them apart by the question each one answers. The software architect: how this system is built. The solution architect: how to meet a business need by putting systems together. The enterprise architect: which systems the organization needs for its strategy, with a capability map, the list of what the company knows how to do, to spot gaps and duplicates. On pay-in-three, that gives: does the capability exist, provider or in-house build, then integration behind a single adapter. I then say which of the three levels I practice most, and whom I rely on for the others."

**Read next**: [Map of scales](../../knowledge/architecture.md#map-of-scales), [Urbanizing the information system](../../knowledge/architecture.md#urbanizing-the-information-system), [Reference frameworks](../../knowledge/architecture.md#reference-frameworks), [Build, buy or partner](../../knowledge/culture-entreprise.md#build-buy-or-partner), [Software, solution and enterprise architects](../../knowledge/culture-entreprise.md#software-solution-and-enterprise-architects)

### "How do you stay technically credible without coding every day?"

**In plain words.** grace, an architect at acme.example, no longer takes sprint tickets, otherwise the team would wait for her. She codes a two-day prototype to test an option, reads selected merge requests and attends postmortems, the incident reviews. She codes where it serves her decisions, not on the critical path.

- I do not code on a team's critical path: I would become a bottleneck. I code where it serves my decisions: a <span class="term" data-term="prototype">prototype</span>, a <span class="term" data-term="spike">spike</span>, a tool that checks an architecture rule.
- I read code every week through targeted reviews, and I take part in <span class="term" data-term="postmortem">postmortems</span>, where the real architecture drifts from the diagram.
- I translate both ways, from the cost of a technical choice for management to the business constraint for the team: Gregor Hohpe's elevator ("The Software Architect Elevator", 2020).
- I keep a short, regular tech watch aimed at my next decisions, and I say "I don't know, I'll check" when that is the case.

**The answer to avoid**: "I keep taking tickets like the other developers." I become the team's bottleneck, and my tickets stay blocked during my meetings.

**My 30-second answer**:

> "I don't code on a team's critical path, otherwise the team waits for me. I code where it serves my decisions: a prototype or a spike, a short throwaway experiment, to check that an option holds, or a tool that checks an architecture rule. I read code every week through targeted reviews, and I attend postmortems, because that is where the real architecture drifts from the diagram. I keep a short watch focused on my next decisions. And when I don't know, I say 'I don't know, I'll check'."

**Read next**: [Tech watch: architect](../../knowledge/veille.md#architect), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Estimating and slicing a feature](../../knowledge/culture-entreprise.md#estimating-and-slicing-a-feature), [Splitting my time and showing impact](../../knowledge/culture-entreprise.md#splitting-my-time-and-showing-impact)

## Requirements and quality attributes

### "The business wants a 'fast and reliable' system: how do you turn a vague need into architecture requirements?"

**In plain words.** The business side of the acme.example shop asks for a "fast" site. ada translates: 500 people check their order at the same time, and 99 pages out of 100 load in under 300 ms (example numbers). An adjective cannot be tested, a number can.

- I turn each adjective into a <span class="term" data-term="quality-attribute-scenario">measurable scenario</span> in six parts: "fast" becomes "500 users check their order, the page answers in under 300 ms at the <span class="term" data-term="p99">p99</span>".
- I get the numbers approved by those who pay for them, showing what each level costs.
- I sort the scenarios in a <span class="term" data-term="utility-tree">utility tree</span>, rated by business importance and technical difficulty: the important and difficult ones drive the architecture.
- I reread the ISO/IEC 25010 list (2023 revision) so as not to forget a quality family.

**The answer to avoid**: "We'll pick high-performance technologies so it's fast." Nobody can tell whether the goal is met, and we may pay for an architecture ten times too expensive.

**My 30-second answer**:

> "I turn every adjective into a measurable scenario. For example, 'fast' becomes: 500 users check their order, the page answers in under 300 ms at p99, meaning for 99 requests out of 100; these numbers are examples. I get the numbers approved by those who pay for them, showing what each level costs. I then sort the scenarios in a utility tree, rated by business importance and technical difficulty: the most important and hardest ones drive the architecture. I reread the ISO/IEC 25010 list so I don't forget a quality family, like security or maintainability."

**Read next**: [Quality scenarios, utility tree and ATAM](../../knowledge/architecture.md#quality-scenarios-utility-tree-and-atam), [What quality means: ISO/IEC 25010](../../knowledge/qualite.md#what-quality-means-isoiec-25010)

### "How do you trade off between conflicting quality attributes?"

**In plain words.** In the shop, a cache makes the product page faster, but it can show a price that is five minutes old. That is fine for the catalog, not for payment. Everything is a trade-off, and I decide operation by operation, with the ranking the business approved.

- I assume everything is a trade-off: <span class="term" data-term="availability">availability</span> costs money, a cache that cuts <span class="term" data-term="latency">latency</span> serves stale data.
- I decide with the scenario ranking approved by the business, not with my preferences, and I price each option in euros and risk.
- I do not make one trade-off for the whole system: a catalog accepts <span class="term" data-term="eventual-consistency">eventual consistency</span>, a payment does not.
- I write the trade-off and the threshold that should trigger a review; the ATAM method (Software Engineering Institute, 2000) calls these decisions tradeoff points.

**The answer to avoid**: "I pick the fastest and most reliable solution." No option wins everywhere, and the interviewer hears that I don't see what I'm giving up.

**My 30-second answer**:

> "I start from the idea that everything is a trade-off: availability costs money, a cache that cuts waiting time serves stale data. I decide with the scenario ranking the business approved, not with my preferences, and I price each option in money and in risk. I don't decide once for the whole system: a catalog accepts a price that updates a few seconds late, a payment does not. I write down the trade-off and the threshold that should trigger a review; the ATAM method calls these decisions tradeoff points."

**Read next**: [Quality scenarios, utility tree and ATAM](../../knowledge/architecture.md#quality-scenarios-utility-tree-and-atam), [Strong or eventual consistency](../../knowledge/architecture.md#strong-or-eventual-consistency), [Presenting a technical trade-off in business terms](../../knowledge/culture-entreprise.md#presenting-a-technical-trade-off-in-business-terms)

### "How do you estimate the capacity you need?", "How many servers for one million daily active users?"

**In plain words.** acme.example expects one million daily active users. A day has about 100,000 seconds, so one million actions a day is about ten per second on average. A back-of-the-envelope calculation on the whiteboard is enough to tell one database from fifty servers.

- I do a <span class="term" data-term="back-of-envelope">back-of-the-envelope calculation</span> on the board: a day is about 100,000 seconds, so one million actions a day is about ten per second on average.
- I apply a peak factor, split reads and writes, estimate storage over the retention period, then Little's law (John Little, 1961) gives me the number of requests in flight.
- I compare with known orders of magnitude ("Latency Numbers Every Programmer Should Know", Jeff Dean, around 2009) to know whether one database is enough.
- I then validate with a <span class="term" data-term="load-test">load test</span>: a mental calculation stays a hypothesis.

**The answer to avoid**: "I'd use Kubernetes with autoscaling, it will adapt." I gave no number, so I don't know whether a single database is enough or whether the bill will explode.

**My 30-second answer**:

> "I do a back-of-the-envelope calculation, out loud. One million users doing ten actions each per day, as an example, is ten million actions; a day has about 100,000 seconds, so about a hundred requests per second on average. I apply a peak factor, I split reads and writes, and I estimate storage over the retention period. Little's law, throughput times response time, gives me the number of requests in flight at once. I then compare with well-known orders of magnitude to see whether one database is enough, and I validate with a load test, because a mental calculation is still a hypothesis."

**Read next**: [Orders of magnitude](../../knowledge/architecture.md#orders-of-magnitude), [Average and peak QPS](../../knowledge/architecture.md#average-and-peak-qps), [Little's law](../../knowledge/architecture.md#littles-law), [And the database](../../knowledge/architecture.md#and-the-database)

### "How do you approach a system design exercise?"

**In plain words.** ada is asked to design a URL shortener in 45 minutes. She first asks questions: how many links per day, how many clicks, how long we keep them. Then she draws the simplest version, and only then the scaling.

- I first clarify the needs and the quality attributes, then I state my assumptions and the orders of magnitude.
- I draw the simplest version that meets the need, each arrow with a verb and a protocol, and only then the scaling.
- I name the rejected option for each strong choice and I say what I would not do.
- I end with the limits: the points of failure, what breaks first at ten times the load, what I would measure.

**The answer to avoid**: "I start by drawing Kafka, Redis and Kubernetes." I answer a problem I haven't understood, and the interviewer sees no reasoning.

**My 30-second answer**:

> "I start by clarifying the needs and quality attributes, for a URL shortener for example: how many links created, how many clicks, what wait is acceptable. I state my assumptions and the orders of magnitude. I draw the simplest version that meets the need, each arrow with a verb and a protocol, and only then the scaling. At each strong choice, I name the option I ruled out. I finish with the limits: the points of failure, what breaks first at ten times the load, and what I would measure."

**Read next**: [Estimating capacity](../../knowledge/architecture.md#estimating-capacity), [Resilience](../../knowledge/architecture.md#resilience), [the live exercises](exercices.md), [Example: a URL shortener](../../knowledge/architecture.md#example-a-url-shortener)

## Architecture styles and decomposition

### "Monolith, modular monolith or microservices: how do you choose?", "What is a distributed monolith?"

**In plain words.** acme.example has two teams and one shop. Splitting it into twenty microservices turns function calls into network calls that fail. A modular monolith, a single application whose modules are separated by checked boundaries, is enough as long as no team needs to ship on its own.

- I choose based on the number of teams and their need for independence, not on code size or fashion.
- By default, a <span class="term" data-term="modular-monolith">modular monolith</span> whose boundaries are checked automatically; I extract a <span class="term" data-term="microservice">microservice</span> for a measurable reason (delivery pace, scaling, isolation).
- Microservices turn function calls into network calls that fail, and data that no longer fits in one transaction. The worst outcome is the <span class="term" data-term="distributed-monolith">distributed monolith</span>, which adds up the flaws of both.
- I quote "Monolith First" (Martin Fowler, 2015) and I write down the signals that will trigger an extraction.

**The answer to avoid**: "Microservices are the modern standard." I build a distributed monolith: services that must ship together, with network failures on top.

**My 30-second answer**:

> "I choose by the number of teams and their need for independence, not by code size or fashion. By default, I start with a modular monolith, a single application whose module boundaries are checked by an automated test. I extract a microservice for a measurable reason: a team slowed down by the others' release pace, a part that must scale on its own, or an isolation need. The worst outcome is the distributed monolith: services that must ship together, with network failures on top. I quote Martin Fowler's 'Monolith First', and I write down in advance the signals that will trigger the extraction."

**Read next**: [Which style to choose](../../knowledge/architecture.md#which-style-to-choose), [Modular monolith](../../knowledge/architecture.md#modular-monolith), [Microservices](../../knowledge/architecture.md#microservices), [Lewis and Fowler, "Microservices" (2014)](../../knowledge/textes-fondateurs.md#lewis-and-fowler-microservices-2014)

### "How do you split a system into modules or services?", "How do you break up a monolith?"

**In plain words.** In the shop, a "product" is not the same thing for the catalog (photos, description) and for the warehouse (weight, location). If a single `Product` object serves both, every change for one breaks the other. I split where the meaning of words changes.

- I split neither by technical layer nor by table: I split where the business language changes.
- I bring business and developers into an <span class="term" data-term="event-storming">event storming</span> workshop: a "product" does not mean the same thing to the catalog and to the warehouse, each meaning becomes a <span class="term" data-term="bounded-context">bounded context</span>.
- I draw the <span class="term" data-term="context-map">context map</span> (Eric Evans, "Domain-Driven Design", 2003) to decide who adapts to whom.
- A context is not necessarily a service; to leave a monolith, I start with the easiest and least risky context, then the strangler fig.

**The answer to avoid**: "One service per table, or a front service, a back service and a database service." Every feature then touches several services, and teams have to ship together.

**My 30-second answer**:

> "I don't split by technical layer or by table: I split where the business language changes. I bring business people and developers into an event storming workshop, where we stick the business events on the wall in order. We quickly see that a 'product' does not mean the same thing to the catalog and to the warehouse: each meaning becomes a bounded context, an area where each word has one meaning. I then draw the context map to decide who adapts to whom. A context is not necessarily a service, and to get out of a monolith, I start with the easiest and least risky context, using the strangler fig."

**Read next**: [Splitting the system](../../knowledge/architecture.md#splitting-the-system), [Event storming](../../knowledge/architecture.md#event-storming), [Context map](../../knowledge/architecture.md#context-map), [Strangler fig](../../knowledge/architecture.md#strangler-fig)

### "Hexagonal architecture, clean architecture: when are they worth their cost?"

**In plain words.** In the shop, the rule "we never pay for a cancelled order" lives in a `PayOrder` class that knows neither the database nor the payment provider. Changing provider means writing a new adapter without touching the rule. It is worth it for rich rules, not for a form that writes rows.

- I open with an example, not a definition: in a shop, the rule "a cancelled order is never paid" lives in a `PayOrder` class that knows neither the database nor the payment provider.
- It declares what it needs through interfaces, the ports ("charge this amount", "save the order"). Adapters implement them: the provider's API, Postgres, and a <span class="term" data-term="fake-object">fake</span> in tests (Alistair Cockburn, ports and adapters, 2005). It is <span class="term" data-term="dependency-inversion">dependency inversion</span> applied to a whole service.
- They are worth it when the rules are rich and will live long, or when a technology is going to change: I test the cancellation rule in milliseconds, and changing provider means a new adapter without touching `PayOrder`.
- They are worth nothing for a service that reads and writes rows with no rule: interfaces and conversions for nothing.
- I apply them to the business core only, and have the dependency rule checked by an automated test.

**The answer to avoid**: "I apply it everywhere, it's best practice." A service with no rules ends up with interfaces and mappings that slow everyone down for nothing.

**My 30-second answer**:

> "I take an example: in a shop, the rule 'we never pay for a cancelled order' lives in a `PayOrder` class that knows neither the database nor the payment provider. It declares what it needs through interfaces, the ports, and adapters implement them: the provider's API, Postgres, or a fake object in tests. I test the cancellation rule in milliseconds, and changing provider means writing a new adapter. It is worth its cost when the rules are rich and will live long. For a service that reads and writes rows with no rules, I don't apply it: it would be interfaces for nothing."

**Read next**: [Hexagonal and clean architecture](../../knowledge/architecture.md#hexagonal-and-clean-architecture), [D: dependency inversion](../../knowledge/principes-conception.md#d-dependency-inversion), [Fitness functions](../../knowledge/architecture.md#fitness-functions)

### "When should you choose an event-driven architecture?", "What happens if a message arrives twice?"

**In plain words.** When an order is paid, the warehouse prepares the parcel, billing issues the invoice and the mail service notifies ada. The orders service publishes one fact, "order paid", and each one reacts without the orders service waiting for them. But the message can arrive twice, so each consumer must ignore the duplicate instead of shipping two parcels.

- I choose <span class="term" data-term="domain-event">domain events</span> when several services react to the same fact, or when the sender must not depend on their availability. I keep a synchronous call when the caller needs the answer to continue.
- <span class="term" data-term="choreography">Choreography</span> for independent reactions, orchestration for a multi-step process with cancellations, like a saga.
- A broker delivers at least once: I make each consumer idempotent, I plan a <span class="term" data-term="dead-letter-queue">dead letter queue</span> and I publish through the outbox.
- I make the flow observable end to end, otherwise nobody knows where an order stands.

**The answer to avoid**: "The broker guarantees each message arrives exactly once." In practice delivery is "at least once", and a duplicate ships two parcels or bills twice.

**My 30-second answer**:

> "I choose business events when several services react to the same fact, like 'order paid' triggering packing, the invoice and the email, or when the sender must not depend on their availability. I keep a synchronous call when the caller needs the answer to continue. A broker, the software that carries the messages, delivers at least once: I make every consumer idempotent, meaning it ignores a message it already handled, and I plan a dead letter queue for those that keep failing. I publish with the outbox so no event is lost. Finally, I make the flow observable end to end, otherwise nobody knows where an order stands."

**Read next**: [Event-driven architecture](../../knowledge/architecture.md#event-driven-architecture), [Queue or topic](../../knowledge/api-rest-async.md#queue-or-topic), [Delivery guarantees](../../knowledge/api-rest-async.md#delivery-guarantees), [Idempotency](../../knowledge/architecture.md#idempotency)

### "Serverless, containers or virtual machines: how do you choose?"

**In plain words.** acme.example builds a PDF report a few times a day, and runs its orders API all the time. The report fits serverless, code the provider runs on demand and bills per execution; the API fits better in a container. I choose by load profile, not by fashion.

- I start from the load profile: <span class="term" data-term="serverless">serverless</span> for rare or spiky event-driven load; <span class="term" data-term="container">containers</span> for a service that runs all the time; a virtual machine for software or a license that requires one.
- I weigh the limits: <span class="term" data-term="cold-start">cold start</span>, maximum execution time, coupling to the provider.
- I compare the <span class="term" data-term="total-cost-ownership">total cost of ownership</span>, operating skills included: a Kubernetes platform needs a team that knows how to run it.
- I keep <span class="term" data-term="stateless">stateless</span> services, configured through the environment ("The Twelve-Factor App", Adam Wiggins, 2011), so I can change my mind.

**The answer to avoid**: "Everything serverless, we only pay for what we use." A service called all the time then costs more, suffers cold starts and hits the maximum execution time.

**My 30-second answer**:

> "I start from the load profile. Serverless fits rare or spiky load, triggered by events, like a report built a few times a day. Containers fit a service that runs all the time, like an orders API, and a virtual machine fits software or a license that requires one. I weigh the limits, cold start, maximum execution time, provider coupling, and I compare the total cost, operations skills included: a Kubernetes platform needs a team that knows how to run it. I keep services stateless, configured through the environment, so I can change my mind."

**Read next**: [Serverless](../../knowledge/architecture.md#serverless), [Autoscaling and serverless: HPA, KEDA, Knative, Karpenter](../../knowledge/kubernetes-echelle.md#autoscaling-and-serverless-hpa-keda-knative-karpenter), [Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership)

## Distributed systems and data

### "What does the CAP theorem say, and how do you use it?", "Strong or eventual consistency for a bank balance, and for a like counter?"

**In plain words.** A cut cable separates a bank's two data centers. During the outage, each side chooses: refuse withdrawals (consistent) or accept them at the risk of a wrong balance (available). For a like counter, showing 1,203 instead of 1,205 bothers nobody.

- CAP (Eric Brewer, 2000, proven by Gilbert and Lynch in 2002): during a <span class="term" data-term="network-partition">network partition</span>, a distributed system chooses between consistency and availability. "Two out of three" is misleading: the partition is not optional.
- Outside failures, PACELC (Daniel Abadi, 2012) adds the trade-off between latency and consistency.
- I reason per operation: a bank balance wants <span class="term" data-term="strong-consistency">strong consistency</span>, a like counter accepts eventual consistency.
- I translate into settings: read and write <span class="term" data-term="quorum">quorums</span>, read from the leader or from a replica.

**The answer to avoid**: "CAP means picking two properties out of three." A network partition is not a choice, it happens, and the interviewer knows the formula is misleading.

**My 30-second answer**:

> "CAP says that during a network partition, meaning when servers can no longer talk to each other, a distributed system chooses between consistency and availability. The 'two out of three' formula is misleading, because the partition is not optional. Outside failures, PACELC adds another trade-off, between latency and consistency. So I reason per operation: a bank balance needs strong consistency, a like counter accepts eventual consistency. I translate it into concrete settings: how many copies must confirm a read or a write, reading from the primary server or from a replica."

**Read next**: [CAP and PACELC](../../knowledge/architecture.md#cap-and-pacelc), [Strong or eventual consistency](../../knowledge/architecture.md#strong-or-eventual-consistency), [Replication and quorum](../../knowledge/architecture.md#replication-and-quorum), [The eight fallacies](../../knowledge/architecture.md#the-eight-fallacies)

### "How do you choose a database?"

**In plain words.** The team-core team wants MongoDB to store product sheets with varying attributes. Postgres with a JSONB column, JSON stored and indexed in a table, covers that need, with transactions on top. Every extra database is one more technology to back up, monitor and fix at night.

- I start from access patterns and volumes, not from a technology name.
- By default, a <span class="term" data-term="relational-database">relational database</span>: transactions, constraints, a technology everyone knows how to run; with <span class="term" data-term="jsonb">JSONB</span>, it covers many "document" needs.
- I add another family (key-value, document, wide-column, graph, search) only for a pattern the relational one serves badly, and I feed it through <span class="term" data-term="cdc">CDC</span> rather than a dual write.
- I quote the innovation tokens of "Choose Boring Technology" (Dan McKinley, 2015): each extra database costs in operations.

**The answer to avoid**: "I'll take MongoDB, it's more flexible and it scales." I choose on reputation, with no access pattern or volume, and the team pays for one more database to run.

**My 30-second answer**:

> "I start from access patterns and volumes, not from a technology name. By default, I take a relational database: transactions, constraints, and everyone knows how to run it; with JSONB it also covers many document-style needs. I add another family, key-value, search or graph, only for a pattern the relational database serves badly, for example a full-text search that tolerates typos. I then feed it with CDC, capturing the database's changes, rather than with a dual write in the code. Every extra database costs in operations: that is the idea of Dan McKinley's 'Choose Boring Technology'."

**Read next**: [Choosing the type of database](../../knowledge/architecture.md#choosing-the-type-of-database), [One database per service](../../knowledge/architecture.md#one-database-per-service), [Exercise 2: the catalog ADR](exercices.md)

### "Your database is saturated, what do you do?", "Vertical or horizontal: how do you decide?"

**In plain words.** The acme.example shop database hits 90% CPU every evening. Before talking about sharding, splitting the data across several databases, ada looks at the slow queries: a missing index often explains everything. I climb the ladder from cheapest to most expensive.

- I clear up the ambiguity: "vertical" and "horizontal" talk about the machine or the data.
- I start from the numbers (volume, write throughput, read share, growth) and climb the ladder from cheapest to most expensive: queries and indexes, a <span class="term" data-term="vertical-scaling">bigger machine</span>, <span class="term" data-term="read-replica">read replicas</span> while handling <span class="term" data-term="replication-lag">replication lag</span>, table partitioning.
- <span class="term" data-term="sharding">Sharding</span> comes last: it is almost irreversible, the key freezes the possible queries. I then compare it with <span class="term" data-term="distributed-sql">distributed SQL</span>.
- I write the decision with the signal that would trigger the next step.

**The answer to avoid**: "We shard the database." It is nearly irreversible, the shard key freezes the possible queries, when an index might have been enough.

**My 30-second answer**:

> "I first clear up the ambiguity: 'vertical' and 'horizontal' can talk about the machine or the data. I start from the numbers: volume, write throughput, read share, growth. Then I climb the ladder from cheapest to most expensive: queries and indexes, a bigger machine, read replicas while handling their lag, table partitioning. Sharding comes last, because it is nearly irreversible: the key freezes the possible queries, and I then compare it with distributed SQL. I write the decision down with the signal that would trigger the next step."

**Read next**: [Scaling a database](../../knowledge/sql.md#scaling-a-database), [Two meanings of "vertical" and "horizontal"](../../knowledge/sql.md#two-meanings-of-vertical-and-horizontal), [Sharding, last](../../knowledge/sql.md#sharding-last)

### "How do you keep data consistent across several services without a distributed transaction?", "How do you publish an event without losing it once the database has written?"

**In plain words.** A shop order reserves stock, charges the card and creates the shipment, in three services. If the charge fails, the stock must be released: that is a saga, a series of steps that each have their undo. And to publish "order created" without losing it, I write the message in the same transaction as the order, in an outbox table.

- I separate what must be true at every instant (in one service, a <span class="term" data-term="db-transaction">local transaction</span>) from what can converge later (a saga).
- Saga (Garcia-Molina and Salem, 1987): each step has a <span class="term" data-term="compensation">compensation</span>; beyond three or four steps, I prefer orchestration, which keeps the state in one place.
- I write each message through the <span class="term" data-term="outbox-pattern">outbox</span>, delivered at least once, handled by an <span class="term" data-term="idempotent-consumer">idempotent consumer</span>.
- I rule out <span class="term" data-term="two-phase-commit">two-phase commit</span> between services: it blocks everyone as soon as one participant stops answering.

**The answer to avoid**: "I use a distributed transaction with two-phase commit." As soon as one participant stops answering, all the others stay blocked holding their locks.

**My 30-second answer**:

> "I separate what must be true at every moment, which I keep in a single service with a local transaction, from what can converge later, with a saga. A saga is a series of steps that each have a compensation: if the payment fails, I release the reserved stock. Beyond three or four steps, I prefer orchestration, which keeps the state in one place. To lose no event, I write the message in the same transaction as the data, in an outbox table, then a process publishes it, delivered at least once to an idempotent consumer. I rule out two-phase commit between services, which blocks everyone as soon as one participant stops answering."

**Read next**: [Orchestrated or choreographed saga](../../knowledge/architecture.md#orchestrated-or-choreographed-saga), [Outbox](../../knowledge/architecture.md#outbox), [The write-then-publish trap](../../knowledge/api-rest-async.md#the-write-then-publish-trap), [Exercise 5: the order saga](exercices.md), [Payment authorization and capture](../../knowledge/architecture.md#payment-authorization-and-capture)

### "Two customers book the last slot at the same time, what happens?"

**In plain words.** ada and grace click the hairdresser's last slot in the same second. Both read "free", both write, so two bookings for one chair. Only the database can settle it, with an atomic write or a constraint.

- I show the read, decide, write timeline: both read "free", both write, so two bookings.
- I protect in the database, not in the code nor in the cache: an atomic `UPDATE ... WHERE seats_left > 0`, a uniqueness constraint or an exclusion constraint on time ranges.
- I choose pessimistic locking when conflicts are frequent, optimistic when they are rare.

**The answer to avoid**: "I check in the code that the slot is free before saving." Between the read and the write, the other request gets through too, so the double booking is still possible.

**My 30-second answer**:

> "I walk through the read, decide, write timeline: both customers read 'free', both decide to book, both write, so two bookings. I protect it in the database, not in the code or the cache. For example an atomic `UPDATE ... WHERE seats_left > 0`, which succeeds for only one of the two, a unique constraint, or an exclusion constraint that forbids two overlapping time ranges. If conflicts are frequent, I take a pessimistic lock, taken before reading; if they are rare, an optimistic lock, which checks a version number at write time."

**Read next**: [Concurrent writes](../../knowledge/sql.md#concurrent-writes), [Isolation levels](../../knowledge/sql.md#isolation-levels), [Exercise 3: the C4 views of a booking platform](exercices.md), [Exclusion constraint: no overlapping slots](../../knowledge/sql.md#exclusion-constraint-no-overlapping-slots), [Constraints: the database keeps the rules](../../knowledge/sql.md#constraints-the-database-keeps-the-rules)

### "CQRS and event sourcing: when to use them, and when to avoid them?"

**In plain words.** The acme.example orders service records orders one by one, but the dashboard wants totals per region and per day. CQRS separates the write model from the read model. Event sourcing, which stores every change instead of the final state, is only worth it if "what happened, and when?" is a real business question, as in an accounting ledger.

- I treat the two ideas separately: <span class="term" data-term="cqrs">CQRS</span> (Greg Young, 2010) separates write and read models where their shapes diverge, without requiring event sourcing.
- I keep <span class="term" data-term="event-sourcing">event sourcing</span> for domains where "what happened, and when?" is a business question: an accounting ledger, a claims workflow.
- I price the cost: lagging <span class="term" data-term="projection-read-model">projections</span>, event versioning, erasure of personal data.
- I apply it to one subdomain, never to the whole system, and stay with CRUD elsewhere.

**The answer to avoid**: "CQRS and event sourcing go together, I put them on the whole system." The team pays everywhere for lagging views, event versioning and erasing personal data, for nothing.

**My 30-second answer**:

> "I treat the two ideas separately. CQRS separates write and read models where their shapes diverge, for example orders written one by one and a dashboard that wants totals per region, without requiring event sourcing. I keep event sourcing, which stores the sequence of events instead of the final state, for domains where history is a business question: an accounting ledger, insurance claims tracking. I price its cost: read views that lag, event versioning, and erasing personal data in a log nobody modifies. I apply it to one subdomain, never to the whole system, and I stay with plain CRUD elsewhere."

**Read next**: [CQRS](../../knowledge/architecture.md#cqrs), [Event sourcing](../../knowledge/architecture.md#event-sourcing), [Right to erasure and event logs](../../knowledge/securite.md#right-to-erasure-and-event-logs)

### "How do you evolve a schema without downtime?", "How do you rename a column in production?"

**In plain words.** team-core wants to rename the `name` column to `full_name`. During a rolling deployment, the old version of the app still reads `name` while the new one reads `full_name`: a direct rename breaks one of them. I split it into small compatible steps, each one reversible.

- During a <span class="term" data-term="rolling-update">rolling deployment</span>, the old and new versions run together on the same schema: a direct rename breaks one of them.
- I split into <span class="term" data-term="expand-contract">expand / contract</span> (Danilo Sato, "Parallel Change", 2014): add, write to both, <span class="term" data-term="backfill">backfill</span> in batches, switch reads, stop the old write, drop.
- Each step is a separate, reversible deployment, except the drop, done after a backup.
- To change databases, I prefer CDC to an application <span class="term" data-term="dual-write">dual write</span>, which diverges silently.

**The answer to avoid**: "I run an `ALTER TABLE RENAME` during a maintenance window." Either I take the service down, or the old instances still online crash in the middle of the deployment.

**My 30-second answer**:

> "During a rolling deployment, the old and new versions run together on the same schema, so a direct rename breaks one of them. I split it with expand / contract: I add the `full_name` column, write to both, copy the existing data in batches, switch the reads, stop writing to `name`, then drop it. Each step is a separate, reversible deployment, except the drop, which I do after a backup. To change databases, I prefer CDC to a dual write in the code, which drifts silently."

**Read next**: [Zero-downtime schema migrations](../../knowledge/sql.md#zero-downtime-schema-migrations), [Changing without breaking: expand and contract](../../knowledge/architecture.md#changing-without-breaking-expand-and-contract), [Exercise 9: rename a column](exercices.md)

## Integration and APIs

### "REST, gRPC, GraphQL or messages: how do you choose the integration style?"

**In plain words.** The shop's mobile app asks for the price of a cart: it waits for the answer, so it is a REST call. When an order is paid, the orders service just announces the fact with a message, without waiting for anyone. The first choice is not the tool, it is synchronous or asynchronous.

- I first choose between synchronous and asynchronous: if the caller needs the answer, a call; if it announces a fact, an event, which removes <span class="term" data-term="temporal-coupling">temporal coupling</span>.
- <span class="term" data-term="rest-api">REST</span> by default for the web and partners; <span class="term" data-term="grpc">gRPC</span> between high-traffic internal services; <span class="term" data-term="graphql">GraphQL</span> when several screens compose the same data differently.
- I limit the company to three or four styles, each described in a contract (<span class="term" data-term="openapi">OpenAPI</span>, `.proto`, GraphQL schema, <span class="term" data-term="asyncapi">AsyncAPI</span>).
- Reference: "Enterprise Integration Patterns" (Gregor Hohpe and Bobby Woolf, 2003).

**The answer to avoid**: "gRPC everywhere, it's the fastest." Partners and browsers handle it badly, and I didn't ask the real question: does the caller wait for the answer?

**My 30-second answer**:

> "I first choose between synchronous and asynchronous. If the caller needs the answer to continue, like the price of a cart, it is a call; if it announces a fact, like 'order paid', it is an event, and the sender no longer depends on the others being available. Then, REST by default for the web and partners, gRPC between high-traffic internal services, GraphQL when several screens combine the same data differently. I limit the company to three or four styles, each described in a contract, like OpenAPI or AsyncAPI."

**Read next**: [REST or GraphQL?](../../knowledge/api-rest-async.md#rest-or-graphql), [Other styles, in one line](../../knowledge/api-rest-async.md#other-styles-in-one-line), [Message, event, command](../../knowledge/api-rest-async.md#message-event-command)

### "How do you evolve contracts between teams without blocking them?", "How do you evolve an API without breaking its clients?"

**In plain words.** team-core's orders service wants to rename a field in its API, used by the mobile app and by billing. With a contract test, each client writes down what it really uses, and team-core's CI fails before deployment if a client breaks. team-core ships on its own, without a coordination meeting.

- I want a provider to deploy alone as long as it breaks nobody, and the CI to prove it.
- Synchronous APIs: <span class="term" data-term="consumer-driven-contract">consumer-driven contracts</span> (Ian Robinson, 2006, tooled with Pact); messages: a <span class="term" data-term="schema-registry">schema registry</span> that enforces a compatibility rule.
- On the consumer side, the <span class="term" data-term="tolerant-reader">tolerant reader</span>; on the provider side, a <span class="term" data-term="breaking-change">breaking change</span> becomes a new field or a new version, with an announced removal date.
- I assume every visible behavior is used by someone (Hyrum's law).

**The answer to avoid**: "We warn the other teams by email before deploying." Someone misses the email, the mobile app breaks in production, and so does trust between teams.

**My 30-second answer**:

> "I want a team that provides an API to deploy on its own as long as it breaks nobody, and the CI to prove it. For synchronous APIs, I use consumer-driven contracts, tooled with Pact: each client describes what it uses, and the provider checks it on every build. For messages, a schema registry rejects an incompatible schema. On the client side, a tolerant reader ignores fields it doesn't know; on the provider side, a breaking change becomes a new field or a new version, with an announced retirement date. I assume every visible behavior is used by someone: that is Hyrum's law."

**Read next**: [Versioning](../../knowledge/api-rest-async.md#versioning), [Tolerant Reader: a client that does not break](../../knowledge/api-rest-async.md#tolerant-reader-a-client-that-does-not-break), [The contract test](../../knowledge/qualite.md#the-contract-test), [Hyrum's law](../../knowledge/lois-et-principes.md#hyrums-law)

### "API gateway, BFF, service mesh: what role for each?"

**In plain words.** At acme.example, the gateway checks the token and rate-limits at the entrance, the mobile team's BFF assembles the data its screens need, and the service mesh encrypts calls between services. Three roles, three owners. The danger: slipping a business rule into the gateway, which becomes a shared monolith.

- The <span class="term" data-term="api-gateway">API gateway</span> guards the boundary (token, <span class="term" data-term="rate-limit">rate limit</span>, routing, logs), with no business rule at all.
- The <span class="term" data-term="bff">BFF</span> (Sam Newman, 2015) belongs to the team of one interface and assembles data for its screens.
- The <span class="term" data-term="service-mesh">service mesh</span> handles internal traffic uniformly: <span class="term" data-term="mtls">mTLS</span>, timeouts, retries, traces, without touching the code. I only add it when the number of services makes manual work unmanageable.
- The main risk: business logic in the gateway, which becomes a shared monolith.

**The answer to avoid**: "The gateway can compute discounts, it's handy, everything goes through it." Every team then depends on the gateway to ship, and it becomes a shared monolith.

**My 30-second answer**:

> "The gateway protects the edge: it checks the token, applies a rate limit, routes and logs, with no business rule at all. The BFF, for backend for frontend, belongs to the team of one interface, for example the mobile app, and assembles the data for its screens. The service mesh handles internal traffic uniformly, mutual encryption, timeouts, retries, traces, without touching the code, and I only add it when the number of services makes that work unmanageable by hand. The main risk is business logic in the gateway, which becomes a shared monolith."

**Read next**: [API management](../../knowledge/api-rest-async.md#api-management), [API gateway: KrakenD, nginx](../../knowledge/outils.md#api-gateway-krakend-nginx), [Zero trust and service-to-service identity](../../knowledge/securite.md#zero-trust-and-service-to-service-identity)

### "What is a webhook, and how do you secure it?"

**In plain words.** The payment provider calls the shop's URL as soon as a payment is approved, instead of the shop asking every minute. Anyone can call that URL, so I check the signature. And a webhook can get lost or arrive twice.

- The sender calls my URL when the event happens, instead of me polling it in a loop.
- I always check the signature, I answer `200` fast then process, and I accept receiving the same webhook twice.
- I do not rely on the webhook alone: a job polls the provider for states left pending too long.

**The answer to avoid**: "I trust the webhooks that reach my URL." Anyone can then mark an order as paid, and a lost webhook leaves an order stuck forever.

**My 30-second answer**:

> "A webhook is the sender calling my URL when the event happens, instead of me polling it in a loop, for example a payment provider telling me a payment is approved. I always check the signature, otherwise anyone can mark an order as paid. I answer `200` quickly and then process, and I accept receiving the same webhook twice without charging twice. I don't rely on the webhook alone: a job queries the provider for payments left pending too long."

**Read next**: [Webhook](../../knowledge/api-rest-async.md#webhook), [Exercise 3: payment by webhook](exercices.md)

## Reliability, performance and scaling

### "How do you design a highly available system?"

**In plain words.** The shop's site depends on an API and a database, each 99.9% available. In series, the whole drops to 99.8%, about 17.5 hours of downtime a year instead of 8.8. Before adding servers, I ask what an hour of downtime costs.

- I ask what one hour of downtime costs, journey by journey, to set an <span class="term" data-term="slo">SLO</span>, an <span class="term" data-term="rto">RTO</span> and an <span class="term" data-term="rpo">RPO</span>.
- I do the math: two components at 99.9 % in series give 99.8 %, about 17.5 hours of downtime a year instead of 8.8.
- I remove each <span class="term" data-term="spof">SPOF</span> through redundancy, in the order instance, zone, region; multi-region only if the RTO or the law requires it.
- A <span class="term" data-term="failover">failover</span> never tested does not exist: I have it rehearsed.

**The answer to avoid**: "I put everything multi-region, so we never have an outage." I multiply the bill and the complexity without knowing whether the business needs it, and a failover never tested won't work on the day.

**My 30-second answer**:

> "I start by asking what an hour of downtime costs, journey by journey, to set an SLO, the availability target, an RTO, the accepted time to recover, and an RPO, the amount of data we accept to lose. I do the math: two components at 99.9% in series give 99.8%, about 17.5 hours of downtime a year instead of 8.8. I remove each single point of failure with redundancy, in the order instance, zone, region; multi-region only if the RTO or the law requires it. And I have the failover rehearsed, because a failover never tested does not exist."

**Read next**: [Single point of failure](../../knowledge/architecture.md#single-point-of-failure), [Composite availability](../../knowledge/architecture.md#composite-availability), [Zones and regions](../../knowledge/architecture.md#zones-and-regions), [RTO and RPO](../../knowledge/architecture.md#rto-and-rpo)

### "How do you prevent cascading failures?", "A service you depend on becomes slow, what do you do?"

**In plain words.** The shop's recommendation service answers in 30 seconds instead of 50 ms. Without a timeout, every connection of the product page waits, and the whole site goes down because of a secondary feature. A slow dependency is more dangerous than a dead one.

- A slow dependency is more dangerous than a dead one: it holds resources. Each call has a <span class="term" data-term="timeout">timeout</span> shorter than the caller's.
- Rare retries, with <span class="term" data-term="exponential-backoff">exponential backoff</span> and <span class="term" data-term="jitter">jitter</span>, at a single level, on idempotent operations: three levels that each make three attempts send up to 27 requests to the saturated dependency.
- A <span class="term" data-term="circuit-breaker">circuit breaker</span> per dependency, <span class="term" data-term="bulkhead">bulkheads</span>, <span class="term" data-term="load-shedding">load shedding</span> at the entrance (Michael Nygard, "Release It!", 2007, 2nd edition 2018).
- I decide with the product the degraded mode of each non-critical dependency, before the incident.

**The answer to avoid**: "I add retries to make sure the call goes through." Every level that retries multiplies the load on the already saturated service, and the outage gets worse.

**My 30-second answer**:

> "A slow dependency is more dangerous than a dead one, because it holds resources: if recommendations answer in 30 seconds, the whole product page waits. So every call has a timeout shorter than its caller's. I limit retries: rare, more and more spaced out with a bit of randomness, at a single level, and only on idempotent operations, because three levels that each make three attempts send up to 27 requests to the saturated service. I add a circuit breaker per dependency, which stops calls when it fails too much, bulkheads to isolate resources, and load shedding at the entrance. And I decide with product, before the incident, on the degraded mode: without recommendations, the page still shows."

**Read next**: [Resilience](../../knowledge/architecture.md#resilience), [Retry budget](../../knowledge/architecture.md#retry-budget), [Graceful degradation](../../knowledge/architecture.md#graceful-degradation), [Exercise 6: the resilient client](exercices.md)

### "How does the architecture limit the impact of incidents?", "Is MTTR a good indicator?"

**In plain words.** acme.example serves 200 stores on a single platform. By cutting it into cells, independent copies of 20 stores each, a bad release only hits 20 (example numbers). And a single ten-hour incident is enough to blow up the average MTTR, the mean time to recover, even if all the others last ten minutes.

- I reduce the <span class="term" data-term="blast-radius">blast radius</span> by construction: <span class="term" data-term="cell-based-architecture">cell-based architecture</span>, isolation of the customers of a <span class="term" data-term="multi-tenancy">multi-tenant</span> platform, cell-by-cell releases.
- I decide each function's degradation in advance, I plan a <span class="term" data-term="kill-switch">kill switch</span> and I aim for <span class="term" data-term="static-stability">static stability</span>.
- Average <span class="term" data-term="mttr">MTTR</span> is misleading: one long incident crushes it. I look at the median, the worst case and recurring incidents.
- I read postmortems together: a recurring pattern becomes an ADR, then a fitness function, and a <span class="term" data-term="game-day">game day</span> checks the fix.

**The answer to avoid**: "Yes, we aim for the lowest possible MTTR and track it every month." An average crushed by one long incident says nothing about real reliability, and pushes people to close incidents too early.

**My 30-second answer**:

> "I reduce the blast radius by design. For example, I cut a 200-store platform into independent cells of 20, and I release cell by cell: a bad version hits 20 stores, not 200 (example numbers). I decide each feature's degradation in advance and I plan a kill switch, a switch that turns a feature off without redeploying. Average MTTR is misleading, because one long incident crushes it: I look at the median, the worst case and recurring incidents. A pattern that keeps coming back in postmortems becomes an ADR, then an automated test, and a game day, a simulated outage exercise, checks the fix."

**Read next**: [Cell-based architecture](../../knowledge/architecture.md#cell-based-architecture), [Metrics and their limits](../../knowledge/incidents.md#metrics-and-their-limits), [Learning from incidents at scale](../../knowledge/incidents.md#learning-from-incidents-at-scale), [Practicing: game days and chaos engineering](../../knowledge/incidents.md#practicing-game-days-and-chaos-engineering)

### "The load is multiplied by ten, what do you do?", "Why doesn't doubling the servers double the throughput?"

**In plain words.** acme.example plans a Black Friday at ten times its usual traffic. Doubling the application servers is useless if they all wait on the same stock row in the database: the part that cannot be shared caps the gain. I first measure what breaks first.

- I measure before choosing: a load test at ten times the traffic shows what breaks first.
- I make the application stateless and scale it out; I relieve the database (indexes, cache, replicas), partitioning last; I take off the critical path whatever can be asynchronous.
- I look for hot keys and contention: Amdahl's law (1967) caps the gain if 5 % of the work stays sequential, the <span class="term" data-term="usl">USL</span> (Neil Gunther, 1993) shows that too many machines lower the throughput.
- For a worker reading a queue, I scale on the queue lag, not on CPU.

**The answer to avoid**: "We multiply the servers by ten." If the bottleneck is the database or a hot key, ten times more servers give no more throughput, sometimes even less.

**My 30-second answer**:

> "I measure before choosing: a load test at ten times the traffic shows what breaks first. I make the application stateless to scale it by adding instances, I relieve the database with indexes, cache and replicas, partitioning last, and I move off the critical path what can wait, like sending emails. Doubling the servers does not double throughput because of what stays sequential: by Amdahl's law, if 5% of the work cannot be shared, the gain is capped, and the USL shows that too many machines coordinating even lower throughput. So I look for hot keys, like a stock row everyone updates. For a worker reading a queue, I add instances based on the queue backlog, not on CPU."

**Read next**: [Scale cube](../../knowledge/architecture.md#scale-cube), [Amdahl's law](../../knowledge/lois-et-principes.md#amdahls-law), [Universal Scalability Law (USL)](../../knowledge/lois-et-principes.md#universal-scalability-law-usl), [What to use for scaling](../../knowledge/kubernetes-echelle.md#what-to-use-for-scaling)

### "Where do you put a cache, and how do you keep a popular key that expires from taking down the database?"

**In plain words.** The shop's home page is served from a cache that expires every five minutes. At expiry, 10,000 requests find the cache empty at the same time and hit the database: that is a cache stampede. I let a single request recompute while the others get the old version.

- I sort data by acceptable freshness and computation cost before talking about tools.
- I reason in layers: browser, <span class="term" data-term="cdn">CDN</span> with explicit `Cache-Control`, gateway, then <span class="term" data-term="cache-aside">cache-aside</span> in the application with a TTL set by the business.
- Against a <span class="term" data-term="cache-stampede">cache stampede</span>: request coalescing, <span class="term" data-term="stale-while-revalidate">stale-while-revalidate</span> (RFC 5861, 2010), slightly random expiry.
- I keep sensitive decisions out of the cache, like a payment or an access right.

**The answer to avoid**: "I put Redis in front of the database and everything gets faster." With no agreed freshness and no stampede protection, the database falls over the first time a popular key expires.

**My 30-second answer**:

> "I first sort the data by acceptable freshness and cost to compute, before talking about tools. I reason in layers: browser, CDN with an explicit `Cache-Control`, gateway, then a cache in the application, read first and filled when the data is missing, with a lifetime the business decides. Against a stampede, when a popular key expires and thousands of requests hit the database at once, I coalesce requests so only one recomputes, I serve the old value during the recompute with stale-while-revalidate, and I add a bit of randomness to expiry times. I keep sensitive decisions out of the cache, like a payment or an access right."

**Read next**: [Where to put a cache](../../knowledge/architecture.md#where-to-put-a-cache), [Reading and writing with a cache](../../knowledge/architecture.md#reading-and-writing-with-a-cache), [Invalidation and cache stampede](../../knowledge/architecture.md#invalidation-and-cache-stampede)

### "Design a rate limiter for an API open to partners."

**In plain words.** A shop partner is allowed 100 requests per second on its API (example number). With three instances each counting on their own, the partner gets 300. The counter must be shared, for example in Redis.

- I compare fixed window, sliding window and token bucket, which accepts bounded bursts.
- I share the counter between instances, for example in Redis, otherwise each instance lets its own limit through.
- I return `429` with `Retry-After`, and I document the limits per partner.

**The answer to avoid**: "I count requests in memory in each instance." Each instance lets its own limit through, so the partner gets three or ten times its quota.

**My 30-second answer**:

> "I compare three algorithms: the fixed window, simple but letting up to double through where two windows meet, the sliding window, and the token bucket, which accepts bounded bursts. I share the counter between instances, for example in Redis, otherwise a partner limited to 100 requests per second gets 300 with three instances (example numbers). When the limit is reached, I return `429` with a `Retry-After` header that says when to retry. And I document the limits per partner, so they can adapt."

**Read next**: [Rate limiting](../../knowledge/architecture.md#rate-limiting), [Load shedding and backpressure](../../knowledge/architecture.md#load-shedding-and-backpressure), [Multi-tenant isolation and the noisy neighbor](../../knowledge/architecture.md#multi-tenant-isolation-and-the-noisy-neighbor)

## Security and compliance

### "How do you build security in from the design stage?", "Have you ever done threat modeling?"

**In plain words.** team-core adds PDF invoice uploads. Before coding, ada spends an hour with the team on the data flow diagram: what happens if someone uploads a fake PDF, or downloads another customer's invoice? Every threat kept becomes a test.

- I run a one-hour <span class="term" data-term="threat-modeling">threat modeling</span> session for each feature that touches a <span class="term" data-term="trust-boundary">trust boundary</span>, with a data flow diagram.
- I run each element through the <span class="term" data-term="stride">STRIDE</span> grid (Kohnfelder and Garg, Microsoft, 1999), with Adam Shostack's four questions (2014).
- I rank by likelihood and impact, and each threat kept becomes a testable requirement: a refusal test, a <span class="term" data-term="static-analysis">static analysis</span> rule, an infrastructure policy.
- I reason in <span class="term" data-term="defense-in-depth">defense in depth</span>, and I quote BOLA, first risk of the OWASP API Security Top 10 (2023 edition).

**The answer to avoid**: "We'll run a penetration test before going live." Design flaws, like a missing access check, are found too late to fix without redoing everything.

**My 30-second answer**:

> "For every feature that crosses a trust boundary, for example an upload of files coming from the internet, I run a one-hour threat modeling session with the team, on a data flow diagram. I run each element through the STRIDE grid: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege. I rank by likelihood and impact, and every threat kept becomes a testable requirement: a test that checks a refusal, a static analysis rule, an infrastructure policy. I think in defense in depth, several barriers rather than one, and I think first of BOLA, the top risk of the OWASP API Security Top 10: reading someone else's object by changing an identifier."

**Read next**: [Threat modeling (STRIDE)](../../knowledge/securite.md#threat-modeling-stride), [The most common API vulnerabilities](../../knowledge/securite.md#the-most-common-api-vulnerabilities), [Exercise 10: STRIDE of an upload API](exercices.md)

### "How do you secure communication between services?", "What is zero trust?"

**In plain words.** An attacker takes over the recommendation service in acme.example's cluster. If "being in the cluster" is enough to call the payment service, they can trigger refunds. In zero trust, every service proves its identity and may only call what it needs.

- I start from <span class="term" data-term="zero-trust">zero trust</span> (NIST SP 800-207, 2020): being inside the cluster proves nothing.
- Each service gets a short-lived <span class="term" data-term="workload-identity">workload identity</span> issued by the platform (for example in the <span class="term" data-term="spiffe">SPIFFE</span> format), and calls go over mTLS.
- A policy says who may call what, following <span class="term" data-term="least-privilege">least privilege</span>, deny by default.
- When a service acts for a user, I propagate the person's identity in a token with a restricted audience.

**The answer to avoid**: "The services are on a private network, so they trust each other." A single compromised service then gives access to all the others.

**My 30-second answer**:

> "I start from zero trust: being in the cluster proves nothing. Each service gets a short-lived identity issued by the platform, for example in the SPIFFE format, and calls go over mTLS, where both sides present a certificate. A policy says who can call what, deny by default, following least privilege: the recommendation service has no reason to call payment. When a service acts for a user, I propagate the person's identity in a token whose audience is restricted to the target service."

**Read next**: [Zero trust and service-to-service identity](../../knowledge/securite.md#zero-trust-and-service-to-service-identity), [A deny-by-default policy](../../knowledge/securite.md#a-deny-by-default-policy), [NIST SP 800-207](../../knowledge/textes-fondateurs.md#nist-sp-800-207-zero-trust-architecture-2020)

### "RBAC or ABAC?", "Where do you check permissions?"

**In plain words.** In acme.example's expense tool, a "manager" role is not enough: grace may only approve her own team's expenses, under 1,000 euros (example number). The rule depends on the data, so on attributes. And the check happens in the service that owns the expense, on every read.

- Roles for a few stable profiles, attributes when the rule depends on the data (country, amount, owner), relationships for sharing.
- The decision is made server side, in the service that owns the data, deny by default; the gateway only checks the token.
- I check that the object belongs to the caller on every read: that is what prevents BOLA.

**The answer to avoid**: "The gateway checks permissions, the services behind it trust it." The gateway doesn't know who owns expense 42: a user changes the identifier in the URL and reads someone else's.

**My 30-second answer**:

> "I use roles for a few stable profiles, like 'administrator'; attributes when the rule depends on the data, like 'a manager approves their team's expenses under a certain amount'; relationships for sharing, like a document shared with ada. The decision is made server side, in the service that owns the data, deny by default; the gateway only checks the token. I check object ownership on every read: that is what prevents BOLA, where someone changes an identifier in the URL to read someone else's data."

**Read next**: [Modeling permissions: RBAC, ABAC, ReBAC](../../knowledge/securite.md#modeling-permissions-rbac-abac-rebac), [Where to enforce checks](../../knowledge/securite.md#where-to-enforce-checks)

### "How does the architecture take GDPR and personal data into account?"

**In plain words.** In the shop, ten services need to know who the customer is, but only one needs their name and address. The others keep only a customer identifier. When ada asks for erasure, I have only one place to handle, and for logs that cannot be modified, I destroy her encryption key.

- I treat <span class="term" data-term="gdpr">GDPR</span> as an architecture requirement: <span class="term" data-term="privacy-by-design">privacy by design</span> (article 25, applied since May 2018) starts with <span class="term" data-term="data-minimization">data minimization</span>.
- I concentrate personal data in one owning service and the others only handle an identifier: <span class="term" data-term="pseudonymization">pseudonymization</span>, which does not take the data out of GDPR.
- The right to erasure in immutable logs and backups goes through <span class="term" data-term="crypto-shredding">crypto-shredding</span>.
- <span class="term" data-term="data-residency">Data residency</span> guides the choice of regions; for a risky processing, an impact assessment with the <span class="term" data-term="dpo">DPO</span> before freezing the architecture.

**The answer to avoid**: "We anonymize by replacing the name with an identifier." That is pseudonymization, the data is still under GDPR, and I promise compliance that does not exist.

**My 30-second answer**:

> "I treat GDPR as an architecture requirement: privacy by design starts with data minimization, collecting only what is used. I concentrate personal data in one owning service, and the others handle only an identifier: that is pseudonymization, which lowers the risk but does not take the data out of GDPR. For the right to erasure in immutable logs and backups, I use crypto-shredding: I encrypt each person's data with their own key, and I destroy the key. Data residency drives the choice of regions, and for a risky processing, I run an impact assessment with the DPO before freezing the architecture."

**Read next**: [Personal data and GDPR in the architecture](../../knowledge/securite.md#personal-data-and-gdpr-in-the-architecture), [Pseudonymisation or anonymisation](../../knowledge/securite.md#pseudonymisation-or-anonymisation), [Data residency](../../knowledge/securite.md#data-residency)

## Cloud, costs and operations

### "How do you factor cost into architecture choices?"

**In plain words.** acme.example's cloud bill doubled in a year. But orders tripled, so the cost per 1,000 orders went down (example numbers). A total alone says nothing, a cost per business unit says whether the architecture is getting more efficient.

- I treat cost as a quality attribute, just like performance.
- I express it per business unit, with <span class="term" data-term="unit-economics">unit costs</span> like the cost per 1,000 orders: a growing total may just reflect growing activity.
- For each option, I compare infrastructure, human operating time and the cost of the downtime it avoids.
- I make these numbers visible to the teams that generate them, in the <span class="term" data-term="finops">FinOps</span> spirit (FinOps Foundation, 2019).

**The answer to avoid**: "Cost is finance's job, I choose the best technical solution." I propose architectures nobody can pay for, and I can't defend a choice in front of management.

**My 30-second answer**:

> "I treat cost as a quality attribute, just like performance. I express it per business unit, like the cost per 1,000 orders: a bill that doubles while orders triple is good news. For each option, I compare infrastructure, human operations time and the cost of the downtime avoided. And I make these numbers visible to the teams that generate them, in the FinOps spirit, so they see the effect of their choices."

**Read next**: [Costs and savings](../../knowledge/donnees-decision.md#costs-and-savings), [Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership), [CAPEX and OPEX](../../knowledge/culture-entreprise.md#capex-and-opex), [Exercise 12: weigh a cost](exercices.md)

### "Should you avoid cloud provider lock-in?"

**In plain words.** team-core hesitates between its cloud provider's managed message queue and a Kafka it would run itself to stay portable. The managed queue is ready in a day; Kafka takes months and an on-call rotation. Lock-in is a cost to price, not an absolute evil.

- I treat lock-in as one cost among others, not as an absolute evil: a <span class="term" data-term="managed-service">managed service</span> often saves months of operations right now.
- For each component I estimate the <span class="term" data-term="vendor-lock-in">lock-in</span> it creates, the likelihood of having to leave and the <span class="term" data-term="switching-cost">switching cost</span>.
- I keep the portability effort for components where leaving is likely or expensive, I watch the <span class="term" data-term="egress-fees">egress fees</span> and I keep data in exportable formats.
- Reference: "Don't get locked up into avoiding lock-in" (Gregor Hohpe, 2019).

**The answer to avoid**: "I avoid every proprietary service so we can change clouds." I pay every day for a portability we may never use, in months of operations and missing features.

**My 30-second answer**:

> "I treat lock-in as one cost among others: a managed service often saves months of operations right now. For each component, I estimate the lock-in it creates, the likelihood of having to leave and the switching cost. I keep the portability effort for components where leaving is likely or expensive. I watch data egress fees, charged by the provider when data leaves its cloud, and I keep data in exportable formats. Gregor Hohpe sums it up: don't get locked up into avoiding lock-in."

**Read next**: [Vendor lock-in, a cost to price](../../knowledge/culture-entreprise.md#vendor-lock-in-a-cost-to-price), [Build, buy or partner](../../knowledge/culture-entreprise.md#build-buy-or-partner)

### "How do you make observability an architecture requirement?", "SLI, SLO, SLA: what is the difference?"

**In plain words.** One of ada's orders takes ten seconds and crosses five services from three teams. Without distributed tracing, every team says "all fine on our side". With a trace identifier passed from service to service, we see in a minute which one is slow.

- A service nobody can diagnose is not ready for production: I require three things before go-live.
- SLOs written from the user's point of view; common <span class="term" data-term="instrumentation">instrumentation</span> with <span class="term" data-term="opentelemetry">OpenTelemetry</span>, so that <span class="term" data-term="trace-distributed">distributed traces</span> cross team boundaries thanks to the `traceparent` header; alerts on the consumption of the <span class="term" data-term="error-budget">error budget</span>.
- The SLI is the measured number, the SLO the internal target, the SLA the contract with a penalty, looser than the SLO.
- The error budget arbitrates between new features and reliability ("Site Reliability Engineering", Google, 2016).

**The answer to avoid**: "We'll add logs and dashboards after going live." At the first incident, nobody knows where to look, and every team blames the next one.

**My 30-second answer**:

> "A service nobody can diagnose is not ready for production, so I require three things before it goes live. SLOs written from the user's point of view, like '99% of orders go through in under two seconds', an example number. Shared instrumentation with OpenTelemetry, so traces cross teams thanks to the `traceparent` header. And alerts on how fast the error budget is being burned. The SLI is the measured number, the SLO the internal target, the SLA the contract with a penalty, looser than the SLO."

**Read next**: [SLI, SLO, error budget](../../knowledge/observabilite.md#sli-slo-error-budget), [Burn rate](../../knowledge/observabilite.md#burn-rate), [Propagation across services](../../knowledge/observabilite.md#propagation-across-services), [Alerting on symptoms](../../knowledge/observabilite.md#alert-on-symptoms-not-on-causes)

## Modernization and evolution

### "How do you modernize an existing system?"

**In plain words.** acme.example has an old billing module nobody dares to touch. Instead of rewriting everything, ada puts a router in front: invoices for a single country go to the new service, the rest to the old one. Country after country, the old code shrinks, like a strangler fig growing around a tree.

- I start from a precise business problem, not from a craving for technology.
- I apply the <span class="term" data-term="strangler-fig">strangler fig</span> (Martin Fowler, 2004): a routing point sends some requests to the new component, an <span class="term" data-term="anti-corruption-layer">anti-corruption layer</span> translates the models.
- In the code, <span class="term" data-term="branch-by-abstraction">branch by abstraction</span> and <span class="term" data-term="feature-flag">feature flags</span> to switch gradually and roll back in a minute.
- Each step delivers value and removes old code.

**The answer to avoid**: "We start from scratch on a modern stack." For months nothing ships, and the old system keeps changing, so the target keeps moving.

**My 30-second answer**:

> "I start from a precise business problem, not a craving for technology, for example billing we can no longer evolve. I apply the strangler fig: a routing point sends some requests to the new component, and an anti-corruption layer translates between the old model and the new one. In the code, I use branch by abstraction and feature flags, switches in the configuration, to switch over gradually and roll back in a minute. Every step delivers value and removes old code."

**Read next**: [Strangler fig](../../knowledge/architecture.md#strangler-fig), [Modernizing an existing system](../../knowledge/architecture.md#modernizing-an-existing-system), [Changing legacy code](../../knowledge/principes-conception.md#changing-legacy-code)

### "Full rewrite or gradual overhaul: how do you decide?"

**In plain words.** team-core wants to rewrite the old back office. It holds ten years of rules nobody wrote down, like "no discount on inventory day". A rewrite must find them all while the old system keeps changing, and ships nothing before the switch.

- My default position is the gradual overhaul: a <span class="term" data-term="rewrite">rewrite</span> must catch up with years of implicit rules while the old system keeps evolving, and delivers nothing before the switch.
- I quote "Things You Should Never Do" (Joel Spolsky, 2000) and the <span class="term" data-term="second-system-effect">second-system effect</span> (Fred Brooks, 1975).
- I only rewrite in a few cases: a technology with no upgrade path, a small and well-tested system, a need so different that the old code covers almost none of it.
- Even then, I deliver in slices and set stop criteria before starting.

**The answer to avoid**: "The code is too messy, we'll rewrite it in six months." Six months become two years, forgotten implicit rules come back as bugs, and nothing ships in the meantime.

**My 30-second answer**:

> "My default position is the gradual overhaul. A rewrite must catch up with years of implicit rules while the old system keeps changing, and ships nothing before the switch; Joel Spolsky described it in 'Things You Should Never Do'. I only rewrite in a few cases: a technology with no upgrade path, a small and well-tested system, or a need so different that the old code covers almost none of it. Even then, I ship in slices and I set stop criteria before starting."

**Read next**: [Rewrite or redesign progressively](../../knowledge/architecture.md#rewrite-or-redesign-progressively), [Sacrificial architecture](../../knowledge/architecture.md#sacrificial-architecture), [Chesterton's fence](../../knowledge/lois-et-principes.md#chestertons-fence)

### "How do you keep the architecture from drifting away from the code over time?"

**In plain words.** team-core decided that the domain never imports the ORM, the database access library. Six months later, an import slipped into a merge request on a Friday evening. An import-linter rule in the CI would have blocked it in two seconds.

- I turn important decisions into fitness functions (Ford, Parsons and Kua, "Building Evolutionary Architectures", 2017) that run in the CI on every merge request.
- For dependencies between modules, <span class="term" data-term="architecture-rule">architecture rules</span> with import-linter in Python or ArchUnit in Java.
- I start with two or three rules, like no <span class="term" data-term="dependency-cycle">dependency cycles</span>.
- Existing exceptions are listed, dated, and the list only shrinks.

**The answer to avoid**: "We wrote the rules in the wiki, the developers know them." Nobody rereads the wiki, and the real architecture drifts from the diagram with every merge request.

**My 30-second answer**:

> "I turn important decisions into fitness functions, automated tests that check a property of the architecture, running in the CI on every merge request. For dependencies between modules, I write rules with import-linter in Python or ArchUnit in Java, for example 'the domain never imports the ORM'. I start with two or three rules, like no dependency cycles. Existing exceptions are listed and dated, and the list only shrinks."

**Read next**: [Fitness functions](../../knowledge/architecture.md#fitness-functions), [Exercise 11: a fitness function](exercices.md), [Waivers and the target architecture](../../knowledge/architecture.md#waivers-and-the-target-architecture)

### "How do you ship several times a day without downtime?"

**In plain words.** team-core puts the new payment page into production on Tuesday, but hidden behind a feature flag. On Thursday, it turns it on for 5% of customers, watches the error rate, then widens. Deploying and releasing are two separate actions.

- I design for independent deployment: compatible contracts, expand / contract migrations, no shared database that forces teams to release together.
- I separate deploying from enabling with feature flags, and I release progressively (canary, blue-green) with stop criteria written beforehand.
- I measure with the four DORA metrics, speed and stability read together.

**The answer to avoid**: "We ship on Friday evening, when traffic is low." Releases stay big and rare, and every problem hits all customers at once.

**My 30-second answer**:

> "I design for independent deployment: compatible contracts, expand / contract migrations, and no shared database that forces teams to ship together. I separate deploying from releasing with feature flags: the code goes to production switched off, and I turn it on when I want. I release progressively, as a canary on a small share of traffic, or blue-green, with two environments we switch between, and stop criteria written in advance. I measure with the four DORA metrics, reading speed and stability together."

**Read next**: [Designing for continuous delivery](../../knowledge/architecture.md#designing-for-continuous-delivery), [Separating deploy from release](../../knowledge/architecture.md#separating-deploy-from-release), [Progressive deployment](../../knowledge/livraison.md#progressive-deployment), [Measuring delivery: DORA](../../knowledge/livraison.md#measuring-delivery-dora)

## Documentation, governance and communication

### "How do you document an architecture?", "How do you document an architecture decision?"

**In plain words.** A newcomer in team-core asks why the catalog has its own database. Nobody remembers: the person who decided has left. A one-page ADR in the repository would have kept the context, the rejected options and the reason.

- I document for specific readers: a newcomer, a neighboring team, an auditor.
- For diagrams, the <span class="term" data-term="c4-model">C4 model</span> (Simon Brown): context for everyone, containers for developers, rarely further.
- For decisions, short ADRs (Michael Nygard, 2011), because the "why" is what gets lost fastest; a superseded decision keeps its ADR, with the status "superseded by".
- Everything lives in the repository as <span class="term" data-term="docs-as-code">docs as code</span>, reviewed in the same merge request as the change.

**The answer to avoid**: "We have a big architecture document on the wiki." It is outdated after three months, nobody reads it, and the "why" of the decisions is lost.

**My 30-second answer**:

> "I document for specific readers: a newcomer, a neighboring team, an auditor. For diagrams, I use the C4 model: a context view for everyone, a container view for developers, rarely further. For decisions, I write short ADRs, because the 'why' is what gets lost fastest; a superseded decision keeps its ADR, with the status 'superseded by'. Everything lives in the repository, as docs as code, reviewed in the same merge request as the change."

**Read next**: [C4 model](../../knowledge/architecture.md#c4-model), [ADR](../../knowledge/architecture.md#adr), [arc42](../../knowledge/architecture.md#arc42), [Design before coding](../../knowledge/livraison.md#design-before-coding), [Superseding an outdated ADR](../../knowledge/architecture.md#superseding-an-outdated-adr)

### "How do you run a useful architecture review without becoming a blocking committee?", "How do you make an important technical decision as a team?"

**In plain words.** At acme.example, a monthly architecture board made teams wait three weeks for an opinion. ada replaces it with the advice process: the team that lives with the consequences decides, after asking the people affected for advice. The harder a decision is to undo, the more careful the review.

- I make the review a service, not a gate: the <span class="term" data-term="advice-process">advice process</span> (Andrew Harmel-Law, 2021) lets the team that bears the consequences decide, after seeking advice.
- I scale the effort to reversibility: an easy-to-undo decision takes one discussion, a hard-to-undo one deserves a written review (type 1 and type 2 decisions).
- I test the proposal against a few concrete scenarios, and the advice and decisions are public.
- When I disagree, I write my objection, then I commit to the decision taken.

**The answer to avoid**: "Every important decision goes through me for approval." I become a blocking board, and teams learn to work around me.

**My 30-second answer**:

> "I make review a service, not a gate. With the advice process, the team that lives with the consequences decides, after asking the people affected and the experts for advice. I scale the effort to reversibility: a decision easy to undo is made in one conversation, a decision hard to undo, like choosing a database, deserves a written review. I test the proposal against a few concrete scenarios, and opinions and decisions are public. When I disagree, I write down my objection, then I commit to the decision made."

**Read next**: [Advice process](../../knowledge/culture-entreprise.md#advice-process), [Type 1 and type 2 decisions](../../knowledge/culture-entreprise.md#type-1-and-type-2-decisions), [RFCs and design documents](../../knowledge/culture-entreprise.md#rfcs-and-design-documents), [Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Influence without authority and communities of practice](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice)

### "How do you frame technology choices across several teams?"

**In plain words.** At acme.example, five teams use four different message queue tools, so four on-call rotations. A technology radar with written criteria says which are adopted, on trial or to avoid. The adopted tool becomes a golden path, a tooled and documented route that teams follow because it is the easiest.

- I keep a company radar with a clear mandate, written criteria per ring and a review at a fixed pace.
- Proposals are open to every team; an adopted technology becomes a tooled <span class="term" data-term="golden-path">golden path</span>, a retained technology gets an ADR.

**The answer to avoid**: "I publish the list of allowed technologies, everything else is forbidden." Teams quietly work around the list, or innovation stops.

**My 30-second answer**:

> "I run a company technology radar, with a clear mandate, written criteria for each ring, like 'adopt', 'trial' or 'hold', and a review on a fixed rhythm. Proposals are open to every team, not just architects. An adopted technology becomes a tooled golden path: a project template, a ready CI, documentation, so the right way is also the easiest. Every technology kept gets an ADR that keeps the why."

**Read next**: [Company tech radar](../../knowledge/architecture.md#company-tech-radar), [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Waivers and the target architecture](../../knowledge/architecture.md#waivers-and-the-target-architecture)

### "How do you present an architecture choice to non-technical decision makers?", "How do you convince management to fund an overhaul?"

**In plain words.** ada needs three months to overhaul payment. She doesn't talk about technical debt: she says each payment incident loses sales, what the "do nothing" option costs per quarter, and which decision she expects. Recommendation first, reasons after.

- I start with the recommendation and the decision I expect, then the reasons (pyramid principle, Barbara Minto).
- I translate each argument into a consequence the decision maker already arbitrates: cost, delay, customer risk, legal obligation.
- I always present the "do nothing" option with its cost, and the cost of delay.
- I say whether the decision is a <span class="term" data-term="reversible-change">reversible change</span>, and what would change my recommendation.

**The answer to avoid**: "The code has become unreadable, we need to redo it." The decision maker hears developer comfort, with no cost or risk they know how to weigh.

**My 30-second answer**:

> "I start with the recommendation and the decision expected, then I give the reasons: that is the pyramid principle. I translate every argument into a consequence the decision maker already weighs: cost, time, customer risk, legal obligation. For example, rather than 'technical debt', I say how many orders a payment incident makes us lose. I always present the 'do nothing' option with its cost, and what a month of delay costs. Finally, I say whether the decision is reversible, and what would change my recommendation."

**Read next**: [Pyramid principle](../../knowledge/culture-entreprise.md#pyramid-principle), [Presenting a technical trade-off in business terms](../../knowledge/culture-entreprise.md#presenting-a-technical-trade-off-in-business-terms), [Cost of delay](../../knowledge/culture-entreprise.md#cost-of-delay), [One-pager](../../knowledge/culture-entreprise.md#one-pager)

### "What does Conway's law say, and how do you use it?", "How would you organize teams around a platform?"

**In plain words.** acme.example has a front-end team, a back-end team and a database team. The result: three coupled technical layers, and every feature needs three teams and three releases. The system copies the organization, so changing the architecture also means changing the teams.

- Melvin Conway (1968): systems mirror the communication structure of those who design them. A front-end team, a back-end team and a database team produce three coupled layers.
- I use it to diagnose (a service that needs three teams for every release) and to design, with the <span class="term" data-term="inverse-conway-maneuver">inverse Conway maneuver</span>.
- I split by cognitive load with "Team Topologies" (Skelton and Pais, 2019), and I work with the managers, who own the team structure.

**The answer to avoid**: "Conway's law is a curiosity, architecture is decided independently of the teams." I draw an architecture the organization will bend, without working with the managers.

**My 30-second answer**:

> "Melvin Conway observed that systems mirror the communication structure of the people who design them: a front-end team, a back-end team and a database team produce three coupled layers. I use it to diagnose, for example a service that needs three teams for every release. I also use it to design, with the inverse Conway maneuver: I organize the teams around the architecture I want to get. I split according to each team's cognitive load, with 'Team Topologies', and I work with the managers, who own the team structure."

**Read next**: [Conway's law](../../knowledge/architecture.md#conways-law), [Conway's law (laws page)](../../knowledge/lois-et-principes.md#conways-law), [Team Topologies](../../knowledge/culture-entreprise.md#team-topologies)

### "How do you know your new architecture works?"

**In plain words.** team-core moved the catalog into its own service to ship more often. Before, one release a week; four weeks after, one a day (example numbers). But if the production error rate doubled in the meantime, it is not a success: that is what the guard metric is for.

- I take a baseline before the change, the same measure after, over a window of the same length, and a guard metric that must not get worse.
- I give an SLI, an internal SLO and, if there is an external customer, a looser SLA with a penalty.

**The answer to avoid**: "The team is happy, and it works in production." With no measure before and after, I can prove no gain, nor see what got worse.

**My 30-second answer**:

> "I take a baseline before the change, then the same measure after, over a window of the same length. For example, if I move a service out to ship more often, I compare the number of releases per week before and after. I add a guard metric that must not get worse, like the production error rate. Finally, I give an SLI, the number tracked, an internal SLO, and, if there is an external customer, a looser SLA with a penalty."

**Read next**: [Measuring success (architecture)](../../knowledge/architecture.md#measuring-success), [Measuring success](#measuring-success)

## AI and architecture

### "How do you integrate a language model into an architecture?", "Five teams call LLMs each with their own key, what do you propose?"

**In plain words.** At acme.example, five teams call an LLM each with its own key: nobody knows what it costs, nor which customer data goes to the provider. A single LLM gateway keeps the keys, masks personal data and counts the cost per team. The model stays a slow, paid and unpredictable dependency.

- I treat an <span class="term" data-term="llm">LLM</span> as an external dependency that is slow, billed per <span class="term" data-term="token-llm">token</span> and non-deterministic.
- All calls go through an <span class="term" data-term="llm-gateway">LLM gateway</span> that alone holds the keys, applies quotas and masking of personal data, and tracks cost per team.
- For factual answers, <span class="term" data-term="rag">RAG</span> (Patrick Lewis et al., 2020) limits <span class="term" data-term="hallucination">hallucinations</span>; <span class="term" data-term="llm-eval">evaluations</span> are replayed on every prompt or model change.
- I treat every input as a possible <span class="term" data-term="prompt-injection">prompt injection</span> and limit the model's actions with <span class="term" data-term="llm-guardrail">guardrails</span> and least privilege.

**The answer to avoid**: "Each team handles its own integration, it's more agile." Keys lie around in five repositories, costs are invisible, and personal data leaves without control.

**My 30-second answer**:

> "I treat an LLM as a slow external dependency, billed per token, a piece of a word, and that never answers the same way twice. All calls go through an LLM gateway that alone holds the keys, applies quotas and personal data masking, and tracks the cost per team. For factual answers, I use RAG: I give the model the relevant documents to limit made-up answers. I replay evaluations on every prompt or model change. And I treat every input as a possible prompt injection, so I limit what the model can do with guardrails and least privilege."

**Read next**: [The LLM gateway: a single point of passage](../../knowledge/ia-entreprise.md#the-llm-gateway-a-single-point-of-passage), [RAG](../../knowledge/ia-agents.md#rag-retrieval-augmented-generation), [Context security](../../knowledge/ia-agents.md#context-security), [Testing an agent-based system](../../knowledge/ia-capacites.md#testing-an-agent-based-system)

## Deal-breakers

These questions test the stance more than the technique: one bad answer is enough to rule out a candidate.

| Question | What rules me out | What I answer | Read next |
|---|---|---|---|
| "What do you do if teams do not follow the target architecture?" | imposing, blocking, saying no to everything | I listen first, because a deviation often signals a target that is badly explained or too costly; I make the right path easier with a <span class="term" data-term="golden-path">golden path</span>, I accept written and dated <span class="term" data-term="waiver">waivers</span>, and I only block on security, data or reliability | [Golden paths and templates](../../knowledge/devx.md#golden-paths-and-templates), [Getting a tool adopted without imposing it](../../knowledge/devx.md#getting-a-tool-adopted-without-imposing-it) |
| "How do you recognize that you have over-architected a system?" | never having over-architected | I name the signs of <span class="term" data-term="over-engineering">over-engineering</span> (more time on the platform than on the business, components for a load that never came, one change that touches five services); it is <span class="term" data-term="accidental-complexity">accidental complexity</span>, which I prevent with <span class="term" data-term="yagni">YAGNI</span> and by distrusting <span class="term" data-term="resume-driven-development">resume-driven development</span>, mine included | [YAGNI and rule of three](../../knowledge/principes-conception.md#yagni-and-rule-of-three), [Gall's law](../../knowledge/lois-et-principes.md#galls-law) |
| "How do you react when one of your architecture decisions turns out to be wrong?" | defending the decision on principle, or hiding the mistake | I acknowledge it fast with facts, I separate the quality of the decision from that of the outcome, I price fixing, working around or rolling back without counting the effort already spent, I write a new ADR that supersedes the old one and I run a blameless postmortem on the decision | [ADR](../../knowledge/architecture.md#adr), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem) |

## The three things an architect does all the time

1. **Make trade-offs explicit**: I translate each choice into quality requirements, costs and risks, and I say what we accept not to have. For example, before going multi-region, I set the yearly cost of the option against the real cost of a region outage, then the business picks its level of risk.
2. **Keep the architecture true in the code**: I protect important decisions with automated tests, documentation in the repository and up-to-date ADRs. For example, an import-linter rule keeps the domain from importing the ORM, and the list of exceptions shrinks with every ticket.
3. **Get teams to decide rather than deciding for them**: I advise, test proposals against concrete scenarios and make the right path easy. For example, I replace a monthly committee with an advice process: the team asks for advice, decides and writes an ADR within a week.

## Answering out loud

For almost every architecture question, I follow this thread, close to the STAR method (situation, task, action, result):

1. **Context**: which business problem, for whom, with what volume and which team?
2. **Quality requirements**: which properties matter here (availability, latency, cost, security, evolvability), with numbers?
3. **Options**: which architectures are possible, including "change nothing"?
4. **Trade-offs**: what each option brings, what it costs, what it gives up.
5. **Decision**: the option I recommend, and why in this precise context.
6. **Risks and reversibility**: what can go wrong, and what a rollback costs.
7. **Verification**: the measure, automated test or checkpoint that will tell whether the decision was right.

I favor lived examples; if I have not lived a case, I present it as hypothetical and explain my reasoning. The core idea: an architect does not pick the most elegant solution, they pick the one whose trade-offs fit the context, make them visible, and make sure the decision stays true in the code and in the organization.

## Measuring success

I know my preparation works when I answer a random question in two minutes, out loud, with a named trade-off and a lived story. Before starting, I take a baseline: I draw ten questions from this page and count those where my answer contains a context, a rejected option and a verification. I take the same measure two weeks later, on ten other questions. The guard metric is the share of answers based on a lived case: if it drops while the score rises, I am learning outlines by heart instead of preparing my stories.

I track an <span class="term" data-term="sli">SLI</span> (the measured number) with an <span class="term" data-term="slo">SLO</span> (my internal target); an <span class="term" data-term="sla">SLA</span> (the contractual promise made to a customer) makes no sense for personal preparation.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| read the outline out loud, then the linked section | share of random questions I answer in two minutes | 8 questions out of 10 | not applicable: no external contract |
| prepare one lived story per theme | number of themes covered by at least one lived decision I can tell | 10 themes out of 12 | not applicable: no external contract |
| name the trade-off and the rejected option | share of recorded answers that mention a rejected option | 9 answers out of 10 | not applicable: no external contract |
| follow the answering thread | share of answers that end with a verification (measure, test, checkpoint) | 8 answers out of 10 | not applicable: no external contract |
| rehearse the deal-breakers | answers to the three deal-breaker questions without a defensive stance, judged by a peer | 3 out of 3 | not applicable: no external contract |

[Take with caution: example orders of magnitude, to adjust to my starting level and to the target role]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **Answering in the conditional**: I say "I would" to a question about a past decision. | The interviewer hears a theory and doubts I have ever decided anything. | I prepare one lived story per theme and tell it with the [answering thread](#answering-out-loud). |
| **Quoting a pattern without its cost**: I recommend microservices, CQRS or multi-region without saying what they cost. | My answer sounds learned, and the next question asks when I would not do it. | I always name the trade-off and the situation where I would do the opposite ([The three things](#the-three-things-an-architect-does-all-the-time)). |
| **Deciding for the teams**: I present the architect as the one who settles everything. | The interviewer sees a future blocking committee, bypassed by the teams. | I describe the advice process and the golden path ([Deal-breakers](#deal-breakers)). |
| **Forgetting the business**: I start from technology instead of the need and the quality attributes. | I cannot justify any choice with an approved number. | I start from the quality scenarios and the cost of an hour of downtime ([Requirements and quality attributes](#requirements-and-quality-attributes)). |
| **Reciting the outlines**: I learn this page by heart. | I get stuck as soon as the question is phrased differently, and the answer sounds fake. | I read the linked section to understand the mechanism, then I answer with my own words and numbers. |
| **Never admitting a mistake**: I have "never" made a bad decision. | It is a deal-breaker: an architect who is never wrong teaches teams to hide their mistakes. | I prepare a decision that turned out wrong, with the ADR that superseded it ([Deal-breakers](#deal-breakers)). |
| **Getting lost in detail**: I answer "monolith or microservices?" with the Kubernetes configuration. | The interviewer does not see the overall reasoning. | I start with the conclusion, then zoom in only if asked ([Answering out loud](#answering-out-loud)). |
