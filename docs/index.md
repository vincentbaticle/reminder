---
hide:
  - navigation
  - toc
---

# Reminder { .hero-title }

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

<div class="hero" markdown>

<p class="hero__tagline">Mes pense-bêtes de développeur : une définition simple, un exemple concret, et quand utiliser quoi.</p>

<div class="hero__chips" markdown>
<span class="hero__chip" markdown>:material-lightbulb-on-outline: Un exemple par notion</span>
<span class="hero__chip" markdown>:material-gesture-tap: Définitions au survol</span>
<span class="hero__chip" markdown>:material-translate: Français et anglais</span>
<span class="hero__chip" markdown>:material-magnify: Recherche dans les deux langues</span>
</div>

[:material-dice-multiple-outline: Une page au hasard](#){ .md-button .hero__random }

</div>

??? tip "Comment lire les pages"
    Chaque page suit le même fil : **Vocabulaire**, puis une notion par titre, avec sa définition, un exemple et un tableau « je veux... j'utilise... ». Repères visuels :

    | Repère | Ce que c'est |
    |---|---|
    | <span class="pill pill-scope pill-scope-code">Code</span> <span class="pill pill-scope pill-scope-system">Système</span>... | l'échelle à laquelle la notion s'applique ([carte des échelles](knowledge/architecture.md#carte-des-echelles)) |
    | mot souligné en pointillé | une définition au survol, avec un exemple |
    | encadré jaune **As noob** | la notion expliquée simplement, avec une image du quotidien |
    | schéma | le mécanisme dessiné, à lire avant le texte quand on découvre le sujet |
    | <span class="pill pill-ex pill-ex-bad">À éviter</span> <span class="pill pill-ex pill-ex-good">Recommandé</span> en tête d'un bloc de code | une démonstration écrite pour l'exemple : l'erreur classique, puis la bonne pratique ; à lire comme un avis, pas comme une doc |
    | <span class="pill pill-ex pill-ex-ref">Référence</span> en tête d'un bloc de code | la syntaxe, la commande, la sortie ou le format réels d'un outil ou d'une norme, comme dans sa documentation ; seules les valeurs (noms, nombres) sont inventées |
    | <span class="pill pill-ex pill-ex-illus">Illustration</span> en tête d'un bloc de code | un scénario inventé pour rendre une idée concrète (chronologie, calcul, arborescence, schéma de code) : ni une syntaxe officielle, ni un avis |
    | <span class="pill pill-ex pill-ex-compare">Comparaison</span> en tête d'un bloc de code | deux versions côte à côte dans le même bloc, chacune nommée dans le bloc |
    | :material-book-open-variant: **Doc de référence** | la documentation officielle ou la source d'origine de la notion, datée |
    | ligne en italique sous un outil | les outils concurrents, complémentaires ou qui le remplacent ([vue d'ensemble](knowledge/outils.md#complementaires-ou-concurrents)) |
    | sommaire à droite | les sections de la page ; le nom du site en haut ramène toujours à l'accueil |

## Knowledge

### Code

<div class="grid cards group-code" markdown>

-   :material-git:{ .lg .middle } **Git**

    ---

    Les commandes par situation : merge ou rebase, conflit, réparer une erreur, retrouver un commit perdu.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/git.md)

-   :material-shape-outline:{ .lg .middle } **Design patterns**

    ---

    Factory, Builder, Singleton, Adapter, Decorator, Facade, Repository, injection de dépendances : le même exemple en PHP, Python et Java, au choix.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/design-patterns.md)

-   :material-swap-horizontal:{ .lg .middle } **Design patterns de comportement**

    ---

    Strategy, Observer, Command, Template Method, Chain of Responsibility et State : le même exemple en PHP, Python et Java, au choix.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/design-patterns-comportement.md)

-   :material-scale-balance:{ .lg .middle } **Principes de conception**

    ---

    SOLID lettre par lettre, les défauts STUPID, KISS, DRY, YAGNI, loi de Déméter, composition plutôt qu'héritage, cohésion et couplage, CUPID : en PHP, Python et Java, et ce qu'on en demande en entretien.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/principes-conception.md)

-   :material-sitemap-outline:{ .lg .middle } **Architecture et systèmes distribués**

    ---

    Carte des échelles (code, application, système, infrastructure, entreprise), styles d'architecture, architecture hexagonale (quand, pourquoi, comment), urbanisation du SI et TOGAF, DDD, CAP et PACELC, réplication et quorum, sagas, CQRS, résilience (retry, circuit breaker), haute disponibilité, RTO et RPO, estimation de capacité, C4 et fitness functions, tech radar d'entreprise.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/architecture.md)

