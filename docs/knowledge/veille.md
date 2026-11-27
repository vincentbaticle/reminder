# Veille technique par métier

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : développeur, QA, architecte, ingénieur plateforme ou DevX, ingénieur workplace, product manager, data analyst, AI engineer.
    - **Usages** : je prépare un entretien où l'on me demande « comment fais-tu ta veille ? » ; je cherche trois sources fiables pour mon métier sans m'abonner à trente ; mon équipe doit choisir un outil de test et je veux savoir s'il est assez mûr ; je veux un créneau et une méthode qui tiennent dans une semaine chargée.

Faire de la veille, c'est suivre ce qui change dans mon métier (outils, pratiques, idées) sans y passer mes journées. Cette page dit pourquoi, quand et comment la faire, puis liste les sources les plus citées pour huit métiers : architecte, DevX et plateforme, QA, développeur, workplace et IT interne, product manager, data analyst, AI engineer.

!!! noob "As noob"
    La veille, c'est comme regarder la météo avant une randonnée : quelques minutes régulières suffisent pour ne pas être surpris par l'orage, sans devenir météorologue. Je ne cherche pas à tout savoir, seulement à voir venir ce qui va toucher mon travail. La phrase à retenir : **une veille utile est courte, régulière et tournée vers mes prochaines décisions.**

!!! info "Liste établie en novembre 2026"
    Les sites, newsletters et podcasts naissent, changent de nom et s'arrêtent. Les années indiquent la création quand elle est connue ; « à vérifier » quand elle n'a pas été vérifiée à la source. Vérifier qu'une source est toujours active avant de s'y abonner.

## Vocabulaire

**<span class="term" data-term="tech-watch">Veille technique</span>** : le temps régulier consacré à suivre les évolutions de son domaine, et à trier ce qui mérite d'être essayé.

**<span class="term" data-term="newsletter">Newsletter</span>** : une lettre envoyée par e-mail à intervalle fixe (souvent chaque semaine), qui sélectionne et résume des articles. C'est le format le plus économe : quelqu'un a déjà trié.

**<span class="term" data-term="rss-feed">Flux RSS</span>** : un fichier publié par un site, qui liste ses derniers articles. Un lecteur de flux (Feedly, Inoreader, NetNewsWire, Miniflux) regroupe tous les sites suivis dans une seule liste, sans algorithme ni publicité.

