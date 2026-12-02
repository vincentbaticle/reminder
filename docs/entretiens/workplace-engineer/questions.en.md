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

**In plain words.** ada starts on Monday. Without a workplace engineer, someone creates her account and access by hand and sets up her laptop. With one, a rule does it on its own from her HR record. The job is to build what replaces repeated manual work.

- I define <span class="term" data-term="workplace-engineering">workplace engineering</span> by its scope: everything an employee uses to work, outside the product the company sells (identity, computer, online tools, office network, support).
- Support handles requests one by one, operations keeps the existing services running, security sets the rules; I build and automate the system that makes those gestures unnecessary or safe.
- My stance: every request that comes back is a sign that an automation or a self-service page is missing.
- Example: instead of creating every `team-core` joiner's accounts by hand, I write the rule that does it from the HRIS, and the test that checks it.

**The answer to avoid**: "I do support, but with scripts." The interviewer hears a faster technician, not someone who removes the need for the ticket.

**My 30-second answer**:

> "Workplace engineering is everything an employee uses to work, outside the product the company sells: their identity, their computer, their online tools, the office network and support. Support handles requests one by one, operations keeps the existing systems running. I build the system that makes those requests unnecessary. For example, instead of creating each new hire's accounts by hand, I write the rule that creates them from the HRIS, with a test that checks it. Every ticket that keeps coming back tells me an automation or a self-service page is missing."