-   :material-cellphone-link:{ .lg .middle } **Front-end et applications web**

    ---

    React, application web sur mobile et PWA (iPhone, service worker), micro front-ends et Module Federation, design system et Storybook, stratégies de rendu (CSR, SSR, SSG, ISR), bundlers.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/front-end.md)

-   :material-database-search-outline:{ .lg .middle } **SQL**

    ---

    SELECT, jointures, regroupements, transactions, EXPLAIN et index, pièges des NULL et des dates, faire grandir une base (vertical ou horizontal, partitions, sharding), migrer un schéma sans interruption, injection, SQL pour la QA.

    *:material-calendar-check: Mis à jour le 23/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/sql.md)

-   :material-chip:{ .lg .middle } **Systèmes embarqués et temps réel**

    ---

    Temps réel dur et souple, WCET, code analysable (MISRA C), rate monotonic et temps de réponse, inversion de priorité, exécutif cyclique et ARINC 653, Linux PREEMPT_RT, SIL, HIL et MC/DC.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/temps-reel.md)

</div>

### API et sécurité

<div class="grid cards group-api" markdown>

-   :material-api:{ .lg .middle } **API REST et asynchrone**

    ---

    Méthodes et codes HTTP, pagination, versions, OpenAPI, API first, API management, GraphQL, messages et événements, files, DLQ, outbox, AsyncAPI.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/api-rest-async.md)

-   :material-shield-lock-outline:{ .lg .middle } **Sécurité**

    ---

    OAuth, OIDC, JWT, flux et PKCE, OAuth 2.1, DPoP, métadonnées, DCR, Auth0, OWASP API Top 10, modélisation des menaces (STRIDE), zero trust et mTLS, RGPD dans l'architecture, secrets.

    *:material-calendar-check: Mis à jour le 19/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/securite.md)

-   :material-incognito:{ .lg .middle } **Cybersécurité et hacking éthique**

    ---

    Cadre légal et divulgation, kill chain et MITRE ATT&CK, pentest, red team, purple team et bug bounty, nmap et Burp, s'entraîner légalement, CVSS, EPSS et KEV, chaîne d'approvisionnement, et les outils d'IA qui simulent des attaques (Daybreak, XBOW, Claude Mythos).

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/cybersecurite.md)

</div>

### Exploitation

<div class="grid cards group-ops" markdown>

-   :material-kubernetes:{ .lg .middle } **Conteneurs, Kubernetes et déploiement**

    ---

    Pods, Deployment, readiness / liveness / startup probes, puis Dockerfile, Helm, Argo CD et Cloud Run : le chemin d'une image jusqu'à la production.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/kubernetes.md)

-   :material-arrow-expand-all:{ .lg .middle } **Kubernetes à l'échelle**

    ---

    Autoscaling des pods et des nœuds (HPA, KEDA, Knative, Karpenter) et opérateurs (Strimzi) : faire suivre la charge sans payer des machines vides.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/kubernetes-echelle.md)

-   :material-chart-timeline-variant:{ .lg .middle } **Observabilité**

    ---

    Logs, métriques, traces, OpenTelemetry, collecteur, sampling, SLO, SLA, ITA et alertes, et le cas du bruit des probes.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/observabilite.md)

-   :material-rocket-launch-outline:{ .lg .middle } **Livraison et pratiques d'ingénierie**

    ---

    Conception technique, ADR, trunk-based, tests automatisés, livraison et déploiement continus, déploiement progressif, tests en production, DORA, SPACE, DevEx, amélioration continue.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/livraison.md)

