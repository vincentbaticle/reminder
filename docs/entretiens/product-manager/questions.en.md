# Product Manager interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: product manager, product owner aiming at a PM role, product designer or tech lead moving towards product, QA engineer or analyst preparing a product interview.
    - **Uses**: I prepare a PM interview next week and I want the list of questions with an answer outline; the day before, I reread a single theme, like metrics; I look for the Knowledge page that explains a notion I want to quote, like the RICE score; I prepare one lived story per theme, like a feature I removed because nobody used it.

This page lists, theme by theme, the questions a product manager gets asked, worded the way the interviewer says them. For each question, I read the answer outline (a few lines, in the first person), then I open the linked Knowledge section, which holds the full explanation, the examples and the pitfalls. The outline is not something to recite: it structures **a lived story**, with my own numbers (activation rate, retention, share of bets that worked). When I have not lived a case, I present it as a scenario and explain my reasoning.

A PM interview mixes behavioural questions ("tell me about a time when..."), where the interviewer expects "I did", not "I would", and case studies ("design a product for...", "this metric dropped, what do you do?"), where the approach counts more than the answer. The apps quoted (`bike-app`, bike rental; `recipe-app`, a recipe app), the people (ada the PM, grace the designer, alan the tech lead) and all numbers are made up. The live exercises, with worked tables, queries and calculations, are in [Product Manager interview: the exercises](exercices.md).

## The product manager role

### "What is a product manager, and how do they differ from a product owner or a project manager?"

**In plain words.** On `bike-app`, alan the project manager says "booking ships on 15 April". ada, the PM, says "I want more new sign-ups to take a second ride". The project manager is accountable for a delivery on a date, the PM for what changes for users.

- The <span class="term" data-term="product-manager">product manager</span> is accountable for the outcome: the right problem, for the right users, with a measurable effect.
- The <span class="term" data-term="product-owner">product owner</span> is a Scrum role (Scrum Guide, November 2020): they maximise the product's value and order the backlog; in many companies, it is the same person.
- The project manager is accountable for a scope delivered on time and on budget; the designer, for the experience.
- I quote Martin Eriksson (2011): the PM at the crossing of business, technology and user experience.
- Example: on `bike-app`, I am not accountable for "booking shipped on 15 April", but for "more new sign-ups take a second ride".

**The answer to avoid**: "The PM writes the specs and tracks the schedule." The interviewer hears a project manager or a backlog secretary, not someone accountable for the outcome.

**My 30-second answer**:

> "On a bike rental app, I am not accountable for 'booking shipped on 15 April', but for 'more new sign-ups take a second ride'. That is the difference: the product manager is accountable for the outcome, meaning the right problem, for the right users, with a measurable effect. The project manager is accountable for a scope delivered on time and on budget. The product owner is a role defined by Scrum: they order the backlog to maximise value, and in many companies it is the same person as the PM. I sit at the crossing of business, technology and user experience."