**<span class="term" data-term="tech-radar">Radar technologique</span>** : un classement des technologies en quatre anneaux, popularisé par Thoughtworks (Technology Radar, publié deux fois par an depuis 2010) : **Adopt** (à utiliser), **Trial** (à essayer sur un vrai projet), **Assess** (à étudier), **Hold** (à éviter pour les nouveaux usages ; Thoughtworks l'appelle aujourd'hui Caution). Les radars publics et les outils pour en dessiner un sont dans [Panorama des outils : tech radar](outils.md#tech-radar-thoughtworks-byor-zalando-aoe-cncf), le radar d'entreprise dans [Architecture : tech radar d'entreprise](architecture.md#tech-radar-dentreprise).

**<span class="term" data-term="sli">SLI</span>** (Service Level Indicator, indicateur de niveau de service) : le chiffre que je mesure pour savoir si quelque chose marche, par exemple le nombre de sujets de veille essayés sur un vrai cas chaque mois.

**<span class="term" data-term="slo">SLO</span>** (Service Level Objective, objectif de niveau de service) : la cible interne que je me fixe sur ce chiffre, par exemple « au moins un essai par mois, onze mois sur douze ».

**<span class="term" data-term="sla">SLA</span>** (Service Level Agreement, accord de niveau de service) : la promesse contractuelle faite à un client, avec une pénalité si elle n'est pas tenue, en général plus lâche que le SLO. Une veille personnelle ou d'équipe n'a pas de client externe, donc pas de SLA.

## Pourquoi, quand et comment

**Pourquoi.** Trois raisons concrètes :

- j'évite de réinventer ce qui existe déjà : mon équipe s'apprête à écrire son propre outil de mocks alors qu'une bibliothèque, une pratique ou un retour d'expérience règle déjà le problème ;
- je vois venir les changements qui touchent mon travail, comme la fin de support de la version de Python de mon projet ou un outil qui en remplace un autre, avant qu'ils ne bloquent une mise à jour ;
- j'ai des arguments datés et sourcés quand je propose un changement à l'équipe, au lieu d'un « j'ai lu quelque part ».

**Quand.** Un créneau fixe et court vaut mieux qu'une lecture au fil de l'eau : par exemple 1 h par semaine, le vendredi après-midi, plus 15 minutes en début de journée pour survoler. Et une veille ciblée, plus intense, au moment d'un choix (choisir un outil de test, un broker, une base).

**Comment.** Une méthode simple :

1. **centraliser** : les newsletters dans un dossier dédié de la messagerie, les blogs dans un lecteur RSS ;
2. **survoler puis trier** chaque article dans un des anneaux du radar : la plupart finissent dans « rien à faire » ;
3. **garder une trace** : une ligne par sujet retenu, avec la date, la source et ce que j'en pense ;
4. **essayer** une chose par mois sur un vrai cas, même petit ;
5. **partager** : un message court à l'équipe, une démo, une ligne dans le radar d'équipe.

!!! noob "As noob"
    Trier ses lectures, c'est comme trier son courrier : la plupart des enveloppes partent au recyclage, quelques-unes demandent une action, une ou deux méritent d'être classées. Si je garde tout « au cas où », je ne retrouve plus rien. La phrase à retenir : **lire n'est que la moitié du travail, l'autre moitié consiste à décider quoi en faire.**

``` { .text .ex-illus title="Illustration" }
radar-perso.md (exemple)
| Date       | Sujet                  | Anneau | Source                         | Pourquoi                        |
|------------|------------------------|--------|--------------------------------|---------------------------------|
| 2026-10-03 | Testcontainers modules | Trial  | blog de l'outil                | remplacer nos bases partagées   |
| 2026-10-17 | outil X de mocks       | Assess | Software Testing Weekly        | à comparer à Microcks           |
| 2026-10-24 | framework Y            | Hold   | Technology Radar               | trop jeune, un seul mainteneur  |
```

Pièges :

- **la peur de rater quelque chose** : s'abonner à tout, ne rien lire. Mieux vaut trois sources lues que trente empilées ;
- **l'effet de mode** : un outil très partagé n'est pas forcément mûr. Regarder l'âge du projet, le nombre de mainteneurs, qui l'utilise en production ;
- **les sources d'éditeurs** : utiles pour les nouveautés, mais elles vendent leur produit. Croiser avec une source indépendante.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | une ou deux personnes font de la veille, chacune de son côté, et en parlent quand l'occasion se présente |
    | N2 | l'équipe a un créneau fixe, des sources partagées (dossier de newsletters, lecteur RSS) et un radar d'équipe où chaque sujet retenu a sa ligne datée |
    | N3 | la veille est ancrée dans les rituels : un point « veille » à chaque rétro ou démo, et tout choix d'outil commence par une ligne au radar sans que personne le demande |
    | N4 | l'équipe suit combien de sujets passent d'Assess à Trial puis à Adopt, et combien d'essais aboutissent, et ajuste ses sources et son créneau d'après ces chiffres |

    **Je mesure** : le nombre de lignes ajoutées au radar d'équipe par mois et la part de ces lignes qui mènent à un essai, lus dans l'historique du fichier radar ; le nombre de choix d'outils de l'année qui citent une source de veille, lu dans les décisions d'architecture.

## Commun à tous les métiers

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [Thoughtworks Technology Radar](https://www.thoughtworks.com/radar) (depuis 2010) | rapport, deux fois par an | un avis argumenté sur des centaines de technologies, avec l'anneau et le pourquoi |
| [InfoQ](https://www.infoq.com/) (depuis 2006) | articles, conférences filmées | conférences QCon en accès libre, sujets architecture, dev, culture |
| [Hacker News](https://news.ycombinator.com/) (depuis 2007) | agrégateur communautaire | ce dont la communauté parle aujourd'hui ; les commentaires sont souvent plus utiles que l'article |
| [The Pragmatic Engineer](https://newsletter.pragmaticengineer.com/) (Gergely Orosz, depuis 2021) | newsletter, podcast | comment travaillent les équipes d'ingénierie, salaires, organisation, outils |
| [martinfowler.com](https://martinfowler.com/) (date de création non indiquée) | articles de fond | des définitions de référence (refactoring, microservices, tests), mises à jour au fil des ans |
| [Stack Overflow Developer Survey](https://survey.stackoverflow.co/) (annuelle depuis 2011) | enquête | ce que les développeurs utilisent vraiment, langages et outils |
| [Les Cast Codeurs](https://lescastcodeurs.com/) (depuis 2009) | podcast en français | actualité de l'écosystème, une à deux fois par mois |

## Architecte

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [InfoQ, rubrique Architecture & Design](https://www.infoq.com/architecture-design/) (depuis 2006) | articles, conférences | retours d'expérience d'architecture à grande échelle |
| [High Scalability](https://highscalability.com/) (Todd Hoff, depuis 2007) | blog | comment des systèmes connus ont été construits, à lire avec un œil critique sur les dates |
| [ByteByteGo](https://blog.bytebytego.com/) (Alex Xu, depuis 2022, à vérifier) | newsletter, schémas | concepts de conception de systèmes expliqués en un schéma |
| [microservices.io](https://microservices.io/) (Chris Richardson, date de création à vérifier) | catalogue de patterns | sagas, outbox, découpage : chaque pattern avec ses forces et ses limites |
| [AWS Architecture Blog](https://aws.amazon.com/blogs/architecture/) et [Google Cloud Architecture Center](https://cloud.google.com/architecture) (dates de création non indiquées) | guides d'éditeurs | architectures de référence ; source d'éditeur, à croiser |
| [The Open Group](https://www.opengroup.org/) (TOGAF, ArchiMate ; dates des versions dans [Architecture](architecture.md#urbaniser-le-systeme-dinformation)) | normes | pour l'architecture d'entreprise et l'urbanisation |
| [c4model.com](https://c4model.com/) (Simon Brown, date de création à vérifier) | site de référence | documenter une architecture lisiblement |

## DevX et plateforme

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [DORA](https://dora.dev/) (rapport State of DevOps annuel depuis 2014, à vérifier) | recherche, rapport annuel | les indicateurs de livraison et les capacités qui les font progresser, chiffres à l'appui |
| [CNCF](https://www.cncf.io/) (fondée en 2015) et son [Landscape](https://landscape.cncf.io/) | fondation, carte des outils | l'état et la maturité des projets cloud native (sandbox, incubating, graduated) |
| [platformengineering.org](https://platformengineering.org/) (depuis 2022, à vérifier) | communauté, articles, conférences | platform engineering, portails, golden paths |
| [The New Stack](https://thenewstack.io/) (depuis 2014) | média | actualité cloud native, DevOps, outils de développement |
| [Engineering Enablement](https://newsletter.getdx.com/) (Abi Noda, depuis 2021, à vérifier) | newsletter | résumés d'études sur la productivité et l'expérience développeur ; l'auteur dirige un éditeur du domaine, à croiser |
| [Team Topologies](https://teamtopologies.com/) (livre de 2019) | site, articles | organisation des équipes plateforme et de leurs interactions |
| [LeadDev](https://leaddev.com/) (date de création à vérifier) | articles, conférences | management technique, conduite du changement, plateformes internes |

## QA

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [Ministry of Testing](https://www.ministryoftesting.com/) (née Software Testing Club en 2007, à vérifier) | communauté, articles, conférences | la plus grande communauté de testeurs ; test exploratoire, automatisation, carrière |
| [Software Testing Weekly](https://softwaretestingweekly.com/) (Dawid Dylowicz, date de création à vérifier) | newsletter | une sélection hebdomadaire d'articles et d'outils de test |
| [Google Testing Blog](https://testing.googleblog.com/) (depuis 2007) | blog | tests à grande échelle, tests instables, « Testing on the Toilet » |
| [Test Automation University](https://testautomationu.applitools.com/) (Applitools, depuis 2019) | cours gratuits | Playwright, Cypress, tests d'API ; plateforme d'un éditeur, cours indépendants de son produit pour la plupart |
| [DevelopSense](https://developsense.com/) (Michael Bolton) et [Satisfice](https://www.satisfice.com/) (James Bach) (dates de création non indiquées) | blogs | le test comme activité de recherche et d'esprit critique, pas seulement d'exécution |
| [Hamel Husain, blog](https://hamel.dev/) (articles sur les evals depuis 2024) | blog | évaluer un produit à base de LLM : jeux de cas, juges, analyse des erreurs ([Déterminisme et IA](determinisme-ia.md)) |
| [Notes de version de Playwright](https://playwright.dev/docs/release-notes) | documentation | une nouvelle version par mois environ : nouvelles API, changements à anticiper |
| [ISTQB](https://www.istqb.org/) et [CFTL](https://www.cftl.fr/) (comité français) | normes, syllabus | vocabulaire commun et évolutions des certifications |

## Développeur

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [Notes de version](https://docs.python.org/3/whatsnew/index.html) du langage et des frameworks utilisés | documentation | la source la plus fiable : ce qui arrive, ce qui devient obsolète |
| [JavaScript Weekly](https://javascriptweekly.com/) et [Python Weekly](https://www.pythonweekly.com/) (dates de création à vérifier) | newsletters | une sélection hebdomadaire par écosystème |
| [State of JS](https://stateofjs.com/) (annuelle depuis 2016) | enquête | adoption et satisfaction des outils front-end |
| [OWASP](https://owasp.org/) (fondée en 2001) | fondation, Top 10 | les failles les plus courantes et comment les éviter |
| [Lobsters](https://lobste.rs/) (depuis 2012, à vérifier) | agrégateur communautaire | plus technique et plus calme que Hacker News |
| [Devoxx France](https://www.devoxx.fr/) (depuis 2012) | conférence, vidéos en ligne | les conférences de l'année, en français pour la plupart |
| [GitHub Changelog](https://github.blog/changelog/) (date de création non indiquée) | journal des nouveautés | évolutions des outils de développement et de CI les plus utilisés |
| [Gaffer On Games](https://gafferongames.com/) (Glenn Fiedler, articles depuis 2004) | blog | réseau des jeux, boucle à pas fixe, déterminisme et flottants : la référence citée partout ([Jeu vidéo et IA](determinisme-ia.md#jeu-video-et-ia)) |
| [Embedded.fm](https://embedded.fm/) (podcast, date de création à vérifier) et [The Embedded Muse](https://www.ganssle.com/) (Jack Ganssle, newsletter, date de création à vérifier) | podcast, newsletter | systèmes embarqués et temps réel, du matériel au logiciel ([Systèmes embarqués et temps réel](temps-reel.md)) |

## Workplace et IT interne

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [Apple Platform Deployment](https://support.apple.com/guide/deployment/welcome/web) (consultée en novembre 2026) | documentation | ce qui change dans l'inscription et la gestion des Mac, iPhone et iPad à chaque version de macOS et iOS |
| [Notes de sécurité Apple](https://support.apple.com/en-us/100100) (consultée en novembre 2026) | liste des correctifs | savoir quelles failles chaque mise à jour corrige, pour décider de l'urgence du déploiement sur le parc |
| [MacAdmins Foundation](https://macadmins.org/) (date de création à vérifier) | communauté, Slack, conférences | la communauté des administrateurs Apple : retours d'expérience sur les MDM, scripts, problèmes du jour de sortie |
| [Google Workspace Updates](https://workspaceupdates.googleblog.com/) (blog officiel, mis à jour en continu) | blog | les nouveautés de Google Workspace avec leur canal de publication et leur date d'arrivée : de quoi préparer l'article ou désactiver une fonction avant que les questions arrivent |
| [CISA, catalogue Known Exploited Vulnerabilities](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) (depuis 2021) | catalogue | les failles réellement exploitées : ce qui doit être corrigé sur les postes en priorité |
| [CERT-FR](https://www.cert.ssi.gouv.fr/) (ANSSI, date de création à vérifier) | alertes et avis, en français | les alertes de sécurité à traiter, avec les versions concernées |
| [SANS Internet Storm Center](https://isc.sans.edu/) (depuis 2001, à vérifier) | journal quotidien, podcast | un résumé court des menaces du jour, utile pour le support et la sécurité des postes |
| [Krebs on Security](https://krebsonsecurity.com/) (Brian Krebs, depuis 2009) | blog d'enquête | comment les attaques se passent vraiment (hameçonnage, vol de comptes), de quoi nourrir la sensibilisation des collègues |

## Product manager

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [SVPG](https://www.svpg.com/articles/) (Marty Cagan, date de création à vérifier) | articles de fond | équipes produit autonomes, discovery, rôle du product manager ; le vocabulaire de [Product management](product-management.md) vient en partie d'ici |
| [Product Talk](https://www.producttalk.org/) (Teresa Torres, date de création à vérifier) | blog, cours | discovery continue : parler aux utilisateurs chaque semaine, arbre des opportunités |
| [Lenny's Newsletter](https://www.lennysnewsletter.com/) (Lenny Rachitsky, depuis 2019, à vérifier) | newsletter, podcast | croissance, rétention, carrière de PM, avec des chiffres d'entreprises réelles ; payante en partie |
| [Mind the Product](https://www.mindtheproduct.com/) (date de création à vérifier) | communauté, articles, conférences | la communauté produit la plus large, conférences filmées en accès libre |
| [Nielsen Norman Group](https://www.nngroup.com/articles/) (fondé en 1998) | articles de recherche | ergonomie et recherche utilisateur, études chiffrées et méthodes de test avec des utilisateurs |
| [The Beautiful Mess](https://cutlefish.substack.com/) (John Cutler, date de création à vérifier) | newsletter | organisation produit, priorisation, ce qui coince entre produit et ingénierie |
| [The Scrum Guide](https://scrumguides.org/scrum-guide.html) (révision de novembre 2020) | guide officiel | le texte de référence quand une discussion sur les rituels ou les rôles dérape ; détail dans [Agilité](agilite.md) |

## Data analyst

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [Modern SQL](https://modern-sql.com/) (Markus Winand, date de création à vérifier) | site, articles | ce que le standard SQL permet vraiment, base par base : fonctions de fenêtre, `IS DISTINCT FROM`, `FILTER` ; complète [SQL](sql.md) |
| [Wes McKinney, « Python for Data Analysis »](https://wesmckinney.com/book/) (3e édition, 2022) | livre en accès libre | le livre de l'auteur de pandas : lecture de fichiers, types, jointures, regroupements |
| [Notes de version de pandas](https://pandas.pydata.org/docs/whatsnew/index.html) (mises à jour à chaque version) | documentation | les changements qui cassent un script de contrôle (types de texte, copie des données) avant la mise à jour |
| [Data Elixir](https://dataelixir.com/) (date de création à vérifier) | newsletter hebdomadaire | une sélection d'articles d'analyse, de visualisation et d'outils, déjà triée |
| [ESMA, actualités](https://www.esma.europa.eu/press-news/esma-news) (mises à jour en continu) | site officiel | pour le reporting réglementaire : nouvelles normes techniques, consultations, dates d'entrée en vigueur ; détail dans [Reporting réglementaire](reporting-reglementaire.md) |
| [ESMA, questions-réponses](https://www.esma.europa.eu/questions-and-answers) (mises à jour régulièrement) | site officiel | les réponses officielles aux cas ambigus de déclaration, à citer quand une règle se discute |
| [Comité de Bâle, publications](https://www.bis.org/bcbs/) (BCBS 239 publié en janvier 2013) | textes de référence | les principes de qualité des données de risque attendus des banques |

## AI engineer

| Source | Format | Pourquoi la suivre |
|---|---|---|
| [Simon Willison's Weblog](https://simonwillison.net/) (depuis 2002) | blog, notes quotidiennes | essais concrets des nouveaux modèles et outils, et la référence sur l'injection de prompt (« The lethal trifecta », juin 2025) ; complète [Sécurité du contexte](ia-agents.md#securite-du-contexte) |
| [Anthropic Engineering](https://www.anthropic.com/engineering) (date de création non indiquée) | articles techniques | evals d'agents, context engineering, conception d'outils pour agents ; source d'éditeur, à croiser |
| [Chip Huyen, « AI Engineering »](https://huyenchip.com/books/) (O'Reilly, 2025) | livre | construire des applications sur des modèles existants : évaluation, RAG, agents, coût et latence |
| [Hamel Husain](https://hamel.dev/) (date de création à vérifier) | blog, cours | évaluer un produit à base de LLM : analyse d'erreurs, jeux d'évaluation, juges ; complète [Tester un système à base d'agents](ia-capacites.md#tester-un-systeme-a-base-dagents) |
| [Eugene Yan](https://eugeneyan.com/) (date de création à vérifier) | blog | patterns de systèmes à base de LLM, évaluation, recherche et recommandation, avec des retours d'expérience |
| [Latent Space](https://www.latent.space/) (swyx et Alessio Fanelli, depuis 2023, à vérifier) | newsletter, podcast | l'actualité du métier d'AI engineer, entretiens avec les équipes qui construisent les outils |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) (édition 2025) | référentiel | les risques de sécurité propres aux LLM, à relire à chaque nouvelle édition |
| [Model Context Protocol](https://modelcontextprotocol.io/) (spécification publiée en novembre 2024, versions datées) | spécification | ce que MCP permet vraiment, version par version ; détail dans [MCP](ia-capacites.md#mcp-model-context-protocol) |

## Mesurer le succès

Je sais que ma veille marche quand elle change des décisions, pas quand je lis beaucoup. Avant de changer ma méthode, je note une base : par exemple, sur les trois derniers mois, combien de sujets j'ai essayés et combien de choix d'équipe citaient une source. Je reprends la même mesure trois mois plus tard. La métrique garde-fou est le temps passé : si la veille dépasse le créneau prévu (1 h par semaine dans mon exemple), elle grignote le travail au lieu de l'aider.

| Solution ou situation | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| créneau fixe et court, comme 1 h le vendredi | temps de veille par semaine, noté dans mon agenda | entre 45 min et 1 h 30, quatre semaines sur cinq | sans objet : pas de contrat externe |
| trier chaque article dans un anneau du radar | part des sources suivies réellement lues dans le mois | au moins trois sources sur quatre lues ; sinon je me désabonne, c'est le signe que j'en suis trop | sans objet : pas de contrat externe |
| garder une trace (radar perso ou d'équipe) | nombre de lignes ajoutées au radar par mois | au moins deux lignes par mois | sans objet : pas de contrat externe |
| essayer une chose par mois sur un vrai cas | nombre d'essais menés par trimestre | trois essais par trimestre, un par mois | sans objet : pas de contrat externe |
| partager avec l'équipe | nombre de messages, démos ou lignes de radar partagés par mois | au moins un partage par mois | sans objet : pas de contrat externe |
| veille ciblée au moment d'un choix d'outil | part des choix d'outils de l'année qui citent au moins deux sources, dont une indépendante | 100 % des choix d'outils, puisqu'un seul choix non sourcé suffit à reprendre l'outil à la mode | sans objet : pas de contrat externe |

[À prendre avec précaution : ordres de grandeur d'exemple, à fixer avec le métier]

!!! noob "As noob"
    Le SLO, c'est l'objectif que je me fixe moi-même, comme « courir trois fois par semaine » ; le SLA, c'est une promesse signée à quelqu'un d'autre, avec une amende si je ne la tiens pas, comme un coach qui rembourse ses clients. Je me fixe toujours un objectif plus exigeant que ce que je promets, pour avoir de la marge. La phrase à retenir : **le SLO est ma cible interne, le SLA est l'engagement plus lâche que je signe avec un client.**

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Tout suivre** : je m'abonne à trente sources par peur de rater quelque chose. | Je n'en lis aucune et tout s'empile. | Je garde trois sources que je lis vraiment. |
| **Lire au fil de l'eau** : je lis dès qu'un article passe. | La veille grignote mes journées sans rien produire. | Je garde un créneau fixe et court, comme 1 h le vendredi ([Quand](#pourquoi-quand-et-comment)). |
| **Suivre la mode** : j'adopte un outil parce que tout le monde le partage cette semaine. | Mon équipe se retrouve avec un projet trop jeune, au seul mainteneur. | Je regarde l'âge du projet, le nombre de mainteneurs et qui l'utilise en production, puis je le classe dans le [radar](#vocabulaire). |
| **Croire l'éditeur sur parole** : je prends un blog d'éditeur pour un avis neutre. | Je m'appuie sur un texte écrit pour vendre son produit. | Je croise avec une source indépendante avant de proposer quoi que ce soit. |
| **Lire sans garder de trace** : je ne note rien. | Trois mois plus tard, je ne retrouve ni la source ni pourquoi l'outil m'avait plu. | J'écris une ligne par sujet retenu, avec la date, la source et mon avis. |
| **Ne jamais essayer** : je lis tout mais je ne teste rien. | Je n'ai que des impressions à proposer à l'équipe. | J'essaie une chose par mois sur un vrai cas, même petit. |
| **Suivre une source morte** : je m'abonne à une newsletter citée partout qui a cessé de paraître ou changé de nom. | Je ne reçois rien, ou plus sous le nom que je suivais. | Je vérifie qu'une source est toujours active avant de m'y abonner. |

## Ce qu'on demande en entretien

Les questions typiques :

- « Comment fais-tu ta veille technique ? », « Combien de temps y consacres-tu ? » Pour répondre : je décris ma méthode (centraliser, trier, garder une trace, essayer, partager) et mon créneau ([Pourquoi, quand et comment](#pourquoi-quand-et-comment)).
- « Quelles sources suis-tu ? Cites-en trois » Pour répondre : je cite des sources de mon métier que je lis vraiment, avec ce que chacune m'apporte ([Commun à tous les métiers](#commun-a-tous-les-metiers), [QA](#qa), [Développeur](#developpeur)).
- « Comment décides-tu qu'un outil est assez mûr pour l'adopter ? » Pour répondre : je regarde l'âge du projet, ses mainteneurs, qui l'utilise en production, et l'anneau du Technology Radar ([Pièges à éviter](#pieges-a-eviter)).
- « Raconte une fois où ta veille a changé une décision dans ton équipe » Pour répondre : je raconte une histoire vécue, avec ce que j'ai essayé, ce que j'ai partagé et ce que l'équipe a décidé ([Pourquoi, quand et comment](#pourquoi-quand-et-comment)).
- « Comment sais-tu que ta veille sert à quelque chose ? » Pour répondre : je donne un indicateur (essais menés, choix d'outils sourcés), une base avant, la même mesure trois mois après, et le temps passé comme garde-fou ([Mesurer le succès](#mesurer-le-succes)).
- « Comment suis-tu les failles qui touchent les postes de travail ? » Pour répondre : je cite une source de failles réellement exploitées et une source d'alertes, et je dis comment elles décident de l'urgence d'un déploiement ([Workplace et IT interne](#workplace-et-it-interne)).
- « Quels auteurs produit lis-tu, et qu'as-tu changé grâce à eux ? » Pour répondre : je cite deux sources et une pratique que j'ai essayée, comme un entretien utilisateur par semaine ([Product manager](#product-manager)).
- « Comment suis-tu les évolutions réglementaires qui touchent tes contrôles ? » Pour répondre : je cite les actualités et les questions-réponses de l'ESMA, et je dis comment une nouvelle norme devient une analyse d'impact sur les champs contrôlés ([Data analyst](#data-analyst)).
- « Les modèles changent chaque mois : comment restes-tu à jour sans tout essayer ? » Pour répondre : je cite deux sources qui testent en pratique, je garde mon jeu d'évaluation et je n'essaie un nouveau modèle que sur lui, pas sur une impression ([AI engineer](#ai-engineer)).
- « Comment restes-tu à jour sur les outils de test ? » Pour répondre : je lis les notes de version de l'outil, une newsletter de test, et je suis une communauté comme Ministry of Testing ([QA](#qa)).

Ce qui fait une bonne réponse : montrer une habitude régulière plutôt qu'une liste de noms, avec une méthode, deux ou trois sources vraiment lues, et un exemple de chose essayée puis partagée.

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [Staff Engineer](../entretiens/staff-engineer/questions.md), [DevX Engineer](../entretiens/devx-engineer/questions.md), [QA Engineer](../entretiens/qa-engineer/questions.md), [Software Engineer](../entretiens/software-engineer/questions.md), [Software Architect](../entretiens/software-architect/questions.md), [Workplace Engineer](../entretiens/workplace-engineer/questions.md), [Product Manager](../entretiens/product-manager/questions.md), [Data Analyst](../entretiens/data-analyst/questions.md), [AI Engineer](../entretiens/ai-engineer/questions.md).

## Quoi suivre selon le besoin

| Besoin | Source |
|---|---|
| je n'ai que 10 minutes par semaine et je veux une seule source qui a déjà trié pour moi | une newsletter de mon métier |
| un collègue propose un framework découvert la semaine dernière et je veux savoir s'il est assez mûr pour un vrai projet | Thoughtworks Technology Radar, CNCF Landscape |
| mon équipe doit choisir un outil, comme un outil de test ou un broker, et je veux comparer sur du concret | notes de version, enquêtes annuelles, retours d'expérience InfoQ |
| j'entends parler de sagas ou d'outbox en réunion et je veux vraiment comprendre l'idée, pas juste le mot | martinfowler.com, microservices.io |
| je dois convaincre ma direction de changer la façon de livrer, et il me faut des chiffres plutôt qu'une impression | rapports DORA |
| je sais déjà écrire des tests Playwright et je veux progresser sur la façon de penser le test, pas sur l'outil | Ministry of Testing, DevelopSense, Satisfice |
| je préfère suivre l'actualité en français, en podcast ou en vidéo | Les Cast Codeurs, Devoxx France |
| je gère les postes de l'entreprise et une mise à jour de macOS corrige une faille : je dois décider si je la pousse aujourd'hui ou la semaine prochaine | notes de sécurité Apple, catalogue CISA KEV, CERT-FR |
| je suis product manager et je veux progresser sur la discovery, comme apprendre à interviewer des utilisateurs sans orienter leurs réponses | Product Talk, SVPG, Nielsen Norman Group |
| je suis data analyst dans une équipe de contrôle et je veux savoir à temps qu'une nouvelle norme change les champs à déclarer | actualités et questions-réponses de l'ESMA |
| je veux écrire des requêtes et des scripts de contrôle plus sûrs, sans pièges de `NULL` ni de types | Modern SQL, « Python for Data Analysis », notes de version de pandas |
| un nouveau modèle sort chaque mois et je veux savoir lequel mérite un essai sur mon assistant, sans croire chaque annonce | Simon Willison's Weblog, Latent Space, puis mon propre jeu d'évaluation |
| je construis une fonctionnalité à base de LLM et je ne sais pas comment prouver qu'elle marche | Hamel Husain, Eugene Yan, « AI Engineering » de Chip Huyen |