-   :material-fire-alert:{ .lg .middle } **Incidents et incidentologie**

    ---

    Cycle de vie d'un incident, sévérités, rôles, communication, runbooks, postmortem sans recherche de coupable, suivi des actions, MTTR et ses limites, astreinte, game days.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/incidents.md)

-   :material-laptop-account:{ .lg .middle } **Workplace engineering et IT d'entreprise**

    ---

    Identité et SSO, SCIM, MFA résistante au phishing, arrivées et départs pilotés par le SIRH, MDM et enrôlement zero-touch, sécurité des postes, Google Workspace en profondeur (UO, DMARC, Vault, durcissement), workplace as code, workflows no-code, SaaS et shadow IT, ITSM, réseau du bureau (DNS, Wi-Fi, TLS, segmentation), parc matériel, fournisseurs et contrats, continuité d'activité, conformité.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/workplace.md)

</div>

### Qualité et outils

<div class="grid cards group-quality" markdown>

-   :material-check-decagram-outline:{ .lg .middle } **Qualité et tests**

    ---

    pyramide, trophée, nid d'abeille, quadrants, ISO/IEC 25010, niveaux de test, tests synthétiques, Testcontainers, contrats, Gherkin, couverture, quality gates, CI, tests canary et blue-green, A/B test, mutation testing, écoles de Londres et de Detroit, tests instables, revue.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/qualite.md)

-   :material-clipboard-check-outline:{ .lg .middle } **Concevoir les tests**

    ---

    Stratégie par les risques et critères de sortie, scénarios, partitions et valeurs limites, tables de décision, transitions d'état, tests par paires et par propriétés, test exploratoire, données de test, TDD et code legacy, rapport de bug, accessibilité.

    *:material-calendar-check: Mis à jour le 23/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/conception-tests.md)

-   :material-dice-multiple-outline:{ .lg .middle } **Déterminisme**

    ---

    Sources de variation, graine et générateur, horloge injectée, ordre et concurrence, cassettes, suite de tests déterministe, et la carte des domaines : jeu vidéo, temps réel, réplication, workflows durables, données, finance, builds, front-end, agents.

    *:material-calendar-check: Mis à jour le 27/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/determinisme.md)

-   :material-tools:{ .lg .middle } **Panorama des outils techniques**

    ---

    RabbitMQ, Kafka, Pub/Sub, Redis, PostgreSQL, BigQuery, Kubernetes, Argo CD, CI, observabilité, Playwright, k6, Checkly : mini benchmarks et pourquoi l'un ou l'autre, et les tech radars (Thoughtworks, CNCF, Zalando, BYOR).

    *:material-calendar-check: Mis à jour le 11/12/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/outils.md)

-   :material-package-variant-closed:{ .lg .middle } **Gestionnaires de paquets**

    ---

    Système, versions d'outils et langage, manifeste et lockfile, SemVer et plages, résolution des conflits, npm, pnpm, yarn, Bun, uv, Poetry, Composer, Maven, workspaces, registres privés, sécuriser l'installation, mises à jour.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/gestionnaires-paquets.md)

-   :material-chart-box-outline:{ .lg .middle } **Données et décision**

    ---

    Décisions pilotées par les données, time to insight, temps réel, A/B testing, visualisation, gouvernance des données, contrôle de la qualité (dimensions, réconciliation, cause racine, pandas), data science, IA prédictive et générative, FinOps.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/donnees-decision.md)

-   :material-bank-outline:{ .lg .middle } **Reporting réglementaire**

    ---

    EMIR, MiFIR, SFTR, MMSR, chaîne d'un rapport transactionnel, LEI et UTI, rejets et corrections, évaluer l'impact d'une anomalie, dispositif de contrôle.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/reporting-reglementaire.md)

-   :material-account-cog-outline:{ .lg .middle } **Developer Experience et plateforme**

    ---

    Boucle interne et externe, projet prêt en une commande, CI rapide, platform engineering, golden paths, portail, documentation (Diátaxis), onboarding, migrations à grande échelle, mesurer sans surveiller.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/devx.md)

</div>

### IA

<div class="grid cards group-ai" markdown>

