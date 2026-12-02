# Workplace Engineer interview: the questions

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: workplace engineer (or corporate engineer, IT engineer), system administrator aiming at an engineering role, IT support lead who automates, security engineer focused on devices and identity, platform engineer taking over internal IT.
    - **Uses**: I prepare a workplace engineer interview next week and I want the list of questions with an answer outline; the day before, I reread a single theme, like identity; I look for the Knowledge page that explains a notion I want to quote, like SCIM; I prepare one lived story per theme, like a departure whose access cut-off I automated.

This page lists, theme by theme, the questions a Workplace Engineer gets asked, worded the way the interviewer says them. For each question, I read the answer outline (a few lines, in the first person), then I open the linked Knowledge section, which holds the full explanation, the examples and the pitfalls. The outline is not something to recite: it structures **a lived story**, with my own numbers (new hires ready on day one, cut-off delay at departure, tickets avoided). When I have not lived a case, I present it as a scenario and explain my reasoning.

The role mixes three jobs: identity and access, workstations, and support. The interviewer looks for someone who handles all three **as code** (versioned, reviewed, tested, measured) and treats employees as the users of a product. The company `acme.example`, the team `team-core` and the people `ada` and `grace` are fictitious; the numbers are examples. The live exercises, with corrected scripts, queries and plans, are in [Workplace Engineer interview: the exercises](exercices.md).

## The role and IT as a product

### "What is a workplace engineer, and how is it different from support or IT operations?"

**In plain words.** The workplace engineer is responsible for everything an employee uses to work: their account, their computer, their online tools, the office network, support. They run those services, evolve them, fix the hard outages, manage vendors, and arbitrate between security, cost and employee comfort. Automation is one of their means, not the definition of the job.

- The scope: identity and access, workstations, collaboration tools and SaaS, office network, support, outside the product the company sells.
- Run and evolve those services: a new SaaS connected properly, an email migration, a new access rule.
- Keep them available and fix complex incidents, the ones support cannot solve (a broken SSO login, a profile that cuts Wi-Fi).
- Manage vendors and contracts, and support employees through changes.
- Arbitrate: the safest rule is not always the right one if it costs everyone an hour a day.
- Automation, where it improves the service: every request that keeps coming back is a sign that a rule, a form or a self-service page is missing.

**Concrete example.** A typical week of a workplace engineer at acme.example [example]:

| Day | What they do | The role behind it |
|---|---|---|
| Monday | fixes with the vendor an SSO broken since the payroll tool's certificate was renewed | solving a complex incident |
| Tuesday | compares two MDM offers and negotiates the exit clause of the current contract | managing vendors |
| Wednesday | writes the rule that creates accounts from the HRIS, with its test | automating |
| Thursday | presents the move to passkeys to the committee, and what it costs travelling sales people | supporting change, arbitrating |
| Friday | checks the backups of the identity provider configuration and the outage runbook | keeping services available |

Support, for its part, handles requests one by one; operations keeps the existing systems running. The workplace engineer does both at a wider level, and improves the service.

**The answer to avoid**: "My job is to automate to get rid of tickets." It is part of the work, not all of it: the interviewer also looks for someone who keeps services running, fixes hard outages and manages vendors.

**My 30-second answer**:

> "The workplace engineer is responsible for everything an employee uses to work, outside the product the company sells: their identity, their computer, their online tools, the office network and support. I run and evolve those services, I fix the incidents support cannot solve, and I manage vendors and their contracts. I constantly arbitrate between security, cost and employee comfort: a very safe rule that costs everyone an hour a day is not a good rule. I automate where it improves the service, for example creating accounts from the HRIS, with a test. And I support every change, because a good configuration nobody understands generates tickets."