**Read next**: [The role: workplace engineering](../../knowledge/workplace.md#the-role-workplace-engineering), [Terminology](../../knowledge/workplace.md#terminology)

### "How do you treat internal IT as a product?", "How do you know whether employees are happy with IT?"

**In plain words.** Employees are my customers. If ada waits three days for access to the payroll tool, the company loses that time, even though no server is down. I measure that lost time the way a product team measures its users.

- My users are the employees, and their lost time is my first indicator.
- I start from their frequent tasks (joining, getting access, replacing a laptop) rather than from the tools I administer.
- I publish a measurable promise, like <span class="term" data-term="day-one-readiness">day-one readiness</span>: 95% of joiners ready at 9 a.m. [example figure].
- I measure by ticket category, with a short question after each closed ticket and a twice-yearly survey, and I publish three actions after each survey.
- A team that works around IT (a tool bought with a card) gives me a product signal, not a lack of discipline.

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

**The answer to avoid**: "With SSO, leavers are handled." SSO blocks the login, but the account stays open in the application, with its paid licence and sometimes a still-valid API token.

**My 30-second answer**:

> "SSO answers 'who is logging in': the application delegates the login to the identity provider. SCIM answers 'who has an account': it creates, updates and closes accounts in the application through a standard API. Without SCIM, ada joins and has no account, and grace leaves and keeps hers. SAML and OIDC are two ways of doing SSO: SAML passes through the browser an XML assertion signed by the identity provider, OIDC a JWT token. In practice, many established SaaS speak SAML, newer applications OIDC, and I mostly check whether the vendor keeps SSO for its most expensive plan."

**Read next**: [Identity provider and SSO](../../knowledge/workplace.md#identity-provider-and-sso), [Automatic provisioning: SCIM](../../knowledge/workplace.md#automatic-provisioning-scim), [OpenID Connect](../../knowledge/securite.md#openid-connect-oidc-knowing-who-is-logged-in)

### "Someone leaves the company tonight at 6 p.m. Walk me through everything that happens."

**In plain words.** grace leaves tonight. Blocking her password is not enough: if she is already logged in on her phone, she stays logged in until her session is cut. A departure is a chain of steps triggered by the HRIS, plus a check the next day.

- The <span class="term" data-term="hris">HRIS</span> is the source of truth: the departure is entered there with its time, and it is the trigger.
- At 6 p.m., the identity provider suspends the account and revokes sessions and tokens (without that revocation, someone already logged in stays logged in); SCIM deactivates application accounts and frees the licences; the MDM locks the laptop if it has not been returned.
- Applications without SSO each open a named task; files and the mailbox go to the manager according to the policy.
- Everything is logged, and a check on D+1 confirms that no access remains.
- For a contentious departure (dismissal, suspected fraud), the cut-off is triggered by hand during the exit meeting, coordinated with HR and the manager, without waiting for 6 p.m.

**The answer to avoid**: "I disable her account in the identity provider, that's it." This is the classic dealbreaker: open sessions, API tokens and apps without SSO stay usable.

**My 30-second answer**:

> "Everything starts from the HRIS: HR enters the departure with its time, and the HRIS triggers it. At 6 p.m., the identity provider suspends grace's account and cuts her sessions and tokens, because someone already logged in stays logged in otherwise. SCIM closes her accounts in the applications and frees the licences, the MDM locks her laptop if it is not returned. The few apps without SSO each open a named task, and her files go to her manager according to the policy. Everything is logged, and the next day a check confirms she has no access left."

**Read next**: [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris), [Scripts against admin APIs](../../knowledge/workplace.md#scripts-against-admin-apis), [Departure: retaining and transferring data](../../knowledge/workplace.md#departure-retaining-and-transferring-data), [Exercise 1: joiners and leavers](exercices.md#exercise-1-automating-joiners-and-leavers-from-the-hris)

### "How do you handle a team change?", "How do you stop someone from piling up access rights?"

**In plain words.** ada moves from finance to the data team. She gets the data access, but nobody thinks of removing the finance access. After three moves, she can read payroll, contracts and customer data: this is the case most often missed.

- The mover in the <span class="term" data-term="joiner-mover-leaver">joiner, mover, leaver</span> cycle is the case most often missed: new access gets added and the old one is never removed.
- I never grant access to a person: I grant it to a group computed from an HRIS attribute (team, job, country), so changing team removes the old group the same day.
- For on-request access, a quarterly <span class="term" data-term="access-review">access review</span> by the access owner, with the last login shown.
- Example: after three team changes, ada held the rights of three teams; with computed groups, she only has `team-data`'s.

**The answer to avoid**: "I grant access on request, case by case." Every access granted by hand stays after the team change, and nobody knows any more why it exists.

**My 30-second answer**:

> "The team change is the case most often missed: new access is added and old access is forgotten. So I never grant access to a person. I grant it to a group computed from the HRIS, for example 'team equals data'. When HR changes ada's team, she leaves the finance group and joins the data group the same day, with no ticket. For access granted on request, the owner of that access reviews it every quarter, with the last login date in front of them."

**Read next**: [Groups, roles and access reviews](../../knowledge/workplace.md#groups-roles-and-access-reviews), [Modeling permissions: RBAC](../../knowledge/securite.md#modeling-permissions-rbac-abac-rebac)

### "Which MFA would you choose, and for whom first?", "Should passwords change every 90 days?"

**In plain words.** An SMS code can be copied: a fake site asks ada for the code, she types it, the attacker uses it within a minute. A passkey or a FIDO2 key only works on the real site, so the fake site gets nothing.

- <span class="term" data-term="phishing-resistant-mfa">Phishing-resistant MFA</span> (a FIDO2 key or a <span class="term" data-term="passkey">passkey</span>) binds the proof to the real domain name, so a fake site gets nothing; SMS and codes can be copied.
- Administrators of the identity provider, the MDM and mail first, then everyone, group by group.
- Two registered methods per person, and a recovery checked on a video call with ID, never through a plain call to support.
- No to changes every 90 days: NIST SP 800-63B (2017, confirmed in 2025) asks for a change only after a compromise.

**The answer to avoid**: "We have SMS MFA, we're protected." SMS and six-digit codes fall to a simple fake login page.

**My 30-second answer**:

> "I choose phishing-resistant MFA: a passkey or a FIDO2 key. It is bound to the real domain name, so a fake site cannot use it, whereas an SMS code can be copied. I start with the admins of the identity provider, the MDM and email, then everyone, group by group. Each person enrols two methods, and recovery happens over video with an ID document, never on a simple phone call. And no, I do not force password changes every 90 days: NIST says to change them only after a compromise."

**Read next**: [Phishing-resistant MFA](../../knowledge/workplace.md#phishing-resistant-mfa), [Misconception: changing passwords every 90 days](../../knowledge/workplace.md#misconception-changing-passwords-every-90-days), [Social engineering](../../knowledge/cybersecurite.md#social-engineering)

### "What is an emergency account, and how do you protect it?"

**In plain words.** One Monday, a badly written access rule locks out every admin, me included. Without an emergency account, nobody can fix the rule. That account is the spare key kept in a safe.

- A <span class="term" data-term="break-glass-account">break-glass account</span> is an administrator account excluded from conditional access rules, kept under lock, to repair things when a wrong rule or an MFA outage locks everyone out.
- Two accounts, not tied to a person, protected by FIDO2 keys kept in a safe.
- Every login triggers an immediate alert to security.
- I test it every quarter: an account never tested does not work on the day it is needed, an account without an alert is a back door.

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

**The answer to avoid**: "An MDM is an antivirus." The MDM configures and inventories devices; detecting attacks is the EDR's job.

**My 30-second answer**:

> "An MDM keeps a link with every enrolled device. It pushes configuration profiles, apps and commands, like lock or wipe, and receives an inventory back. With Apple's declarative management, the server no longer sends a series of orders: it sends a desired state, for example 'this software installed and up to date', and the device applies it, keeps it on its own and reports its changes. It is the same idea as GitOps: I describe the result, not the steps. Before migrating, I check what my tool really supports."

**Read next**: [MDM and configuration profiles](../../knowledge/workplace.md#mdm-and-configuration-profiles), [Apple declarative device management](../../knowledge/workplace.md#apple-declarative-device-management)

### "Developers want Linux, and sales people want their personal phone. What do you answer?"

**In plain words.** I answer neither yes nor no. I ask: can I prove this device is encrypted, up to date and locked? If yes, it gets access; if not, it does not reach sensitive applications.

- Linux: yes if I can prove the same controls (encryption, updates, screen lock) with a configuration tool and an inventory agent like osquery; otherwise a Mac or a remote development environment.
- Personal phone (<span class="term" data-term="byod">BYOD</span>): no full takeover, but a user enrollment that separates company data and only wipes that.
- Conditional access refuses sensitive applications to non-compliant devices.
- I write down what the company sees on a personal device, for trust and for GDPR.

**The answer to avoid**: "No, the policy forbids it." Developers install Linux anyway, and IT sees nothing any more.

**My 30-second answer**:

> "For Linux, I say yes if I can prove the same controls as elsewhere, encryption, updates, screen lock, with a configuration tool and an agent like osquery. Otherwise, I offer a Mac or a remote development environment. For sales people's personal phones, I do not take full control of the device: user enrolment separates company data and only wipes that. Conditional access refuses sensitive apps to a device that does not prove its compliance. And I write down plainly what the company can see on a personal device, for trust and for GDPR."

**Read next**: [Linux and personal devices (BYOD)](../../knowledge/workplace.md#linux-and-personal-devices-byod), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

### "Which MDM would you choose for a mixed macOS, Windows and Linux fleet?"

**In plain words.** There is no best MDM in the absolute. I start from what the company already uses, Microsoft 365 or Google Workspace, and from the share of Macs, PCs and Linux in the fleet.

- I start from the suite in place: with Microsoft 365 and Entra ID, Intune is the natural choice for Windows; on Google Workspace without Microsoft, an all-in-one tool like JumpCloud brings directory, SSO and MDM together for all three systems.
- An Apple-specialist tool (Jamf, Kandji) goes further on Macs; I pick it when Macs are the majority.
- I check declarative management for Macs, zero-touch enrollment and what is really managed on Linux (often inventory and a few settings).
- One MDM per platform, and device compliance reported to the identity provider for conditional access.
- Whatever MDM I choose, Apple Business Manager is still needed for Macs: it is not an MDM, it is Apple's register that sends each new Mac to the chosen MDM. JumpCloud, Jamf or Intune all plug into ABM the same way.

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

**The answer to avoid**: "The web console is enough, it has a history." The history says who clicked, not why, and nothing is reviewed before it applies.

**My 30-second answer**:

> "In a web console, a wrong click goes to production with no review. So I describe the configuration as code, for example with Terraform and the Okta or Entra ID provider. Every change goes through a merge request: CI shows the plan, a colleague reviews it, the merge applies it. A plan run every night detects what was changed by hand. And I protect critical resources against deletion, with a Terraform token stored in a secrets manager."

**Read next**: [Configuration in Git](../../knowledge/workplace.md#configuration-in-git), [Secret managers](../../knowledge/securite.md#secret-managers-for-machines-and-for-humans), [Exercise 9: Terraform](exercices.md#exercise-9-managing-identity-provider-groups-in-terraform)

### "How do you write a script that touches accounts safely?"

**In plain words.** A script that touches accounts acts on hundreds of people in a few seconds, so a small mistake becomes a big outage. Three typical accidents: a badly copied address suspends a director instead of grace; the HRIS export comes back empty because of an outage, and the script believes all 800 employees have left; the script crashes halfway through a departure, and grace keeps half of her access. Each safeguard in the answer answers one of those accidents.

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

**The answer to avoid**: "I forbid any purchase outside IT." Shadow IT moves to personal accounts, even less visible.

**My 30-second answer**:

> "I do not start by forbidding, because forbidden shadow IT just hides better. I find the tools through spending, cards and expense reports, through 'Sign in with Google or Microsoft' logins, and through the OAuth consents employees granted. For each tool, I name an owner and decide: connect it to SSO and SCIM, replace it with a tool we already pay for, or close it. And I offer a fast purchase path for small tools with no sensitive data, so that going through IT is simpler than going around it."

**Read next**: [SaaS sprawl and shadow IT](../../knowledge/workplace.md#saas-sprawl-and-shadow-it), [Build, buy or partner](../../knowledge/culture-entreprise.md#build-buy-or-partner)

### "How do you cut licence costs?"

**In plain words.** The company pays for 200 licences of a drawing tool, but only 120 people logged in this month [example figures]. The other 80 are often former employees or forgotten accounts.

- I compare paid licences with accounts active in the last 30 days, tool by tool.
- SCIM frees the licence at departure; without it, I pay for months of ghost accounts.
- I spot duplicate tools (three survey tools) and consolidate at renewal.
- An archive licence rather than a full licence for a suspended account we keep.
- Example: 40 licences of a drawing tool without a login for three months [example figure], freed after a message to the people concerned.

**The answer to avoid**: "I negotiate a discount with the vendor." I pay less for licences nobody uses.

**My 30-second answer**:

> "Tool by tool, I compare paid licences with accounts active in the last 30 days. SCIM frees the licence when someone leaves; without it, I pay for months of ghost accounts. I also spot duplicate tools, like three survey tools, and consolidate at renewal. For a suspended account we must keep, an archive licence costs less than a full one. Example: 40 licences with no login for three months, freed after a message to the people concerned."

**Read next**: [SaaS sprawl and shadow IT](../../knowledge/workplace.md#saas-sprawl-and-shadow-it), [Total cost of ownership](../../knowledge/culture-entreprise.md#total-cost-of-ownership)

### "What happens to the files and mailbox of someone who leaves?"

**In plain words.** grace leaves. Her manager needs the contracts she was handling, but her mailbox also holds private and HR exchanges. I close access right away, transfer what the policy allows, and only delete after checking legal obligations.

- Suspend right away, without deleting: the data stays, the door is closed.
- Transfer file ownership to the manager within the week, redirect or share the mailbox for a few weeks, according to the written policy.
- Check for a <span class="term" data-term="legal-hold">legal hold</span> before any deletion.
- Archive or delete after the set period, for example 30 to 90 days.
- Limit the transfer to what the policy allows: a mailbox can hold private or HR exchanges.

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

**The answer to avoid**: "I block all third-party apps at once." The tools teams use every day break the next morning.

**My 30-second answer**:

> "I start with the list of connected apps and their number of users. I classify the most used ones as trusted, limited or blocked, then I block the rest, with a way to request an app. For unmanaged devices, context-aware access makes Drive or Gmail depend on the device's state, like the identity provider's conditional access. And alerts from the alert center go to the security team's tool, not to a console nobody opens."

**Read next**: [Third-party apps, Context-Aware Access and the alert center](../../knowledge/workplace.md#third-party-apps-context-aware-access-and-the-alert-center), [Device trust and conditional access](../../knowledge/workplace.md#device-trust-and-conditional-access)

### "How do you follow Google Workspace new features, and what do you do when a feature lands?"

**In plain words.** Google adds a feature on Tuesday, employees see it on Wednesday and ask support about it on Thursday. I want to see it before them, and decide whether it is safe.

- The IT team and volunteers on Rapid Release, everyone else on Scheduled Release: IT sees new features before the questions arrive.
- I read the Google Workspace Updates blog every week and sort each new feature: no impact, to announce, to turn off, to study.
- For a feature that changes habits, an article and a short message to employees; for a risky feature (a new kind of sharing), I turn it off while I study it.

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

**The answer to avoid**: "Level 3 is the experts we call when it gets complicated." The same cases come back every month, and level 3 becomes a bottleneck.

**My 30-second answer**:

> "Level 3 handles what touches system configuration and root causes, and goes through the ticket, not directly with employees. Every case solved at level 3 must go down: a procedure for level 1, an article for self-service, or a problem to remove. A helpdesk procedure has a goal as its title, the required role, the identity check, numbered steps, the result check and when to escalate. Each article has an owner and a review date, and a new feature that changes a screen triggers its review."

**Read next**: [Support tiers and escalation](../../knowledge/workplace.md#support-tiers-and-escalation), [Documenting for the helpdesk and for employees](../../knowledge/workplace.md#documenting-for-the-helpdesk-and-for-employees)

### "Which SLAs or SLOs would you set for support?"

**In plain words.** An SLO is a target the team sets itself, an SLA a promise written in a contract, with a penalty. In internal IT, there is only an SLA if support is outsourced to a provider.

- I tell the <span class="term" data-term="slo">SLO</span>, an internal target, from the <span class="term" data-term="sla">SLA</span>, a contractual promise with a penalty, which only exists in internal IT when support is outsourced to a provider.
- I choose indicators that matter to employees: time to first response, resolution time for standard requests, share resolved through self-service.
- Example: first response within 4 business hours for 90% of tickets [example value].
- I always read a delay together with satisfaction: a ticket closed fast but reopened is not a success.

**The answer to avoid**: "A 4-hour SLA on every ticket." With no contract or penalty, it is not an SLA, and a deadline alone pushes people to close badly solved tickets fast.

**My 30-second answer**:

> "I separate the SLO, an internal target, from the SLA, a contractual promise with a penalty, which only exists in internal IT if support is outsourced. I pick indicators that matter to employees: time to first response, time to resolve standard requests, share solved through self-service. For example, a first response within 4 business hours for 90% of tickets. And I always read a delay together with satisfaction: a ticket closed fast but reopened is not a success."

**Read next**: [Measuring success (workplace)](../../knowledge/workplace.md#measuring-success), [Support and ITSM](../../knowledge/workplace.md#support-and-itsm)

## Incidents

### "An employee's account is compromised, what do you do in the first hour?"

**In plain words.** grace's account is used from the other side of the world, and a rule forwards her invoices outside. Changing her password is not enough: the attacker is already logged in. I close every entry first, then keep the evidence, then investigate.

- The signals: <span class="term" data-term="impossible-travel">impossible travel</span>, <span class="term" data-term="mfa-fatigue">MFA fatigue</span>, a new mail forwarding rule, an unknown OAuth consent.
- Contain: suspend without deleting, revoke sessions and tokens, remove recent MFA methods, consents and forwarding rules.
- Preserve: export the logs before they expire; measure the scope: what was read, shared or sent.
- Restore with phishing-resistant MFA, registered on a video call with ID.
- Security leads the investigation, I execute and provide the logs; I warn the person by phone, not on the compromised mailbox.

**The answer to avoid**: "I change her password." The attacker stays logged in, the authorized app still reads the mailbox, and the forwarding rule keeps running.

**My 30-second answer**:

> "I recognize the signals: an impossible journey, dozens of MFA prompts, a new mail forwarding rule. I contain first: I suspend the account without deleting it, cut sessions and tokens, and remove recently enrolled MFA, OAuth consents and the forwarding rule. Changing the password alone does nothing. Then I preserve evidence by exporting logs before they expire, and with security, who leads the investigation, I look at what was read or sent. I warn grace by phone, not by mail, and restore her account with a passkey enrolled over video."

**Read next**: [Compromised account: contain, then investigate](../../knowledge/workplace.md#compromised-account-contain-then-investigate), [The lifecycle of an incident](../../knowledge/incidents.md#the-lifecycle-of-an-incident), [Exercise 6: compromised account](exercices.md#exercise-6-responding-to-a-compromised-account)

### "An MDM profile pushed yesterday broke Wi-Fi on 200 laptops, what do you do?"

**In plain words.** 200 laptops have no Wi-Fi. The trap: to receive the MDM's fix, they need a network. I restore first, look for the cause second, and warn people through a channel that does not depend on Wi-Fi.

- I open an incident with an <span class="term" data-term="incident-commander">incident commander</span> and a single channel, and I warn employees through a means that does not depend on Wi-Fi (SMS, signs, phone tethering).
- I restore first: remove the profile from the group in the MDM; laptops without a network do not receive it, so I plan a cable or tethering for them to get the fix.
- Then the cause: why did the profile reach 200 devices without going through the rings?
- A blameless <span class="term" data-term="postmortem">postmortem</span>, with actions: rings mandatory for network profiles, automatic stop criterion.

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

**The answer to avoid**: "It's a SaaS, it never goes down." On the day it does, I have neither a channel to warn employees nor an account to act.

**My 30-second answer**:

> "No new login is possible: it is a single point of failure, which I treat as a critical component with its own alerts. Sessions already open often keep working until they expire, so the outage shows first with people arriving in the morning. I had prepared a communication channel outside the suite, a status page or SMS, emergency accounts and a runbook. And I measure on my side the share of successful logins, to compare with the provider's commitment in the contract."

**Read next**: [Identity provider and SSO](../../knowledge/workplace.md#identity-provider-and-sso), [Severity levels](../../knowledge/incidents.md#severity-levels), [Runbooks and playbooks](../../knowledge/incidents.md#runbooks-and-playbooks)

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

**The answer to avoid**: "Security decides, I apply." The interviewer hears someone who executes, not someone who makes rules workable without blocking work.

**My 30-second answer**:

> "HR holds the source of truth. I agree with them on a delay for entering joiners and leavers, and on an emergency procedure for an immediate departure. Security sets the rules and leads investigations; I make them workable and measurable, without blocking work. For sensitive moments, hostile departure, compromised account, monitoring request, I write down who decides what in a RACI matrix. And every month, I share the numbers with them: time to cut access, non-compliant devices, access tickets."

**Read next**: [RACI](../../knowledge/culture-entreprise.md#raci), [Influence without authority](../../knowledge/culture-entreprise.md#influence-without-authority-and-communities-of-practice), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-the-lifecycle-driven-by-the-hris)

### "Tell me about an automation you are proud of.", "Tell me about a mistake you made in production."

**In plain words.** A good automation story has a number before and a number after. A good mistake story shows how I saw it, limited it, and which safeguard I added so it does not happen again.

- For the automation: the situation in numbers before (for example, departures cut off in three days on average), what I built, the number after, and what I would do differently.
- For the mistake: I pick a real one, explain how I detected it, what I did to limit the impact, and the guardrail I added (rings, dry-run mode, safety cap).
- I talk about what the system allowed, not about who clicked: that is the spirit of the blameless postmortem.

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
| first-line support outsourced to a provider | share of tickets picked up within the deadline | 95% within 4 business hours [Take with caution: example value] | 90% within 4 business hours, with a penalty [Take with caution: example value, depending on the contract] |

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