-   :material-robot-outline:{ .lg .middle } **Agents, skills et contexte**

    ---

    Construire un contexte pertinent (context engineering), LLM, agent, sub-agent et skill, CLAUDE.md, mémoire, recherche dans le code, outils du moment, Elephant-Goldfish et Ponytail, avec des exemples concrets.

    *:material-calendar-check: Mis à jour le 11/12/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/ia-agents.md)

-   :material-toolbox-outline:{ .lg .middle } **Agents : outils, MCP, skills et hooks**

    ---

    Donner des capacités à un agent de code et les encadrer : outils, permissions, MCP, skills, sub-agents, hooks, plugins, mods, mode non interactif, workflows multi-agents.

    *:material-calendar-check: Mis à jour le 26/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/ia-capacites.md)

-   :material-scale-balance:{ .lg .middle } **IA en entreprise**

    ---

    Mesurer l'usage des assistants IA sans surveiller les personnes, pseudonymisation, EU AI Act, et les débats sur l'intelligence et la conscience des modèles.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/ia-entreprise.md)

-   :material-scale-balance:{ .lg .middle } **Déterminisme et IA**

    ---

    Pourquoi un modèle ne répond jamais pareil, l'IA à la conception et le déterminisme à l'exécution, écrire et enregistrer des tests, documentation et assistants, jeu vidéo (pas fixe, lockstep, rollback, replays, dialogues de personnages, intentions du joueur, quêtes générées, ennemis à réseau de neurones, agents de test), médical (algorithme verrouillé, PCCP), finance, juridique, support, extraction, revue de code.

    *:material-calendar-check: Mis à jour le 27/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/determinisme-ia.md)

</div>

### Culture

<div class="grid cards group-culture" markdown>

-   :material-book-open-page-variant-outline:{ .lg .middle } **Textes fondateurs**

    ---

    Livres blancs, articles de recherche, RFC, normes, manifestes et ouvrages de référence : ce que chacun dit, pourquoi il compte encore, comment le citer en entretien, de Conway et Brooks à Dynamo, Raft, Accelerate et « Attention Is All You Need ».

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/textes-fondateurs.md)

-   :material-gavel:{ .lg .middle } **Lois et principes éponymes**

    ---

    Conway, Brooks, Parkinson, Hofstadter, Goodhart, Hyrum, Postel, Gall, Amdahl, Little, Chesterton et les autres : l'énoncé, l'origine, un exemple, et le mauvais usage à éviter.

    *:material-calendar-check: Mis à jour le 17/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/lois-et-principes.md)

-   :material-domain:{ .lg .middle } **Culture d'entreprise et organisation**

    ---

    Westrum, sécurité psychologique, Team Topologies, OKR, Cynefin, Lean, théorie des contraintes, Wardley, CAPEX et OPEX, coût du retard, parler à la direction, carrière d'expert.

    *:material-calendar-check: Mis à jour le 19/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/culture-entreprise.md)

-   :material-bullseye-arrow:{ .lg .middle } **Product management**

    ---

    Rôle du PM et trio produit, résultats plutôt que livrables, discovery continue, The Mom Test, RICE, Kano, feuilles de route Now/Next/Later, métriques produit (AARRR, HEART, cohortes), product-market fit, stories et lancement, taille de marché.

    *:material-calendar-check: Mis à jour le 19/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/product-management.md)

-   :material-sync:{ .lg .middle } **Agilité, Scrum et Kanban**

    ---

    Manifeste agile, comparaison des méthodes (Scrum, Kanban, XP, Lean, Crystal, DSDM, SAFe, Disciplined Agile) et comment les combiner avec DevOps, Scrum selon le guide 2020 (responsabilités, événements, artefacts et engagements), Kanban en profondeur (tableau, limites de WIP, mesures du flux, classes de service), Scrumban, Extreme Programming, story points et prévision de Monte Carlo, rétrospectives utiles, agilité à l'échelle, qualité dans le sprint, dérives.

    *:material-calendar-check: Mis à jour le 19/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/agilite.md)

</div>

## Entretiens

Pour chaque métier, les questions posées avec une piste de réponse et des liens vers les pages Knowledge, puis des exercices en direct corrigés.

<div class="grid cards group-interview" markdown>