**Read next**: [Product manager, product owner, project manager, product designer](../../knowledge/product-management.md#product-manager-product-owner-project-manager-product-designer), [What the PM is accountable for](../../knowledge/product-management.md#what-the-pm-is-accountable-for), [Product or project](../../knowledge/culture-entreprise.md#product-or-project)

### "How do you work with design and engineering?"

**In plain words.** ada (PM), grace (designer) and alan (tech lead) sit in on one user interview together every week. Each one watches a different risk: ada "is it useful?", grace "will people manage to use it?", alan "can we build it?". This group of three is called the product trio, and ada gives the problem, not the screen.

- I work as a <span class="term" data-term="product-trio">product trio</span> (Teresa Torres, "Continuous Discovery Habits", 2021): the PM, the designer and the tech lead run discovery together.
- Each one sees a risk: I see value and viability, the designer usability, the tech lead feasibility.
- I give the problem and the target outcome, not the solution or the screen: the team chooses how.
- The trio decides which opportunities and solutions to test; it does not approve a button colour.
- Example: one user interview a week with all three present, and a shared opportunity tree.

**The answer to avoid**: "I make the mockups and the team builds them." It shows I decide the solution alone, and the team stops proposing anything better.

**My 30-second answer**:

> "I work as a trio: me, the designer and the tech lead, and we run discovery of user needs together. For example, all three of us sit in on one user interview a week and keep a shared opportunity tree, meaning the map of user problems we could solve. Each one sees a risk: I see value and viability for the business, the designer usability, the tech lead feasibility. I give the problem and the target outcome, and the team chooses how to solve it. The trio decides what to test, it does not spend its time approving a button colour."

**Read next**: [The product trio](../../knowledge/product-management.md#the-product-trio), [Discovery and delivery](../../knowledge/culture-entreprise.md#discovery-and-delivery), [RACI](../../knowledge/culture-entreprise.md#raci)

### "What sets a good PM apart from an average one?", "What are you accountable for?"

**In plain words.** ada shipped ten features on `recipe-app` this quarter, but nobody cooks more than before. grace shipped two, and the share of new users cooking two recipes went up. A good PM is judged by the change in users, not by the number of releases.

- I judge myself by the outcome reached with users, not by the number of features shipped or meetings run (Ben Horowitz, "Good Product Manager/Bad Product Manager", text from 1996 to check).
- I tell apart the output, the <span class="term" data-term="product-outcome">outcome</span> and the impact (Joshua Seiden, "Outcomes Over Output", 2019).
- I am accountable for clarity: everyone knows what we do, why, and what we do not do.
- I write decisions down, what we set aside and what would make us change our mind.
- I negotiate room to act together with the goal: an outcome without levers is an empty responsibility.

**The answer to avoid**: "A good PM ships a lot and hits their dates." The interviewer hears a PM who measures the team's output, not its effect.

**My 30-second answer**:

> "I judge myself by the outcome reached with users, not by the number of features shipped. For example, ten features shipped on a recipe app are worth nothing if nobody cooks more than before. So I tell apart three things: the output (what we ship), the outcome (the behaviour that changes) and the impact (what the business gains). I am also accountable for clarity: everyone knows what we do, why, and what we do not do, and I write decisions down with what we set aside. Finally, I negotiate room to act together with the goal, because an outcome without levers is an empty responsibility."

**Read next**: [What the PM is accountable for](../../knowledge/product-management.md#what-the-pm-is-accountable-for), [Outcomes over outputs](../../knowledge/product-management.md#outcomes-over-outputs), [The PM by company stage](../../knowledge/product-management.md#the-pm-by-company-stage)

## Product sense

### "Design an app that helps students cook", "Design a product for X"

**In plain words.** "Students" is too broad. ada picks grace, 19, who has just left her parents' home, cooks alone on 40 euros a week [example number] and does not know what to do with leftovers in the evening. A design is only good for one precise person in one precise situation.

- I clarify first: which goal (growth, revenue, social impact), which constraint, which horizon?
- I pick a precise segment rather than "students": for example those who have just left home and cook alone on a small budget.
- I list their needs as situations, in the spirit of <span class="term" data-term="jobs-to-be-done">jobs to be done</span>: "in the evening, I do not know what to make with what is left in my fridge".
- I prioritise one need (frequency, pain, what already exists), I propose three solutions, I pick one and say why.
- I end with measurement: a main metric, an input metric and a guardrail, then a limit of my choice.
- Lewis Lin's CIRCLES framework ("Decode and Conquer", 2013) follows this order; I use it as a thread, without reciting it.

**The answer to avoid**: "I would build an app with recipes, a shopping list and a chat." I jump to the solution with no segment or need, and the interviewer sees no reason behind my choices.

**My 30-second answer**:

> "I start with one question: is the goal growth, revenue or social impact? Then I pick a precise segment, for example students who have just left home and cook alone on a small budget. Their painful situation: in the evening, they do not know what to make with what is left in the fridge. I propose three solutions, from the lightest to the heaviest, and I pick for example 'three recipes from three ingredients typed in', because it is the fastest to test. I measure with recipes cooked per week, an input metric and a guardrail, and I state the limit of my choice: I leave aside students who share a flat."

**Read next**: [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done), [Continuous discovery and the opportunity solution tree](../../knowledge/product-management.md#continuous-discovery-and-the-opportunity-solution-tree), [The problem statement](../../knowledge/product-management.md#the-problem-statement), [Exercise 1: design a product](exercices.md#exercise-1-design-an-app-that-helps-students-cook)

### "What is your favourite product, and how would you improve it?"

**In plain words.** ada picks the app that comes with her e-bike, which she uses every morning, rather than a famous social network. She knows who it is for and where it hurts: the remaining range is wrong in cold weather. A good answer starts from real use and a pain seen up close.

- I pick a product I really use and whose users I know, not the most famous one.
- I say who it is made for and which need it serves, then what it does better than its competitors.
- I identify a poorly served segment and a precise pain, observed in myself or in others.
- I propose an improvement, say how I would test it cheaply and how I would measure its success.
- I avoid "add a dark mode": an improvement is justified by a need, not by a feature list.

**The answer to avoid**: "I would add a dark mode." It is a feature-list item with no need or user behind it, and the interviewer concludes I do not start from problems.

**My 30-second answer**:

> "I pick a product I really use, for example the app that comes with my e-bike. It serves people who ride every day, and it beats its competitors on ride tracking. But I saw a precise pain, in myself and in other riders: the range shown is wrong when it is cold, and people run out of battery. I would propose an estimate that takes temperature into account, and test it cheaply first with a few volunteers. I would measure success by the drop in rides cut short by a flat battery."

**Read next**: [The four risks](../../knowledge/product-management.md#the-four-risks), [Kano model](../../knowledge/product-management.md#kano-model), [HEART](../../knowledge/product-management.md#heart)

## Discovery and user research

### "How do you know an idea is worth building?"

**In plain words.** alan wants two months to code bike booking on `bike-app`. ada first proposes two weeks where she books by hand for 30 riders [example numbers]: it is a "concierge" test, a service done by hand before automating it. The riskiest assumption gets tested first, with the cheapest test.

- I list Marty Cagan's four risks ("Inspired", 2017): value, usability, feasibility, viability.
- I do an <span class="term" data-term="assumption-mapping">assumption map</span> and test first the assumptions that are important and lack evidence.
- I pick the cheapest test that answers: a <span class="term" data-term="fake-door-test">fake door</span>, a <span class="term" data-term="concierge-test">concierge</span>, a clickable prototype.
- I write the success criterion before the test, with a decision date.
- Example: a two-week concierge test with 30 riders instead of two months of building the booking feature [example numbers].

**The answer to avoid**: "If users ask for it, it is worth it." A request is not proof of use, and the team can spend two months building something nobody uses.

**My 30-second answer**:

> "For example, before coding bike booking for two months, I proposed a two-week test where I booked by hand for 30 riders, example numbers. I start from the four risks: does it have value, will people manage to use it, can we build it, is it viable for the business. I list my assumptions and test first the ones that are important and lack evidence. I pick the cheapest test: a fake door (a button that measures interest before the feature exists), a concierge or a clickable prototype. I write the success criterion before the test, with a decision date."

**Read next**: [The four risks](../../knowledge/product-management.md#the-four-risks), [Mapping assumptions](../../knowledge/product-management.md#mapping-assumptions), [Prototypes and tests](../../knowledge/product-management.md#prototypes-and-tests-fake-door-concierge-wizard-of-oz)

### "How do you run a user interview?"

**In plain words.** If ada asks grace "would you use an anti-waste recipe app?", grace will say yes to be nice. If ada asks "tell me about the last time you threw food away", she gets a fact. The interview is about the person's life, not the idea: that is the Mom Test principle.

- I follow the <span class="term" data-term="mom-test">Mom Test</span> (Rob Fitzpatrick, 2013): I talk about their life, not my idea.
- I ask for past facts ("tell me about the last time..."), never promises ("would you use...?").
- I look for a real commitment (leaving a phone number, paying upfront) rather than a compliment.
- I also interview those who left, not only the loyal ones.
- I write down exact quotes during the interview, and I do one interview a week rather than one big study a year.

**The answer to avoid**: "I show my mockup and ask whether they would use it." People answer out of politeness, and I build on promises that never come true.

**My 30-second answer**:

> "I talk about their life, not my idea. For example, instead of asking 'would you use an anti-waste app?', I ask 'tell me about the last time you threw food away'. I look for past facts, and a real commitment, like leaving a phone number or paying upfront, rather than a compliment. I also interview those who left, not only the loyal ones. I write down exact quotes, and I prefer one interview a week to one big study a year."

**Read next**: [Interviewing without bias: The Mom Test](../../knowledge/product-management.md#interviewing-without-bias-the-mom-test), [Continuous discovery and the opportunity solution tree](../../knowledge/product-management.md#continuous-discovery-and-the-opportunity-solution-tree)

### "What is an MVP? Give an example."

**In plain words.** On `bike-app`, the MVP is not a small app: ada lets 30 riders book by text message, and decides beforehand that if 18 book twice a week for two weeks, we carry on [example numbers]. An MVP (minimum viable product) is an experiment that answers one question, not a cut-price version 1.

- Eric Ries's <span class="term" data-term="mvp">MVP</span> ("The Lean Startup", 2011) is an experiment: the most validated learning for the least effort.
- It is not a cut-price version 1: one assumption, one decision criterion, a short duration.
- At the end, I persevere or pivot, based on the criterion written beforehand.
- "Minimum" is about scope, not about the quality of what is shown.
- Example: booking by text message for 30 riders; criterion: 18 out of 30 book twice a week for two weeks [example numbers].

**The answer to avoid**: "The MVP is version 1 with fewer features." We ship a sloppy product and learn nothing, because no question or criterion was set.

**My 30-second answer**:

> "To me, an MVP is an experiment: the most learning for the least effort. For example, to test bike booking, I let 30 riders book by plain text message, with a criterion written beforehand: 18 out of 30 book twice a week for two weeks, example numbers. One assumption, one criterion, a short duration. At the end, I carry on or change direction based on that criterion. 'Minimum' is about scope, not about the quality of what I show."

**Read next**: [MVP and build-measure-learn](../../knowledge/product-management.md#mvp-and-build-measure-learn), [Prototypes and tests](../../knowledge/product-management.md#prototypes-and-tests-fake-door-concierge-wizard-of-oz)

### "An executive comes with a ready-made solution, what do you do?"

**In plain words.** The head of `bike-app` says "we need booking". ada asks why, and finds the real problem: 30% of morning riders find their station empty [example number]. Before any yes or no, the PM goes back to the problem, and the executive's solution becomes one option among others.

- I say neither yes nor no: I go back to the problem ("which customer, which situation, what does it cost them today?").
- I write a <span class="term" data-term="problem-statement">problem statement</span> without the solution, and have the executive validate it.
- I propose two or three solutions, theirs included, and a quick test to decide between them.
- If their solution wins, good: I have made it measurable.
- Example: "we need booking" becomes "30% of morning riders find their station empty".

**The answer to avoid**: "I say yes, they are the boss." or "I refuse, it is not their call." In the first case the team may build the wrong thing, in the second I lose the executive's trust.

**My 30-second answer**:

> "I say neither yes nor no, I go back to the problem: which customer, which situation, what does it cost them today? For example, 'we need booking' became '30% of morning riders find their station empty', example number. I write that problem without the solution and have the executive validate it. Then I propose two or three solutions, theirs included, and a quick test to decide between them. If their solution wins, good: I have made it measurable."

**Read next**: [The problem statement](../../knowledge/product-management.md#the-problem-statement), [Influence without authority](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice)

## Prioritization and roadmap

### "How do you prioritise?", "You have five requests and one team, what do you do?"

**In plain words.** ada has five requests and one team: dark mode, accounting export, notifications, a payment fix, a new sign-up flow. She keeps the one that moves the quarter's goal, and uses a written score (RICE: reach, impact, confidence, divided by effort) to show her assumptions. The score opens the discussion, the goal settles it.

- I first go back to the quarter's goal: which request moves it?
- I use a written method, like the <span class="term" data-term="rice-score">RICE score</span> (Sean McBride, Intercom, 2016), to make the assumptions visible.
- I state its limit: RICE favours small, broad items, like a dark mode, and ignores the cost of delay.
- I handle separately what has an imposed date (contract, law), with the <span class="term" data-term="cost-of-delay">cost of delay</span> (Reinertsen, 2009).
- I write the decision and its reason, refusals included, and publish it.

**The answer to avoid**: "I take what the loudest customer asks for." The roadmap follows the noise, and the quarter's goal does not move.

**My 30-second answer**:

> "I first go back to the quarter's goal: which request moves it? For example, if the goal is new sign-ups taking a second ride, the sign-up flow comes before dark mode. I use a written method like RICE, which scores reach, impact and confidence, divided by effort, to make my assumptions visible. I know its limit: it favours small, broad items and ignores the cost of delay, so I handle separately what has an imposed date, a contract or a law. I write the decision and its reason, refusals included, and publish it."

**Read next**: [RICE](../../knowledge/product-management.md#rice), [WSJF and cost of delay](../../knowledge/product-management.md#wsjf-and-cost-of-delay), [Which method, and when it fails](../../knowledge/product-management.md#which-method-and-when-it-fails), [Exercise 3: prioritise a backlog](exercices.md#exercise-3-prioritize-a-backlog-of-eight-items-with-rice)

### "How do you say no to an executive or a big customer?"

**In plain words.** A big `bike-app` customer wants a custom dashboard. ada rephrases their real need (tracking their employees' rides), shows what would slip if the team built it, and offers an export done by hand every month. Saying no means offering a cheaper path, not closing the door.

- I rephrase the need behind the request, to show I understood it.
- I show the <span class="term" data-term="opportunity-cost">opportunity cost</span>: what slips if we take the request.
- I propose a cheaper alternative (an export done by hand for this customer) and a condition for reconsidering.
- I log every refused request and go back to its author if the context changes.
- I rely on the written goal and on data, not on my intuition alone.

**The answer to avoid**: "I say yes to keep the customer." The team drops the goal for one customer, and the next request comes with the same leverage.

**My 30-second answer**:

> "I start by rephrasing the need behind the request, to show I understood it. For example, a big customer wanted a custom dashboard, when their need was to track their employees' rides. I show the opportunity cost, meaning what slips if we accept, relying on the written goal and on data. I propose a cheaper alternative, an export done by hand every month, and a condition for reconsidering. I log every refusal and go back to its author if the context changes."

**Read next**: [Saying no](../../knowledge/product-management.md#saying-no), [Communicating a trade-off](../../knowledge/product-management.md#communicating-a-trade-off)

### "What does your roadmap look like?", "Sales wants a date, what do you answer?"

**In plain words.** The `bike-app` roadmap has three columns: "now" (precise), "next" (less precise), "later" (ideas). When sales wants a date, ada says "1 September, 80% confidence, if payment is approved by June" [example]. A roadmap never shows more precision than the team really has.

- A <span class="term" data-term="now-next-later">Now, Next, Later</span> roadmap (Janna Bastow): the precision shown matches the real precision.
- Each item says which outcome it serves: it is an outcome roadmap, not a feature list.
- I give dates where they really exist (start of the university year, contract, law), with a confidence: "1 September, 80% confidence, if...".
- For a real date, I fix the date and let the scope vary, with MoSCoW.
- I flag a risk as soon as an assumption falls, not the day before.

**The answer to avoid**: "I give the date they ask for, we will sort it out." The promise becomes firm in the customer's head, and I miss it.

**My 30-second answer**:

> "I use a roadmap in three columns, now, next, later: the precision shown matches the real precision. Each item says which outcome it serves, it is not a feature list. When sales wants a date, I give it where it really exists, with a confidence, for example '1 September, 80% confidence, if this assumption holds'. For a firm date, I fix the date and let the scope vary, by sorting what is essential from what can wait. And I flag a risk as soon as an assumption falls, not the day before."

**Read next**: [Now, Next, Later](../../knowledge/product-management.md#now-next-later), [Outcome or date roadmap](../../knowledge/product-management.md#outcome-or-date-roadmap), [Holding a date commitment](../../knowledge/product-management.md#holding-a-date-commitment), [Exercise 8: a demanded date](exercices.md#exercise-8-arbitrate-the-roadmap-against-a-demanded-date)

## Metrics and analytics

### "Which North Star would you pick for our product?"

**In plain words.** For `recipe-app`, ada picks "recipes cooked per week", not "recipes viewed": reading a recipe helps nobody have dinner. A North Star is the single number that captures the value users receive and predicts future revenue.

- I start from the value users receive: a <span class="term" data-term="north-star-metric">North Star</span> captures that value and predicts future revenue.
- For `bike-app`: rides completed per week; for `recipe-app`: recipes cooked per week, not recipes viewed.
- I break it down into <span class="term" data-term="input-metric">input metrics</span> a team can act on (active riders, rides per rider, bikes available).
- I add a counter-measure against Goodhart's law: a volume North Star grows with free rides handed out en masse.
- I refuse <span class="term" data-term="vanity-metric">vanity metrics</span> (cumulative downloads), which always go up.

**The answer to avoid**: "The number of downloads." That cumulative number always goes up, even when the product is losing its users: it is a vanity metric.

**My 30-second answer**:

> "I start from the value users receive. For example, for a bike rental app I would take rides completed per week, and for a recipe app, recipes cooked, not viewed. I break it down into input metrics a team can act on: active riders, rides per rider, bikes available. I add a counter-measure, because a volume number grows if we hand out free rides en masse. And I refuse cumulative downloads, which always go up."

**Read next**: [North Star and metric tree](../../knowledge/product-management.md#north-star-and-metric-tree), [North Star metric](../../knowledge/culture-entreprise.md#north-star-metric), [Avoiding the Goodhart trap](../../knowledge/culture-entreprise.md#avoiding-the-goodhart-trap)

### "How would you define success for this feature?"

**In plain words.** ada launches shopping lists on `recipe-app`. Before launch, she writes: "we go from 22% to 26% of new users cooking two recipes in 14 days, read on the 1st of next month, with no rise in unsubscribes" [example numbers]. Success is defined beforehand, with a baseline, a target, a date and a guardrail.

- I first say which behaviour must change, and for whom: that is the main metric.
- I use HEART (Google, CHI 2010) and its goals, signals, metrics approach, keeping only two useful categories.
- I add one or two <span class="term" data-term="guardrail-metric">guardrail metrics</span>, with their threshold written beforehand.
- I set the baseline, the target, the reading date and the decision I will take depending on the result.
- I put the <span class="term" data-term="tracking-plan">tracking plan</span> in the definition of done: no events, no measurement.

**The answer to avoid**: "If users use it, it is a success." With no baseline or target, any number can be presented as a win.

**My 30-second answer**:

> "I first say which behaviour must change, and for whom: that is my main metric. For example, for a shopping list, the share of new sign-ups cooking two recipes in 14 days, from 22% to 26%, example numbers. I add one or two guardrails, numbers that must not get worse, with their threshold written beforehand. I set the reading date and the decision I will take depending on the result. And I put event tracking in the definition of done: no events, no measurement."

**Read next**: [HEART](../../knowledge/product-management.md#heart), [Guardrail metrics](../../knowledge/product-management.md#guardrail-metrics), [Definition of done](../../knowledge/product-management.md#definition-of-done), [Exercise 4: success metrics](exercices.md#exercise-4-define-the-success-metrics-of-a-feature)

### "Active users dropped by 15% yesterday, what do you do?"

**In plain words.** On Monday, the `bike-app` dashboard shows 15% fewer active users than on Sunday. ada first checks the number is true (did tracking change?), then compares with the previous Monday, then splits by platform. She finds that only Android users on the latest version dropped.

- I check the drop is real: tracking change, late dashboard, collection bug.
- I compare with the same weekday the week before, not with the previous day.
- I separate external causes (holidays, weather, an app store outage) from internal ones (release, price, a campaign stopped).
- I segment: platform, version, country, new or existing users, <span class="term" data-term="conversion-funnel">funnel</span> step.
- I give a hypothesis, the query that checks it, then the action and how I communicate it; I watch out for <span class="term" data-term="simpson-paradox">Simpson's paradox</span>.

**The answer to avoid**: "It is probably the weather." I settle on the first cause that comes to mind, and the real bug stays in production.

**My 30-second answer**:

> "I first check the drop is real: a tracking change, a late dashboard or a collection bug. Then I compare with the same weekday the week before, not with the previous day. I separate external causes, like holidays or an app store outage, from internal ones, like a new release or a price change. Then I split: platform, version, country, new or existing users, funnel step. For example, if only Android users on the latest version dropped, I have a hypothesis, the query that checks it, then the action and how I communicate it."

**Read next**: [Investigating a metric drop](../../knowledge/product-management.md#investigating-a-metric-drop), [Funnel and activation](../../knowledge/product-management.md#funnel-and-activation), [Exercise 2: diagnose a drop](exercices.md#exercise-2-diagnose-a-drop-in-active-users)

### "Your A/B test shows +3% conversion, do we ship it?"

**In plain words.** On `bike-app`, a new button gives +3% conversion. ada sees that group B got 55% of the traffic instead of 50%: the split is broken, so the result is worthless. An A/B test (two versions shown to two randomly drawn groups) is checked before it is read.

- I first check the split between groups: a <span class="term" data-term="sample-ratio-mismatch">sample ratio mismatch</span> invalidates everything else.
- I read the <span class="term" data-term="confidence-interval">confidence interval</span> of the difference: does it contain 0, is its lower bound worth the change?
- I look at the difference week by week to spot a <span class="term" data-term="novelty-effect">novelty effect</span>.
- I check the guardrails and refuse to hunt afterwards for the segment where "it works".
- I recall the rule: sample size fixed beforehand, no stopping as soon as the number looks good.

**The answer to avoid**: "+3% is positive, let us ship it." The result may come from chance or a badly split group, and we ship a change that does nothing or does harm.

**My 30-second answer**:

> "I first check the split between groups: if we aimed for 50/50 and got 55/45, the test is invalid. Then I read the confidence interval of the difference, the range where the true effect probably lies: if it contains zero, I have proven nothing, and I check whether its lower bound is worth the change. I look at the difference week by week, to spot a novelty effect that fades. I check the guardrails and refuse to hunt afterwards for the segment where 'it works'. And the sample size is fixed beforehand, we do not stop as soon as the number looks good."

**Read next**: [Experimenting with an A/B test](../../knowledge/product-management.md#experimenting-with-an-ab-test), [A/B testing](../../knowledge/donnees-decision.md#ab-testing), [Exercise 5: read an A/B test](exercices.md#exercise-5-read-the-result-of-an-ab-test)

### "How do you know a product has found its market?"

**In plain words.** On `recipe-app`, ada follows each month's sign-ups: how many still cook after 1, 2, 3 months. If the curve drops then levels off around 25% [example number] instead of falling to zero, a group of users really needs the product. Retention that levels off is the best sign a product has found its market.

- The most reliable sign: a <span class="term" data-term="cohort-retention">cohort retention</span> curve that flattens above zero.
- Sean Ellis's test: at least 40% "very disappointed" if the product disappeared [Take with caution: a threshold drawn from its author's experience, with no published study].
- I read both per segment: one segment may have found its market while the average has not.
- Before that point, speeding up acquisition fills a leaky bucket.

**The answer to avoid**: "We get lots of sign-ups, so the market is there." Sign-ups can leave as fast as they come, and we spend money filling a leaky bucket.

**My 30-second answer**:

> "The most reliable sign, to me, is cohort retention, meaning each group of users who signed up the same month, followed over time. If the curve flattens above zero, for example around 25% after three months, example number, people really need the product. I add Sean Ellis's test: at least 40% 'very disappointed' if the product disappeared, a threshold to take with caution. I read both per segment, because one segment may have found its market while the average has not. Before that point, I do not speed up acquisition, otherwise I fill a leaky bucket."

**Read next**: [Product-market fit](../../knowledge/product-management.md#what-product-market-fit-means), [Sean Ellis's 40% test](../../knowledge/product-management.md#sean-elliss-40-test), [The flattening retention curve](../../knowledge/product-management.md#the-flattening-retention-curve)

## Execution

### "How do you write a story and its acceptance criteria?"

**In plain words.** For `bike-app`, ada writes with alan and the QA engineer: "as a rider, I return my bike so I stop paying", with the criterion "the bike becomes available again". A story describes a user need and what must happen, not the screen.

- A <span class="term" data-term="user-story">story</span> starts from a user, a need and a value, and follows INVEST (Bill Wake, 2003).
- I slice vertically: each slice goes through database, API and screen and can ship on its own.
- I write the <span class="term" data-term="acceptance-criteria">acceptance criteria</span> with the developer and the QA engineer, in Gherkin when useful.
- I describe behaviour, not the interface: "the bike becomes available again", not "the button turns grey".

**The answer to avoid**: "The story says: the button turns grey." I dictate the interface, I block the designer, and the test checks a colour instead of the behaviour.

**My 30-second answer**:

> "A story starts from a user, a need and a value. For example: 'as a rider, I return my bike so I stop paying'. I slice vertically, each slice goes through database, API and screen and can ship on its own. I write the acceptance criteria with the developer and the QA engineer, in Gherkin when useful, meaning sentences in the 'given, when, then' form. I describe behaviour, 'the bike becomes available again', not the interface, 'the button turns grey'."

**Read next**: [User stories and INVEST](../../knowledge/product-management.md#user-stories-and-invest), [Acceptance criteria](../../knowledge/product-management.md#acceptance-criteria), [Gherkin with a "Goal"](../../knowledge/conception-tests.md#gherkin-with-a-goal), [Exercise 9: slice an epic](exercices.md#exercise-9-slice-an-epic-into-stories-with-gherkin-criteria)

### "What is the product owner's role in Scrum? Scrum or Kanban for your team?"

**In plain words.** In ada's team, she orders the backlog and gives the sprint goal: "a rider can return their bike at any station". Developers decide how much they take and how. The support team next door, which mostly gets unplanned requests, works better with Kanban, a continuous flow with no sprints.

- In Scrum, the <span class="term" data-term="product-owner">PO</span> is accountable for the product's value: they write the product goal and order the backlog; developers decide how much they take and how.
- I give each sprint a one-sentence goal, not a list of tickets: it lets us negotiate scope without losing the purpose.
- I pick the framework from the work: Scrum for a feature that takes shape goal by goal, Kanban when the team mostly gets unplanned requests.
- I come to the sprint review with real users or business representatives, and leave with changes in the backlog.

**The answer to avoid**: "The PO assigns tickets to developers and sets their workload." That is the opposite of the Scrum role, and the team no longer commits to what it chose.

**My 30-second answer**:

> "In Scrum, the product owner is accountable for the product's value: they write the product goal and order the backlog, and developers decide how much they take and how. I give each sprint a one-sentence goal, for example 'a rider can return their bike at any station', not a list of tickets, which lets us negotiate scope without losing the purpose. I pick Scrum for a feature that takes shape goal by goal, Kanban when the team mostly gets unplanned requests. I come to the sprint review with real users or business people, and leave with changes in the backlog."

**Read next**: [The Scrum Team and its three accountabilities](../../knowledge/agilite.md#the-scrum-team-and-its-three-accountabilities), [The three artifacts and their commitments](../../knowledge/agilite.md#the-three-artifacts-and-their-commitments), [Scrum, Kanban or Scrumban](../../knowledge/agilite.md#scrum-kanban-or-scrumban)

### "Launch is in two weeks and the team will not make the date, what do you do?"

**In plain words.** `bike-app` must ship before the start of the university year, and alan says the team will not make it. ada does not ask for extra people: she drops ride history from the launch and keeps booking, with all its tests. When the date cannot move, the scope moves.

- I check whether the date is external (contract, season) or internal: an internal target can move.
- For an external date, I cut scope (MoSCoW), never the tests.
- I do not add people at the last minute: <span class="term" data-term="brooks-law">Brooks's law</span> (1975) says it delays things further.
- I tell stakeholders right away, with two costed options and my recommendation.
- I note what made the estimate slip, for next time.

**The answer to avoid**: "I add two developers." The newcomers need onboarding, the team slows down, and the date is missed by even more (Brooks's law).

**My 30-second answer**:

> "I first check whether the date is external, a contract or a season, or internal: an internal target can move. For an external date, I cut scope by sorting what is essential, never the tests. For example, I drop ride history and keep booking. I do not add people at the last minute, because onboarding them slows the team down further. I tell stakeholders right away, with two costed options and my recommendation, then I note what made the estimate slip."

**Read next**: [Holding a date commitment](../../knowledge/product-management.md#holding-a-date-commitment), [MoSCoW](../../knowledge/product-management.md#moscow), [Communicating a trade-off](../../knowledge/product-management.md#communicating-a-trade-off)

### "How do you prepare a launch?"

**In plain words.** The new `recipe-app` flow has been in production since Monday, but hidden behind a switch in the code (a feature flag). ada opens it to 5% of users, watches complaints, then moves to 50% and 100%. Deploying the code and showing it to people are two different moments.

- I separate deploying, enabling and launching: a <span class="term" data-term="feature-flag">feature flag</span> lets me deploy without showing.
- I open progressively (closed beta, 5%, 50%, 100%) while watching the guardrails.
- I prepare the <span class="term" data-term="go-to-market">go-to-market</span>: segment, message, channel, price, trained support and sales.
- I write the release note for the user, not for the team.
- Eight weeks later, I check whether the target outcome moved: keep, improve or remove.

**The answer to avoid**: "On launch day, we put it in production for everyone." The smallest bug hits 100% of users at once, and rolling back is slow.

**My 30-second answer**:

> "I separate deploying, enabling and launching: a feature flag, a switch in the code, lets me deploy without showing. Then I open progressively, closed beta, 5%, 50%, then 100%, while watching the guardrails. I prepare the go-to-market: who we target, which message, which channel, which price, and trained support and sales. I write the release note for the user, not for the team. Eight weeks later, I check whether the target outcome moved, and I decide to keep, improve or remove."

**Read next**: [Shipping a feature](../../knowledge/product-management.md#shipping-a-feature-flags-beta-launch), [Progressive deployment](../../knowledge/livraison.md#progressive-deployment)

### "How do you trade off new features against technical debt?"

**In plain words.** On `bike-app`, every release takes three weeks because the old payment code breaks at every change. ada does not talk about "refactoring", she says "this code costs us a week per release". Technical debt is yesterday's shortcuts slowing us down today, and it gets paid back once it is tied to an outcome.

- I do not set it against features: I tie <span class="term" data-term="technical-debt">technical debt</span> to an outcome I track (lead time, incidents).
- I ask the tech lead for the list of debts ranked by cost.
- I reserve a fixed share of capacity, for example 20%, that is not renegotiated every sprint.
- I accept deliberate, prudent debt for an MVP, if its repayment is written down.

**The answer to avoid**: "Features come first, we will handle the debt later." Later never comes, and every release gets slower and riskier.

**My 30-second answer**:

> "I do not set technical debt against features, I tie it to an outcome I track, like lead time or incidents. For example, 'the payment code costs us a week per release' is easier to defend than 'we need to refactor'. I ask the tech lead for the list of debts ranked by cost. I reserve a fixed share of capacity, for example 20%, that is not renegotiated every sprint. I accept deliberate debt for an MVP, as long as its repayment is written down."

**Read next**: [Negotiating technical debt](../../knowledge/product-management.md#negotiating-technical-debt)

## Strategy and market

### "Should we launch our offer in this new market?"

**In plain words.** `bike-app` works in Lyon and wants to open in Lille. ada counts possible customers bottom-up (for example, workers who commute less than 5 km), compares what one customer brings in with what it costs to acquire, and proposes a test in a single district. Only what already works at home is worth exporting.

- I size the market bottom-up (<span class="term" data-term="tam-sam-som">TAM, SAM, SOM</span>), from customers I can count.
- I look at the economics of one customer: <span class="term" data-term="customer-lifetime-value">customer lifetime value</span> and <span class="term" data-term="customer-acquisition-cost">acquisition cost</span>.
- I check that the product has already found its market in the original segment: otherwise, I export a problem.
- I propose a limited test (one city, one segment) with a decision criterion.
- I say what we will not do in the meantime.

**The answer to avoid**: "The market is worth 2 billion, let us go." A global number from a report says neither how many customers I can really win, nor whether each one is profitable.

**My 30-second answer**:

> "I size the market bottom-up, from customers I can count, rather than a big number from a report. I look at the economics of one customer: what they bring in over their lifetime against what they cost to acquire. I check that the product has already found its market in the original city, otherwise I export a problem. For example, I propose a test limited to one city or one segment, with a decision criterion written beforehand. And I say what we will not do in the meantime."

**Read next**: [TAM, SAM, SOM](../../knowledge/product-management.md#market-size-tam-sam-som), [LTV and CAC](../../knowledge/product-management.md#customer-value-and-acquisition-cost-ltv-and-cac), [Good and bad strategy](../../knowledge/culture-entreprise.md#good-and-bad-strategy), [Exercise 6: market size](exercices.md#exercise-6-estimate-a-market-and-the-economics-of-a-subscription)

### "A competitor launches the same feature for free, what do you do?"

**In plain words.** A `recipe-app` competitor gives away for free the shopping list ada charges for. Before reacting, she checks whether subscribers cancel, and why. If nobody leaves, copying in a panic would cost a quarter for nothing.

- I do not copy in a panic: I first check whether our customers are leaving (retention, cancellations, reasons given).
- I go back to what sets us apart and what our best customers love.
- I assess the threat with the innovator's dilemma (Christensen, 1997): a "worse but free" offer can take the low end of the market.
- I answer on value (quality, integration, service) before price.

**The answer to avoid**: "We make it free too, right now." I lose revenue without knowing whether customers were really leaving, and I do not think about what sets us apart.

**My 30-second answer**:

> "I do not copy in a panic. I first check whether our customers are leaving: retention, cancellations and the reasons given. I go back to what sets us apart and what our best customers love, for example the quality of the recipes rather than the shopping list. I still assess the threat: a worse but free offer can take the low end of the market, that is the innovator's dilemma. I answer on value first, quality, integration, service, before touching the price."

**Read next**: [The innovator's dilemma](../../knowledge/culture-entreprise.md#the-innovators-dilemma), [Wardley maps](../../knowledge/culture-entreprise.md#wardley-maps), [Sean Ellis's 40% test](../../knowledge/product-management.md#sean-elliss-40-test)

### "How would you price our subscription?"

**In plain words.** For `recipe-app`, the cost of one subscriber matters little: ada mostly looks at competitors' prices and at what users think the service is worth. She asks at which price it would be "too expensive" or "suspiciously cheap", then tests 4.99 euros in a single city [example number].

- Three references: cost, competitors, perceived value (<span class="term" data-term="value-based-pricing">value-based pricing</span>); for a digital product, mostly the last two.
- I look for an acceptable range (Van Westendorp questionnaire, 1976), then test on a segment or a city.
- I check the effect on LTV, not only on conversion.
- I decide with finance and legal, and I know a price cut is hard to take back.

**The answer to avoid**: "I take the competitor's price minus 10%." I let the competitor set my value, and a price cut is very hard to take back afterwards.

**My 30-second answer**:

> "I have three references: cost, competitors and perceived value, and for a digital product I mostly look at the last two. I look for an acceptable range with a simple questionnaire, from which price it is too expensive, from which price it looks suspicious, that is the Van Westendorp method. Then I test on a segment or a city, for example 4.99 euros, example number. I check the effect on what a customer brings in over time, not only on conversion. And I decide with finance and legal, knowing a price cut is hard to take back."

**Read next**: [Pricing basics](../../knowledge/product-management.md#pricing-basics), [LTV and CAC](../../knowledge/product-management.md#customer-value-and-acquisition-cost-ltv-and-cac)

### "How many recipes are cooked in France every evening?", "How many bikes for a city of 500,000 people?"

**In plain words.** For "how many bikes for a city of 500,000 people", ada breaks it down: how many make short trips, what share would take a shared bike, how many rides one bike makes per day. She multiplies round numbers and checks the order of magnitude. The approach is judged, not the exact result.

- A <span class="term" data-term="fermi-estimate">Fermi estimate</span>: I break the question into factors I can estimate, then multiply.
- I say each assumption out loud, with a round number.
- I check the order of magnitude at the end, by another route or a known reference.
- The approach is judged, not the number.

**The answer to avoid**: "I do not know the number." or a number thrown out with no calculation. The interviewer sees no reasoning, and that is exactly what they assess.

**My 30-second answer**:

> "I break the question into factors I can estimate, then multiply. For example, for a city of 500,000 people: I assume 10% make one short daily trip that could be done by bike, that 10% of them would take a shared bike, and that one bike serves 5 rides a day, all these numbers being example assumptions. That gives 5,000 rides, so about 1,000 bikes. I say each assumption out loud with a round number. At the end, I check the order of magnitude by another route, for example what is known about cities that already have such a service."

**Read next**: [Estimating an order of magnitude](../../knowledge/product-management.md#estimating-an-order-of-magnitude), [Exercise 6: market size](exercices.md#exercise-6-estimate-a-market-and-the-economics-of-a-subscription)

## Stakeholders and leadership

### "How do you align stakeholders who disagree?"

**In plain words.** On `bike-app`, sales wants a business subscription, support first wants fewer bugs. ada sees each one alone before the meeting, then presents two named options with what we gain and what we lose, her recommendation first. A decision is prepared before the meeting, not during it.

- I draw a <span class="term" data-term="stakeholder-map">stakeholder map</span> (power, interest) and do not forget those who bear the decision (support, maintenance).
- I see them one to one before the decision meeting (<span class="term" data-term="nemawashi">nemawashi</span>).
- I present named options, what we gain and what we lose, the recommendation first (<span class="term" data-term="pyramid-principle">pyramid principle</span>).
- Once the decision is made, I ask for <span class="term" data-term="disagree-and-commit">disagree and commit</span>, and write it down.

**The answer to avoid**: "I put them all in a room and we vote." Objections come out in public, nobody wants to lose face, and the decision does not hold afterwards.

**My 30-second answer**:

> "I first draw a stakeholder map by power and interest, without forgetting those who bear the decision, like support. I see them one to one before the decision meeting, to hear objections with no audience. For example, between sales wanting a business subscription and support wanting fewer bugs, I present two named options, what we gain and what we lose, with my recommendation first. Once the decision is made, I ask everyone to commit even if they disagreed, and I write it down."

**Read next**: [Mapping and aligning stakeholders](../../knowledge/product-management.md#mapping-and-aligning-stakeholders), [Communicating a trade-off](../../knowledge/product-management.md#communicating-a-trade-off), [Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Pyramid principle](../../knowledge/culture-entreprise.md#pyramid-principle)

### "How do you influence a team you do not manage?"

**In plain words.** ada is not the manager of alan or the developers. To convince them to rework sign-up, she has them listen to an interview recording where a rider gives up live. With no authority, the problem shown convinces, not an order given.

- I have no line authority over the team: I convince through the problem, the data and listening.
- I share user interviews and raw numbers: the team forms its own opinion.
- I make room for other people's ideas, and credit their contributions publicly.
- I write a <span class="term" data-term="one-pager">one-pager</span> for an important decision: one page, one expected decision, one date.

**The answer to avoid**: "I escalate to their manager." I win once, and lose the team's trust for every time after that.

**My 30-second answer**:

> "I have no line authority over the team, so I convince through the problem, the data and listening. For example, rather than saying 'sign-up must be redone', I have the team listen to an interview where a user gives up live, and I share the raw numbers. The team forms its own opinion. I make room for other people's ideas, and credit their contributions publicly. For an important decision, I write one page with the expected decision and a date."

**Read next**: [Influence without authority](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice), [One-pager](../../knowledge/culture-entreprise.md#one-pager), [Working Backwards](../../knowledge/product-management.md#working-backwards-the-press-release-and-faq), [Exercise 7: PR/FAQ](exercices.md#exercise-7-write-a-prfaq-for-a-new-offer)

### "What do you do in your first 90 days?"

**In plain words.** ada joins `recipe-app`. In month one, she listens to ten users and reads the numbers without changing anything. In month two, she gets a small visible win with the team. In month three, she proposes a roadmap. Understanding comes before changing.

- Month 1, understand: users (about ten interviews), numbers (funnel, retention), team and stakeholders; I read past decisions.
- Month 2, a <span class="term" data-term="quick-win">quick win</span>, visible and low risk, chosen with the team.
- Month 3, a Now, Next, Later roadmap with an outcome goal, validated by the team and leadership.
- I lean on Michael Watkins ("The First 90 Days", 2003): I negotiate the expected success with my manager from the start.

**The answer to avoid**: "I come with my vision and redo the roadmap in week one." I decide without knowing the users or the team, and lose their trust from the start.

**My 30-second answer**:

> "In month one, I understand: about ten user interviews, funnel and retention numbers, the team and stakeholders, and I read past decisions. In month two, I aim for a quick win, visible and low risk, chosen with the team, for example fixing the step where new users drop off most. In month three, I propose a now, next, later roadmap with an outcome goal, validated by the team and leadership. From the start, I negotiate with my manager what they expect as success at 90 days."

**Read next**: [The first 90 days in a new role](../../knowledge/culture-entreprise.md#the-first-90-days-in-a-new-role), [OKR](../../knowledge/culture-entreprise.md#okr)

## Behavioural questions

### "Tell me about a product or feature that failed"

**In plain words.** ada had recipe sharing built on `recipe-app` without testing whether anyone wanted it. Eight weeks later, 2% of users used it [example numbers], and she removed it. A real failure told honestly, with what changed afterwards, reassures more than a flawless record.

- I use the <span class="term" data-term="star-method">STAR method</span>: situation, task, action, result, then what I learned.
- I pick a real failure I was accountable for, not a fake flaw ("I work too much").
- I show what I measured, how I decided to stop and what I changed in my way of working afterwards.
- Example of the shape: a feature shipped without a value test, used by 2% of users, removed after eight weeks; since then, I test with a fake door before building [example numbers].

**The answer to avoid**: "I have never really failed." or "My flaw is that I work too much." The interviewer hears someone who does not learn or who hides things, and cannot trust them.

**My 30-second answer**:

> "Fictional example, to replace with my own story: on a recipe app, I pushed a recipe sharing feature because several users asked for it. I was accountable for that decision, and I had it built without a value test. Eight weeks after release, only 2% of users used it, example numbers, so I proposed removing it to lighten the product. Since then, I test with a fake door, a button that measures interest, before building anything."

**Read next**: [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method), [Prototypes and tests](../../knowledge/product-management.md#prototypes-and-tests-fake-door-concierge-wizard-of-oz)

### "Tell me about a disagreement with an engineer or a designer"

**In plain words.** alan wanted to rewrite the payment module before adding the subscription, ada wanted to ship the subscription first. They ran a two-day technical trial to measure the risk, and the result settled it. A good disagreement is about substance and is settled by a fact, not by rank.

- I tell a disagreement on substance (scope, debt, solution), not a personal conflict.
- I show that I listened to their risk before defending mine, and that we looked for a fact to settle it (a spike, a user test).
- I say who decided, and how the side that lost committed.
- I end with the result and what the relationship gained.

**The answer to avoid**: "I never have disagreements." or a story where the other person was wrong. The interviewer hears someone who avoids conflict or never questions themselves.

**My 30-second answer**:

> "Fictional example, to replace with my own story: the tech lead wanted to rewrite the payment module before we added a subscription, and I wanted to ship the subscription first for the start of the university year. I first listened to his risk: the module broke often. We ran a two-day technical trial to measure that risk. It showed that part of the module needed fixing, not all of it, and I agreed to make that the first batch. We shipped on time, and since then we look for a fact that settles things before debating."

**Read next**: [Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [The product trio](../../knowledge/product-management.md#the-product-trio), [Negotiating technical debt](../../knowledge/product-management.md#negotiating-technical-debt)

### "Data or intuition: tell me about a decision made without enough data"

**In plain words.** ada must choose the order of the sign-up screens with no data. It is reversible in an hour, so she decides fast and watches the sign-up rate. For a choice that is hard to undo, like a price change, she would look for a small test first. Caution grows with how hard the decision is to undo.

- I tell reversible decisions from irreversible ones (type 1 and type 2 decisions, Jeff Bezos, 2015 shareholder letter).
- For a reversible decision, I decide quickly with what I have and plan the measurement that will make me correct course.
- For an irreversible decision, I look for a cheap test that produces the missing data.
- I say what would have changed my mind, and what happened.

**The answer to avoid**: "I never decide without data." The team waits weeks for numbers that do not exist, for decisions that could have been fixed in a day.

**My 30-second answer**:

> "Fictional example, to replace with my own story: I had to choose the order of the sign-up screens, with no data at all about our users. The decision was reversible in an hour, so I decided fast with what I had, and planned to follow the sign-up rate for two weeks. I had written beforehand what would change my mind: a drop in that rate. It went up, numbers to replace with mine, so I kept the choice. For a decision that is hard to undo, I do not do that: I first look for a cheap test that produces the missing data."

**Read next**: [Type 1 and type 2 decisions](../../knowledge/culture-entreprise.md#type-1-and-type-2-decisions), [Deciding with data](../../knowledge/donnees-decision.md#deciding-with-data)

## AI features in the product

!!! info "Section written in November 2026"
    Models, their costs and legal obligations change fast. Dates and tool names are to check at the time of reading.

### "Would you add an AI feature to our product?", "How do you measure its quality?"

**In plain words.** ada wants `recipe-app` to suggest a menu from the fridge using AI. If the AI gets a recipe wrong, a dinner is ruined; if it got a refund wrong, money would be lost. The starting point is a useful task, and the more an error costs, the more a human checks.

- I start from an opportunity, not the technology: which frequent task would an approximate answer already help?
- I ask what a wrong answer costs: a <span class="term" data-term="hallucination">hallucination</span> about a recipe costs a dinner, about a refund it costs money.
- The more an error costs, the more I keep a <span class="term" data-term="human-in-the-loop">human in the loop</span>.
- Before launch, an <span class="term" data-term="llm-eval">eval</span> on real questions, with a written threshold; I replay it at every model change.
- After, I measure task success, not the number of messages, with a guardrail (complaints), the cost per request and the duty to tell users (AI Act, article 50, from 2 August 2026, to check).

**The answer to avoid**: "Yes, everyone is adding AI." I start from the technology instead of the need, and launch without knowing how to measure whether the answers are good.

**My 30-second answer**:

> "I start from an opportunity, not the technology: which frequent task would an approximate answer already help? For example, suggesting a menu from what is left in the fridge. I ask what a wrong answer costs: an AI invention about a recipe costs a dinner, about a refund it costs money, and the more an error costs, the more I keep a human who approves. Before launch, I evaluate on real questions with a written threshold, and I replay that test at every model change. After, I measure task success, not the number of messages, with complaints as a guardrail, the cost per request and the duty to tell users."

**Read next**: [An AI feature in the product](../../knowledge/product-management.md#an-ai-feature-in-the-product), [Hallucination](../../knowledge/ia-agents.md#hallucination), [Testing an agent-based system](../../knowledge/ia-capacites.md#testing-an-agent-based-system), [The four risk levels of the AI Act](../../knowledge/ia-entreprise.md#the-four-risk-levels)

## Elimination criteria

Three questions where a single bad answer is enough to rule out a PM candidate.

| Interviewer's question | Answer that eliminates | What I answer | Read next |
|---|---|---|---|
| "How do you know your feature succeeded?" | "It shipped on time", or "users liked it in the demo". | Through a behaviour change measured against a baseline, with a guardrail, read on a date set before launch; and I say what I would have done if the number had not moved. | [Outcomes over outputs](../../knowledge/product-management.md#outcomes-over-outputs), [Guardrail metrics](../../knowledge/product-management.md#guardrail-metrics) |
| "How do you validate an idea with users?" | "I show them the mock-up and ask whether they would use it." | I get them to tell past facts following the Mom Test, I test the riskiest assumption with a fake door or a concierge, with a criterion written beforehand. | [The Mom Test](../../knowledge/product-management.md#interviewing-without-bias-the-mom-test), [Prototypes and tests](../../knowledge/product-management.md#prototypes-and-tests-fake-door-concierge-wizard-of-oz) |
| "Who decides the technical solution and the estimate?" | "I do: I give the team the detailed specs and the date." | The team estimates and the tech lead picks the solution; I give the problem, the outcome and the constraints, and I propose cutting scope when the range exceeds the appetite. | [The product trio](../../knowledge/product-management.md#the-product-trio), [Estimating and slicing](../../knowledge/product-management.md#estimating-and-slicing) |

## The 3 things a PM does all the time

1. **Start from the users' problem, heard from them.** I talk to users every week and write the problem before the solution. Example: "we need booking" becomes "morning riders find their station empty".
2. **Choose, and say what we do not do.** One outcome goal, an explicit prioritisation method, reasoned refusals. Example: dark mode waits, because it does not move the second ride of new sign-ups.
3. **Measure the effect and correct.** Baseline, target, guardrail, reading date, and the courage to remove what does not help. Example: a feature used by 2% of users after eight weeks is removed, and the lesson changes the next discovery.

## Simple structure for an oral answer

For a behavioural question, I follow the STAR method and end with what I learned ([Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method)). For a case study, I follow this thread:

1. **Clarify**: which goal, which constraint, which horizon? One or two questions, not ten.
2. **Users**: which precise segment, and why this one?
3. **Needs**: which painful situations, how often?
4. **Options**: three solutions, from the lightest to the heaviest.
5. **Choice**: which one, why, and what I do not do.
6. **Measurement**: main metric, input metric, guardrail, baseline and target.
7. **Risks and next steps**: the limit of my choice, and the test that would check it cheaply.

The core idea: a product manager is not judged by the number of features shipped. They pick the right problem for the right users, make assumptions visible, test before building, measure the effect and know how to stop what does not help.

## Measuring success

I am almost always asked "how do you know it worked?". My answer takes the same shape for every initiative: a **baseline** measured before (for example, 22% of `recipe-app` new sign-ups cook two recipes in their first 14 days), the **same measure after**, on the next cohorts, and a **guardrail metric** that must not degrade (the rate of notifications switched off, or support tickets). Then I give, per solution, an internal <span class="term" data-term="sli">SLI</span> and <span class="term" data-term="slo">SLO</span>; an <span class="term" data-term="sla">SLA</span> only makes sense when a customer has signed a promise.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| quarterly outcome goal | share of shipped bets that move their outcome the right way | at least 1 in 3 [Take with caution: example order of magnitude, depends on the product] | n/a: no external contract |
| continuous discovery | user interviews per trio per week | at least 1 a week, 10 weeks out of 12 [Take with caution: example value] | n/a: no external contract |
| activation | share of new sign-ups who cook 2 recipes within 14 days | from 22% to 30% in one quarter [Take with caution: example value] | n/a: no external contract |
| external date commitment | share of dates promised to partners kept over the year | at least 90% [Take with caution: example value] | depends on the contract: a date promised to a partner may carry a penalty |
| feature launch | share of targeted users who used it at least once within 30 days | at least 15% [Take with caution: example value] | n/a: no external contract |
| AI feature | share of questions solved without a ticket, with stable complaints | at least 40% [Take with caution: example value, no external standard] | n/a: no external contract |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Jumping to the solution**: on "design a product for X", I describe screens in the first minute. | The interviewer sees neither the segment, nor the need, nor the reason for the choice. | I clarify, pick a segment and a need, then three solutions ([Structure for an oral answer](#simple-structure-for-an-oral-answer)). |
| **Covering everyone**: I design for "students" or "users". | The answer stays generic and nothing is prioritised. | I pick a precise segment and say why ([Product sense](#product-sense)). |
| **Measuring delivery**: I answer "the feature shipped on time". | Elimination criterion: I show I judge output, not outcome. | Baseline, target, guardrail and reading date ([Measuring success](#measuring-success)). |
| **Trusting the score**: I rank the backlog by RICE score and stop there. | Dark mode goes ahead of what serves the goal. | The score opens the discussion, the goal decides ([Prioritization](#prioritization-and-roadmap)). |
| **Concluding on the first cause**: "active users are down, it is the weather". | The real bug stays in production. | Real, external or internal, then segment ([Metrics and analytics](#metrics-and-analytics)). |
| **Answering in the conditional**: I say "I would" with no lived story. | The answer sounds like a recited book. | One STAR story per theme, with my numbers ([Behavioural questions](#behavioural-questions)). |
| **Promising a date to please**: I give sales the date they want. | The promise becomes firm in their head, and I miss it. | A date with its confidence and conditions, variable scope ([Prioritization](#prioritization-and-roadmap)). |