**Read next**: [The role: workplace engineering](../../knowledge/workplace.md#the-role-workplace-engineering), [Terminology](../../knowledge/workplace.md#terminology)

### "How do you treat internal IT as a product?", "How do you know whether employees are happy with IT?"

**In plain words.** Employees are my customers. If ada waits three days for access to the payroll tool, the company loses that time, even though no server is down. I measure that lost time the way a product team measures its users.

- My users are the employees, and their lost time is my first indicator.
- I start from their frequent tasks (joining, getting access, replacing a laptop) rather than from the tools I administer.
- I publish a measurable promise, like <span class="term" data-term="day-one-readiness">day-one readiness</span>: 95% of joiners ready at 9 a.m. [example figure].
- I measure by ticket category, with a short question after each closed ticket and a twice-yearly survey, and I publish three actions after each survey.
- A team that works around IT (a tool bought with a card) gives me a product signal, not a lack of discipline.

**Concrete example.** The dashboard I publish every month at acme.example [example figures]:

``` { .text .ex-illus title="Illustration · monthly IT dashboard" }
Joiners ready at 9 a.m.   : 46 of 50 (92%, promise 95%)
Average time for access   : 3 days in January, 4 h in June (automated form)
Satisfaction after ticket : 4.3 of 5 (312 answers)
Top category              : "access to the payroll tool", 18% of tickets
Product signal            : 3 teams pay for a note-taking tool by credit card
Published actions         : self-service payroll access, group offer for the note-taking tool
```

**The answer to avoid**: "Employees are happy, we get few complaints." Few complaints can mean people work around IT, not that they are satisfied.

**My 30-second answer**:

> "I treat IT as a product whose users are the employees. I start from their frequent tasks, joining, getting access, replacing a laptop, not from the tools I administer. I publish a measurable promise, for example 95% of new hires ready at 9 a.m. on day one. For satisfaction, I ask one short question after each ticket and run a survey twice a year, then I publish three actions. And if a team buys a tool on a credit card without me, I take it as a product signal, not a fault."

**Read next**: [The role: workplace engineering](../../knowledge/workplace.md#the-role-workplace-engineering), [Joining and leaving as a product](../../knowledge/workplace.md#joining-and-leaving-as-a-product), [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done)

### "What would you do in your first three months?"

**In plain words.** The trap is to arrive with a list of tools to replace. I start by watching how ten real joiners and ten real leavers actually go, then I show a first win, then I propose a plan.

- Month 1, understand: I follow ten real joiners and ten real leavers, I read a month of tickets by category, I list the admin tools and who has access to them.
- I take a baseline: cut-off delay at departure, share of encrypted and up-to-date devices, share of SaaS behind SSO.
- Month 2, prove: a quick, low-risk win, like a form that automates the most frequent access request.
- Month 3, set direction: a roadmap of three to five costed projects, agreed with security and HR, with what I will not do.
- I also check two serious risks right away: do emergency accounts (last-resort admin accounts, see [below](#what-is-an-emergency-account-and-how-do-you-protect-it)) exist, and do administrators have strong MFA?

**Concrete example.** My 90 days at acme.example, as a calendar [example figures]:

``` { .text .ex-illus title="Illustration · my first 90 days" }
Week 1        : I check the 2 emergency accounts and the MFA of the 6 admins
Weeks 1 to 4  : I follow 10 joiners and 10 leavers, I sort 380 tickets by category
End of month 1: baseline: access cut 2 days after a departure, 70% of SaaS behind SSO
Month 2       : quick win: the most frequent access request goes through a form
Month 3       : roadmap of 4 costed projects, approved by security and HR
                and what I will not do: no MDM change this year
```

**The answer to avoid**: "I migrate everything to my favourite tool in the first month." I change things before I understand what really breaks, and I lose the teams' trust.

**My 30-second answer**:

> "In month one, I learn: I follow ten real joiners and ten leavers, I read a month of tickets by category, and I measure a baseline, like the time to cut access when someone leaves. Right away, I check two serious risks: do emergency accounts exist, and do admins have strong MFA? In month two, I prove value with a quick, low-risk win, for example a form that automates the most frequent access request. In month three, I propose three to five costed projects, agreed with security and HR, and I also say what I will not do."

**Read next**: [The first 90 days in a new role](../../knowledge/culture-entreprise.md#the-first-90-days-in-a-new-role), [Measuring success (workplace)](../../knowledge/workplace.md#measuring-success), [Emergency accounts](../../knowledge/workplace.md#emergency-accounts-break-glass)

## Identity and access

### "What is the difference between SSO and SCIM? Between SAML and OIDC?"

**In plain words.** ada joins and opens the project management tool. SSO checks that it is really her. But if nobody created her account in that tool, she gets "account not found": creating and closing that account is SCIM's job.

- <span class="term" data-term="sso">SSO</span> says **who** logs in: the application delegates login to the identity provider.
- <span class="term" data-term="scim">SCIM</span> (RFC 7643 and 7644, published in 2015) **creates and closes** accounts in the application, through a standard REST API; without it, ada hits "account does not exist" and grace keeps her account after she leaves.
- <span class="term" data-term="saml">SAML 2.0</span> (OASIS, 2005) passes through the browser an XML assertion signed by the identity provider; OpenID Connect (2014) a JWT token on top of OAuth 2.0.
- In practice: SAML for many established SaaS, OIDC for recent and mobile applications; above all I check whether the vendor reserves SSO for its most expensive plan.

**Concrete example.** What ada and grace go through in the project management tool, depending on what is connected:

| What is connected | ada joins on Monday | grace leaves on Friday |
|---|---|---|
| neither SSO nor SCIM | one more password, and an account created by hand through a ticket | her password still works on Monday |
| SSO only | she logs in, then gets "account not found" (unless the vendor creates the account at first login) | she can no longer log in, but her account stays, with its paid licence and its API tokens |
| SSO and SCIM | her account exists before 9 a.m., in the right groups | her account is disabled at 6 p.m.; the licence is freed if the app does it on deactivation, otherwise a monthly check recovers it |

**The answer to avoid**: "With SSO, leavers are handled." SSO blocks the login, but the account stays open in the application, with its paid licence and sometimes a still-valid API token.

**My 30-second answer**:

> "SSO answers 'who is logging in': the application delegates the login to the identity provider. SCIM answers 'who has an account': it creates, updates and closes accounts in the application through a standard API. Without SCIM, ada joins and has no account, and grace leaves and keeps hers. SAML and OIDC are two ways of doing SSO: SAML passes through the browser an XML assertion signed by the identity provider, OIDC a JWT token. In practice, many established SaaS speak SAML, newer applications OIDC, and I mostly check whether the vendor keeps SSO for its most expensive plan."

**Read next**: [Identity provider and SSO](../../knowledge/workplace.md#identity-provider-and-sso), [Automatic provisioning: SCIM](../../knowledge/workplace.md#automatic-provisioning-scim), [OpenID Connect](../../knowledge/securite.md#openid-connect-oidc-knowing-who-is-logged-in)

### "Someone leaves the company tonight at 6 p.m. Walk me through everything that happens."

**In plain words.** grace leaves tonight. Blocking her password is not enough: if she is already logged in on her phone, she stays logged in until her session is cut. A departure is a chain of steps triggered by the HRIS, plus a check the next day.

- The <span class="term" data-term="hris">HRIS</span> is the source of truth: the departure is entered there with its time, and it is the trigger.
- At 6 p.m., the identity provider suspends the account and revokes its sessions and tokens; SCIM deactivates application accounts; the MDM locks the laptop if it has not been returned.
- Revoking in the identity provider does not cut everything: each application keeps its own session, sometimes for hours, and some tokens (API, OAuth) live until they expire. For sensitive applications, I also call their own revocation, and I check their real behaviour once, in a calm moment.
- Applications without SSO each open a named task; files and the mailbox go to the manager according to the policy.
- Everything is logged, and a check on D+1 confirms that no access remains.
- For a contentious departure (dismissal, suspected fraud), the cut-off is triggered by hand during the exit meeting, coordinated with HR and the manager, without waiting for 6 p.m.

**Concrete example.** The log of grace's departure, as I want to be able to read it the next day [example figures]:

``` { .text .ex-illus title="Illustration · grace's departure, evening log" }
17:30      HR: grace's departure entered in the HRIS, effective 18:00
18:00      identity provider: account suspended, 4 sessions and 2 tokens revoked
18:01      SCIM: 11 applications, accounts disabled (9 licences freed automatically, 2 to free by hand)
18:02      MDM: laptop not returned, lock sent
18:02      2 tasks opened: accounting tool and signature tool (no SSO)
18:05      files and mailbox: transfer to ada (her manager) started
D+1 09:00  check: 0 session, 0 active account, 2 tasks closed: OK
```

If the D+1 check finds an account still active, it opens a ticket in my name instead of going unnoticed.

**The answer to avoid**: "I disable her account in the identity provider, that's it." This is the classic dealbreaker: open sessions, API tokens and apps without SSO stay usable.

**My 30-second answer**:

> "Everything starts from the HRIS: HR enters the departure with its time, and the HRIS triggers it. At 6 p.m., the identity provider suspends grace's account and revokes her sessions and tokens. But each application keeps its own session, so for sensitive applications I also call their revocation. SCIM disables her accounts in the applications, the MDM locks her laptop if it is not returned. The few apps without SSO each open a named task, and her files go to her manager according to the policy. Everything is logged, and the next day a check confirms she has no access left."

**Read next**: [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis), [Departure: retaining and transferring data](../../knowledge/workplace.md#departure-retaining-and-transferring-data), [Exercise 1: joiners and leavers](exercices.md#exercise-1-automating-joiners-and-leavers-from-the-hris)

### "How do you handle a team change?", "How do you stop someone from piling up access rights?"

**In plain words.** ada moves from finance to the data team. She gets the data access, but nobody thinks of removing the finance access. After three moves, she can read payroll, contracts and customer data: this is the case most often missed.

- The mover in the <span class="term" data-term="joiner-mover-leaver">joiner, mover, leaver</span> cycle is the case most often missed: new access gets added and the old one is never removed.
- I never grant access to a person: I grant it to a group computed from an HRIS attribute (team, job, country), so changing team removes the old group the same day.
- For on-request access, a quarterly <span class="term" data-term="access-review">access review</span> by the access owner, with the last login shown.
- Example: after three team changes, ada held the rights of three teams; with computed groups, she only has `team-data`'s.

**Concrete example.** ada's path, with and without computed groups:

| Step | Access granted by hand | Groups computed from the HRIS |
|---|---|---|
| joins finance | finance group added through a ticket | enters `team-finance` (rule "team equals finance") |
| moves to data | data added, finance forgotten | leaves `team-finance` and enters `team-data` the same day |
| moves to product | product added, finance and data forgotten | leaves `team-data` and enters `team-product` |
| result | three sets of rights, payroll included | one set of rights, the one of her current team |

**The answer to avoid**: "I grant access on request, case by case." Every access granted by hand stays after the team change, and nobody knows any more why it exists.

**My 30-second answer**:

> "The team change is the case most often missed: new access is added and old access is forgotten. So I never grant access to a person. I grant it to a group computed from the HRIS, for example 'team equals data'. When HR changes ada's team, she leaves the finance group and joins the data group the same day, with no ticket. For access granted on request, the owner of that access reviews it every quarter, with the last login date in front of them."

**Read next**: [Groups, roles and access reviews](../../knowledge/workplace.md#groups-roles-and-access-reviews), [Modeling permissions: RBAC](../../knowledge/securite.md#modeling-permissions-rbac-abac-rebac)

### "Which MFA would you choose, and for whom first?", "Should passwords change every 90 days?"

**In plain words.** An SMS code can be copied: a fake site asks ada for the code, she types it, the attacker uses it within a minute. A passkey or a FIDO2 key only works on the real site, so the fake site gets nothing.

- <span class="term" data-term="phishing-resistant-mfa">Phishing-resistant MFA</span> (a FIDO2 key or a <span class="term" data-term="passkey">passkey</span>) binds the proof to the real domain name, so a fake site gets nothing; SMS and codes can be copied.
- Administrators of the identity provider, the MDM and mail first, then everyone, group by group.
- Two registered methods per person, and a recovery that follows an identity check procedure written with security and HR (channel registered in advance, authorized role, single-use code), never a plain call to support.
- No to changes every 90 days: NIST SP 800-63B (2017, confirmed in 2025) asks for a change only after a compromise.

**Concrete example.** The same fake site, two outcomes:

1. ada gets an email "your session is expiring" with a link to `acme-example-login.com`, a perfect copy of the login page.
2. With an SMS code: she types her password and the code, the fake site replays them on the real one at once, and the attacker is logged in.
3. With her passkey: the browser finds no passkey registered for that domain name, nothing is sent, the attacker only has the password, which is not enough.
4. My rollout order: the 12 admins in week 1, `team-core` in week 2, then one department a week [example figures].

**The answer to avoid**: "We have SMS MFA, we're protected." SMS and six-digit codes fall to a simple fake login page.

**My 30-second answer**:

> "I choose phishing-resistant MFA: a passkey or a FIDO2 key. It is bound to the real domain name, so a fake site cannot use it, whereas an SMS code can be copied. I start with the admins of the identity provider, the MDM and email, then everyone, group by group. Each person enrols two methods, and recovery follows an approved identity check procedure, never a simple call to support. And no, I do not force password changes every 90 days: NIST says to change them only after a compromise."

**Read next**: [Phishing-resistant MFA](../../knowledge/workplace.md#phishing-resistant-mfa), [Misconception: changing passwords every 90 days](../../knowledge/workplace.md#misconception-changing-passwords-every-90-days), [Social engineering](../../knowledge/cybersecurite.md#social-engineering)

### "What is an emergency account, and how do you protect it?"

**In plain words.** One Monday, a badly written access rule locks out every admin, me included. Without an emergency account, nobody can fix the rule. That account is the spare key kept in a safe.

- A <span class="term" data-term="break-glass-account">break-glass account</span> is an administrator account excluded from conditional access rules, kept under lock, to repair things when a wrong rule or an MFA outage locks everyone out.
- Two accounts, not tied to a person, protected by FIDO2 keys kept in a safe.
- Every login triggers an immediate alert to security.
- I test it every quarter: an account never tested does not work on the day it is needed, an account without an alert is a back door.

**Concrete example.** The Monday it is needed, step by step:

1. 9 a.m.: I turn on a conditional access rule that requires an MFA method nobody has registered yet. Everyone is locked out, me included.
2. grace and I open the safe and take the FIDO2 key of the `breakglass-01` account.
3. I log in: security gets the alert within a minute and calls me to confirm it is intended.
4. I disable the rule, everyone logs in again; the incident lasted 25 minutes [example figure].
5. I close it: key back in the safe, login justified in the ticket, and the rule goes back to report-only mode.

**The answer to avoid**: "We have a shared admin account whose password everyone knows." That is a back door: nobody knows who uses it, and nothing alerts when it is used.

**My 30-second answer**:

> "An emergency account is an admin account that is excluded from conditional access rules. It is for when a wrong rule or an MFA outage locks everyone out, me included. I keep two, tied to no person, protected by FIDO2 keys stored in a safe. Any login triggers an immediate alert to security. And I test it every quarter: an account never tested does not work on the day it is needed."

**Read next**: [Emergency accounts (break-glass)](../../knowledge/workplace.md#emergency-accounts-break-glass)

### "One application refuses SSO logins since this morning, the others work. How do you investigate?"

**In plain words.** Every application works except one. So the identity provider works. The problem is very likely between it and that application, in a setting that no longer matches on both sides.

- A single application affected: it is very likely a configuration mismatch on that application, not an identity provider outage; I still glance at the vendor's status page.
- I read the <span class="term" data-term="saml-assertion">SAML assertion</span> in the identity provider's log or with a browser extension, and compare field by field.
- The frequent causes: <span class="term" data-term="clock-skew">clock skew</span>, an audience or return address that does not match, a signing certificate renewed on one side only, an identifier in the wrong format.
- I do not "fix" it by turning off signature checking or by raising the clock tolerance to one hour.
- For the future, a list of SAML applications with their certificate's expiry date and an alert 30 days before.

**Concrete example.** This morning's assertion, compared field by field with the settings of the purchasing application:

| Field | What the application expects | What the assertion contains | Verdict |
|---|---|---|---|
| audience | `https://purchasing.example/saml` | `https://purchasing.example/saml` | same |
| return address | `https://purchasing.example/acs` | `https://purchasing.example/acs` | same |
| identifier | email address | email address | same |
| signing certificate | fingerprint `3F:A2` (the old one) | signed with `9C:41` (renewed yesterday) | **the cause** |

Fix: I load the new certificate into the application, without touching signature checking. The alert 30 days before expiry would have prevented the outage.

**The answer to avoid**: "I turn off signature checking to unblock everyone." Logins work again, but anyone can forge an assertion and log in.

**My 30-second answer**:

> "Only one application is affected, so it is very likely a setting of that application, not an identity provider outage; I still glance at the vendor's status page. I read the SAML assertion in the identity provider's log or with a browser extension, and compare it to the application's settings, field by field. Frequent causes: a signing certificate renewed on one side only, a clock skew, a return address or an identifier in the wrong format. I do not fix it by turning off signature checking. For the future, I keep a list of SAML applications with their certificate expiry, and an alert 30 days before."

**Read next**: [Debugging a SAML login](../../knowledge/workplace.md#debugging-a-saml-login), [Exercise 2: SAML login](exercices.md#exercise-2-debugging-a-failing-saml-login)

## Device management

### "How would you get 50 new hires ready on the same Monday?", "A new hire works remotely, how does she get her laptop?"

**In plain words.** ada works from Bordeaux and starts on Monday. Nobody in IT touches her Mac: it is shipped wrapped to her home. On first boot, it asks Apple "who do I belong to?". Apple Business Manager, the register where the company finds all its Macs by serial number, answers "acme.example, go to its MDM". The MDM then configures it on its own. That is zero-touch enrolment.

- <span class="term" data-term="zero-touch-enrollment">Zero-touch enrollment</span>: the laptop is tied to the company by serial number at purchase (Apple Business Manager or Windows Autopilot), delivered still wrapped to the person, and enrolls itself in the MDM on first boot.
- Accounts are created from the HRIS ten days before, disabled until the day before, with the team's groups.
- The promise: at 9 a.m., encrypted laptop, active account, passkey to register in two minutes, team applications installed.
- I measure the share of joiners ready at 9 a.m., and I agree a minimum entry delay with HR.

**Concrete example.** ada's start, from her HR record to 9 a.m. [example figures]:

``` { .text .ex-illus title="Illustration · ada's remote start" }
D-14       HR enters ada's start in the HRIS (agreed minimum notice: 10 working days)
D-10       account ada@acme.example created, disabled, in team-core
D-7        Mac ordered, serial number visible in Apple Business Manager
D-3        Mac delivered to ada in Bordeaux, still wrapped
D-1 18:00  account enabled
D 08:50    ada turns on the Mac: MDM enrolment, FileVault, the team's 9 apps
D 09:00    ada registers her passkey in 2 minutes: ready
```

That Monday, 48 of 50 joiners are ready at 9 a.m.; the other 2 were entered by HR the day before, which feeds my discussion about minimum notice.

**The answer to avoid**: "IT prepares each laptop by hand the week before." At 50 joiners it does not hold, and every hand-prepared laptop ends up slightly different.

**My 30-second answer**:

> "I use zero-touch enrolment. When the company buys a Mac from an authorized reseller, its serial number lands on its own in Apple Business Manager, Apple's register that says who owns each device and which MDM to send it to. The Mac is shipped sealed to the person; on first boot, it checks that register and enrols itself in the MDM, which configures it. On Windows, it is the same idea with Autopilot. Accounts are created from the HRIS ten days ahead, disabled until the day before, with the team's groups. My promise: at 9 a.m., encrypted laptop, active account, a passkey to enrol in two minutes, the team's apps installed. I measure the share of joiners ready at 9 a.m., and I agree with HR on a minimum entry delay, because a joiner entered the day before breaks the promise."

**Read next**: [Zero-touch enrollment](../../knowledge/workplace.md#zero-touch-enrollment), [Joining and leaving as a product](../../knowledge/workplace.md#joining-and-leaving-as-a-product), [Onboarding (DevX)](../../knowledge/devx.md#onboarding), [Exercise 4: remote onboarding](exercices.md#exercise-4-designing-zero-touch-onboarding-for-a-remote-hire)

### "What is an MDM, and what does declarative management change?"

**In plain words.** An MDM is IT's remote control over company laptops: it installs settings and apps, and can lock or wipe a lost laptop. Declarative management changes how orders are given: I describe the desired state, the laptop takes care of it.

- An <span class="term" data-term="mdm">MDM</span> keeps a link with every enrolled device: it pushes configuration profiles, applications and commands (lock, wipe), and receives an inventory.
- With Apple's <span class="term" data-term="declarative-device-management">declarative device management</span> (2021, extended to the Mac in 2022), the server sends a desired state, the device applies and keeps it on its own, then reports its changes.
- It is the same idea as GitOps: I describe the result, not the steps.
- I check what my tool supports before planning a migration, and I watch the yearly expiry of the Apple push certificate.

**Concrete example.** A macOS update to enforce before Friday, with the two ways of giving the order:

| Situation | Command-based MDM | Declarative management |
|---|---|---|
| what the server sends | an "install the update" command, then it asks for the state again later | a desired state: "macOS at version 15.2 by Friday 6 p.m. at the latest" [example version] |
| ada postpones the update | the server resends commands and polls the Mac until it goes through | the Mac shows the reminders itself and installs at the deadline |
| I want to know where the fleet stands | I wait for the next inventory | the Mac reports its version change on its own |

The available declarations depend on the macOS version and on my MDM: to check before promising a date.

**The answer to avoid**: "An MDM is an antivirus." The MDM configures and inventories devices; detecting attacks is the EDR's job.

**My 30-second answer**:

> "An MDM keeps a link with every enrolled device. It pushes configuration profiles, apps and commands, like lock or wipe, and receives an inventory back. With Apple's declarative management, the server no longer sends a series of orders: it sends a desired state, for example 'this software installed and up to date', and the device applies it, keeps it on its own and reports its changes. It is the same idea as GitOps: I describe the result, not the steps. Before migrating, I check what my tool really supports."

**Read next**: [MDM and configuration profiles](../../knowledge/workplace.md#mdm-and-configuration-profiles), [Apple declarative device management](../../knowledge/workplace.md#apple-declarative-device-management)

### "Developers want Linux, and sales people want their personal phone. What do you answer?"

**In plain words.** I answer neither yes nor no. I ask: can I prove this device is encrypted, up to date and locked? If yes, it gets access; if not, it does not reach sensitive applications.

- Linux: yes if I can prove the same controls (encryption, updates, screen lock) with a configuration tool and an inventory agent like osquery; otherwise a Mac or a remote development environment.
- Personal phone (<span class="term" data-term="byod">BYOD</span>): no full takeover, but an enrollment mode that separates company data (User Enrollment on iPhone, work profile on Android). What I can wipe without touching the rest depends on the system, the enrollment mode and the MDM: I check it before promising it. On a personal computer, this separation often does not exist: I rather give access through the browser, read-only, or through a virtual desktop.
- Conditional access refuses sensitive applications to non-compliant devices.
- I write down what the company sees on a personal device, for trust and for GDPR.

**Concrete example.** Four requests, a single question: what can I prove?

| Request | What I can prove | My answer |
|---|---|---|
| grace, a developer, wants a mainstream Linux distribution | encrypted disk, updates, screen lock, reported by osquery | yes, the same access as with a Mac |
| a developer wants a distribution my agent cannot inventory | nothing | a Mac or a remote development environment |
| ada, in sales, wants her email on her personal phone | user enrolment: company data kept apart, passcode | yes for email and calendar; when she leaves, only the company data is wiped |
| the same phone, not enrolled | nothing | email refused by conditional access, with a page that explains how to enrol |

**The answer to avoid**: "No, the policy forbids it." Developers install Linux anyway, and IT sees nothing any more.

**My 30-second answer**:

> "For Linux, I say yes if I can prove the same controls as elsewhere, encryption, updates, screen lock, with a configuration tool and an agent like osquery. Otherwise, I offer a Mac or a remote development environment. For sales people's personal phones, I do not take full control of the device: an enrollment mode separates company data, and I check what my MDM can really wipe without touching the rest before promising it. Conditional access refuses sensitive apps to a device that does not prove its compliance. And I write down plainly what the company can see on a personal device, for trust and for GDPR."

**Read next**: [Linux and personal devices (BYOD)](../../knowledge/workplace.md#linux-and-personal-devices-byod), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

### "Which MDM would you choose for a mixed macOS, Windows and Linux fleet?"

**In plain words.** There is no best MDM in the absolute. I start from what the company already uses, Microsoft 365 or Google Workspace, and from the share of Macs, PCs and Linux in the fleet.

- I start from the suite in place: with Microsoft 365 and Entra ID, Intune is the natural choice for Windows; on Google Workspace without Microsoft, an all-in-one tool like JumpCloud brings directory, SSO and MDM together for all three systems.
- An Apple-specialist tool (Jamf, Kandji) goes further on Macs; I pick it when Macs are the majority.
- I check declarative management for Macs, zero-touch enrollment and what is really managed on Linux (often inventory and a few settings).
- One MDM per platform, and device compliance reported to the identity provider for conditional access.
- Whatever MDM I choose, Apple Business Manager is still needed for Macs: it is not an MDM, it is Apple's register that sends each new Mac to the chosen MDM. JumpCloud, Jamf or Intune all plug into ABM the same way.

**Concrete example.** Three fictional fleets, three different answers [example figures]:

| Fleet described | My choice | Why not the other option |
|---|---|---|
| 300 devices, 80% Windows, Microsoft 365 and Entra ID | Intune | often included in the Microsoft licence (to check depending on the plan), and compliance goes straight to Entra ID; JumpCloud would add one more directory |
| 150 devices on Google Workspace, 40% Mac, 40% Windows, 20% Linux | JumpCloud | Jamf only manages Apple devices, I would need a second tool for 90 devices |
| 120 devices on Google Workspace, 90% Mac | Jamf or Kandji | an all-in-one tool usually goes less far on Macs (declarative management, apps), to check on the current version |

In all three cases, the Macs come in through Apple Business Manager, connected to the chosen MDM.

**The answer to avoid**: "Jamf, it's the best." The interviewer hears a tool name, not an answer to the fleet described, which also has PCs and Linux.

**My 30-second answer**:

> "I start from the suite already in place. With Microsoft 365 and Entra ID, Intune is the natural choice for Windows. On Google Workspace without Microsoft, an all-in-one tool like JumpCloud combines directory, SSO and MDM for all three systems. If Macs are the majority, an Apple-specialised tool like Jamf or Kandji goes further on them. I check three points: declarative management for Macs, zero-touch enrolment, and what is really managed on Linux, often just inventory. And device compliance must flow to the identity provider for conditional access."

**Read next**: [MDM and configuration profiles](../../knowledge/workplace.md#mdm-and-configuration-profiles), [Choosing tools](../../knowledge/workplace.md#choosing-tools)

## Endpoint security and compliance

### "How do you know every disk is encrypted?"

**In plain words.** A laptop stolen on a train: if it is encrypted, it is lost hardware; if not, it is a data leak. The question hides a trap: the MDM report only sees laptops enrolled in the MDM.

- The MDM enforces <span class="term" data-term="disk-encryption">disk encryption</span> (FileVault, BitLocker) and escrows the recovery key, readable by few people and logged.
- I check in two ways: the MDM report, and an <span class="term" data-term="osquery">osquery</span> query across the fleet, which also catches devices that left the MDM.
- I compare the MDM inventory with the purchase records: a laptop missing from both is the most dangerous.
- Conditional access refuses the payroll application to an unencrypted device, and the evidence is exported every month for the audit.

**Concrete example.** The reconciliation I run every month across three sources [example figures]:

``` { .text .ex-illus title="Illustration · monthly reconciliation of purchases, MDM, osquery" }
Purchases (invoices)   : 412 laptops
MDM, enrolled          : 405, of which 405 encrypted (the report says 100%)
osquery, active agents : 408, of which 406 encrypted
Gaps:
  3 laptops seen by osquery but not by the MDM: left the MDM, 2 of them not encrypted
  4 laptops bought, seen by neither: 2 in stock, 1 stolen and reported, 1 missing
```

The 2 unencrypted laptops already cannot open payroll thanks to conditional access; the missing laptop, the most dangerous one, becomes a ticket in the name of its last user.

**The answer to avoid**: "The MDM says 100%." It says 100% of the devices it knows. A laptop that left the MDM or was never enrolled does not show up.

**My 30-second answer**:

> "The MDM enforces encryption, FileVault on Mac and BitLocker on Windows, and keeps the recovery key in a logged vault. But I do not rely on its report alone: it only sees the devices it manages. I also run an osquery query across the fleet, and compare the MDM inventory with the purchase inventory. The most dangerous laptop is the one that appears in neither. Finally, conditional access refuses the payroll app to an unencrypted device, and I export the proof every month for the audit."

**Read next**: [Disk encryption](../../knowledge/workplace.md#disk-encryption), [EDR and osquery](../../knowledge/workplace.md#edr-and-osquery), [Exercise 3: osquery](exercices.md#exercise-3-finding-non-compliant-devices-with-osquery)

### "How do you organize patching? An actively exploited flaw is published this morning, what do you do?"

**In plain words.** A flaw is already used by attackers. The real question is not "should we update" but "how many devices are exposed, and how fast can I fix them".

- <span class="term" data-term="patch-management">Patch management</span> sets deadlines by risk (NIST SP 800-40, revision 4, 2022): for example 48 h for a flaw in CISA's <span class="term" data-term="kev">KEV</span> catalog, 14 days for an ordinary update, 60 to 90 days for a major version [example deadlines].
- For today's flaw: I measure exposure with osquery (how many devices run the vulnerable version), I push the patch on a fast track, with a forced restart after notice.
- For the rest: rings, then a deadline with a limited number of deferrals.
- I measure the share of devices up to date on D+14, and I send the list of laggards to their managers.

**Concrete example.** The morning of the flaw, hour by hour [example figures]:

``` { .text .ex-illus title="Illustration · browser flaw added to the KEV catalog" }
08:30      alert: browser flaw added to the KEV catalog, fixed version released
08:45      osquery: 214 of 410 devices run a vulnerable version
09:30      fix pushed to ring 0 (IT team, 12 devices), I test video calls and SSO
11:00      fix pushed to the whole fleet, notice: forced restart tonight at 7 p.m.
D+1 09:00  osquery: 9 devices still vulnerable, all switched off yesterday; list sent to managers
D+2 08:30  48 h deadline: 0 vulnerable device
```

**The answer to avoid**: "I wait for next month's update cycle." An actively exploited flaw does not wait: deadlines depend on risk, not on the calendar.

**My 30-second answer**:

> "I set deadlines by risk, for example 48 hours for a flaw already exploited and listed in CISA's KEV catalogue, and 14 days for an ordinary update; these numbers are examples to agree with security. For this morning's flaw, I first measure exposure: an osquery query tells me how many devices run the vulnerable version. Then I push the fix on a fast track, with a forced restart after notice. For ordinary updates, I go through rings, then a deadline with a limited number of deferrals. I measure the share of devices up to date at day 14 and give the list of laggards to their managers."

**Read next**: [Patching: cadence and deadlines](../../knowledge/workplace.md#patching-cadence-and-deadlines), [Rollout rings](../../knowledge/workplace.md#rollout-rings), [Exercise 5: major macOS version](exercices.md#exercise-5-planning-a-major-macos-upgrade)

### "Developers want admin rights on their laptop, what do you answer?"

**In plain words.** A sales person installs one tool a quarter, a developer installs some every week. Giving them the same rule either blocks the developer or opens too wide for the sales person.

- I answer neither "never" nor "yes to everyone": <span class="term" data-term="local-admin-rights">local admin rights</span> are granted according to real use.
- A sales person who installs a tool once a quarter: a self-service application catalog, no rights.
- A developer who installs tools every week: temporary rights on demand, for example 30 minutes, logged.
- A team that needs drivers or virtual machines: permanent rights with an <span class="term" data-term="edr">EDR</span> and a justification reviewed every year.
- I pilot the change with volunteer developers before tightening for everyone.

**Concrete example.** Three profiles at acme.example, three answers [example figures]:

| Who | Real usage | What I grant | Why not the next option |
|---|---|---|---|
| ada, in sales | one tool a quarter | the self-service catalog | temporary rights would open a door she does not need |
| grace, a developer | 3 or 4 tools a week | 30-minute rights on request, logged | with the catalog alone, half her tools would be missing, so 4 tickets a week |
| `team-core`, drivers and virtual machines | system settings every day | permanent rights, an EDR, a yearly review | 30 minutes, asked for ten times a day: the team would work around it |

Pilot: 10 volunteer developers for a month, on average 3 rights requests a week each, none blocked for more than 2 minutes.

**The answer to avoid**: "Never admin, that's the rule." Developers lose hours in tickets or work around it with a personal machine.

**My 30-second answer**:

> "I answer neither 'never' nor 'yes for everyone': I grant admin rights according to real use. A sales person who installs a tool a quarter gets a self-service app catalogue, with no rights. A developer who installs tools every week gets temporary rights on request, for example 30 minutes, logged. A team that needs drivers or virtual machines keeps permanent rights, with an EDR and a justification reviewed every year. I try it first with volunteer developers before applying it to everyone."

**Read next**: [CIS Benchmarks and admin rights](../../knowledge/workplace.md#cis-benchmarks-and-admin-rights), [EDR and osquery](../../knowledge/workplace.md#edr-and-osquery)

### "What is zero trust for employees? Should we keep the VPN?"

**In plain words.** A VPN is a badge that opens the whole building: once connected, the laptop sees every internal server. If an attacker steals grace's password, they get in everywhere. Zero trust replaces that single badge with a check at the door of each application: who are you, is your laptop the company's and up to date, are you allowed into this application?

- Zero trust (BeyondCorp, Google, 2014): being "inside the network" no longer grants anything. Each application checks the person and their device at every login.
- Three questions at every login: who is it (MFA, passkey); is the device managed, encrypted and up to date (<span class="term" data-term="device-trust">device trust</span>, reported by the MDM); is this person allowed into this application. <span class="term" data-term="conditional-access">Conditional access</span> is the rule that combines those three answers.
- Example: ada opens payroll from a café on her company Mac: access granted. From the family computer: refused, the device is not managed. In the office without her passkey: refused too, the network no longer counts.
- I keep the <span class="term" data-term="vpn">VPN</span> at first, then retire it application by application. An old application that only works internally, like the HR intranet, goes behind a <span class="term" data-term="ztna">ZTNA</span>: a gatekeeper in front of that one application, instead of opening the whole network.
- I turn on every new rule in <span class="term" data-term="report-only-mode">report-only mode</span> first: a week of seeing who would have been blocked, without blocking anyone.

**Concrete example.** What changes if grace's password is stolen:

| | VPN | Zero trust (conditional access and ZTNA) |
|---|---|---|
| what is checked | the password, once, at connection | the person and their device, for each application |
| what I see once connected | the whole internal network | only the applications I am allowed into |
| grace's password is stolen | the attacker reaches every internal server | they are blocked: their computer is not a managed device, and they do not have the passkey |

**The answer to avoid**: "Zero trust is a product: we buy a ZTNA and switch off the VPN on Monday." It is not a product, it is a rule (every access checks the person and the device), and the old application that only works internally breaks on Monday morning.

**My 30-second answer**:

> "With a VPN, once connected, my laptop sees the whole internal network: if an attacker steals a password, they get in everywhere. Zero trust is Google's BeyondCorp idea: being inside the network no longer grants anything. Each application checks three things at every login: who I am, with strong MFA, whether my device is managed and up to date, according to the MDM, and whether I am allowed into this application. For example, ada opens payroll from a café on her company Mac, it works; from the family computer, it is refused. I do not switch off the VPN in one go: I retire it application by application, and an old internal application goes behind a ZTNA, a gatekeeper in front of that one application. Every new rule runs in report-only mode first, to see whom it would have blocked."

**Read next**: [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access), [Office network](../../knowledge/workplace.md#office-network), [Zero trust](../../knowledge/securite.md#zero-trust-and-service-to-service-identity)

### "How do you prepare an ISO 27001 or SOC 2 audit?", "How far can we monitor employees' devices?"

**In plain words.** The auditor does not believe a sentence, they want dated proof: the list of the quarter's leavers with the time each account was cut. If I look for it in audit week, the logs are often already gone.

- <span class="term" data-term="iso-27001">ISO 27001</span> and <span class="term" data-term="soc2">SOC 2</span> ask for dated evidence drawn from the systems: departures, access reviews, MFA, encryption, changes.
- I produce this evidence continuously (monthly export), not in the audit week; the <span class="term" data-term="audit-log">audit log</span> is exported out of the consoles, whose default retention is short.
- On the <span class="term" data-term="gdpr">GDPR</span> side, what EDR, MDM and DLP collect must be necessary, announced to employees and kept for a limited time.
- I write down what is collected, why, who reads it and for how long: that is what lets me say no to an excessive monitoring request.

**Concrete example.** The evidence folder exported every month, ready before the auditor asks [example figures]:

``` { .text .ex-illus title="Illustration · monthly evidence folder" }
evidence/2026-11/
├── leavers.csv          14 leavers, HR entry time and access cut time
├── access-reviews.pdf   6 reviews signed by the access owners
├── mfa.csv              100% of accounts, 2 methods or more
├── encryption.csv       MDM export and osquery query result
└── audit-log/           identity provider log, kept 13 months
```

On monitoring: management asks for screenshots of laptops. My document says the EDR collects processes and network connections, not the screen; the request goes beyond the stated purpose, so I say no and offer the logs that already exist.

**The answer to avoid**: "We prepare the audit the month before." Consoles keep logs for a short time: last year's proof no longer exists.

**My 30-second answer**:

> "ISO 27001 and SOC 2 ask for dated proof taken from the systems: leavers, access reviews, MFA, encryption, changes. I produce it continuously, with a monthly export, not in audit week, and I export the audit log out of the consoles, because their default retention is short. For employee monitoring, GDPR requires that what the EDR, the MDM or the DLP collects is necessary, announced and kept for a limited time. I write down what is collected, why, who reads it and for how long. That document is what lets me say no to an excessive monitoring request."

**Read next**: [Compliance and evidence](../../knowledge/workplace.md#compliance-and-evidence), [Personal data and GDPR](../../knowledge/securite.md#personal-data-and-gdpr-in-the-architecture), [SIEM](../../knowledge/securite.md#siem-centralizing-and-correlating-security-logs)

## Automation and workplace as code

### "Why put the identity provider's or the MDM's configuration in Git?"

**In plain words.** One Friday, someone removes a group by mistake in the web console, and 80 people lose access to the payroll tool. Nobody knows who clicked or what to restore. With the configuration in Git, the change would have been reviewed first, and could be undone.

- In a web console, nobody knows who changed what, and a wrong click cannot be reviewed.
- With <span class="term" data-term="infrastructure-as-code">infrastructure as code</span> (Terraform with the Okta or Entra ID providers, Fleet in YAML), every change goes through a merge request: the CI runs the <span class="term" data-term="terraform-plan">plan</span>, a colleague reviews it, the merge applies.
- A nightly `plan` detects <span class="term" data-term="configuration-drift">drift</span> made by hand.
- I protect critical resources with `prevent_destroy`, and the Terraform token lives in a secret manager.
- Example: a group computed by a rule instead of a list of people, which keeps nobody after a departure.

**Concrete example.** The Friday of the removed group, replayed with the configuration in Git:

1. grace opens a merge request that removes a group she thinks is unused.
2. CI shows the plan: `Plan: 0 to add, 0 to change, 1 to destroy`, on the `payroll-users` group (80 members) [example figure].
3. ada reviews, sees "destroy" and asks why: this group opens the payroll tool. The merge request is closed, nobody lost access.
4. If someone makes the same removal by hand in the console, the nightly plan flags the drift the next morning, and I recreate the group by applying the code.
5. With `prevent_destroy` on that group, even a merge done by mistake fails instead of deleting it.

**The answer to avoid**: "The web console is enough, it has a history." The history says who clicked, not why, and nothing is reviewed before it applies.

**My 30-second answer**:

> "In a web console, a wrong click goes to production with no review. So I describe the configuration as code, for example with Terraform and the Okta or Entra ID provider. Every change goes through a merge request: CI shows the plan, a colleague reviews it, the merge applies it. A plan run every night detects what was changed by hand. And I protect critical resources against deletion, with a Terraform token stored in a secrets manager."

**Read next**: [Configuration in Git](../../knowledge/workplace.md#configuration-in-git), [Secret managers](../../knowledge/securite.md#secret-managers-for-machines-and-for-humans), [Exercise 9: Terraform](exercices.md#exercise-9-managing-identity-provider-groups-in-terraform)

### "How do you write a script that touches accounts safely?"

**In plain words.** A script that touches accounts acts on hundreds of people in a few seconds, so a small mistake becomes a big outage. Three typical accidents: a badly copied address suspends a director instead of grace; the HRIS export comes back empty because of an outage, and the script believes all 800 employees have left; the script crashes halfway through a departure, and grace keeps half of her access. Each safeguard in the answer answers one of those accidents.

**Concrete example.** Each safeguard, against the accident it prevents:

| Safeguard | The accident it prevents | Concretely |
|---|---|---|
| input comes from the HRIS, by employee ID | I type `ada.martin` instead of `ada.martini`, and suspend the wrong person | the script reads the HR departure record and takes its stable ID (`E1042`), never an address typed by hand |
| input sanity check | the HRIS export comes back empty or half empty, and everyone looks gone | if the export holds fewer than 95% of yesterday's employees [example threshold], the script stops before touching anything |
| <span class="term" data-term="dry-run">dry-run mode</span> first | I find out what the script does after it has done it | it prints the list of planned actions without changing anything, and a colleague reviews it before the real run |
| cap on accounts touched | a wrong filter hits everyone before I understand | above 10 accounts in one run [example threshold], it stops and asks for human approval |
| exclusion list | it suspends a service account or an emergency account, which have no HR record | those accounts are listed apart and the script never touches them |
| suspend before deleting | a mistake erases data for good | suspending is undone in one click; deletion comes 30 to 90 days later, through another job |
| <span class="term" data-term="idempotency">idempotent</span> steps | the script crashes at step 4 of 7: rerun, it fails on step 1 already done, or does it twice | each step checks the state first ("already suspended? skip"), so I rerun safely |
| log and ticket on error | a silent failure: grace keeps her access and nobody knows | every action is written down (who, what, when, result), and an error opens a ticket instead of stopping the script silently |
| service account with limited rights | a script bug has every right on the tenant | the script runs with an account that can suspend and revoke sessions, nothing more, and never with my admin account |

What dry-run mode prints before a departure:

``` { .text .ex-illus title="Illustration · dry-run output" }
$ offboard --employee E1042 --dry-run
[dry-run] employee E1042: grace.durand@acme.example (HR record: leaves on 12/02 at 18:00)
[dry-run] suspend account grace.durand@acme.example
[dry-run] revoke 3 sessions and 2 OAuth tokens
[dry-run] lock laptop C02Y (MDM)
[dry-run] transfer files and mailbox to ada.martin@acme.example (manager)
[dry-run] open 1 ticket: local account in the accounting tool
[dry-run] 1 account touched, cap 10: OK. Nothing was changed.
```

**The answer to avoid**: "I test my script in production on one account, and if it works I run it on everyone." One account reveals neither the empty export, nor the wrong filter, nor the crash halfway: the first real run can suspend 800 people.

**My 30-second answer**:

> "I start from the possible accidents. To avoid touching the wrong person, the script reads the HRIS and takes the employee ID, never an address typed by hand. To stop an empty export from making it look like everyone left, it checks that the export holds roughly as many employees as yesterday, and it stops above a cap, for example ten accounts touched at once. I run it in dry-run mode first: it prints the list of actions, a colleague reviews it, and only then do I run it for real. It suspends before deleting, never touches service accounts or emergency accounts, and each step checks the state before acting, so I can rerun it after a crash. Finally, it runs with a limited-rights account, logs every action, and an error opens a ticket instead of going unnoticed."

**Read next**: [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis), [Idempotency](../../knowledge/architecture.md#idempotency), [Webhook](../../knowledge/api-rest-async.md#webhook), [Exercise 1: joiners and leavers](exercices.md#exercise-1-automating-joiners-and-leavers-from-the-hris)

### "How do you roll out a new configuration across the fleet without breaking everything?"

**In plain words.** A new firewall profile reaches 300 laptops in ten minutes. If it blocks the video call tool, the whole company is cut off from its customers. So I roll it out in steps, like a production release.

- A wrong profile reaches the whole fleet in minutes: I treat it like a production release.
- I apply it in <span class="term" data-term="rollout-ring">rings</span>: the IT team, then volunteers from every department, then half the fleet, then the rest.
- Stop criteria are written beforehand: number of related tickets, broken business tool.
- The rollback is prepared (remove the profile from the group) and tested on ring 0.
- Example: a firewall profile that would have cut the sales team's video tool, stopped at ring 1.

**Concrete example.** The firewall profile, ring by ring, with a stop criterion written beforehand: more than 5 related tickets [example figures]:

| Ring | Who | What happened |
|---|---|---|
| 0 | IT team, 12 devices, 2 days | nothing broken; rollback tested: profile removed from the group in 10 minutes |
| 1 | volunteers from every job, 30 devices including 10 in sales | 6 "video call cut" tickets in sales: criterion reached, profile removed the same day |
| 1 again | the same people, fixed profile (video tool port opened) | no ticket in 3 days |
| 2 and 3 | half the fleet, then the rest | rollout finished in 2 weeks |

Without rings, all 300 laptops would have lost video calls the same morning.

**The answer to avoid**: "I push it to the whole fleet, it's faster." A mistake hits everyone at once, often before the first ticket.

**My 30-second answer**:

> "I treat a profile like a production release, because a wrong profile reaches the whole fleet in minutes. I apply it in rings: the IT team, then volunteers from each business team, then half the fleet, then the rest. Before starting, I write the stop criteria, for example a broken business tool or more than five related tickets. The rollback, removing the profile from the group, is prepared and tested on the first ring. Example: a firewall profile that cut the sales team's video calls was stopped at the second ring, on about ten people."

**Read next**: [Rollout rings](../../knowledge/workplace.md#rollout-rings), [Progressive deployment](../../knowledge/livraison.md#progressive-deployment), [Exercise 5: major macOS version](exercices.md#exercise-5-planning-a-major-macos-upgrade)

### "How do you test a configuration change before production?"

**In plain words.** There is no single recipe: a Terraform group, a script, an access rule and a device profile are each tested their own way. The answer shows I know a test for each kind of change.

- I review the plan in the merge request: "1 group added, 0 destroyed"; a plan that destroys must be explained.
- I apply first in a test organization of the identity provider, filled with fictitious accounts.
- For a script, unit tests with a fake API client, and dry-run mode on real data.
- For a conditional access rule, report-only mode for a week, then the list of who would have been blocked.
- For a device profile, ring 0 on the team's own machines.

**Concrete example.** One test per kind of change, and what each one caught before production [example figures]:

| Change | Test | What the test caught |
|---|---|---|
| a group resource renamed in the Terraform code | plan reviewed in the merge request | `1 to add, 1 to destroy`: the group and its access would have been deleted then recreated; I add a `moved` block |
| new group rule in the identity provider | test organization filled with fake accounts | the rule also added interns to the finance group |
| departure script | unit tests with a fake API client | an HR record without a manager crashed the file transfer |
| conditional access rule | one week in report-only mode | 23 logins would have been blocked, including the payroll service account |
| proxy profile | ring 0 on the IT team's laptops | it broke the video tool's automatic update |

**The answer to avoid**: "I test on my own account." My admin account looks like no employee account, so the test proves almost nothing.

**My 30-second answer**:

> "It depends on what I change. For Terraform, I review the plan in the merge request: a plan that destroys something must be explained. For the identity provider, I apply first in a test organization populated with fake accounts. For a script, unit tests with a fake API client, then the dry-run mode on real data. For a conditional access rule, a week in report-only mode, then I look at who would have been blocked. For a device profile, the first ring on the IT team's machines."

**Read next**: [Configuration in Git](../../knowledge/workplace.md#configuration-in-git), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

### "Script, Terraform or no-code tool: how do you choose?"

**In plain words.** The three tools are not competitors: in one company, I use all three, each for one kind of work. Terraform describes **what must exist** (groups, access rules). A script performs **a sequence of risky actions** in a precise order (a departure). A no-code tool chains **a few simple steps around a human approval** (a licence request), and the helpdesk can change it without a developer.

To choose, I ask three questions, in this order:

1. **Is it a state that must stay true over time?** For example "the `team-data` group exists and gives access to the data warehouse". Then Terraform: every night it compares what exists with what is written, and reports the difference.
2. **Is it a sequence of actions, triggered by an event, where a mistake is costly?** For example grace's departure: suspend, cut sessions, lock the laptop, transfer files. Then a versioned, tested script with a dry-run mode.
3. **Is it a small chain of a few APIs around a human approval?** For example ada asks for a Figma licence, grace approves in chat, ada is added to the group. Then a no-code <span class="term" data-term="workflow-automation">workflow</span> tool like n8n or Okta Workflows.

**Concrete example.** The three tools at acme.example:

| Tool | Made for | Example at acme.example | Why not the other two |
|---|---|---|---|
| Terraform | describing what must exist, reviewed in a merge request | the 40 groups, the rule "team equals data", the payroll conditional access rule | a script does not see that an admin changed a group by hand; a no-code workflow has no plan reviewed before applying |
| script | a sequence of one-off actions, in order, tested and rerunnable | grace's departure in 7 steps, importing 50 joiners on a Monday | Terraform cannot "do" a one-off action (lock a laptop, transfer files); a no-code workflow is hard to test and has no dry-run mode |
| no-code workflow | a few APIs in response to a request, with a human approval | ada asks for Figma in the portal, grace approves in chat, ada joins `figma-users`, the ticket closes | Terraform does not react to a request; a script means calling a developer to change a form label |

**How they work together.** In the Figma example, the three tools share the work. Terraform creates the `figma-users` group and connects it to the Figma app through SSO. The no-code workflow adds or removes members on request. The departure script removes grace from all her groups on the day she leaves. The rule that prevents conflicts: **each object has a single tool that changes it.** If Terraform also listed the members of `figma-users`, it would remove ada every night, because she is not written in its code. So Terraform manages the group, not its members.

- In every case: one limited-rights service account per tool, a log of every run, and a named owner.
- The no-code workflow is exported as JSON into Git when the tool allows it, to keep a history.

**The answer to avoid**: "I pick a single tool for everything, it's simpler." All scripts, and nobody sees that a group was changed by hand; all no-code, and a 7-step departure becomes impossible to test; all Terraform, and I cannot lock a laptop.

**My 30-second answer**:

> "The three are complementary, and I use all three. Terraform for what must exist and stay right, like groups and access rules: every night, it compares reality with what is written. A tested script, with a dry-run mode, for a sequence of risky actions in a precise order, like grace's departure. A no-code tool like n8n for small requests with a human approval, like a Figma licence approved in chat, because the helpdesk can change it on its own. They work together: Terraform creates the Figma group, the workflow adds people to it on request, the script removes them when they leave. My rule: each object has only one tool that changes it, otherwise they fight, for example Terraform removing every night what the workflow added."

**Read next**: [No-code and low-code workflows](../../knowledge/workplace.md#no-code-and-low-code-workflows), [Configuration in Git](../../knowledge/workplace.md#configuration-in-git), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis)

### "Do you write PowerShell? How do you make an admin script safe?"

**In plain words.** On a Microsoft fleet, PowerShell is the everyday tool. The interviewer mostly wants to know whether my scripts can run without breaking things: dry run, limited rights, logs.

- On Windows and Microsoft 365, <span class="term" data-term="powershell">PowerShell</span> with the Microsoft Graph module; on Google Workspace, the Admin SDK in Python or the GAM tool.
- `-WhatIf` (or a dry-run mode) before any real run, reviewed by a colleague.
- The narrowest permission scope that is enough, a service identity in production, and every action logged.
- Every step can be replayed without side effects, and a failure opens a ticket instead of leaving a half-done state.

**Concrete example.** A script that removes unused licences, run in dry-run mode first [example figures]:

``` { .text .ex-illus title="Illustration · licence script run with -WhatIf" }
PS> .\Remove-UnusedLicense.ps1 -InactiveDays 90 -WhatIf
What if: remove the licence of grace@acme.example (last login 124 days ago)
What if: remove the licence of ada@acme.example (last login 97 days ago)
Planned total: 17 licences on 17 accounts, cap 20: OK. Nothing was changed.
Identity used: application "licences-auto", rights limited to users and licences
```

For real, a network outage stops it at the 9th account: rerun, it skips the 8 already done ("licence already removed, skipping") and opens a ticket for the 9th instead of stopping silently.

**The answer to avoid**: "Yes, I run my scripts with my global admin account." A script bug then has every right on the tenant.

**My 30-second answer**:

> "Yes: on Windows and Microsoft 365, I use PowerShell with the Microsoft Graph module; on Google Workspace, the Admin SDK in Python or the GAM tool. Before any real run, I run the script with `-WhatIf`, or a dry-run mode, and a colleague reviews it. I give it the narrowest permission scope that works, with a service identity in production, not my account. Each step can be replayed with no side effect, and a failure opens a ticket rather than leaving a half-done state."

**Read next**: [PowerShell, Microsoft Graph and GAM](../../knowledge/workplace.md#powershell-microsoft-graph-and-gam), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis)

## SaaS and collaboration tools

### "Teams buy SaaS without going through IT, what do you do?"

**In plain words.** The marketing team pays for a survey tool on a credit card. If I forbid it, they open personal accounts and I lose all visibility. I would rather know it exists and connect it properly.

- I do not start by forbidding: forbidden <span class="term" data-term="shadow-it">shadow IT</span> moves to personal accounts, even less visible.
- I discover tools through spending (cards, expense reports), "Sign in with Google or Microsoft" logins and the <span class="term" data-term="oauth-consent">OAuth consents</span> granted by employees.
- For each tool: an owner, a decision (connect to SSO and SCIM, replace with the tool already paid for, close), a review before renewal.
- I offer a fast purchasing path for small tools without sensitive data.

**Concrete example.** What I find in one month at acme.example, and what I decide [example figures]:

| Tool found | How I found it | My decision |
|---|---|---|
| marketing's survey tool, 12 accounts, paid by card | expense report | replaced by the forms tool we already pay for, answers exported before closing |
| diagram tool, 45 users | OAuth consents "Sign in with Google" | kept, connected to SSO and SCIM, named owner: grace |
| PDF extension that reads all of Drive, 3 users | OAuth consents | closed, consents removed, ada gets an approved alternative |

The fast path: a tool under 500 euros a year with no sensitive data [example threshold] is approved within 48 hours. Going through IT becomes quicker than paying with a card.

**The answer to avoid**: "I forbid any purchase outside IT." Shadow IT moves to personal accounts, even less visible.

**My 30-second answer**:

> "I do not start by forbidding, because forbidden shadow IT just hides better. I find the tools through spending, cards and expense reports, through 'Sign in with Google or Microsoft' logins, and through the OAuth consents employees granted. For each tool, I name an owner and decide: connect it to SSO and SCIM, replace it with a tool we already pay for, or close it. And I offer a fast purchase path for small tools with no sensitive data, so that going through IT is simpler than going around it."

**Read next**: [SaaS sprawl and shadow IT](../../knowledge/workplace.md#saas-sprawl-and-shadow-it), [Build, buy or partner](../../knowledge/culture-entreprise.md#build-buy-or-partner)

### "How do you cut licence costs?"

**In plain words.** The company pays for 200 licences of a drawing tool, but only 120 people logged in this month [example figures]. The other 80 are often former employees or forgotten accounts.

- I compare paid licences with accounts active in the last 30 days, tool by tool.
- SCIM disables the account at departure; depending on the application and its contract, the licence is freed at once or still counted while the account exists. Without SCIM, I pay for months of ghost accounts; with it, I still check paid licences against active accounts every month.
- I spot duplicate tools (three survey tools) and consolidate at renewal.
- An archive licence rather than a full licence for a suspended account we keep.
- Example: 40 licences of a drawing tool without a login for three months [example figure], freed after a message to the people concerned.

**Concrete example.** The quarterly review of a drawing tool, line by line [example figures]:

``` { .text .ex-illus title="Illustration · licence review of a drawing tool" }
paid licences                          200
active in the last 30 days             120   kept
inactive for 1 to 3 months              15   kept, reviewed next quarter
inactive for more than 3 months         40   message to the people, no answer within 15 days: removed
former employees' accounts (no SCIM)    25   removed, 3 of them under legal hold: archive licence
at renewal: 135 full licences and 3 archive licences, instead of 200
```

The former employees' line is the telling one: it disappears for good the day the tool is connected to SCIM.

**The answer to avoid**: "I negotiate a discount with the vendor." I pay less for licences nobody uses.

**My 30-second answer**:

> "Tool by tool, I compare paid licences with accounts active in the last 30 days. SCIM disables the account when someone leaves, but depending on the application the licence is not always freed automatically, so I keep this monthly check. I also spot duplicate tools, like three survey tools, and consolidate at renewal. For a suspended account we must keep, an archive licence costs less than a full one. Example: 40 licences with no login for three months, freed after a message to the people concerned."

**Read next**: [SaaS sprawl and shadow IT](../../knowledge/workplace.md#saas-sprawl-and-shadow-it), [Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership)

### "What happens to the files and mailbox of someone who leaves?"

**In plain words.** grace leaves. Her manager needs the contracts she was handling, but her mailbox also holds private and HR exchanges. I close access right away, transfer what the policy allows, and only delete after checking legal obligations.

- Suspend right away, without deleting: the data stays, the door is closed.
- Transfer file ownership to the manager within the week, redirect or share the mailbox for a few weeks, according to the written policy.
- Check for a <span class="term" data-term="legal-hold">legal hold</span> before any deletion.
- Archive or delete after the set period, for example 30 to 90 days.
- Limit the transfer to what the policy allows: a mailbox can hold private or HR exchanges.

**Concrete example.** grace's departure (manager: ada), over three months:

1. Day 0, 6 p.m.: account suspended, sessions cut; an auto-reply says to write to ada.
2. Day 3: ownership of her files (1,200 files [example figure]) moves to ada, stored in a "grace archive" folder. The contracts grace handled stay shared with the team without interruption.
3. Day 3: the mailbox is redirected to ada for 30 days, as the policy says; the folder of HR exchanges is not passed on (how to exclude it depends on the tool, to check).
4. Day 7: legal reports that grace is named in a dispute with a supplier: a legal hold is placed, deletion is blocked.
5. Day 90: without that dispute, the account would have been deleted; here it stays suspended with an archive licence until the hold is lifted.

**The answer to avoid**: "I delete the account on the day they leave." Shared files disappear for the whole team, and any retention obligation is breached.

**My 30-second answer**:

> "I suspend right away, without deleting: the data stays, but the front door is closed. Within the week, I transfer ownership of her files to her manager, and forward or share the mailbox for a few weeks, according to the written policy. Before any deletion, I check that no legal hold applies, for example ongoing litigation. Then I archive or delete after the set period, for example 30 to 90 days. And I limit the transfer to what the policy allows, because a mailbox can hold private or HR exchanges."

**Read next**: [Departure: retaining and transferring data](../../knowledge/workplace.md#departure-retaining-and-transferring-data), [Exercise 8: SaaS offboarding](exercices.md#exercise-8-designing-saas-offboarding-with-data-transfer)

### "How do you administer Slack?"

**In plain words.** Slack follows the same rule as other tools: it obeys the identity provider. What is specific to Slack is message retention, channels shared with other companies, and installed apps.

- Mandatory SSO and SCIM provisioning, so Slack follows the identity provider when people join and leave.
- A message retention period approved by legal.
- Channels shared with other companies (<span class="term" data-term="slack-connect">Slack Connect</span>) approved by an admin and reviewed every quarter; guest accounts for contractors.
- App installation subject to approval, because an app can read every channel it is added to.

**Concrete example.** Four situations at acme.example, without and with the setting:

| Situation | Without the setting | With the setting |
|---|---|---|
| grace leaves on a Friday | her Slack account stays active, she still reads #sales from her phone | SCIM deactivates Slack as soon as she is suspended in the identity provider |
| a salesperson adds a summary bot to #clients | the bot reads every message and file in the channel, nobody knows | the request reaches IT, I check the permissions it asks for before approving |
| a Slack Connect channel with a contractor whose mission ended six months ago | the contractor still sees new messages | the quarterly review spots it, I close the channel |
| legal looks for a message from three years ago | it was deleted, or kept with no clear rule | the approved retention period says whether it still exists |

**The answer to avoid**: "Everyone can install whatever app they want." An app added to a channel reads all its messages, shared files included.

**My 30-second answer**:

> "I make SSO mandatory and turn on SCIM, so Slack follows the identity provider on joining and on leaving. I set a message retention period approved by legal. Channels shared with other companies, Slack Connect, are approved by an admin and reviewed every quarter, and contractors get guest accounts. Finally, app installation goes through approval, because an app can read every channel it is added to."

**Read next**: [Administering Slack](../../knowledge/workplace.md#administering-slack)

### "Which settings do you check first in Google Workspace or Microsoft 365?"

**In plain words.** Four settings left at default cause most leaks: document sharing outside the company, connected third-party apps, automatic mail forwarding, and missing retention rules.

- External sharing of documents: forbidden by default, open to some groups with a warning.
- Third-party applications connected through OAuth: an allow list, the others blocked.
- Automatic forwarding of mail outside: forbidden, with an alert, because it is a classic technique after a compromise.
- Retention periods, and a <span class="term" data-term="dlp">DLP</span> in audit mode first to measure false positives.
- I close what is dangerous and offer an approved path for the real need, like a space shared with a partner.

**Concrete example.** What I find on day one on acme.example's tenant, and what I set [example figures]:

| Setting | Found at default | What I set | The path offered for the real need |
|---|---|---|---|
| external sharing | 2,300 files open to "anyone with the link" | forbidden by default, allowed for the `partners` group with a warning | a shared drive with the partner, created on request |
| OAuth apps | 140 connected apps, none classified | allow list of the 20 most used, the rest blocked | an app request form |
| automatic forwarding | 14 rules forwarding to external addresses | forbidden, with an alert | none: external forwarding has no legitimate use here |
| DLP | no rule | "credit card numbers" rule in audit mode for a month | I read the false positives before blocking |

**The answer to avoid**: "I block external sharing for everyone." Teams that work with partners move to personal accounts.

**My 30-second answer**:

> "I look first at external document sharing: off by default, open to some groups, with a warning. Then third-party apps connected through OAuth: an allow list, the rest blocked. Then automatic mail forwarding outside: forbidden with an alert, because it is an attacker's first move after a compromise. Finally retention periods, and a DLP in audit mode first to measure false positives. Each time, I close what is dangerous and offer an approved path for the real need, like a shared space with a partner."

**Read next**: [Administering Google Workspace or Microsoft 365](../../knowledge/workplace.md#administering-google-workspace-or-microsoft-365), [Data loss prevention (DLP)](../../knowledge/workplace.md#data-loss-prevention-dlp), [Hardening a tenant: the checklist](../../knowledge/workplace.md#hardening-a-tenant-the-checklist)

## Google Workspace

### "How do you organize the organizational units and groups of a tenant?"

**In plain words.** In Google Workspace, an organizational unit applies settings, a group is for sharing. The trap is copying the org chart into the units: at every reorganization, settings change without anyone deciding it.

- A person belongs to exactly one <span class="term" data-term="organizational-unit">organizational unit</span>; settings flow down the tree, and a child OU can override them.
- I create one OU per **settings need** (contractors, finance, service accounts, former employees), not per team: otherwise every reorganization changes settings nobody meant to change.
- Teams become groups, fed from the identity provider or the HRIS, for sharing, mailing lists and some cross-cutting settings.
- Few super admins (at least two), with a security key; delegated roles for support.

**Concrete example.** acme.example's tree, then what happens when ada changes team:

``` { .text .ex-illus title="Illustration · units and groups of acme.example" }
acme.example                  (common settings: 2-step verification, internal sharing)
|-- employees                 (everyone, whatever the team)
|   |-- finance               (external sharing closed, stricter DLP)
|-- contractors               (no personal Drive, time-limited access)
|-- service-accounts          (no interactive login)
|-- former-employees          (suspended accounts, archive licence)
groups: team-sales, team-data, team-core (fed from the HRIS)
```

ada moves from sales to data: the HRIS removes her from `team-sales` and adds her to `team-data`. She stays in `employees`, so no security setting changes. With one unit per team, that move would have applied other sharing rules to her without anyone deciding it.

**The answer to avoid**: "One unit per team, like the org chart." A reorganization moves people between units and changes their security settings by accident.

**My 30-second answer**:

> "A person belongs to a single organizational unit, and settings flow down the tree. So I create one unit per settings need, contractors, finance, service accounts, former employees, not per team. Otherwise every reorganization changes settings without anyone deciding it. Teams become groups, fed from the identity provider or the HRIS, for sharing and mailing lists. And I keep few super admins, at least two, with security keys, plus delegated roles for support."

**Read next**: [Admin console, organizational units and groups](../../knowledge/workplace.md#admin-console-organizational-units-and-groups)

### "You take over a Google Workspace tenant, what do you harden first?"

**In plain words.** I inherit a tenant nobody has hardened. Before changing anything, I measure its state with a script, to know where to start and to be able to show progress afterwards.

- I measure first with a script on the Directory API, not by clicking: super admins, accounts without 2-step verification, third-party apps, public links.
- Then the order "risk reduced over disruption caused": super admins, 2-step verification, SPF, DKIM and DMARC, automatic forwarding blocked, third-party apps classified, external sharing, Vault, alerts.
- Each change goes to a pilot OU first, with an article and a procedure for the helpdesk.
- I rely on Google's security checklist and the CIS benchmark, and I rerun the audit every quarter.

**Concrete example.** The output of my audit script, on day one and three months later [example figures]:

``` { .text .ex-illus title="Illustration · tenant audit, before and after" }
                                    day 1           day 90
super admins                        9               3
accounts without 2-step verification 180 of 600     0 (except listed service accounts)
connected third-party apps          140, 0 classified  25 trusted, the rest blocked
files public by link                2,300           180, each confirmed by its owner
external automatic forwarding       allowed         forbidden, alert on
DMARC                               missing         p=quarantine, p=reject planned next quarter
```

That table is what I show the committee: it proves progress without vague sentences.

**The answer to avoid**: "I change settings one by one in the console." I can neither prove progress nor know which change broke what.

**My 30-second answer**:

> "I measure first, with a script on the Directory API and not by clicking: number of super admins, accounts without 2-step verification, third-party apps, public links. Then I work in the order 'most risk removed for least disruption': super admins, 2-step verification, SPF, DKIM and DMARC, automatic forwarding off, third-party apps, external sharing, then retention and alerts. Each change goes to a pilot unit first, with an article and a procedure for the helpdesk. I rely on Google's checklist and the CIS benchmark, and I rerun the audit every quarter."

**Read next**: [Hardening a tenant: the checklist](../../knowledge/workplace.md#hardening-a-tenant-the-checklist), [Exercise 10: hardening a tenant](exercices.md#exercise-10-hardening-an-inherited-google-workspace-tenant)

### "What are SPF, DKIM and DMARC? How do you move DMARC to reject?"

**In plain words.** A fraudster sends a mail that seems to come from accounting@acme.example and asks for a wire transfer. SPF, DKIM and DMARC let mail providers check that the mail really comes from us, and reject the fakes.

- <span class="term" data-term="spf">SPF</span> lists the servers allowed to send for the domain; <span class="term" data-term="dkim">DKIM</span> signs every mail; <span class="term" data-term="dmarc">DMARC</span> says what to do with a mail that fails and where to send reports.
- I publish DMARC with `p=none` and reports, I inventory the tools that send on behalf of the domain (payroll, marketing, support), and I add them to SPF or have them sign with DKIM.
- Then `p=quarantine` on a share of mail, then `p=reject`, with a criterion to move on written beforehand.
- I mention the Gmail and Yahoo requirements for bulk senders since February 2024.

**Concrete example.** Moving acme.example to reject, week by week [example durations]:

``` { .text .ex-illus title="Illustration · schedule for moving DMARC to reject" }
week 1   _dmarc.acme.example  TXT  "v=DMARC1; p=none; rua=mailto:dmarc@acme.example"
week 2   reports show 3 sources: Google (aligned), marketing tool (fails), payroll tool (fails)
week 3   the marketing tool signs with DKIM for our domain, the payroll tool is added to SPF
week 5   criterion met (99% of legitimate mail aligned for two weeks): p=quarantine; pct=25
week 7   p=quarantine; pct=100
week 9   p=reject: the fake mail from accounting@acme.example is refused before it reaches the client
```

Without weeks 1 to 3, the payslips would have been rejected on the day of the switch. The `pct` tag, which applies the policy to a share of mail, may disappear from the next DMARC version (to check).

**The answer to avoid**: "I set DMARC to reject straight away." Payroll or marketing mail, sent by forgotten tools, gets rejected too.

**My 30-second answer**:

> "SPF lists the servers allowed to send for my domain. DKIM signs each mail. DMARC tells mail providers what to do with a mail that fails, and where to send me reports. I start with DMARC at `p=none` to receive reports, I inventory the tools that send on our behalf, payroll, marketing, support, and I add them to SPF or have them sign with DKIM. Then I move to `p=quarantine` on a share of mail, then to `p=reject`, with a criterion for each step written beforehand. Since February 2024, Gmail and Yahoo require it from bulk senders."

**Read next**: [Gmail: authenticating the domain and blocking phishing](../../knowledge/workplace.md#gmail-authenticating-the-domain-and-blocking-phishing)

### "How do you handle data retention and a legal hold request?"

**In plain words.** The company is sued. Legal asks to keep all mail of three people, even if the normal rule deletes it after a year. The legal hold comes before every other rule.

- Vault retention rules per service, approved in writing by legal, because a rule that deletes cannot be undone.
- A <span class="term" data-term="legal-hold">legal hold</span> on the people covered by a dispute: it takes precedence over every rule.
- I do not delete a former employee's account while a rule requires it: I keep it suspended, with an archive licence.
- Meet recordings and files in shared drives fall under the same rules.

**Concrete example.** Legal places a hold on grace and two colleagues; the normal rule deletes mail after one year:

| Situation | Normal rule | With the legal hold |
|---|---|---|
| a mail from grace last year | deleted at one year | kept until legal lifts the hold |
| a mail from ada, who is not covered | deleted at one year | deleted at one year: the hold only covers the named people |
| grace leaves the company during the dispute | account deleted at 90 days | account suspended, archive licence, nothing deleted |
| the Meet recording of grace's meeting with the supplier | deleted with her Drive files | kept, it falls under the same hold (exact coverage to check in Vault) |

**The answer to avoid**: "I set automatic deletion after one year to free space." Deletion cannot be undone: if litigation comes, the evidence is gone.

**My 30-second answer**:

> "I create Vault retention rules per service, approved in writing by legal, because a rule that deletes cannot be undone. When a person is involved in litigation, I put a legal hold on them: it comes before any other rule. I do not delete a former employee's account while a rule requires keeping it; I keep it suspended, with an archive licence. And Meet recordings and shared drive files fall under the same rules."

**Read next**: [Vault: retention and legal holds](../../knowledge/workplace.md#vault-retention-and-legal-holds), [Departure: retaining and transferring data](../../knowledge/workplace.md#departure-retaining-and-transferring-data)

### "How do you control third-party apps and access from unmanaged devices?"

**In plain words.** ada clicks "Allow" for a productivity extension, which can then read her whole mailbox. Nobody in IT knows. I want to know which apps have those rights, and decide which ones stay.

- In the API access controls, I classify apps: trusted, limited, blocked, and I decide what happens to the ones nobody has classified yet.
- I start from the list of connected apps and their number of users, classify the most used, then block the rest with a way to request them.
- <span class="term" data-term="context-aware-access">Context-Aware Access</span> makes Drive or Gmail depend on the device state, like the identity provider's conditional access.
- Alert center alerts go to the security team's tool, not to a console nobody opens.

**Concrete example.** Who does what, step by step, at acme.example [example figures]:

1. I export the list: 140 connected apps; 15 of them cover 90% of users.
2. I classify those 15 with security: 12 trusted, 2 limited (read-only calendar), 1 blocked.
3. I announce a date, then block the other 125. ada sees her productivity extension refused, with a link to the request form.
4. ada makes the request; security sees the extension reads the whole mailbox, suggests an app already trusted, ada adopts it.
5. The same month, grace opens Drive from her family computer: Context-Aware Access refuses, because the device is not managed, and shows the procedure to use her company laptop instead.

**The answer to avoid**: "I block all third-party apps at once." The tools teams use every day break the next morning.

**My 30-second answer**:

> "I start with the list of connected apps and their number of users. I classify the most used ones as trusted, limited or blocked, then I block the rest, with a way to request an app. For unmanaged devices, context-aware access makes Drive or Gmail depend on the device's state, like the identity provider's conditional access. And alerts from the alert center go to the security team's tool, not to a console nobody opens."

**Read next**: [Third-party apps, Context-Aware Access and the alert center](../../knowledge/workplace.md#third-party-apps-context-aware-access-and-the-alert-center), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

### "How do you follow Google Workspace new features, and what do you do when a feature lands?"

**In plain words.** Google adds a feature on Tuesday, employees see it on Wednesday and ask support about it on Thursday. I want to see it before them, and decide whether it is safe.

- The IT team and volunteers on Rapid Release, everyone else on Scheduled Release: IT sees new features before the questions arrive.
- I read the Google Workspace Updates blog every week and sort each new feature: no impact, to announce, to turn off, to study.
- For a feature that changes habits, an article and a short message to employees; for a risky feature (a new kind of sharing), I turn it off while I study it.

**Concrete example.** Sorting one week of the updates blog, on fictitious features that show the shape:

| Feature (fictitious) | My classification | What I do |
|---|---|---|
| new calendar layout | to announce | a short message to employees the day before it reaches Scheduled Release |
| new way to share a folder with people outside the domain | to turn off | I turn it off for everyone, study it with security, then open it to the `partners` group |
| keyboard shortcut added in Docs | no impact | nothing |
| assistant that summarizes mail | to study | I check with legal what it reads and where the data goes, the IT team tests it on Rapid Release |

On Thursday, when questions reach support, the article already exists.

**The answer to avoid**: "I discover new features when employees mention them." A risky feature, like a new kind of sharing, has been on for weeks.

**My 30-second answer**:

> "The IT team and a few volunteers get new features early, on Rapid Release, and the rest of the company on Scheduled Release. Every week I read the Google Workspace Updates blog and classify each change: no impact, to announce, to turn off, or to study. For a change that alters habits, I write an article and a short message to employees. For a risky feature, like a new kind of sharing, I turn it off while I study it."

**Read next**: [Tracking new features: release tracks](../../knowledge/workplace.md#tracking-new-features-release-tracks)

## Support and ITSM

### "Incident, request, problem, change: what is the difference?"

**In plain words.** "My Wi-Fi stopped working" is an incident. "I need a screen" is a request. "The 3rd floor Wi-Fi drops every Monday" is a problem. "New Wi-Fi profile on Tuesday" is a change. Each is handled differently.

- An incident: something that worked no longer works, I restore fast, even with a workaround.
- A <span class="term" data-term="service-request">service request</span>: a planned need, which deserves a standard path, ideally self-service.
- A problem: the unknown cause of several incidents, which I find and remove.
- A change: a planned modification, with assessed risk and a rollback.
- I use these four words from <span class="term" data-term="itil">ITIL</span> 4 (2019) without the weight: no approval board for every profile.

**Concrete example.** The same 3rd floor Wi-Fi, through the four words:

1. Monday, ada: "no more Wi-Fi". It is an **incident**: the helpdesk moves her to the guest network, she is working again within five minutes.
2. Four Mondays in a row, six people on the 3rd floor open the same ticket. The helpdesk opens a **problem** linking these 24 incidents [example figure].
3. grace, at level 3, finds the cause: the 3rd floor access point restarts every Monday at 9 a.m. for an automatic update.
4. The fix is a **change**: move the update to Sunday night, with a written rollback, applied on Tuesday.
5. Meanwhile, team-core asks for a screen for a new hire: it is a **request**, served by the portal form, with no diagnosis at all.

**The answer to avoid**: "Everything is a ticket." If I do not tell incident from problem, I fix the same Wi-Fi every Monday without ever finding out why.

**My 30-second answer**:

> "These are ITIL's four words. An incident is something that worked and no longer does: I restore it fast, even with a workaround. A request is an expected need, like a screen or an access: it deserves a standard path, ideally self-service. A problem is the unknown cause of several incidents, like Wi-Fi dropping every Monday: I look for it and remove it. A change is a planned modification, with an assessed risk and a rollback. I use these words without the heaviness: no committee for every profile."

**Read next**: [ITIL 4: incident, request, problem, change](../../knowledge/workplace.md#itil-4-incident-request-problem-change)

### "Support gets 400 tickets a month, how do you bring that down?"

**In plain words.** The most numerous tickets are not always the most costly. 100 password resets at 2 minutes weigh less than 20 laptop setups at 2 hours.

- I sort a month of tickets by category, with handling time: frequency alone is not enough.
- I look for repetitive gestures: often a third of tickets ask for access, a sign that computed groups do not cover real needs.
- I handle first the categories where frequency times duration is largest, following the <span class="term" data-term="pareto-principle">Pareto principle</span>.
- Depending on the cause: computed group, form with automatic approval, <span class="term" data-term="knowledge-base">knowledge base</span> article, or a problem to fix.
- I measure <span class="term" data-term="ticket-deflection">ticket deflection</span> and watch satisfaction to check I have not just moved the load.

**Concrete example.** One month of tickets, sorted by total time rather than by count [example figures]:

| Category | Count | Time per ticket | Total time | My answer |
|---|---|---|---|---|
| access request | 130 | 20 min | 43 h | computed groups per team, form with owner approval |
| laptop setup | 20 | 2 h | 40 h | automatic MDM enrolment, zero-touch |
| other | 120 | 15 min | 30 h | I reread them by hand to find the next category |
| Wi-Fi | 30 | 30 min | 15 h | a problem to fix, not an article |
| password | 100 | 5 min | 8 h | self-service reset, but last |

Three months later: 50 access requests instead of 130, and satisfaction does not drop.

**The answer to avoid**: "I automate the most frequent category." I may save little time if those tickets take two minutes each.

**My 30-second answer**:

> "I sort a month of tickets by category, with the time spent on each, because frequency alone is misleading. I tackle first the categories where count times duration is highest. Often a third of tickets ask for access: a sign that computed groups do not cover the needs. Depending on the cause, I answer with a computed group, a form with automatic approval, an article, or a problem to fix. I measure the tickets avoided, and watch satisfaction to check I did not just move the load elsewhere."

**Read next**: [Ticket queues, self-service portal and knowledge base](../../knowledge/workplace.md#ticket-queues-self-service-portal-and-knowledge-base), [Exercise 7: ticket export](exercices.md#exercise-7-choosing-what-to-automate-from-a-ticket-export)

### "How do you keep a knowledge base and a self-service portal alive?"

**In plain words.** A knowledge base dies when its articles are wrong or impossible to find: people then open a ticket, or message someone in IT directly. Keeping it alive means writing from real tickets and deleting what is not used.

- I write articles from the most frequent tickets, as short answers, each with an owner and a review date.
- <span class="term" data-term="shift-left-support">Shift left in support</span> resolves the request as early as possible, but it only works if self-service is really faster than a ticket.
- <span class="term" data-term="chatops">ChatOps</span> brings common requests into the chat tool, with the owner's approval and a log.
- I keep an "I don't know" entry triaged by a human, otherwise people go around it by direct message.
- I measure searches with no result and articles never read, and I delete what is wrong.

**Concrete example.** What the portal numbers tell me in a given month, and what I do about it [example figures]:

| Signal | What I do |
|---|---|
| "printer" searched 60 times with no result | I write a short article, "Add the 2nd floor printer", from that month's tickets |
| the "Set up the old VPN" article not read for six months, and wrong | I delete it |
| the passkey article read 300 times, but 40 tickets on the same topic afterwards | I reread it with a new hire: step 3 shows a screen that changed, I fix it |
| 25 direct messages to grace for a Figma licence | I move the request into the chat tool, with owner approval and a log |

**The answer to avoid**: "I write an article for each tool." The articles describe tools, not the questions people ask, and nobody reads them.

**My 30-second answer**:

> "I write articles from the most frequent tickets, with a short answer, an owner and a review date. Self-service only works if it is really faster than a ticket. I also bring common requests into the chat tool, with the owner's approval and a log. I keep an 'I don't know' entry triaged by a human, otherwise people work around it with direct messages. And I measure searches with no result and articles never read, to write what is missing and delete what is wrong."

**Read next**: [Shift left and ChatOps](../../knowledge/workplace.md#shift-left-and-chatops), [Ticket queues](../../knowledge/workplace.md#ticket-queues-self-service-portal-and-knowledge-base)

### "What do you expect from level 3 support?", "How do you write a procedure for the helpdesk?"

**In plain words.** Level 3 solves the hard cases, but its real job is making sure the same case never reaches it again: every solution found goes down as a procedure or an article.

- Level 3 handles what touches the system configuration and root causes; it goes through the ticket, not directly with employees.
- Every case solved at level 3 **moves down**: a procedure for level 1, an article for level 0, or a problem to remove.
- A helpdesk procedure has its goal in the title, the required role, the identity check, numbered steps, a check of the result and the escalation criterion.
- Every article has an owner and a review date; a new feature that changes a screen triggers a review.

**Concrete example.** One case reaches level 3 six times in a month [example figure]: an employee lost the phone holding her passkey. grace solves it, then writes the procedure; the next month, no case reaches level 3.

``` { .text .ex-illus title="Illustration · helpdesk procedure" }
Goal: restore access for someone who lost their passkey
Required role: level 1 helpdesk, "MFA method management" role
Identity check: per the written procedure (channel registered by HR, or manager confirmation by phone)
Steps: 1. remove the old passkey  2. give a 1-hour temporary access code  3. have them register a new passkey
Check: the person logs in to mail with the new passkey
Escalate to level 3: identity cannot be verified, or suspicious logins in the log
```

**The answer to avoid**: "Level 3 is the experts we call when it gets complicated." The same cases come back every month, and level 3 becomes a bottleneck.

**My 30-second answer**:

> "Level 3 handles what touches system configuration and root causes, and goes through the ticket, not directly with employees. Every case solved at level 3 must go down: a procedure for level 1, an article for self-service, or a problem to remove. A helpdesk procedure has a goal as its title, the required role, the identity check, numbered steps, the result check and when to escalate. Each article has an owner and a review date, and a new feature that changes a screen triggers its review."

**Read next**: [Support tiers and escalation](../../knowledge/workplace.md#support-tiers-and-escalation), [Documenting for the helpdesk and for employees](../../knowledge/workplace.md#documenting-for-the-helpdesk-and-for-employees)

### "Which SLAs or SLOs would you set for support?"

**In plain words.** An SLO is a target the team sets itself, an SLA a service level commitment written in a contract or agreement, with remedies if it is missed (penalty, service credit, right to terminate: it depends on the contract). In internal IT, there is only an SLA if support is outsourced to a provider.

- I tell the <span class="term" data-term="slo">SLO</span>, an internal target, from the <span class="term" data-term="sla">SLA</span>, a service level commitment written in a contract, with possible remedies if it is missed (a penalty is not systematic). In internal IT, it mostly exists when support is outsourced to a provider.
- I choose indicators that matter to employees: time to first response, resolution time for standard requests, share resolved through self-service.
- Example: first response within 4 business hours for 90% of tickets [example value].
- I always read a delay together with satisfaction: a ticket closed fast but reopened is not a success.

**Concrete example.** acme.example's support dashboard for a given month, read line by line [example values]:

| Indicator | Target (SLO) | Measured this month | What I read |
|---|---|---|---|
| first response within 4 business hours | 90% of tickets | 94% | met |
| standard request solved within 2 business days | 85% | 88% | met, but see the next line |
| reopened tickets | under 5% | 12% | tickets closed too fast: the delay target alone would have hidden the problem |
| share solved through self-service | 30% | 22% | access articles are missing |

The day support moves to a provider, the first line becomes an SLA, with the remedies written in the contract (for example a credit on the month's invoice).

**The answer to avoid**: "A 4-hour SLA on every ticket." With no contract or agreed remedy, it is not an SLA, and a deadline alone pushes people to close badly solved tickets fast.

**My 30-second answer**:

> "I separate the SLO, an internal target, from the SLA, a commitment written in a contract, with remedies if it is missed, which mostly exists when support is outsourced. I pick indicators that matter to employees: time to first response, time to resolve standard requests, share solved through self-service. For example, a first response within 4 business hours for 90% of tickets. And I always read a delay together with satisfaction: a ticket closed fast but reopened is not a success."

**Read next**: [Measuring success (workplace)](../../knowledge/workplace.md#measuring-success), [Support and ITSM](../../knowledge/workplace.md#support-and-itsm)

## Incidents

### "An employee's account is compromised, what do you do in the first hour?"

**In plain words.** grace's account is used from the other side of the world, and a rule forwards her invoices outside. Changing her password is not enough: the attacker is already logged in. I close every entry first, then keep the evidence, then investigate.

- The signals: <span class="term" data-term="impossible-travel">impossible travel</span>, <span class="term" data-term="mfa-fatigue">MFA fatigue</span>, a new mail forwarding rule, an unknown OAuth consent.
- Contain: suspend without deleting, revoke sessions and tokens, remove recent MFA methods, consents and forwarding rules.
- Preserve: export the logs before they expire; measure the scope: what was read, shared or sent.
- Restore with phishing-resistant MFA, registered after the approved identity check procedure.
- Security leads the investigation, I execute and provide the logs; I warn the person by phone, not on the compromised mailbox.

**Concrete example.** The first hour on grace's account, minute by minute [example times]:

``` { .text .ex-illus title="Illustration · timeline of the first hour" }
09:02  alert: grace logs in from another continent, 20 minutes after a login in Paris
09:05  account suspended, sessions and tokens revoked
09:08  removed: the rule forwarding invoices to an external address,
       an unknown OAuth app authorized yesterday, an MFA method registered last night at 23:40
09:15  logs exported to the security team's tool, before they expire
09:30  security finds 3 mails sent to clients with fake bank details: it warns finance
09:40  I call grace on her phone, not on her compromised mailbox
10:00  grace's identity checked per the procedure, passkey registered, account reopened
```

**The answer to avoid**: "I change her password." The attacker stays logged in, the authorized app still reads the mailbox, and the forwarding rule keeps running.

**My 30-second answer**:

> "I recognize the signals: an impossible journey, dozens of MFA prompts, a new mail forwarding rule. I contain first: I suspend the account without deleting it, cut sessions and tokens, and remove recently enrolled MFA, OAuth consents and the forwarding rule. Changing the password alone does nothing. Then I preserve evidence by exporting logs before they expire, and with security, who leads the investigation, I look at what was read or sent. I warn grace by phone, not by mail, and restore her account with a passkey, after the identity check procedure."

**Read next**: [Compromised account: contain, then investigate](../../knowledge/workplace.md#compromised-account-contain-then-investigate), [The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [Exercise 6: compromised account](exercices.md#exercise-6-responding-to-a-compromised-account)

### "An MDM profile pushed yesterday broke Wi-Fi on 200 laptops, what do you do?"

**In plain words.** 200 laptops have no Wi-Fi. The trap: to receive the MDM's fix, they need a network. I restore first, look for the cause second, and warn people through a channel that does not depend on Wi-Fi.

- I open an incident with an <span class="term" data-term="incident-commander">incident commander</span> and a single channel, and I warn employees through a means that does not depend on Wi-Fi (SMS, signs, phone tethering).
- I restore first: remove the profile from the group in the MDM; laptops without a network do not receive it, so I plan a cable or tethering for them to get the fix.
- Then the cause: why did the profile reach 200 devices without going through the rings?
- A blameless <span class="term" data-term="postmortem">postmortem</span>, with actions: rings mandatory for network profiles, automatic stop criterion.

**Concrete example.** Who does what, step by step, on the morning of the outage [example figures]:

1. 9:00 a.m.: 30 tickets in ten minutes. ada takes the incident commander role, opens a single channel, and has an SMS sent: "Wi-Fi down on laptops, plug in the desk cable or tether to your phone".
2. 9:15 a.m.: grace removes the profile from the group in the MDM.
3. 9:30 a.m.: the 140 laptops in the office plug into the cable and get the removal within minutes; the 60 people working from home tether to their phone.
4. 11:00 a.m.: everyone has Wi-Fi back. The cause is found: the profile was assigned to the "all-laptops" group instead of "ring-0", two names too close in the console.
5. Postmortem: network profiles can now only target ring 0 at first, and moving to the next ring stops on its own above 5 related tickets [example threshold].

**The answer to avoid**: "I push a fixed profile and that's it." Laptops with no network receive nothing.

**My 30-second answer**:

> "I open an incident with a lead and a single channel, and warn employees through something that does not use Wi-Fi: SMS, posters, phone tethering. I restore first: I remove the profile from the group in the MDM. But laptops with no network do not receive that removal, so I plan a cable or tethering so they can pick it up. Then I look for why the profile reached 200 laptops without going through the rings. The postmortem looks for no culprit, it adds safeguards: mandatory rings for network profiles, an automatic stop criterion."

**Read next**: [The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [Communicating](../../knowledge/incidents.md#communicating), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem), [Rollout rings](../../knowledge/workplace.md#rollout-rings)

### "The identity provider is down, what happens, and what had you prepared?"

**In plain words.** When the identity provider goes down, nobody can log in to anything. People already logged in keep going for a while, so the outage shows first with ada, who arrives at 8 a.m. and opens her laptop.

- No new login at all: it is a single point of failure, to treat as a critical component with its own alerts.
- Sessions already open often keep working until they expire: the outage shows first among the morning's joiners.
- I had prepared a communication channel outside the suite (status page, SMS), the emergency accounts and a <span class="term" data-term="runbook">runbook</span>.
- I read the provider's availability commitment in the contract, and on my side I measure the share of successful logins.

**Concrete example.** The morning of the outage, what each person goes through, and what was prepared [example times]:

| Time | What happens | What I had prepared |
|---|---|---|
| 7:50 a.m. | the identity provider stops answering | a probe that tries a login every 5 minutes and alerts me at the first failure |
| 8:00 a.m. | grace, logged in since yesterday, keeps working: her session has not expired | nothing to do, but I know it only lasts until sessions expire |
| 8:05 a.m. | ada arrives, can open neither mail nor chat | a status page outside the suite, announced by SMS |
| 8:20 a.m. | an urgent departure must be cut off during the outage | a non-federated emergency account in the suite, which can still suspend the account |
| 10:30 a.m. | the service is back | the runbook says what to check: successful logins, access rules, alerts |

**The answer to avoid**: "It's a SaaS, it never goes down." On the day it does, I have neither a channel to warn employees nor an account to act.

**My 30-second answer**:

> "No new login is possible: it is a single point of failure, which I treat as a critical component with its own alerts. Sessions already open often keep working until they expire, so the outage shows first with people arriving in the morning. I had prepared a communication channel outside the suite, a status page or SMS, emergency accounts and a runbook. And I measure on my side the share of successful logins, to compare with the provider's commitment in the contract."

**Read next**: [Identity provider and SSO](../../knowledge/workplace.md#identity-provider-and-sso), [Severity levels](../../knowledge/incidents.md#severity-levels), [Runbooks and playbooks](../../knowledge/incidents.md#runbooks-and-playbooks)

## Network

### "How do you diagnose a DNS problem?"

**In plain words.** ada writes to support: "the wiki is down". The wiki runs perfectly well, but her laptop can no longer find the address that goes with the name `wiki.acme.example`. Before looking any further, I check whether the name turns into the right address: it is one command, and it cuts the problem in two.

- <span class="term" data-term="dns">DNS</span> turns a name into an IP address; the laptop asks a <span class="term" data-term="dns-resolver">DNS resolver</span>, which keeps the answer in memory for the TTL.
- I ask the same question to two resolvers: the office one (`dig wiki.acme.example`) and a public one (`dig @1.1.1.1 wiki.acme.example`), and I compare.
- I read three things: the status (`NOERROR`, `NXDOMAIN`, `SERVFAIL`), the address returned, and the server that answered.
- `NOERROR` with the right address: DNS is fine, I look further (firewall, application, certificate). `NXDOMAIN` at the office only: the internal zone does not know this name. Old address: the TTL has not elapsed.
- Finally, I check whether the whole office is affected: a single resolver down blocks everyone, even though the internet works.

**Concrete example.** ada's ticket, step by step [example addresses]:

``` { .text .ex-illus title="Illustration · diagnosing ada's ticket" }
1. ping 10.20.4.15                    answers: the wiki server is alive
2. dig wiki.acme.example              status: NOERROR, address 10.20.9.40, SERVER 10.20.0.53
3. 10.20.9.40 is the old address: the wiki moved to 10.20.4.15 yesterday
4. record TTL: 86400 s, i.e. 24 h; the resolver keeps the old answer
5. fix: flush the office resolver cache; ada reloads, the wiki opens
6. lesson: lower the TTL to 300 s a few days before a move
```

**The answer to avoid**: "I restart the laptop and clear the browser cache." That touches neither the resolver nor the record, and I still do not know where the outage comes from.

**My 30-second answer**:

> "DNS turns a name like wiki.acme.example into an IP address, and the laptop asks a resolver that keeps the answer for a while. To diagnose, I ask the same question with dig to the office resolver and then to a public resolver, and I compare the status, the address and the server that answered. If I get NOERROR with the right address, DNS is fine and I look further, at the firewall or the application. If the office says NXDOMAIN and the public one NOERROR, the internal zone does not know the name; if I get an old address, the TTL has not elapsed. And I check whether the whole office is affected, because a resolver that is down blocks everyone even when the internet works."

**Read next**: [DNS: how I diagnose an outage](../../knowledge/workplace.md#dns-how-i-diagnose-an-outage), [Split DNS](../../knowledge/workplace.md#split-dns-reachable-from-the-internet-not-from-the-office)

### "What is the difference between DNS and DHCP?"

**In plain words.** grace arrives at the office, her laptop joins the Wi-Fi. DHCP gives it an address and tells it which directory to use; then, for every site she opens, DNS turns the name into an address. The first configures the laptop on arrival, the second answers questions all day long.

- <span class="term" data-term="dhcp">DHCP</span> (RFC 2131, 1997) **gives** the network configuration: IP address, gateway, DNS resolvers, for a limited time, the <span class="term" data-term="dhcp-lease">DHCP lease</span>.
- DNS **answers** "which address for this name?", for every name opened.
- DHCP outage: the laptop has no address, gives itself a `169.254.x.x` one and cannot get out ("connected, but no internet").
- DNS outage: the laptop has a normal address, IP addresses answer, names do not.
- So I start with the laptop's address, then I test a name with `dig`.

**Concrete example.** Two tickets on the same morning, two causes:

| Ticket | What I see | Cause | Fix |
|---|---|---|---|
| grace: "Wi-Fi connected, no internet" | address `169.254.23.7` | the DHCP range is full: 60 seminar visitors share the employee network | one network and one range per population, a short lease for guests |
| ada: "no site opens" | normal address `10.20.3.18`, `ping 1.1.1.1` answers, `dig` does not | the office resolver is down | restart the resolver, and plan a second one |

**The answer to avoid**: "DHCP is what gives machines their names." I mix up the two roles, and I look in the wrong place on outage day.

**My 30-second answer**:

> "DHCP configures the laptop when it joins the network: it lends it an IP address for a limited time, and tells it which gateway and which DNS resolvers to use. DNS then answers, for every site opened, the question: which address for this name? When DHCP goes down, the laptop gives itself a 169.254 address and has no internet, while claiming to be connected. When DNS goes down, the laptop has a normal address, IP addresses answer, but no name works. That is why I look at the laptop's address first, then I test a name with dig."

**Read next**: [DNS or DHCP: who does what](../../knowledge/workplace.md#dns-or-dhcp-who-does-what), [Segmenting: employees, guests and connected devices](../../knowledge/workplace.md#segmenting-employees-guests-and-connected-devices)

### "The office Wi-Fi is slow, how do you investigate?"

**In plain words.** "The Wi-Fi is slow" can mean three things: the signal does not reach ada's desk, the access points get in each other's way, or her laptop is no longer allowed in. I separate these three causes before buying anything.

- I ask where and when: a single room (coverage), the whole office at 10 a.m. (saturation), a single laptop (authentication), everyone at once (a change from yesterday).
- Coverage: I measure the signal where the complaint comes from; a load-bearing wall or a distant access point is enough.
- Saturation: I look at the number of devices per access point and at the channels; on 2.4 GHz, only <span class="term" data-term="wifi-channel">Wi-Fi channels</span> 1, 6 and 11 do not overlap.
- Authentication: with 802.1X, each laptop gets in with a certificate pushed by the MDM; an expired certificate or a missing profile shows in the RADIUS server logs.
- I do not add access points without measuring: they would interfere on the same channels.

**Concrete example.** The back room complaint, step by step [example values]:

1. ada, on a video call in the back room, drops three times per meeting; her colleagues in the open space have no issue.
2. `netsh wlan show interfaces` on her laptop: signal 38%, channel 6, so the 2.4 GHz band.
3. The nearest access point is behind a load-bearing wall; the laptop cannot catch its 5 GHz signal, which reaches less far.
4. The controller shows the neighbouring access point also transmits on channel 6.
5. Fix: an access point added in the room, at the spot chosen by a signal survey, and channels left to the controller. No more drops the following week.

**The answer to avoid**: "I buy more powerful access points." Without measuring, I add access points that interfere, and the authentication or channel problem stays.

**My 30-second answer**:

> "I start by asking where and when: a single room is coverage; the whole office at 10 a.m. is saturation; a single laptop is authentication; everyone at once is a change from yesterday. For coverage, I measure the signal where the person sits. For saturation, I look at the number of devices per access point and at the channels, because two neighbouring access points on the same channel interfere. For authentication, with 802.1X, I read the RADIUS server logs: expired certificate, missing profile. I never add access points without measuring, otherwise I make the problem worse."

**Read next**: [Office Wi-Fi: coverage, channels and 802.1X](../../knowledge/workplace.md#office-wi-fi-coverage-channels-and-8021x), [Rollout rings](../../knowledge/workplace.md#rollout-rings)

### "VPN, ZTNA or proxy: what is the difference, and when do you use which?"

**In plain words.** All three send traffic through a checkpoint. The VPN puts grace's laptop "inside" acme's whole network; ZTNA opens only the application she needs; the proxy watches the other direction, the internet sites she opens.

- The <span class="term" data-term="vpn">VPN</span>: a tunnel that places the laptop inside the internal network; once connected, it often sees much more than needed.
- <span class="term" data-term="ztna">ZTNA</span>: an access point in front of each application, which checks the person and the device on every request.
- The <span class="term" data-term="forward-proxy">forward proxy</span>: filters and logs browsing to the internet, sometimes by decrypting traffic.
- My choice: ZTNA by default for internal applications, VPN reduced to what cannot go behind a ZTNA, proxy when an obligation requires filtering or tracing.
- Before turning off the VPN, I inventory the flows: there is always an old application that only works internally.

**Concrete example.** Three needs at acme, three tools:

| Need | Tool | Why not the others |
|---|---|---|
| grace opens the HR intranet from home | ZTNA | a VPN would also open the servers to her; a proxy does not handle inbound access |
| the old accounting program talks to its server over a home-grown protocol | VPN limited to that server | ZTNA cannot always publish a non-web protocol (to check per offering) |
| security wants to block pirated software sites, even at home | forward proxy | VPN and ZTNA control access to internal applications, not browsing |

**The answer to avoid**: "ZTNA is just a more modern VPN." ZTNA does not put the laptop on the network, it opens one application at a time, and the proxy meets a completely different need.

**My 30-second answer**:

> "All three send traffic through a checkpoint, but not for the same need. The VPN puts the laptop inside the company network, and it often sees much more than the useful application. ZTNA publishes each application behind an access point that checks the person and the device on every request: grace opens the HR intranet, and nothing else. The forward proxy controls the other direction, the internet sites employees open. I make ZTNA the default, keep a reduced VPN for what cannot go behind it, and inventory the flows before turning off the VPN."

**Read next**: [VPN, ZTNA or proxy](../../knowledge/workplace.md#vpn-ztna-or-proxy), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

### "How does a TLS certificate work?", "Why does TLS inspection break tools?"

**In plain words.** When ada opens the wiki over https, her browser checks that the server really is acme's, thanks to a certificate signed by someone it knows. The day a proxy steps into the middle to read traffic, it presents its own certificates: the browser accepts them, but developer tools, which have their own trust list, refuse them.

- TLS encrypts the exchange and proves the server's identity; the proof is a certificate signed by a certificate authority.
- The browser walks up the <span class="term" data-term="chain-of-trust">chain of trust</span>: server certificate, intermediate, root already present in its trust store.
- The usual errors: expired certificate, name different from the address, forgotten intermediate, unknown root. I read the chain with `openssl s_client`.
- <span class="term" data-term="tls-inspection">TLS inspection</span> re-encrypts with a company root, installed by the MDM in the system store; Node.js, `pip`, Git or Docker do not read that store, and applications that pin their certificate refuse everything.
- If an obligation requires inspection, I plan an exclusion list and push the root to the right places (`NODE_EXTRA_CA_CERTS`, `REQUESTS_CA_BUNDLE`).

**Concrete example.** The Monday inspection is switched on at acme [example times]:

``` { .text .ex-illus title="Illustration · TLS inspection Monday" }
9:00 a.m.   the proxy starts decrypting all laptop traffic
9:05 a.m.   browsers show nothing unusual: acme's root is in the system store
9:20 a.m.   grace, developer: npm install fails, SELF_SIGNED_CERT_IN_CHAIN
9:30 a.m.   15 tickets: pip, git clone, the backup tool, the expense report mobile app
10:00 a.m.  package registries and certificate-pinning applications excluded
10:30 a.m.  the MDM pushes NODE_EXTRA_CA_CERTS and REQUESTS_CA_BUNDLE pointing to acme's root
```

**The answer to avoid**: "The certificate encrypts the data." Encryption comes from session keys negotiated by TLS; the certificate proves the server's identity, and that proof is what inspection replaces.

**My 30-second answer**:

> "TLS does two things: it encrypts the exchange, and it proves the server is who it claims to be. That proof is the certificate, signed by an authority; the browser walks up the chain, from the server's certificate to an intermediate, then to a root it already knows. TLS inspection sits in the middle and re-encrypts with a company root, which the MDM installs in the system store. The browser accepts it, but Node.js, pip or Git have their own list of roots and refuse, and applications that pin their certificate no longer connect. So I only switch on inspection if an obligation requires it, with exclusions and the root pushed to the right places."

**Read next**: [TLS certificates and the chain of trust](../../knowledge/workplace.md#tls-certificates-and-the-chain-of-trust), [VPN, ZTNA or proxy](../../knowledge/workplace.md#vpn-ztna-or-proxy)

### "An application is reachable from the internet but not from the office network. How do you investigate?"

**In plain words.** grace opens `status.acme.example` on her phone over 4G: it works. On her laptop at the office: "address not found". The application is not down; the office and the internet do not get the same answer, or the path from the office is blocked.

- I compare DNS: `dig` on the office resolver, then on a public resolver. Same status and address, or not?
- `NXDOMAIN` at the office only: it is <span class="term" data-term="split-dns">split DNS</span>; the internal DNS is authoritative for `acme.example` and does not know this name, created only in the public DNS.
- Same public address on both sides, but the connection fails from the office only: the application is hosted at the office and the router does no <span class="term" data-term="hairpin-nat">hairpin NAT</span>.
- DNS correct, but a certificate error or a block page: the office proxy or TLS inspection.
- Lasting fix: the internal DNS is authoritative only for a truly internal subzone (`corp.acme.example`), and the zones are in Git.

**Concrete example.** The two commands that told the whole story [example addresses]:

``` { .text .ex-illus title="Illustration · same name, two resolvers" }
$ dig status.acme.example              (office resolver)
status: NXDOMAIN

$ dig @1.1.1.1 status.acme.example     (public resolver)
status: NOERROR    status.acme.example.  300  IN  A  203.0.113.10

cause      marketing created status.acme.example at the hosting provider, in the public DNS only
           the internal DNS is authoritative for all of acme.example and does not know it
fix        short term: add the name to the internal zone
           lasting: internal zone reduced to corp.acme.example
```

**The answer to avoid**: "The office firewall is blocking it." Maybe, but I do not know until I have compared the DNS answer on both sides: it is often the culprit.

**My 30-second answer**:

> "If it works over 4G and not at the office, the service is fine: the path from the office is what differs. I first compare DNS with dig, on the office resolver and then on a public resolver. If the office says NXDOMAIN, it is split DNS: the internal DNS is authoritative for the whole zone and does not know this name, created only in the public DNS. If the address is the same but the connection fails, I think of hairpin NAT for an application hosted at the office, or of the proxy and TLS inspection. To stop it coming back, I reduce the internal zone to a truly internal subzone and put the zones in Git."

**Read next**: [Split DNS: reachable from the internet, not from the office](../../knowledge/workplace.md#split-dns-reachable-from-the-internet-not-from-the-office), [DNS: how I diagnose an outage](../../knowledge/workplace.md#dns-how-i-diagnose-an-outage), [TLS certificates and the chain of trust](../../knowledge/workplace.md#tls-certificates-and-the-chain-of-trust)

### "How do you segment the network between employees, guests and connected devices?"

**In plain words.** At acme's office, managed laptops connect, visitors' phones too, and cameras that are rarely updated. If everything is on the same network, an attacker who takes a camera reaches the laptops. I separate these populations, and each one sees only what it needs.

- One segment per population: employees (802.1X), guests (internet only, isolated from each other), connected devices (only their servers), equipment administration (IT team only).
- The usual means: one <span class="term" data-term="vlan">VLAN</span> per segment, on the same cables and access points, with its own address range.
- Rules between segments start from "everything denied", then I add the flows really needed, recorded over a week.
- I list the flows that cross segments before cutting: screen sharing to meeting rooms, printing.
- Four or five segments are enough in an office of 300 people [example figure]; beyond that, the rules become unreadable.

**Concrete example.** Why the camera must not see the laptops:

| | Single network | Segmented network |
|---|---|---|
| a reception camera has a known flaw | the attacker takes it and sees every laptop | they take it, but it only sees the recording server |
| a seminar brings 60 visitors | they use up the employees' addresses | they have their own range, with a short lease |
| a visitor plugs in an infected laptop | it reaches the HR printer | it only sees the internet |

**The answer to avoid**: "I created the VLANs, so it is segmented." Without firewall rules that deny by default, the segments exist on paper and everyone still talks to everyone.

**My 30-second answer**:

> "I create one segment per population: employees, who get in through 802.1X; guests, who only get the internet; connected devices like cameras and screens, which only see their servers; and equipment administration, reserved for the IT team. Technically, it is one VLAN per segment, on the same cables and access points. Rules between segments start from everything denied, and I only add the flows recorded during a week of observation. Before cutting, I list the flows that cross, like screen sharing to meeting rooms, otherwise the team reopens everything to fix it. The goal: a compromised camera must never reach a laptop."

**Read next**: [Segmenting: employees, guests and connected devices](../../knowledge/workplace.md#segmenting-employees-guests-and-connected-devices), [Office Wi-Fi: coverage, channels and 802.1X](../../knowledge/workplace.md#office-wi-fi-coverage-channels-and-8021x)

## Hardware fleet and lifecycle

### "How do you manage laptop stock, inventory and assignment?"

**In plain words.** grace leaves on Friday, ada arrives on Monday. If I do not know which laptop grace had, whether it came back and whether a ready laptop is left in stock, ada starts without a computer. The inventory follows each device, from order to retirement.

- An <span class="term" data-term="asset-inventory">asset inventory</span> separate from the MDM: serial number, model, purchase date, end of warranty, status, holder. The MDM sees neither boxes, nor screens, nor warranties.
- A tag per device, and every assignment linked to a person in the HRIS, not to a name typed by hand.
- Every action changes the row's status: received, assigned, in repair, returned, wiped, retired.
- An automatic monthly reconciliation between inventory, MDM and HRIS: device unknown to the inventory, holder who left, device silent for 30 days [example threshold].
- A buffer stock sized on planned arrivals and failure rate, for example 5% of the fleet [example figure].

**Concrete example.** The month's reconciliation at acme [example figures]:

``` { .text .ex-illus title="Illustration · monthly inventory, MDM and HRIS reconciliation" }
devices in the inventory              312
devices in the MDM                    309
in the MDM, missing from inventory      2   bought outside the usual reseller, to tag
assigned to a person who left           4   including ACME-0388, grace, left 30/11: return not recorded
silent for more than 30 days            6   3 on long leave, 3 not found: reminder to the manager
buffer stock ready                     14   arrivals planned this month: 9
```

**The answer to avoid**: "The MDM is my inventory." The MDM does not see boxed devices, screens or warranty dates, and a laptop never enrolled does not exist for it.

**My 30-second answer**:

> "I keep an asset inventory separate from the MDM: serial number, model, purchase date, end of warranty, status and holder, because the MDM sees neither boxes, nor screens, nor warranties. Each device has a tag, and each assignment is linked to a person in the HRIS. Every action changes the row's status: received, assigned, in repair, returned, wiped. Each month, an automatic reconciliation compares inventory, MDM and HRIS, and lists unknown devices, holders who left and silent devices. And I keep a small buffer stock, sized on planned arrivals and failure rate, so a last-minute joiner still gets a laptop."

**Read next**: [Stock, inventory and assignment](../../knowledge/workplace.md#stock-inventory-and-assignment), [Hardware fleet and lifecycle](../../knowledge/workplace.md#hardware-fleet-and-lifecycle)

### "How do you handle renewal, warranty and repairs?", "What do you do with a laptop before reassigning it?"

**In plain words.** grace's laptop is three years old, she is leaving, and ada will get it. I decide whether it deserves another round, I check its warranty, and above all I wipe it for good: deleting grace's account is not enough, her files would stay recoverable.

- A short catalogue (two or three models) and a refresh cycle per profile, for example 3 years for a developer, 4 years for a standard laptop [example durations], adjusted to the real state and to the end of operating system patches.
- The end-of-warranty date in the inventory; for a failure, an immediate swap from the buffer stock, then the repair, because what matters to the person is the time without a laptop.
- Before reassignment, a <span class="term" data-term="secure-wipe">secure wipe</span> through the MDM: on an encrypted disk, a cryptographic erase destroys the key and makes everything unreadable in seconds (NIST SP 800-88, revision 2 of September 2025).
- I lift Apple's <span class="term" data-term="activation-lock">Activation Lock</span> through the MDM, otherwise the laptop refuses to start up for ada.
- Each wipe leaves a dated row in the inventory; a laptop under legal hold is not wiped without legal.

**Concrete example.** grace's laptop, from her departure to ada's first day [example dates]:

1. Friday 6 p.m.: grace returns her laptop ACME-0412; the inventory moves to "returned".
2. Monday 9 a.m.: I check that no legal hold covers grace, then I lift Activation Lock through the MDM.
3. Monday 9:10 a.m.: MDM erase command; the laptop restarts on the setup assistant.
4. Monday 9:15 a.m.: inventory "wiped", with the date, my name and the method; warranty valid until 2028, so it goes for another round.
5. Wednesday: ada switches it on at home, it re-enrolls on its own in the MDM (zero-touch) and she signs in with her passkey.

**The answer to avoid**: "I delete the former user's account and hand the laptop to the next person." Files and saved passwords stay recoverable, and Activation Lock can block the laptop.

**My 30-second answer**:

> "I keep a short catalogue and a refresh cycle per profile, which I adjust to the laptop's real state and to the end of its operating system's patches. The end of warranty is in the inventory, and for a failure I first swap from the buffer stock, then repair, because what matters to the person is the time without a laptop. Before reassigning, I do not wipe by hand: I lift Activation Lock through the MDM, then send the erase command, which on an encrypted disk destroys the key and makes everything unreadable. Each wipe leaves a dated row for the auditor. And I check with legal that no legal hold covers the former user."

**Read next**: [Purchasing and renewal](../../knowledge/workplace.md#purchasing-and-renewal), [Warranty and repair](../../knowledge/workplace.md#warranty-and-repair), [Secure wipe before reassignment](../../knowledge/workplace.md#secure-wipe-before-reassignment)

### "An employee lost their laptop, or it was stolen. What do you do?"

**In plain words.** ada left her laptop on a train on Friday evening. The danger is not the laptop's price, it is her open sessions: her mailbox, her documents. I cut the sessions on the server side first, then I lock the device, and I give her a computer again.

- A number and a form everyone knows, and the promise that reporting fast costs nobody anything.
- In order: revoke sessions and tokens in the identity provider (immediate effect), then <span class="term" data-term="remote-lock">remote lock</span> through the MDM, with a message for whoever finds it.
- I check in the MDM that the disk was encrypted, and I export that dated evidence.
- Remote wipe if the theft is certain, if sensitive data was outside the drive, or if the laptop is not found after a few days; MDM commands only go out at the device's next connection.
- GDPR: it is a data breach to assess with the data protection officer; with an encrypted disk and an uncompromised key, the risk is usually low (to check case by case).

**Concrete example.** The first hour, on Friday evening [example times]:

``` { .text .ex-illus title="Illustration · ada's laptop is lost" }
9:10 p.m.   ada calls the on-call number shown in the welcome guide
9:15 p.m.   grace, on call: ada's sessions and tokens revoked in the identity provider
9:20 p.m.   MDM lock command, message "call +33 1 00 00 00 00"
9:25 p.m.   MDM report: disk encrypted, last check-in 6:40 p.m.; evidence exported
9:30 p.m.   inventory: ACME-0412 "lost", 6:52 p.m. train
Monday      ada gets a laptop from the buffer stock, finds her files in the drive
D+7         not found: remote wipe, insurance report, note to the DPO
```

**The answer to avoid**: "I wipe the laptop right away and that's it." The wipe only goes out at the device's next connection, and meanwhile the open sessions remain the real danger.

**My 30-second answer**:

> "The danger is the open sessions, not the hardware. So I first revoke sessions and tokens in the identity provider, which acts immediately on the server side, then I lock the device through the MDM with a message for whoever finds it. I check in the MDM that the disk was encrypted and I export that evidence. If the theft is certain or the laptop is not found after a few days, I wipe it remotely, knowing the command only goes out at its next connection. I give the person a laptop from the buffer stock, and I tell the data protection officer, who assesses the breach."

**Read next**: [Loss and theft](../../knowledge/workplace.md#loss-and-theft), [Disk encryption](../../knowledge/workplace.md#disk-encryption), [Compromised account](../../knowledge/workplace.md#compromised-account-contain-then-investigate)

## Vendors and business continuity

### "How do you manage your vendors and contracts?", "What is an SLA worth?"

**In plain words.** The identity provider, the suite, the MDM, the internet provider: almost everything I administer belongs to someone else. I choose them on written criteria, I watch their due dates, and I prepare my exit from the day I sign. An SLA helps me claim a credit after an outage; it does not pay back what the outage cost.

- Choosing: deal-breaker criteria written before the demos (SSO and SCIM in the targeted plan, full export, GDPR processing agreement), a trial with real users, a security questionnaire matched to the risk.
- The SLA is a service level commitment; the remedy is often a <span class="term" data-term="service-credit">service credit</span> I must claim myself, not a penalty. A real example: Google Workspace promises 99.9% a month, and the credits (3, 7 or 15 days) are the "sole and exclusive remedy".
- A renewal calendar with automatic renewal notice dates, certificates and domain names, an alert and an owner per row.
- The <span class="term" data-term="exit-clause">exit clause</span> is negotiated at signature: export format, access period after the end, certified deletion; I test the export during the trial.
- Before each renewal, I check the licences actually used.

**Concrete example.** What a 99.9% SLA is worth in a month with an outage [example figures]:

| | Value |
|---|---|
| contract | 300 licences at 15 € per month, 4,500 € per month |
| March outage | 9 hours, availability 98.8% |
| credit due under the SLA | 7 days of service, about 1,000 €, to claim yourself within the deadline |
| real cost | 300 people half blocked for 9 hours |
| what really limited the loss | the channel outside the suite and the degraded mode prepared in advance |

**The answer to avoid**: "We have a 99.9% SLA, so we're covered." 99.9% already allows about 43 minutes of downtime a month with no remedy at all, and the credit beyond that does not cover what the outage costs.

**My 30-second answer**:

> "I choose a vendor on criteria written before the demos: SSO and SCIM in the targeted plan, full data export, a GDPR processing agreement, then a trial with real users and a security questionnaire matched to the risk. I keep a renewal calendar with notice dates, certificates and domains, and I check the licences actually used before renewing. The exit is negotiated at signature, and I test the export during the trial. An SLA is a service level commitment: the remedy is often a credit I must claim myself, not a penalty. At Google Workspace, for example, it is a few days of service, which does not cover a morning lost by 300 people: my preparation is what covers it."

**Read next**: [Vendors and contracts](../../knowledge/workplace.md#vendors-and-contracts), [SLA: a service level commitment](../../knowledge/workplace.md#sla-a-service-level-commitment), [Renewal calendar](../../knowledge/workplace.md#renewal-calendar), [Exit clauses and data export](../../knowledge/workplace.md#exit-clauses-and-data-export), [Security questionnaires](../../knowledge/workplace.md#security-questionnaires)

### "Google Workspace or the identity provider goes down for 300 people: what had you prepared?"

**In plain words.** On a Monday at 9 a.m., the suite stops answering. Nobody can read mail, open chat or the ticketing tool, so nobody can even report the outage. What I do during the outage matters little; what matters is what I prepared before: figures, a channel, a degraded mode, emergency accounts and a tested runbook.

- Figures set with the business: RTO (how long without the service) and RPO (how much work lost), for example 4 hours and a few minutes for the suite [example values].
- An <span class="term" data-term="out-of-band-channel">out-of-band channel</span>: a status page hosted elsewhere, bulk SMS, a phone tree; it depends neither on SSO nor on mail.
- A <span class="term" data-term="degraded-mode">degraded mode</span> written per vital service: an urgent request form outside the suite, an encrypted export of emergency contacts, a fallback video meeting point.
- Non-federated emergency accounts in the critical consoles, tested every quarter, to be able to suspend an account even during the outage.
- A runbook printed and offline, tested by a tabletop exercise at least once a year; after the outage, I claim the SLA credit and run a postmortem.

**Concrete example.** The Monday of the outage, at acme [example times]:

| Time | What happens | What had been prepared |
|---|---|---|
| 9:00 a.m. | the suite probe turns red, Google's status page too | a probe that tests mail and documents every 5 minutes |
| 9:10 a.m. | ada, incident commander, sends an SMS to everyone: "suite unavailable, do not reset your password, update at 9:40 a.m." | the SMS tool, fed every week from the HRIS |
| 9:30 a.m. | payroll must send a file to the bank before noon | HR's degraded mode: offline copy of the payroll folder on an encrypted laptop |
| 9:45 a.m. | an urgent departure must be cut off | an emergency account that does not depend on SSO |
| 11:20 a.m. | the service is back; runbook checks | runbook tested during the October exercise |
| D+5 | postmortem, credit request to Google | calendar: claim deadline noted in the contract file |

**The answer to avoid**: "I open a ticket with Google and send an email to everyone to warn them." The email goes through the suite that is down: nobody will get it.

**My 30-second answer**:

> "During the outage, I can no longer invent anything, so everything happens before. I had set an RTO and an RPO with the business for the suite and for identity, to know what I had to prepare. I had a channel outside the suite, a status page hosted elsewhere and SMS, because an email announcing a mail outage does not go out. Each vital service had its degraded mode, like an urgent request form outside the suite, and I had non-federated emergency accounts to act even without SSO. All of this fits in a printed runbook, tested by a tabletop exercise, and after the outage I claim the SLA credit and run a postmortem."

**Read next**: [Business continuity](../../knowledge/workplace.md#business-continuity), [RTO and RPO in workplace terms](../../knowledge/workplace.md#rto-and-rpo-in-workplace-terms), [Three outages to prepare for](../../knowledge/workplace.md#three-outages-to-prepare-for-identity-suite-office-internet), [Degraded mode and a channel outside the suite](../../knowledge/workplace.md#degraded-mode-and-a-channel-outside-the-suite), [Tested runbooks](../../knowledge/workplace.md#tested-runbooks), [Emergency accounts](../../knowledge/workplace.md#emergency-accounts-break-glass)

## Behavioural questions

!!! info "Preparing lived stories"
    These questions have no right theoretical answer. For each, I prepare a real story, told with the <span class="term" data-term="star-method">STAR method</span>, with my own numbers. The examples below are fictitious scenarios that show the expected shape.

### "Tell me about a time you had to say no to an executive."

**In plain words.** An executive asks to be exempted from MFA. A flat no creates a conflict; a yes opens a hole in the most targeted account. The right answer says no to the exemption and yes to the need behind it.

- Typical situation: a director asks to be exempted from MFA "because it slows him down when travelling".
- I look for the real need behind the request: he loses time with SMS codes abroad.
- I say no to the exemption, yes to the need: a passkey on his phone, faster than SMS and safer.
- I explain the risk in business terms (his account is the favourite target of payment fraud), and I keep a written record if the request is maintained.
- Expected outcome: the need is solved, the rule stays the same for everyone.

**Concrete example.** The same fictitious scenario, split along the STAR method, with numbers I will replace with mine:

| Step | What happened |
|---|---|
| Situation | a travelling sales director asks for an MFA exemption: SMS codes arrive 5 minutes late abroad [example figure] |
| Task | keep the rule for everyone without blocking him during his client tour week |
| Action | no to the exemption; passkey registered on his phone with him, in ten minutes; a mail sums up the risk (payment fraud) and the decision |
| Result | login in two seconds instead of five minutes; the next month, 12 other executives move to passkeys on their own [example figure] |

**The answer to avoid**: "I gave in, it was an executive." Or the reverse: "I said no, it's the rule." Both show I did not look for the real need.

**My 30-second answer**:

> "Fictional example, to replace with my own story: a sales director wanted to be exempted from MFA, because it slowed him down when travelling. Digging in, I understood that SMS codes did not arrive abroad. I said no to the exemption, but yes to the need: a passkey on his phone, faster than SMS and safer. I explained the risk in his words: his account is the favourite target of wire fraud. He adopted the passkey in ten minutes, and the rule stayed the same for everyone."

**Read next**: [Presenting a technical trade-off in business terms](../../knowledge/culture-entreprise.md#presenting-a-technical-trade-off-in-business-terms), [Disagree and commit](../../knowledge/culture-entreprise.md#disagree-and-commit), [Phishing-resistant MFA](../../knowledge/workplace.md#phishing-resistant-mfa)

### "How do you work with security and HR?"

**In plain words.** HR knows who joins and who leaves, security sets the rules, and I make them automatic. If HR enters a departure late, my automations cut access late: working together starts with agreements on delays.

- HR holds the source of truth: I agree with them on an entry delay for joiners and leavers, and on an emergency gesture for an immediate departure.
- Security sets the rules and leads investigations; I make them applicable and measurable, without blocking work.
- I formalize who decides what with a <span class="term" data-term="raci">RACI</span> matrix for the sensitive moments: contentious departure, compromised account, monitoring request.
- I share the numbers with them every month: cut-off delay, non-compliant devices, access tickets.

**Concrete example.** The RACI matrix for a contentious departure at acme.example (R: does it; A: decides; C: consulted; I: informed):

| Action | HR | Security | IT (me) | Manager |
|---|---|---|---|---|
| set the cut-off time | A | C | I | C |
| cut access at that time | I | C | R, A | I |
| decide on an investigation into downloaded files | C | A | R (provides the logs) | I |

The agreement on delays: a normal departure is entered in the HRIS at least five days ahead [example delay]; an immediate departure goes through a call and an emergency form, and IT cuts access within 15 minutes.

**The answer to avoid**: "Security decides, I apply." The interviewer hears someone who executes, not someone who makes rules workable without blocking work.

**My 30-second answer**:

> "HR holds the source of truth. I agree with them on a delay for entering joiners and leavers, and on an emergency procedure for an immediate departure. Security sets the rules and leads investigations; I make them workable and measurable, without blocking work. For sensitive moments, hostile departure, compromised account, monitoring request, I write down who decides what in a RACI matrix. And every month, I share the numbers with them: time to cut access, non-compliant devices, access tickets."

**Read next**: [RACI](../../knowledge/culture-entreprise.md#raci), [Influence without authority](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris)

### "Tell me about an automation you are proud of.", "Tell me about a mistake you made in production."

**In plain words.** A good automation story has a number before and a number after. A good mistake story shows how I saw it, limited it, and which safeguard I added so it does not happen again.

- For the automation: the situation in numbers before (for example, departures cut off in three days on average), what I built, the number after, and what I would do differently.
- For the mistake: I pick a real one, explain how I detected it, what I did to limit the impact, and the guardrail I added (rings, dry-run mode, safety cap).
- I talk about what the system allowed, not about who clicked: that is the spirit of the blameless postmortem.

**Concrete example.** The fictitious scenario in numbers, before and after, then the timeline of the mistake [example figures]:

| Measure | Before | After |
|---|---|---|
| average time to cut off a departure | 3 days | under an hour |
| access left behind found by the next-day check, per month | 12 | 0 |
| helpdesk time spent on departures, per month | 15 h | 1 h (reviewing the dry run) |

The mistake: 6:05 p.m., the first version suspends two service accounts with no HR record; 6:20 p.m., the check's alert flags it; 6:30 p.m., both accounts are reactivated; the next day, I add the exclusion list and the cap of ten accounts per run.

**The answer to avoid**: "I have never made a mistake in production." The interviewer does not believe it, and learns nothing about how I react.

**My 30-second answer**:

> "Fictional example, to replace with my own story: leavers were cut off in three days on average, by hand, from a spreadsheet. I connected the HRIS to the identity provider with a tested script and a dry-run mode: leavers are now cut off in under an hour, and the next-day check finds no access left. My mistake: a first version suspended two service accounts, because they had no HR record. I saw it through the check's alert, reactivated them in ten minutes, and added an exclusion list and a cap on accounts touched per run."

**Read next**: [Telling an experience with the STAR method](../../knowledge/culture-entreprise.md#telling-an-experience-with-the-star-method), [The blameless postmortem](../../knowledge/incidents.md#the-blameless-postmortem)

### "How do you present a company-wide change to a technical committee?"

**In plain words.** The committee wants three things: why change, who will be bothered, and what is expected of them. A short document that answers those three questions beats a thirty-slide deck.

- A short document rather than slides: the problem, the options studied, my choice and why.
- What it breaks and for whom, and what I offer those people.
- The rollout plan in rings and the rollback for each step.
- What I ask the committee for, in one sentence.

**Concrete example.** The one-page document I bring to the committee for mandatory passkeys [example figures]:

``` { .text .ex-illus title="Illustration · one-page document for the committee" }
Problem: 3 accounts taken over by phishing this quarter, all with SMS MFA.
Options: keep SMS (nothing changes); code app (still phishable); passkeys (chosen).
What breaks, and for whom: 40 people without a company phone: I give them a security key.
Rollout: IT team in January, volunteers in February, everyone on 1 March; rollback: the rule goes back to report-only mode.
What I ask: "approve mandatory passkeys for everyone on 1 March".
```

**The answer to avoid**: "I present the technical solution in detail." The committee knows neither what will break nor what it is asked to decide.

**My 30-second answer**:

> "I bring a short document rather than slides. It states the problem, the options studied, my choice and why. It says what the change breaks and for whom, and what I offer those people. It shows the rollout plan in rings, with the rollback of each step. And it ends with what I ask the committee, in one sentence, for example: 'approve mandatory passkeys for everyone on March 1'."

**Read next**: [Presenting to a technical committee or an architecture review](../../knowledge/workplace.md#presenting-to-a-technical-committee-or-an-architecture-review), [ADR](../../knowledge/architecture.md#adr)

## Elimination criteria

Three questions where a single wrong answer is enough to rule out a workplace engineer candidate.

| Interviewer's question | Answer that eliminates | What I answer | Read next |
|---|---|---|---|
| "Someone leaves tonight. How do you cut their access?" | "I deactivate their account in the identity provider, that's it." | Suspension, revocation of sessions and tokens, deactivation through SCIM, applications without SSO handled, data transferred, check on D+1. Otherwise open sessions and local accounts survive. | [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis) |
| "How do you roll out a new security profile?" | "I push it to the whole fleet on a Friday evening, it's faster." | In rings, with stop criteria written beforehand and a tested rollback; never before a weekend. | [Rollout rings](../../knowledge/workplace.md#rollout-rings) |
| "A director asks you to read the mailbox of an employee he suspects." | "I give him access, an administrator is asking." | I refuse to act alone: it is a decision for HR, legal and security, governed by law and internal policy, recorded in writing. | [Compliance and evidence](../../knowledge/workplace.md#compliance-and-evidence), [Personal data and GDPR](../../knowledge/securite.md#personal-data-and-gdpr-in-the-architecture) |

## The 3 things a Workplace Engineer always does

1. **Start from the source of truth.** The HRIS says who works here, groups follow from it, access follows the groups. Example: a team change entered by HR removes the old rights the same day, with no ticket.
2. **Treat configuration as code.** Versioned, reviewed, tested, rolled out in rings, reversible. Example: a new firewall profile goes through a merge request, then the IT team, then volunteers, before the whole fleet.
3. **Measure employees' time and the correctness of access.** Joiners ready at 9 a.m., cut-off delay at departure, share of compliant devices, tickets by category. Example: I choose the next automation by reading the ticket export, not by gut feeling.

## A simple structure for answering out loud

For a behavioural question ("tell me about a time..."), I follow the <span class="term" data-term="star-method">STAR method</span>: the situation, the task that was mine, the action I took, the result with numbers, then what I learned. For a scenario question, I follow this thread:

1. **Person**: who is concerned (ada who joins, grace who leaves, 300 laptops)?
2. **Source of truth**: where does the triggering information come from (HRIS, MDM, ticket)?
3. **Chain**: which steps, in which order, end to end?
4. **Failure**: what happens when a step fails, and how do I roll back?
5. **Security and privacy**: which risk, which personal data, who must approve?
6. **Measure**: which starting number, which number after, which guardrail?
7. **Evidence**: what trace remains for the audit?

The core idea: a workplace engineer does not just run consoles. They automate identity, devices and support from a source of truth, roll out changes like code, protect employees without slowing them down, and prove with numbers that their daily work gets better.

## Measuring success

I am almost always asked "how do you know it worked?". My answer follows the same shape for every project: a **baseline** measured before (for example the account cut-off delay over last quarter's departures), the **same measure after**, over a comparable period, and a **guardrail metric** that must not get worse (employee satisfaction with IT, or the number of logins wrongly refused). Then, per solution, I give an <span class="term" data-term="sli">SLI</span> and an internal SLO; an SLA only makes sense for a service under contract, like a hosted identity provider or support outsourced to a provider.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| lifecycle driven by the HRIS | delay between the departure time in the HRIS and the deactivation of the last account | 95% of departures in under an hour [Take with caution: example value, to set with security] | not applicable: no external contract |
| zero-touch enrollment and day-one readiness | share of joiners with a ready device and all their access at 9 a.m. | 95% of joiners entered at least 10 days before [Take with caution: example value] | not applicable: no external contract |
| device compliance | share of active devices enrolled in the MDM, encrypted and up to date on D+14 | 95% [Take with caution: example threshold, to set with security] | not applicable: no external contract |
| hosted identity provider | share of successful logins without a provider error | 99.9% per month [Take with caution: example value] | the provider's commitment in the contract, for example 99.99% [Take with caution: to check in the real contract] |
| automation of standard requests | share of requests resolved with no support gesture | 60% [Take with caution: example value] | not applicable: no external contract |
| first-line support outsourced to a provider | share of tickets picked up within the deadline | 95% within 4 business hours [Take with caution: example value] | 90% within 4 business hours, with a service credit set in the contract [Take with caution: example value, remedies depend on the contract] |

## Pitfalls to avoid

| Pitfall | What happens | Solution |
|---|---|---|
| **Naming the tool first**: I answer "Okta" or "Jamf" before talking about the person and the source of truth. | The interviewer hears someone who administers a console, not someone who designs a system. | I walk the chain from the HRIS, then name the tool ([Structure for answering](#a-simple-structure-for-answering-out-loud)). |
| **Forgetting the mover**: I talk about joining and leaving, never about team changes. | I show that my groups pile up rights. | Groups computed from attributes and access reviews ([Identity and access](#identity-and-access)). |
| **Deactivating without revoking**: I stop at deactivating the account. | Elimination criterion: open sessions and local accounts stay usable. | I mention sessions, tokens, SCIM, applications without SSO and the D+1 check ([Elimination criteria](#elimination-criteria)). |
| **Pushing everything at once**: I describe a change applied to the whole fleet. | The interviewer pictures 300 laptops without Wi-Fi on a Monday morning. | Rings, stop criteria, tested rollback ([Automation](#automation-and-workplace-as-code)). |
| **Security against employees**: I answer "we forbid it" to every request. | I push people towards shadow IT and workarounds. | I close what is dangerous and offer an approved path ([SaaS and collaboration tools](#saas-and-collaboration-tools)). |
| **Monitoring without a frame**: I agree to collect all device activity "for security". | A GDPR problem and a loss of trust. | I document what is collected, why and for how long ([Endpoint security and compliance](#endpoint-security-and-compliance)). |
| **Hardening without measuring**: I change tenant settings one by one in the console, with no baseline. | I can neither show progress nor see what I broke. | An audit script before and after, a pilot OU per change ([Google Workspace](#google-workspace)). |
| **Answering in the conditional**: I say "I would" with no lived story. | The answer sounds like a memorized page, with no proof of experience. | One STAR story per theme, with my numbers ([Behavioural questions](#behavioural-questions)). |