-   :material-account-star-outline:{ .lg .middle } **Staff Engineer**

    ---

    Décisions d'architecture, influence sans autorité, qualité à l'échelle de plusieurs équipes, incidents, mesure de l'ingénierie, coaching.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/staff-engineer/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/staff-engineer/exercices.md)

-   :material-tools:{ .lg .middle } **DevX Engineer**

    ---

    Plateforme comme produit, mesure de la productivité, boucles interne et externe, golden paths, portail, migrations, assistants de code IA.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/devx-engineer/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/devx-engineer/exercices.md)

-   :material-bug-check-outline:{ .lg .middle } **QA Engineer**

    ---

    Stratégie par les risques, conception de tests, exploratoire, automatisation, API, contrat et performance, CI, accessibilité, go/no-go.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/qa-engineer/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/qa-engineer/exercices.md)

-   :material-code-braces:{ .lg .middle } **Software Engineer**

    ---

    Code lisible, tests, refactoring, revue et Git, API et bases, concurrence et cache, sécurité et production, conception de système.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/software-engineer/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/software-engineer/exercices.md)

-   :material-floor-plan:{ .lg .middle } **Software Architect**

    ---

    Attributs de qualité, styles et découpage, systèmes distribués, intégration, fiabilité, sécurité, coûts, modernisation, ADR et C4.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/software-architect/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/software-architect/exercices.md)

-   :material-laptop-account:{ .lg .middle } **Workplace Engineer**

    ---

    Identité et SSO, SCIM, arrivées et départs, MDM et zero-touch, sécurité des postes, workplace as code, Google Workspace et durcissement du tenant, SaaS et Slack, ITSM et support N3, compte compromis, réseau (DNS, Wi-Fi, TLS), parc matériel, fournisseurs et continuité ; 15 exercices avec niveau, indices et grille de notation.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/workplace-engineer/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/workplace-engineer/exercices.md)

-   :material-bullseye-arrow:{ .lg .middle } **Product Manager**

    ---

    Product sense, discovery, priorisation et feuille de route, métriques et A/B tests, exécution avec l'ingénierie, stratégie et estimation, parties prenantes.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/product-manager/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/product-manager/exercices.md)

-   :material-table-search:{ .lg .middle } **Data Analyst**

    ---

    SQL de réconciliation, dimensions de la qualité, conception de contrôles, investigation d'anomalies et cause racine, reporting réglementaire, pandas, expression de besoin et recette, parties prenantes.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/data-analyst/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/data-analyst/exercices.md)

-   :material-robot-outline:{ .lg .middle } **AI Engineer**

    ---

    LLM, contexte et prompts, RAG et son évaluation, agents, MCP, hooks et permissions, evals et pass^k, injection de prompt, passerelle LLM, coût, AI Act.

    *:material-calendar-check: Mis à jour le 02/12/2026*

    [:octicons-arrow-right-24: Questions](entretiens/ai-engineer/questions.md) · [:octicons-arrow-right-24: Exercices](entretiens/ai-engineer/exercices.md)

</div>

## Divers

<div class="grid cards group-misc" markdown>

-   :material-play-circle-outline:{ .lg .middle } **Mes exécutions**

    ---

    Lancer le code des exercices d'entretien : dans le navigateur avec Pyodide, sans rien installer, ou en local après un clone, avec Docker pour ceux qui ont besoin d'un vrai service.

    *:material-calendar-check: Mis à jour le 27/11/2026*

    [:octicons-arrow-right-24: Ouvrir](my-executions/index.md)

-   :material-translate:{ .lg .middle } **Expressions courantes (multilingue)**

    ---

    Les expressions françaises les plus courantes, leur sens et leur vrai équivalent anglais, avec un exemple. Page bilingue.

    *:material-calendar-check: Mis à jour le 27/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/expressions.md)

-   :material-radar:{ .lg .middle } **Veille technique par métier**

    ---

    Pourquoi, quand et comment faire sa veille, et les sources à suivre pour l'architecte, la DevX et la plateforme, la QA, le développeur, le workplace et le product manager.

    *:material-calendar-check: Mis à jour le 27/11/2026*

    [:octicons-arrow-right-24: Ouvrir](knowledge/veille.md)

</div>
