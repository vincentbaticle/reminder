# Entretien Product Manager : les questions

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : product manager, product owner qui vise un poste de PM, product designer ou tech lead qui évolue vers le produit, QA ou analyste qui prépare un entretien produit.
    - **Usages** : je prépare un entretien de PM dans une semaine et je veux la liste des questions avec un plan de réponse ; la veille, je relis un seul thème, comme les métriques ; je cherche quelle page Knowledge explique une notion que je veux citer, comme le score RICE ; je prépare une histoire vécue par thème, comme une fonction que j'ai retirée parce qu'elle ne servait pas.

Cette page liste, thème par thème, les questions qu'on pose à un product manager, telles que le recruteur les formule. Pour chaque question, je lis le plan de réponse (quelques lignes, à la première personne), puis j'ouvre la section Knowledge liée, qui donne l'explication complète, les exemples et les pièges. Le plan ne se récite pas : il sert à structurer **une histoire vécue**, avec mes propres chiffres (taux d'activation, rétention, part des paris qui ont marché). Quand je n'ai pas vécu un cas, je le présente comme un scénario et j'explique mon raisonnement.

Un entretien de PM mêle des questions de comportement (« racontez-moi une fois où... »), où le recruteur attend « j'ai fait » et pas « je ferais », et des études de cas (« concevez un produit pour... », « cette métrique a chuté, que faites-vous ? »), où il juge la démarche plus que la réponse. Les applications citées (`bike-app`, location de vélos ; `recipe-app`, application de recettes), les personnes (ada la PM, grace la designer, alan le tech lead) et tous les chiffres sont des exemples inventés. Les exercices en direct, avec tableaux, requêtes et calculs corrigés, sont dans [Entretien Product Manager : les exercices](exercices.md).

## Le rôle de product manager

### « Qu'est-ce qu'un product manager, et en quoi diffère-t-il d'un product owner ou d'un chef de projet ? »

**En clair.** Sur `bike-app`, alan le chef de projet dit « la réservation sort le 15 avril ». ada, la PM, dit « je veux que plus de nouveaux inscrits fassent un deuxième trajet ». Le chef de projet répond d'une livraison à date, la PM répond de ce qui change chez les utilisateurs.

- Le <span class="term" data-term="product-manager">product manager</span> répond du résultat : le bon problème, pour les bons utilisateurs, avec un effet mesurable.
- Le <span class="term" data-term="product-owner">product owner</span> est un rôle de Scrum (Scrum Guide, novembre 2020) : il maximise la valeur du produit et ordonne le backlog ; dans beaucoup d'entreprises, c'est la même personne.
- Le chef de projet répond d'un périmètre livré dans un délai et un budget ; le designer, de l'expérience.
- Je cite Martin Eriksson (2011) : le PM au croisement du business, de la technique et de l'expérience utilisateur.
- Exemple : sur `bike-app`, je ne réponds pas de « la réservation livrée le 15 avril », mais de « plus de nouveaux inscrits font un deuxième trajet ».

**La phrase à éviter** : « Le PM écrit les specs et suit le planning. » Le recruteur entend un chef de projet ou un secrétaire du backlog, pas quelqu'un qui répond du résultat.

**Ma réponse en 30 secondes** :

> « Sur une application de location de vélos, je ne réponds pas de « la réservation livrée le 15 avril », mais de « plus de nouveaux inscrits font un deuxième trajet ». C'est la différence : le product manager répond du résultat, c'est-à-dire le bon problème, pour les bons utilisateurs, avec un effet mesurable. Le chef de projet répond d'un périmètre livré dans un délai et un budget. Le product owner est un rôle défini par Scrum : il ordonne le backlog pour maximiser la valeur, et dans beaucoup d'entreprises c'est la même personne que le PM. Je me place au croisement du business, de la technique et de l'expérience utilisateur. »

**À relire** : [Product manager, product owner, chef de projet, product designer](../../knowledge/product-management.md#product-manager-product-owner-chef-de-projet-product-designer), [Ce dont le PM répond](../../knowledge/product-management.md#ce-dont-le-pm-repond), [Produit ou projet](../../knowledge/culture-entreprise.md#produit-ou-projet)

### « Comment travailles-tu avec le design et l'ingénierie ? »

**En clair.** ada (PM), grace (designer) et alan (tech lead) assistent ensemble à un entretien utilisateur chaque semaine. Chacun surveille un risque différent : ada « est-ce que ça sert ? », grace « est-ce qu'on saura s'en servir ? », alan « est-ce qu'on sait le construire ? ». Ce groupe de trois s'appelle le trio produit, et ada donne le problème, pas l'écran.

- Je travaille en <span class="term" data-term="product-trio">trio produit</span> (Teresa Torres, « Continuous Discovery Habits », 2021) : la PM, le designer et le tech lead mènent la discovery ensemble.
- Chacun voit un risque : moi la valeur et la viabilité, le designer l'utilisabilité, le tech lead la faisabilité.
- Je donne le problème et le résultat visé, pas la solution ni l'écran : l'équipe choisit comment.
- Le trio décide des opportunités et des solutions à tester ; il ne valide pas la couleur d'un bouton.
- Exemple : un entretien utilisateur par semaine où les trois sont présents, et un arbre d'opportunités partagé.

**La phrase à éviter** : « Je fais les maquettes et l'équipe les développe. » Ça montre que je décide seule de la solution, et l'équipe perd l'envie de proposer mieux.

**Ma réponse en 30 secondes** :

> « Je travaille en trio : moi, le designer et le tech lead, et nous faisons la découverte des besoins ensemble. Par exemple, nous assistons tous les trois à un entretien utilisateur par semaine et nous tenons un arbre d'opportunités partagé, c'est-à-dire la carte des problèmes utilisateurs qu'on pourrait résoudre. Chacun voit un risque : moi la valeur et la viabilité pour l'entreprise, le designer l'utilisabilité, le tech lead la faisabilité. Je donne le problème et le résultat visé, et l'équipe choisit comment le résoudre. Le trio décide quoi tester, il ne passe pas son temps à valider la couleur d'un bouton. »

**À relire** : [Le trio produit](../../knowledge/product-management.md#le-trio-produit), [Discovery et delivery](../../knowledge/culture-entreprise.md#discovery-et-delivery), [RACI](../../knowledge/culture-entreprise.md#raci)

### « Qu'est-ce qui distingue un bon PM d'un PM moyen ? », « De quoi es-tu responsable ? »

**En clair.** ada a livré dix fonctions ce trimestre sur `recipe-app`, mais personne ne cuisine plus qu'avant. grace en a livré deux, et la part des nouveaux qui cuisinent deux recettes a monté. Un bon PM se juge au changement chez les utilisateurs, pas au nombre de livraisons.

- Je me juge au résultat obtenu auprès des utilisateurs, pas au nombre de fonctions livrées ni de réunions animées (Ben Horowitz, « Good Product Manager/Bad Product Manager », texte de 1996 à vérifier).
- Je distingue le livrable, le <span class="term" data-term="product-outcome">résultat</span> et l'impact (Joshua Seiden, « Outcomes Over Output », 2019).
- Je réponds de la clarté : chacun sait ce qu'on fait, pourquoi, et ce qu'on ne fait pas.
- J'écris les décisions, ce qu'on a écarté et ce qui nous ferait changer d'avis.
- Je négocie la marge de manœuvre en même temps que l'objectif : un résultat sans levier est une responsabilité vide.

**La phrase à éviter** : « Un bon PM livre beaucoup et tient ses dates. » Le recruteur entend un PM qui mesure la production de l'équipe, pas son effet.

**Ma réponse en 30 secondes** :

> « Je me juge au résultat obtenu auprès des utilisateurs, pas au nombre de fonctions livrées. Par exemple, dix fonctions livrées sur une application de recettes ne valent rien si personne ne cuisine plus qu'avant. Je distingue donc trois choses : le livrable (ce qu'on sort), le résultat (le comportement qui change) et l'impact (ce que l'entreprise y gagne). Je réponds aussi de la clarté : chacun sait ce qu'on fait, pourquoi, et ce qu'on ne fait pas, et j'écris les décisions avec ce qu'on a écarté. Enfin, je négocie la marge de manœuvre avec l'objectif, parce qu'un résultat sans levier est une responsabilité vide. »

**À relire** : [Ce dont le PM répond](../../knowledge/product-management.md#ce-dont-le-pm-repond), [Résultats plutôt que livrables](../../knowledge/product-management.md#resultats-plutot-que-livrables), [Le PM selon la taille de l'entreprise](../../knowledge/product-management.md#le-pm-selon-la-taille-de-lentreprise)

## Sens produit

### « Conçois une application pour aider les étudiants à cuisiner », « Conçois un produit pour X »

**En clair.** « Les étudiants », c'est trop large. ada choisit grace, 19 ans, qui vient de quitter ses parents, cuisine seule avec 40 euros par semaine [chiffre d'exemple] et ne sait pas quoi faire des restes du frigo le soir. On ne conçoit bien que pour une personne précise et une situation précise.

- Je clarifie d'abord : quel but (croissance, revenu, impact social), quelle contrainte, quel horizon ?
- Je choisis un segment précis plutôt que « les étudiants » : par exemple ceux qui viennent de quitter le foyer familial et cuisinent seuls avec un petit budget.
- Je liste leurs besoins sous forme de situations, à la manière des <span class="term" data-term="jobs-to-be-done">jobs to be done</span> : « le soir, je ne sais pas quoi faire avec ce qui reste dans le frigo ».
- Je priorise un besoin (fréquence, douleur, ce qui existe déjà), je propose trois solutions, j'en choisis une et je dis pourquoi.
- Je finis par la mesure : une métrique principale, une métrique d'entrée et un garde-fou, puis une limite de mon choix.
- Le cadre CIRCLES de Lewis Lin (« Decode and Conquer », 2013) suit cet ordre ; je l'utilise comme fil, sans le réciter.

**La phrase à éviter** : « Je ferais une appli avec des recettes, une liste de courses et un chat. » Je saute à la solution sans segment ni besoin, et le recruteur ne voit aucune raison derrière mes choix.

**Ma réponse en 30 secondes** :

> « Je commence par une question : le but, c'est la croissance, le revenu ou un impact social ? Ensuite je choisis un segment précis, par exemple les étudiants qui viennent de quitter leurs parents et cuisinent seuls avec un petit budget. Leur situation douloureuse : le soir, ils ne savent pas quoi faire avec ce qui reste dans le frigo. Je propose trois solutions, de la plus légère à la plus lourde, et je choisis par exemple « trois recettes à partir de trois ingrédients saisis », parce que c'est le plus rapide à tester. Je mesure avec les recettes cuisinées par semaine, une métrique d'entrée et un garde-fou, et je dis la limite de mon choix : je laisse de côté les étudiants qui vivent en colocation. »

**À relire** : [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done), [Discovery continue et arbre d'opportunités](../../knowledge/product-management.md#discovery-continue-et-arbre-dopportunites), [L'énoncé du problème](../../knowledge/product-management.md#lenonce-du-probleme), [Exercice 1 : concevoir un produit](exercices.md#exercice-1-concevoir-une-application-pour-aider-les-etudiants-a-cuisiner)

### « Quel est ton produit préféré, et comment l'améliorerais-tu ? »

**En clair.** ada choisit l'application de son vélo électrique, qu'elle utilise chaque matin, plutôt qu'un réseau social connu. Elle sait pour qui elle est faite et ce qui coince : l'autonomie restante est fausse par temps froid. Une bonne réponse part d'un vrai usage et d'une douleur vue de près.

- Je choisis un produit que j'utilise vraiment et dont je connais les utilisateurs, pas le plus célèbre.
- Je dis pour qui il est fait et quel besoin il sert, puis ce qu'il fait mieux que ses concurrents.
- J'identifie un segment mal servi et une douleur précise, observée chez moi ou chez d'autres.
- Je propose une amélioration, je dis comment je la testerais à bas coût et comment je mesurerais son succès.
- J'évite « ajouter un mode sombre » : une amélioration se justifie par un besoin, pas par une liste de fonctions.

**La phrase à éviter** : « J'ajouterais un mode sombre. » C'est une fonction de liste, sans besoin ni utilisateur derrière, et le recruteur conclut que je ne pars pas des problèmes.

**Ma réponse en 30 secondes** :

> « Je choisis un produit que j'utilise vraiment, par exemple l'application qui accompagne mon vélo électrique. Elle sert les gens qui roulent tous les jours, et elle fait mieux que ses concurrentes sur le suivi des trajets. Mais j'ai vu une douleur précise, chez moi et chez d'autres cyclistes : l'autonomie affichée est fausse quand il fait froid, et on tombe en panne. Je proposerais une estimation qui tient compte de la température, que je testerais d'abord à bas coût auprès de quelques volontaires. Je mesurerais le succès par la baisse des trajets interrompus faute de batterie. »

**À relire** : [Les quatre risques](../../knowledge/product-management.md#les-quatre-risques), [Modèle de Kano](../../knowledge/product-management.md#modele-de-kano), [HEART](../../knowledge/product-management.md#heart)

## Discovery et recherche utilisateur

### « Comment sais-tu qu'une idée vaut la peine d'être construite ? »

**En clair.** alan veut deux mois pour coder la réservation de vélos sur `bike-app`. ada propose d'abord deux semaines où elle réserve elle-même, à la main, pour 30 cyclistes [chiffres d'exemple] : c'est un test « concierge », un service fait à la main avant de l'automatiser. On teste l'hypothèse la plus risquée avec le test le moins cher.

- Je liste les quatre risques de Marty Cagan (« Inspired », 2017) : valeur, utilisabilité, faisabilité, viabilité.
- Je fais une <span class="term" data-term="assumption-mapping">cartographie des hypothèses</span> et je teste d'abord celles qui sont importantes et sans preuve.
- Je choisis le test le moins cher qui répond : une <span class="term" data-term="fake-door-test">fausse porte</span>, un <span class="term" data-term="concierge-test">concierge</span>, un prototype cliquable.
- J'écris le critère de succès avant le test, avec une date de décision.
- Exemple : un test concierge de deux semaines avec 30 cyclistes au lieu de deux mois de développement de la réservation [chiffres d'exemple].

**La phrase à éviter** : « Si les utilisateurs le demandent, ça vaut la peine. » Une demande n'est pas une preuve d'usage, et l'équipe peut passer deux mois à construire quelque chose que personne n'utilise.

**Ma réponse en 30 secondes** :

> « Par exemple, avant de coder une réservation de vélos pendant deux mois, j'ai proposé un test de deux semaines où je réservais à la main pour 30 cyclistes, chiffres d'exemple. Je pars des quatre risques : est-ce que ça a de la valeur, est-ce qu'on saura s'en servir, est-ce qu'on sait le construire, est-ce que c'est viable pour l'entreprise. Je liste mes hypothèses et je teste d'abord celles qui sont importantes et sans preuve. Je choisis le test le moins cher : une fausse porte (un bouton qui mesure l'intérêt avant que la fonction existe), un concierge ou un prototype cliquable. J'écris le critère de succès avant le test, avec une date de décision. »

**À relire** : [Les quatre risques](../../knowledge/product-management.md#les-quatre-risques), [Cartographier les hypothèses](../../knowledge/product-management.md#cartographier-les-hypotheses), [Prototypes et tests](../../knowledge/product-management.md#prototypes-et-tests-fausse-porte-concierge-magicien-doz)

### « Comment mènes-tu un entretien utilisateur ? »

**En clair.** Si ada demande à grace « utiliserais-tu une appli de recettes anti-gaspi ? », grace dira oui pour être gentille. Si ada demande « raconte-moi la dernière fois que tu as jeté de la nourriture », elle obtient un fait. On parle de la vie de la personne, pas de son idée : c'est le principe du Mom Test.

- Je suis le <span class="term" data-term="mom-test">Mom Test</span> (Rob Fitzpatrick, 2013) : je parle de leur vie, pas de mon idée.
- Je demande des faits passés (« racontez-moi la dernière fois que... »), jamais des promesses (« utiliseriez-vous... ? »).
- Je cherche un engagement réel (laisser son numéro, payer d'avance) plutôt qu'un compliment.
- J'interroge aussi ceux qui sont partis, pas seulement les fidèles.
- Je note les citations exactes pendant l'entretien, et je fais un entretien par semaine plutôt qu'une grande étude par an.

**La phrase à éviter** : « Je montre ma maquette et je demande s'ils l'utiliseraient. » Les gens répondent par politesse, et je construis sur des promesses qui ne se réalisent pas.

**Ma réponse en 30 secondes** :

> « Je parle de leur vie, pas de mon idée. Par exemple, au lieu de demander « utiliseriez-vous une appli anti-gaspi ? », je demande « racontez-moi la dernière fois que vous avez jeté de la nourriture ». Je cherche des faits passés, et un engagement réel, comme laisser son numéro ou payer d'avance, plutôt qu'un compliment. J'interroge aussi ceux qui sont partis, pas seulement les fidèles. Je note les citations exactes, et je préfère un entretien par semaine à une grande étude par an. »

**À relire** : [Interviewer sans biais : The Mom Test](../../knowledge/product-management.md#interviewer-sans-biais-the-mom-test), [Discovery continue et arbre d'opportunités](../../knowledge/product-management.md#discovery-continue-et-arbre-dopportunites)

### « Qu'est-ce qu'un MVP ? Donne un exemple. »

**En clair.** Sur `bike-app`, le MVP n'est pas une petite appli : ada laisse 30 cyclistes réserver par SMS, et décide d'avance que si 18 réservent deux fois par semaine pendant deux semaines, on continue [chiffres d'exemple]. Un MVP (produit minimum viable) est une expérience qui répond à une question, pas une version 1 au rabais.

- Le <span class="term" data-term="mvp">MVP</span> d'Eric Ries (« The Lean Startup », 2011) est une expérience : le maximum d'apprentissage validé pour le moins d'effort.
- Ce n'est pas une version 1 au rabais : une seule hypothèse, un critère de décision, une durée courte.
- À la fin, je persévère ou je pivote, d'après le critère écrit avant.
- « Minimum » porte sur le périmètre, pas sur la qualité de ce qui est montré.
- Exemple : réservation par SMS pour 30 cyclistes ; critère : 18 sur 30 réservent deux fois par semaine pendant deux semaines [chiffres d'exemple].

**La phrase à éviter** : « Le MVP, c'est la version 1 avec moins de fonctions. » On livre un produit bâclé sans rien apprendre, parce qu'aucune question ni critère n'a été posé.

**Ma réponse en 30 secondes** :

> « Pour moi, un MVP est une expérience : le maximum d'apprentissage pour le moins d'effort. Par exemple, pour tester la réservation de vélos, j'ai laissé 30 cyclistes réserver par simple SMS, avec un critère écrit avant : 18 sur 30 réservent deux fois par semaine pendant deux semaines, chiffres d'exemple. Une seule hypothèse, un critère, une durée courte. À la fin, je continue ou je change de direction selon ce critère. « Minimum » porte sur le périmètre, pas sur la qualité de ce que je montre. »

**À relire** : [MVP et build-measure-learn](../../knowledge/product-management.md#mvp-et-build-measure-learn), [Prototypes et tests](../../knowledge/product-management.md#prototypes-et-tests-fausse-porte-concierge-magicien-doz)

### « Un dirigeant arrive avec une solution toute faite, que fais-tu ? »

**En clair.** Le directeur de `bike-app` dit « il nous faut une réservation ». ada demande pourquoi, et découvre le vrai problème : 30 % des cyclistes du matin trouvent leur station vide [chiffre d'exemple]. Avant de dire oui ou non, on remonte au problème, et la solution du dirigeant devient une option parmi d'autres.

- Je ne dis ni oui ni non : je remonte au problème (« quel client, quelle situation, qu'est-ce que ça lui coûte aujourd'hui ? »).
- J'écris un <span class="term" data-term="problem-statement">énoncé du problème</span> sans la solution, et je le fais valider par le dirigeant.
- Je propose deux ou trois solutions, dont la sienne, et un test rapide pour départager.
- Si sa solution gagne, tant mieux : je l'ai rendue mesurable.
- Exemple : « il nous faut une réservation » devient « 30 % des cyclistes du matin trouvent leur station vide ».

**La phrase à éviter** : « Je dis oui, c'est lui le chef. » ou « Je refuse, ce n'est pas à lui de décider. » Dans le premier cas l'équipe construit peut-être la mauvaise chose, dans le second je perds la confiance du dirigeant.

**Ma réponse en 30 secondes** :

> « Je ne dis ni oui ni non, je remonte au problème : quel client, quelle situation, qu'est-ce que ça lui coûte aujourd'hui ? Par exemple, « il nous faut une réservation » est devenu « 30 % des cyclistes du matin trouvent leur station vide », chiffre d'exemple. J'écris ce problème sans la solution et je le fais valider par le dirigeant. Ensuite je propose deux ou trois solutions, dont la sienne, et un test rapide pour départager. Si sa solution gagne, tant mieux : je l'ai rendue mesurable. »

**À relire** : [L'énoncé du problème](../../knowledge/product-management.md#lenonce-du-probleme), [Influence sans autorité](../../knowledge/culture-entreprise.md#influence-sans-autorite-et-communautes-de-pratique)

## Priorisation et feuille de route

### « Comment priorises-tu ? », « Tu as cinq demandes et une seule équipe, que fais-tu ? »

**En clair.** ada a cinq demandes et une seule équipe : mode sombre, export comptable, notifications, correctif de paiement, nouveau parcours d'inscription. Elle garde celle qui fait bouger l'objectif du trimestre, et utilise un score écrit (RICE : portée, impact, confiance, divisés par l'effort) pour montrer ses hypothèses. Le score ouvre la discussion, l'objectif tranche.

- Je reviens d'abord à l'objectif du trimestre : quelle demande le fait bouger ?
- J'utilise une méthode écrite, comme le <span class="term" data-term="rice-score">score RICE</span> (Sean McBride, Intercom, 2016), pour rendre les hypothèses visibles.
- Je dis sa limite : RICE favorise les petites choses larges, comme un mode sombre, et ignore le coût du retard.
- Je traite à part ce qui a une date imposée (contrat, loi), avec le <span class="term" data-term="cost-of-delay">coût du retard</span> (Reinertsen, 2009).
- J'écris la décision et sa raison, refus compris, et je la publie.

**La phrase à éviter** : « Je prends ce que le client qui crie le plus fort demande. » La feuille de route suit le bruit, et l'objectif du trimestre n'avance pas.

**Ma réponse en 30 secondes** :

> « Je reviens d'abord à l'objectif du trimestre : quelle demande le fait bouger ? Par exemple, si l'objectif est le deuxième trajet des nouveaux inscrits, le parcours d'inscription passe avant le mode sombre. J'utilise une méthode écrite comme RICE, qui note la portée, l'impact et la confiance, divisés par l'effort, pour rendre mes hypothèses visibles. Je connais sa limite : il favorise les petites choses larges et ignore le coût du retard, donc je traite à part ce qui a une date imposée, un contrat ou une loi. J'écris la décision et sa raison, refus compris, et je la publie. »

**À relire** : [RICE](../../knowledge/product-management.md#rice), [WSJF et coût du retard](../../knowledge/product-management.md#wsjf-et-cout-du-retard), [Quelle méthode, et quand elle échoue](../../knowledge/product-management.md#quelle-methode-et-quand-elle-echoue), [Exercice 3 : prioriser un backlog](exercices.md#exercice-3-prioriser-un-backlog-de-huit-elements-avec-rice)

### « Comment dis-tu non à un dirigeant ou à un gros client ? »

**En clair.** Un gros client de `bike-app` veut un tableau de bord sur mesure. ada reformule son vrai besoin (suivre les trajets de ses salariés), montre ce qui glisserait si l'équipe le faisait, et propose un export fait à la main chaque mois. Dire non, c'est proposer une autre voie moins chère, pas fermer la porte.

- Je reformule le besoin derrière la demande, pour montrer que je l'ai compris.
- Je montre le <span class="term" data-term="opportunity-cost">coût d'opportunité</span> : ce qui glisse si on prend la demande.
- Je propose une alternative moins chère (un export fait à la main pour ce client) et une condition de réexamen.
- Je note chaque demande refusée et je reviens vers son auteur si le contexte change.
- Je m'appuie sur l'objectif écrit et sur des données, pas sur mon intuition seule.

**La phrase à éviter** : « Je dis oui pour garder le client. » L'équipe abandonne l'objectif pour un seul client, et la prochaine demande arrive avec le même levier.

**Ma réponse en 30 secondes** :

> « Je commence par reformuler le besoin derrière la demande, pour montrer que je l'ai compris. Par exemple, un gros client voulait un tableau de bord sur mesure, alors que son besoin était de suivre les trajets de ses salariés. Je montre le coût d'opportunité, c'est-à-dire ce qui glisse si on accepte, en m'appuyant sur l'objectif écrit et sur des données. Je propose une alternative moins chère, un export fait à la main chaque mois, et une condition de réexamen. Je note chaque refus et je reviens vers son auteur si le contexte change. »

**À relire** : [Dire non](../../knowledge/product-management.md#dire-non), [Communiquer un compromis](../../knowledge/product-management.md#communiquer-un-compromis)

### « À quoi ressemble ta feuille de route ? », « Le commercial veut une date, que réponds-tu ? »

**En clair.** La feuille de route de `bike-app` a trois colonnes : « maintenant » (précis), « ensuite » (moins précis), « plus tard » (des idées). Quand le commercial veut une date, ada dit « 1er septembre, confiance 80 %, si le paiement est validé d'ici juin » [exemple]. On n'affiche pas plus de précision qu'on n'en a.

- Une feuille de route <span class="term" data-term="now-next-later">Now, Next, Later</span> (Janna Bastow) : la précision affichée suit la précision réelle.
- Chaque élément dit quel résultat il sert : c'est une feuille de route par résultats, pas une liste de fonctions.
- Je donne des dates là où elles existent vraiment (rentrée universitaire, contrat, loi), avec une confiance : « 1er septembre, confiance 80 %, si... ».
- Pour une vraie date, je fixe la date et je fais varier le périmètre, avec MoSCoW.
- J'annonce un risque dès qu'une hypothèse tombe, pas la veille.

**La phrase à éviter** : « Je donne la date qu'il demande, on s'arrangera. » La promesse devient ferme dans la tête du client, et je la rate.

**Ma réponse en 30 secondes** :

> « J'utilise une feuille de route en trois colonnes, maintenant, ensuite, plus tard : la précision affichée suit la précision réelle. Chaque élément dit quel résultat il sert, ce n'est pas une liste de fonctions. Quand un commercial veut une date, je la donne là où elle existe vraiment, avec une confiance, par exemple « 1er septembre, confiance 80 %, si telle hypothèse tient ». Pour une date ferme, je fixe la date et je fais varier le périmètre en classant ce qui est indispensable et ce qui peut attendre. Et j'annonce un risque dès qu'une hypothèse tombe, pas la veille. »

**À relire** : [Now, Next, Later](../../knowledge/product-management.md#now-next-later), [Feuille de route par résultats ou par dates](../../knowledge/product-management.md#feuille-de-route-par-resultats-ou-par-dates), [Tenir un engagement de date](../../knowledge/product-management.md#tenir-un-engagement-de-date), [Exercice 8 : une date exigée](exercices.md#exercice-8-arbitrer-la-feuille-de-route-face-a-une-date-exigee)

## Métriques et analytique

### « Quelle North Star choisirais-tu pour notre produit ? »

**En clair.** Pour `recipe-app`, ada choisit « recettes cuisinées par semaine », pas « recettes consultées » : lire une recette n'aide personne à dîner. Une North Star (étoile du nord) est le chiffre unique qui capte la valeur reçue par l'utilisateur et annonce le revenu futur.

- Je pars de la valeur reçue par l'utilisateur : une <span class="term" data-term="north-star-metric">North Star</span> capte cette valeur et annonce le revenu futur.
- Pour `bike-app` : trajets terminés par semaine ; pour `recipe-app` : recettes cuisinées par semaine, pas les recettes consultées.
- Je la décompose en <span class="term" data-term="input-metric">métriques d'entrée</span> sur lesquelles une équipe agit (cyclistes actifs, trajets par cycliste, vélos disponibles).
- J'ajoute une contre-mesure contre la loi de Goodhart : une North Star de volume grossit avec des trajets gratuits offerts en masse.
- Je refuse les <span class="term" data-term="vanity-metric">métriques de vanité</span> (téléchargements cumulés), qui montent toujours.

**La phrase à éviter** : « Le nombre de téléchargements. » Ce chiffre cumulé monte toujours, même quand le produit perd ses utilisateurs : c'est une métrique de vanité.

**Ma réponse en 30 secondes** :

> « Je pars de la valeur que l'utilisateur reçoit. Par exemple, pour une application de location de vélos, je prendrais les trajets terminés par semaine, et pour une application de recettes, les recettes cuisinées, pas consultées. Je la décompose en métriques d'entrée sur lesquelles une équipe peut agir : cyclistes actifs, trajets par cycliste, vélos disponibles. J'ajoute une contre-mesure, parce qu'un chiffre de volume grossit si on offre des trajets gratuits en masse. Et je refuse les téléchargements cumulés, qui montent toujours. »

**À relire** : [North Star et arbre de métriques](../../knowledge/product-management.md#north-star-et-arbre-de-metriques), [North Star metric](../../knowledge/culture-entreprise.md#north-star-metric), [Éviter le piège de Goodhart](../../knowledge/culture-entreprise.md#eviter-le-piege-de-goodhart)

### « Comment définirais-tu le succès de cette fonction ? »

**En clair.** ada lance des listes de courses sur `recipe-app`. Avant le lancement, elle écrit : « on passe de 22 % à 26 % des nouveaux qui cuisinent deux recettes en 14 jours, lu le 1er du mois suivant, sans hausse des désinscriptions » [chiffres d'exemple]. Un succès se définit avant, avec une base, une cible, une date et un garde-fou.

- Je dis d'abord quel comportement doit changer, et pour qui : c'est la métrique principale.
- J'utilise HEART (Google, CHI 2010) et sa démarche objectifs, signaux, métriques, en ne gardant que deux catégories utiles.
- J'ajoute une ou deux <span class="term" data-term="guardrail-metric">métriques garde-fous</span>, avec leur seuil écrit avant.
- Je fixe la base, la cible, la date de lecture et la décision que je prendrai selon le résultat.
- Je prévois le <span class="term" data-term="tracking-plan">plan de marquage</span> dans la définition de terminé : sans événements, pas de mesure.

**La phrase à éviter** : « Si les utilisateurs l'utilisent, c'est un succès. » Sans base ni cible, n'importe quel chiffre peut être présenté comme une victoire.

**Ma réponse en 30 secondes** :

> « Je dis d'abord quel comportement doit changer, et pour qui : c'est ma métrique principale. Par exemple, pour une liste de courses, la part des nouveaux inscrits qui cuisinent deux recettes en 14 jours, de 22 % à 26 %, chiffres d'exemple. J'ajoute un ou deux garde-fous, des chiffres qui ne doivent pas se dégrader, avec leur seuil écrit avant. Je fixe la date de lecture et la décision que je prendrai selon le résultat. Et je mets le marquage des événements dans la définition de terminé : sans événements, pas de mesure. »

**À relire** : [HEART](../../knowledge/product-management.md#heart), [Métriques garde-fous](../../knowledge/product-management.md#metriques-garde-fous), [Définition de terminé](../../knowledge/product-management.md#definition-de-termine), [Exercice 4 : métriques de succès](exercices.md#exercice-4-definir-les-metriques-de-succes-dune-fonction)

### « Les utilisateurs actifs ont chuté de 15 % hier, que fais-tu ? »

**En clair.** Lundi, le tableau de bord de `bike-app` montre 15 % d'actifs en moins par rapport à dimanche. ada vérifie d'abord que le chiffre est vrai (le marquage a-t-il changé ?), puis compare au lundi précédent, puis découpe par plateforme. Elle trouve que seuls les utilisateurs Android de la dernière version ont chuté.

- Je vérifie que la baisse est réelle : changement de marquage, tableau de bord en retard, bug de collecte.
- Je compare au même jour de la semaine précédente, pas à la veille.
- Je sépare causes externes (vacances, météo, panne d'un magasin d'applications) et internes (version, prix, campagne arrêtée).
- Je segmente : plateforme, version, pays, nouveaux ou anciens, étape de l'<span class="term" data-term="conversion-funnel">entonnoir</span>.
- Je donne une hypothèse, la requête qui la vérifie, puis l'action et sa communication ; je me méfie du <span class="term" data-term="simpson-paradox">paradoxe de Simpson</span>.

**La phrase à éviter** : « C'est sûrement la météo. » Je conclus sur la première cause qui vient, et le vrai bug reste en production.

**Ma réponse en 30 secondes** :

> « Je vérifie d'abord que la baisse est réelle : un changement de marquage, un tableau de bord en retard ou un bug de collecte. Ensuite je compare au même jour de la semaine précédente, pas à la veille. Je sépare les causes externes, comme les vacances ou une panne d'un magasin d'applications, des causes internes, comme une nouvelle version ou un prix. Puis je découpe : plateforme, version, pays, nouveaux ou anciens, étape du parcours. Par exemple, si seuls les utilisateurs Android de la dernière version baissent, je tiens une hypothèse, la requête qui la vérifie, puis l'action et la communication. »

**À relire** : [Enquêter sur une baisse de métrique](../../knowledge/product-management.md#enqueter-sur-une-baisse-de-metrique), [Entonnoir et activation](../../knowledge/product-management.md#entonnoir-et-activation), [Exercice 2 : diagnostiquer une baisse](exercices.md#exercice-2-diagnostiquer-une-baisse-dutilisateurs-actifs)

### « Ton A/B test montre +3 % de conversion, on le met en production ? »

**En clair.** Sur `bike-app`, un nouveau bouton donne +3 % de conversion. ada voit que le groupe B a reçu 55 % du trafic au lieu de 50 % : la répartition est cassée, donc le résultat ne vaut rien. Un A/B test (deux versions montrées à deux groupes tirés au hasard) se vérifie avant de se lire.

- Je vérifie d'abord la répartition des groupes : un <span class="term" data-term="sample-ratio-mismatch">déséquilibre d'échantillon</span> invalide tout le reste.
- Je lis l'<span class="term" data-term="confidence-interval">intervalle de confiance</span> de l'écart : contient-il 0, sa borne basse vaut-elle le changement ?
- Je regarde l'écart semaine par semaine pour repérer un <span class="term" data-term="novelty-effect">effet de nouveauté</span>.
- Je vérifie les garde-fous et je refuse de chercher après coup le segment où « ça marche ».
- Je rappelle la règle : taille d'échantillon fixée avant, pas d'arrêt dès que le chiffre paraît bon.

**La phrase à éviter** : « +3 %, c'est positif, on met en production. » Le résultat peut venir du hasard ou d'un groupe mal réparti, et on livre un changement qui ne fait rien ou qui nuit.

**Ma réponse en 30 secondes** :

> « Je vérifie d'abord la répartition des groupes : si on visait 50/50 et qu'on obtient 55/45, le test est invalide. Ensuite je lis l'intervalle de confiance de l'écart, la fourchette où se trouve probablement le vrai effet : s'il contient zéro, je n'ai rien prouvé, et je regarde si sa borne basse vaut le changement. Je regarde l'écart semaine par semaine, pour repérer un effet de nouveauté qui s'éteint. Je vérifie les garde-fous et je refuse de chercher après coup le segment où « ça marche ». Et la taille d'échantillon est fixée avant, on n'arrête pas dès que le chiffre paraît bon. »

**À relire** : [Expérimenter avec un A/B test](../../knowledge/product-management.md#experimenter-avec-un-ab-test), [A/B testing](../../knowledge/donnees-decision.md#ab-testing), [Exercice 5 : lire un A/B test](exercices.md#exercice-5-lire-le-resultat-dun-ab-test)

### « Comment sais-tu qu'un produit a trouvé son marché ? »

**En clair.** Sur `recipe-app`, ada suit chaque mois d'inscrits : combien cuisinent encore après 1, 2, 3 mois. Si la courbe descend puis se stabilise vers 25 % [chiffre d'exemple] au lieu de tomber à zéro, un groupe d'utilisateurs a vraiment besoin du produit. Une rétention qui se stabilise est le meilleur signe qu'on a trouvé son marché.

- Le signe le plus fiable : une courbe de <span class="term" data-term="cohort-retention">rétention par cohortes</span> qui s'aplatit au-dessus de zéro.
- Le test de Sean Ellis : au moins 40 % de « très déçu » si le produit disparaît [À prendre avec précaution : seuil tiré de l'expérience de son auteur, sans étude publiée].
- Je lis les deux par segment : un segment peut avoir trouvé son marché quand la moyenne ne l'a pas.
- Avant ce point, accélérer l'acquisition remplit un seau percé.

**La phrase à éviter** : « On a beaucoup d'inscriptions, donc le marché est là. » Les inscrits peuvent partir aussi vite qu'ils arrivent, et on dépense pour remplir un seau percé.

**Ma réponse en 30 secondes** :

> « Le signe le plus fiable, pour moi, c'est la rétention par cohortes, c'est-à-dire chaque groupe d'inscrits du même mois suivi dans le temps. Si la courbe s'aplatit au-dessus de zéro, par exemple vers 25 % après trois mois, chiffre d'exemple, des gens ont vraiment besoin du produit. Je complète avec le test de Sean Ellis : au moins 40 % de « très déçu » si le produit disparaît, un seuil à prendre avec précaution. Je lis les deux par segment, car un segment peut avoir trouvé son marché quand la moyenne ne l'a pas. Avant ce point, je n'accélère pas l'acquisition, sinon je remplis un seau percé. »

**À relire** : [Product-market fit](../../knowledge/product-management.md#ce-que-veut-dire-product-market-fit), [Le test des 40 % de Sean Ellis](../../knowledge/product-management.md#le-test-des-40-de-sean-ellis), [La courbe de rétention qui s'aplatit](../../knowledge/product-management.md#la-courbe-de-retention-qui-saplatit)

## Exécution

### « Comment écris-tu une story et ses critères d'acceptation ? »

**En clair.** Pour `bike-app`, ada écrit avec alan et le QA : « en tant que cycliste, je rends mon vélo pour ne plus payer », avec le critère « le vélo redevient disponible ». Une story décrit un besoin d'utilisateur et ce qui doit se passer, pas l'écran.

- Une <span class="term" data-term="user-story">story</span> part d'un utilisateur, d'un besoin et d'une valeur, et respecte INVEST (Bill Wake, 2003).
- Je découpe en tranches verticales : chaque tranche traverse base, API et écran et peut sortir seule.
- J'écris les <span class="term" data-term="acceptance-criteria">critères d'acceptation</span> avec le développeur et le QA, en Gherkin quand c'est utile.
- Je décris le comportement, pas l'interface : « le vélo redevient disponible », pas « le bouton devient gris ».

**La phrase à éviter** : « La story dit : le bouton devient gris. » Je dicte l'interface, je bloque le designer, et le test vérifie une couleur au lieu du comportement.

**Ma réponse en 30 secondes** :

> « Une story part d'un utilisateur, d'un besoin et d'une valeur. Par exemple : « en tant que cycliste, je rends mon vélo pour ne plus payer ». Je découpe en tranches verticales, chacune traverse la base, l'API et l'écran et peut sortir seule. J'écris les critères d'acceptation avec le développeur et le QA, en Gherkin quand c'est utile, c'est-à-dire en phrases « étant donné, quand, alors ». Je décris le comportement, « le vélo redevient disponible », pas l'interface, « le bouton devient gris ». »

**À relire** : [Stories utilisateur et INVEST](../../knowledge/product-management.md#stories-utilisateur-et-invest), [Critères d'acceptation](../../knowledge/product-management.md#criteres-dacceptation), [Gherkin avec un « Goal »](../../knowledge/conception-tests.md#gherkin-avec-un-goal), [Exercice 9 : découper une epic](exercices.md#exercice-9-decouper-une-epic-en-stories-avec-criteres-gherkin)

### « Quel est le rôle du product owner dans Scrum ? Scrum ou Kanban pour ton équipe ? »

**En clair.** Dans l'équipe d'ada, elle ordonne le backlog et donne l'objectif du sprint : « un cycliste peut rendre son vélo dans n'importe quelle station ». Les développeurs décident combien ils prennent et comment. L'équipe support à côté, qui reçoit surtout des demandes imprévues, travaille mieux en Kanban, un flux continu sans sprint.

- Dans Scrum, le <span class="term" data-term="product-owner">PO</span> répond de la valeur du produit : il écrit l'objectif de produit et ordonne le backlog ; les développeurs décident combien ils prennent et comment.
- Je donne à chaque sprint un objectif en une phrase, pas une liste de tickets : il permet de négocier le périmètre sans perdre le but.
- Je choisis le cadre selon le travail : Scrum pour une fonctionnalité qui se précise par objectifs, Kanban quand l'équipe reçoit surtout des demandes imprévues.
- Je viens à la sprint review avec de vrais utilisateurs ou des représentants du métier, et je repars avec des changements dans le backlog.

**La phrase à éviter** : « Le PO assigne les tickets aux développeurs et fixe leur charge. » C'est le rôle inverse de celui de Scrum, et l'équipe ne s'engage plus sur ce qu'elle a choisi.

**Ma réponse en 30 secondes** :

> « Dans Scrum, le product owner répond de la valeur du produit : il écrit l'objectif de produit et ordonne le backlog, et les développeurs décident combien ils prennent et comment. Je donne à chaque sprint un objectif en une phrase, par exemple « un cycliste peut rendre son vélo dans n'importe quelle station », pas une liste de tickets, ce qui permet de négocier le périmètre sans perdre le but. Je choisis Scrum pour une fonctionnalité qui se précise par objectifs, Kanban quand l'équipe reçoit surtout des demandes imprévues. Je viens à la sprint review avec de vrais utilisateurs ou des gens du métier, et je repars avec des changements dans le backlog. »

**À relire** : [L'équipe Scrum et ses trois responsabilités](../../knowledge/agilite.md#lequipe-scrum-et-ses-trois-responsabilites), [Les trois artefacts et leurs engagements](../../knowledge/agilite.md#les-trois-artefacts-et-leurs-engagements), [Scrum, Kanban ou Scrumban](../../knowledge/agilite.md#scrum-kanban-ou-scrumban)

### « Le lancement est dans deux semaines et l'équipe ne tiendra pas la date, que fais-tu ? »

**En clair.** `bike-app` doit sortir avant la rentrée, et alan dit que l'équipe ne tiendra pas. ada ne demande pas de renfort : elle retire l'historique des trajets du lancement et garde la réservation, avec tous ses tests. Quand la date ne bouge pas, c'est le périmètre qui bouge.

- Je vérifie si la date est externe (contrat, saison) ou interne : une cible interne se déplace.
- Pour une date externe, je coupe du périmètre (MoSCoW), jamais les tests.
- Je n'ajoute pas de personnes en dernière minute : la <span class="term" data-term="brooks-law">loi de Brooks</span> (1975) dit que ça retarde encore.
- J'annonce la situation tout de suite aux parties prenantes, avec deux options chiffrées et ma recommandation.
- Je note ce qui a fait déraper l'estimation, pour la prochaine fois.

**La phrase à éviter** : « J'ajoute deux développeurs. » Les nouveaux doivent être formés, l'équipe ralentit, et la date est encore plus ratée (loi de Brooks).

**Ma réponse en 30 secondes** :

> « Je vérifie d'abord si la date est externe, un contrat ou une saison, ou interne : une cible interne peut se déplacer. Pour une date externe, je coupe du périmètre en classant ce qui est indispensable, jamais les tests. Par exemple, je retire l'historique des trajets et je garde la réservation. Je n'ajoute pas de personnes en dernière minute, parce que les former retarde encore l'équipe. J'annonce la situation tout de suite, avec deux options chiffrées et ma recommandation, puis je note ce qui a fait déraper l'estimation. »

**À relire** : [Tenir un engagement de date](../../knowledge/product-management.md#tenir-un-engagement-de-date), [MoSCoW](../../knowledge/product-management.md#moscow), [Communiquer un compromis](../../knowledge/product-management.md#communiquer-un-compromis)

### « Comment prépares-tu un lancement ? »

**En clair.** Le nouveau parcours de `recipe-app` est en production depuis lundi, mais caché derrière un interrupteur dans le code (un feature flag). ada l'ouvre à 5 % des utilisateurs, surveille les plaintes, puis passe à 50 % et 100 %. Déployer le code et le montrer aux gens sont deux moments différents.

- Je sépare déployer, activer et lancer : un <span class="term" data-term="feature-flag">feature flag</span> permet de déployer sans montrer.
- J'ouvre progressivement (bêta fermée, 5 %, 50 %, 100 %) en surveillant les garde-fous.
- Je prépare le <span class="term" data-term="go-to-market">go-to-market</span> : segment, message, canal, prix, support et ventes formés.
- J'écris la note de version pour l'utilisateur, pas pour l'équipe.
- Huit semaines après, je regarde si le résultat visé a bougé : garder, améliorer ou retirer.

**La phrase à éviter** : « Le jour J, on met en production pour tout le monde. » Le moindre bug touche 100 % des utilisateurs d'un coup, et revenir en arrière est lent.

**Ma réponse en 30 secondes** :

> « Je sépare déployer, activer et lancer : un feature flag, un interrupteur dans le code, me permet de déployer sans montrer. J'ouvre ensuite progressivement, bêta fermée, 5 %, 50 %, puis 100 %, en surveillant les garde-fous. Je prépare le go-to-market : à qui on s'adresse, quel message, quel canal, quel prix, et un support et des ventes formés. J'écris la note de version pour l'utilisateur, pas pour l'équipe. Huit semaines après, je regarde si le résultat visé a bougé, et je décide de garder, améliorer ou retirer. »

**À relire** : [Sortir une fonctionnalité](../../knowledge/product-management.md#sortir-une-fonctionnalite-flags-beta-lancement), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif)

### « Comment arbitres-tu entre nouvelles fonctions et dette technique ? »

**En clair.** Sur `bike-app`, chaque livraison prend trois semaines parce que le vieux code de paiement casse à chaque changement. ada ne parle pas de « refactoring », elle dit « ce code nous coûte une semaine par livraison ». La dette technique, ce sont les raccourcis d'hier qui ralentissent aujourd'hui, et on la rembourse quand on la relie à un résultat.

- Je ne l'oppose pas aux fonctions : je relie la <span class="term" data-term="technical-debt">dette technique</span> à un résultat que je suis (délai de livraison, incidents).
- Je demande au tech lead la liste des dettes classée par coût.
- Je réserve une part fixe de capacité, par exemple 20 %, qui ne se renégocie pas à chaque sprint.
- J'accepte une dette délibérée et prudente pour un MVP, si son remboursement est écrit.

**La phrase à éviter** : « Les fonctions passent d'abord, on fera la dette plus tard. » Plus tard n'arrive jamais, et chaque livraison devient plus lente et plus risquée.

**Ma réponse en 30 secondes** :

> « Je n'oppose pas la dette technique aux fonctions, je la relie à un résultat que je suis, comme le délai de livraison ou les incidents. Par exemple, « le code de paiement nous coûte une semaine par livraison » se défend mieux que « il faut refactorer ». Je demande au tech lead la liste des dettes classée par coût. Je réserve une part fixe de capacité, par exemple 20 %, qui ne se renégocie pas à chaque sprint. J'accepte une dette volontaire pour un MVP, à condition que son remboursement soit écrit. »

**À relire** : [Négocier la dette technique](../../knowledge/product-management.md#negocier-la-dette-technique)

## Stratégie et marché

### « Faut-il lancer notre offre sur ce nouveau marché ? »

**En clair.** `bike-app` marche à Lyon et veut ouvrir à Lille. ada compte les clients possibles de bas en haut (actifs qui vont au travail à moins de 5 km, par exemple), compare ce que rapporte un client à ce qu'il coûte à acquérir, et propose un test sur un seul quartier. On n'exporte que ce qui marche déjà chez soi.

- Je calcule la taille du marché de bas en haut (<span class="term" data-term="tam-sam-som">TAM, SAM, SOM</span>), à partir de clients que je peux compter.
- Je regarde l'économie d'un client : <span class="term" data-term="customer-lifetime-value">valeur vie client</span> et <span class="term" data-term="customer-acquisition-cost">coût d'acquisition</span>.
- Je vérifie que le produit a déjà trouvé son marché dans le segment d'origine : sinon, j'exporte un problème.
- Je propose un test limité (une ville, un segment) avec un critère de décision.
- Je dis ce qu'on ne fera pas pendant ce temps.

**La phrase à éviter** : « Le marché fait 2 milliards, on y va. » Un chiffre global tiré d'un rapport ne dit pas combien de clients je peux vraiment gagner, ni si chacun est rentable.

**Ma réponse en 30 secondes** :

> « Je calcule la taille du marché de bas en haut, à partir de clients que je peux compter, plutôt qu'un grand chiffre de rapport. Je regarde l'économie d'un client : ce qu'il rapporte sur sa durée de vie face à ce qu'il coûte à acquérir. Je vérifie que le produit a déjà trouvé son marché dans la ville d'origine, sinon j'exporte un problème. Par exemple, je propose un test limité à une ville ou un segment, avec un critère de décision écrit avant. Et je dis ce qu'on ne fera pas pendant ce temps. »

**À relire** : [TAM, SAM, SOM](../../knowledge/product-management.md#taille-de-marche-tam-sam-som), [LTV et CAC](../../knowledge/product-management.md#valeur-dun-client-et-cout-dacquisition-ltv-et-cac), [Bonne et mauvaise stratégie](../../knowledge/culture-entreprise.md#bonne-et-mauvaise-strategie), [Exercice 6 : taille de marché](exercices.md#exercice-6-estimer-un-marche-et-leconomie-dun-abonnement)

### « Un concurrent lance la même fonction gratuitement, que fais-tu ? »

**En clair.** Un concurrent de `recipe-app` offre gratuitement la liste de courses qu'ada fait payer. Avant de réagir, elle regarde si ses abonnés résilient, et pourquoi. Si personne ne part, copier dans la panique coûterait un trimestre pour rien.

- Je ne copie pas dans la panique : je regarde d'abord si nos clients partent (rétention, résiliations, motifs donnés).
- Je reviens à ce qui nous différencie et à ce que nos meilleurs clients aiment.
- J'évalue la menace avec le dilemme de l'innovateur (Christensen, 1997) : une offre « moins bonne mais gratuite » peut prendre le bas du marché.
- Je réponds sur la valeur (qualité, intégration, service) avant le prix.

**La phrase à éviter** : « On la rend gratuite aussi, tout de suite. » Je perds du revenu sans savoir si les clients partaient vraiment, et je ne réfléchis pas à ce qui nous différencie.

**Ma réponse en 30 secondes** :

> « Je ne copie pas dans la panique. Je regarde d'abord si nos clients partent : la rétention, les résiliations et les motifs donnés. Je reviens à ce qui nous différencie et à ce que nos meilleurs clients aiment, par exemple la qualité des recettes plutôt que la liste de courses. J'évalue quand même la menace : une offre moins bonne mais gratuite peut prendre le bas du marché, c'est le dilemme de l'innovateur. Je réponds d'abord sur la valeur, la qualité, l'intégration, le service, avant de toucher au prix. »

**À relire** : [Le dilemme de l'innovateur](../../knowledge/culture-entreprise.md#le-dilemme-de-linnovateur), [Cartes de Wardley](../../knowledge/culture-entreprise.md#cartes-de-wardley), [Le test des 40 % de Sean Ellis](../../knowledge/product-management.md#le-test-des-40-de-sean-ellis)

### « Comment fixerais-tu le prix de notre abonnement ? »

**En clair.** Pour `recipe-app`, le coût d'un abonné compte peu : ada regarde surtout les prix des concurrents et ce que les utilisateurs pensent que le service vaut. Elle demande à quel prix ce serait « trop cher » ou « suspect de mauvaise qualité », puis teste 4,99 euros dans une seule ville [chiffre d'exemple].

- Trois références : le coût, les concurrents, la valeur perçue (<span class="term" data-term="value-based-pricing">tarification à la valeur</span>) ; pour un produit numérique, surtout les deux dernières.
- Je cherche une plage acceptable (questionnaire de Van Westendorp, 1976), puis je teste sur un segment ou une ville.
- Je vérifie l'effet sur la LTV, pas seulement sur la conversion.
- Je décide avec la finance et le juridique, et je sais qu'une baisse de prix est difficile à reprendre.

**La phrase à éviter** : « Je prends le prix du concurrent moins 10 %. » Je laisse le concurrent fixer ma valeur, et une baisse de prix est très difficile à reprendre ensuite.

**Ma réponse en 30 secondes** :

> « J'ai trois références : le coût, les concurrents et la valeur perçue, et pour un produit numérique je regarde surtout les deux dernières. Je cherche une plage acceptable avec un questionnaire simple, à partir de quel prix c'est trop cher, à partir de quel prix c'est suspect, c'est la méthode de Van Westendorp. Ensuite je teste sur un segment ou une ville, par exemple 4,99 euros, chiffre d'exemple. Je vérifie l'effet sur ce que rapporte un client dans la durée, pas seulement sur la conversion. Et je décide avec la finance et le juridique, en sachant qu'une baisse de prix est difficile à reprendre. »

**À relire** : [Les bases du prix](../../knowledge/product-management.md#les-bases-du-prix), [LTV et CAC](../../knowledge/product-management.md#valeur-dun-client-et-cout-dacquisition-ltv-et-cac)

### « Combien de recettes cuisine-t-on en France chaque soir ? », « Combien de vélos pour une ville de 500 000 habitants ? »

**En clair.** Pour « combien de vélos dans une ville de 500 000 habitants », ada découpe : combien font des trajets courts, quelle part prendrait un vélo partagé, combien de trajets fait un vélo par jour. Elle multiplie des chiffres ronds et vérifie l'ordre de grandeur. On juge la démarche, pas le résultat exact.

- Une <span class="term" data-term="fermi-estimate">estimation de Fermi</span> : je découpe en facteurs que je peux estimer, puis je multiplie.
- Je dis chaque hypothèse à voix haute, avec un chiffre rond.
- Je vérifie l'ordre de grandeur à la fin, par une autre route ou une référence connue.
- On juge la démarche, pas le chiffre.

**La phrase à éviter** : « Je ne connais pas le chiffre. » ou un nombre lancé sans calcul. Le recruteur ne voit aucun raisonnement, et c'est justement ce qu'il évalue.

**Ma réponse en 30 secondes** :

> « Je découpe la question en facteurs que je peux estimer, puis je multiplie. Par exemple, pour une ville de 500 000 habitants : je suppose que 10 % font un trajet court par jour qui pourrait se faire à vélo, que 10 % d'entre eux prendraient un vélo partagé, et qu'un vélo sert à 5 trajets par jour, tous ces chiffres étant des hypothèses d'exemple. Cela donne 5 000 trajets, donc environ 1 000 vélos. Je dis chaque hypothèse à voix haute avec un chiffre rond. À la fin, je vérifie l'ordre de grandeur par une autre route, par exemple ce qu'on sait des villes qui ont déjà un tel service. »

**À relire** : [Estimer un ordre de grandeur](../../knowledge/product-management.md#estimer-un-ordre-de-grandeur), [Exercice 6 : taille de marché](exercices.md#exercice-6-estimer-un-marche-et-leconomie-dun-abonnement)

## Parties prenantes et leadership

### « Comment alignes-tu des parties prenantes en désaccord ? »

**En clair.** Sur `bike-app`, les ventes veulent un abonnement entreprise, le support veut d'abord moins de bugs. ada voit chacun en tête à tête avant la réunion, puis présente deux options nommées avec ce qu'on gagne et ce qu'on perd, sa recommandation en premier. Une décision se prépare avant la réunion, pas pendant.

- Je fais une <span class="term" data-term="stakeholder-map">carte des parties prenantes</span> (pouvoir, intérêt) et je n'oublie pas ceux qui subissent la décision (support, maintenance).
- Je les vois en tête à tête avant la réunion de décision (<span class="term" data-term="nemawashi">nemawashi</span>).
- Je présente des options nommées, ce qu'on gagne et ce qu'on perd, la recommandation en premier (<span class="term" data-term="pyramid-principle">principe de la pyramide</span>).
- Une fois la décision prise, je demande le <span class="term" data-term="disagree-and-commit">désaccord et engagement</span>, et je l'écris.

**La phrase à éviter** : « Je les mets tous dans une salle et on vote. » Les objections sortent en public, personne ne veut perdre la face, et la décision n'est pas tenue après.

**Ma réponse en 30 secondes** :

> « Je fais d'abord une carte des parties prenantes selon leur pouvoir et leur intérêt, sans oublier ceux qui subissent la décision, comme le support. Je les vois en tête à tête avant la réunion de décision, pour entendre les objections sans public. Par exemple, entre les ventes qui veulent un abonnement entreprise et le support qui veut moins de bugs, je présente deux options nommées, ce qu'on gagne et ce qu'on perd, avec ma recommandation en premier. Une fois la décision prise, je demande à chacun de s'engager même s'il n'était pas d'accord, et je l'écris. »

**À relire** : [Cartographier et aligner les parties prenantes](../../knowledge/product-management.md#cartographier-et-aligner-les-parties-prenantes), [Communiquer un compromis](../../knowledge/product-management.md#communiquer-un-compromis), [Désaccord et engagement](../../knowledge/culture-entreprise.md#desaccord-et-engagement), [Principe de la pyramide](../../knowledge/culture-entreprise.md#principe-de-la-pyramide)

### « Comment influences-tu une équipe que tu ne diriges pas ? »

**En clair.** ada n'est pas la responsable d'alan ni des développeurs. Pour les convaincre de reprendre l'inscription, elle leur fait écouter un enregistrement d'entretien où un cycliste abandonne en direct. Sans autorité, on convainc par le problème montré, pas par l'ordre donné.

- Je n'ai pas d'autorité hiérarchique sur l'équipe : je convaincs par le problème, les données et l'écoute.
- Je partage les entretiens utilisateurs et les chiffres bruts : l'équipe se fait son propre avis.
- Je donne de la place aux idées des autres, et je reconnais publiquement leurs contributions.
- J'écris un <span class="term" data-term="one-pager">one-pager</span> pour une décision importante : une page, une décision attendue, une date.

**La phrase à éviter** : « Je fais remonter à leur manager. » Je gagne une fois, et je perds la confiance de l'équipe pour toutes les fois suivantes.

**Ma réponse en 30 secondes** :

> « Je n'ai pas d'autorité hiérarchique sur l'équipe, alors je convaincs par le problème, les données et l'écoute. Par exemple, plutôt que de dire « il faut refaire l'inscription », je fais écouter à l'équipe un entretien où un utilisateur abandonne en direct, et je partage les chiffres bruts. L'équipe se fait son propre avis. Je donne de la place aux idées des autres, et je reconnais publiquement leurs contributions. Pour une décision importante, j'écris une page avec la décision attendue et une date. »

**À relire** : [Influence sans autorité](../../knowledge/culture-entreprise.md#influence-sans-autorite-et-communautes-de-pratique), [One-pager](../../knowledge/culture-entreprise.md#one-pager), [Working Backwards](../../knowledge/product-management.md#working-backwards-le-communique-et-la-faq), [Exercice 7 : PR/FAQ](exercices.md#exercice-7-ecrire-un-prfaq-pour-une-nouvelle-offre)

### « Que fais-tu pendant tes 90 premiers jours ? »

**En clair.** ada arrive chez `recipe-app`. Le premier mois, elle écoute dix utilisateurs et lit les chiffres sans rien changer. Le deuxième, elle obtient un petit gain visible avec l'équipe. Le troisième, elle propose une feuille de route. On comprend avant de changer.

- Mois 1, comprendre : utilisateurs (une dizaine d'entretiens), chiffres (entonnoir, rétention), équipe et parties prenantes ; je lis les décisions passées.
- Mois 2, une <span class="term" data-term="quick-win">victoire rapide</span>, visible et peu risquée, choisie avec l'équipe.
- Mois 3, une feuille de route Now, Next, Later avec un objectif de résultat, validée par l'équipe et la direction.
- Je m'appuie sur Michael Watkins (« The First 90 Days », 2003) : je négocie le succès attendu avec mon responsable dès le début.

**La phrase à éviter** : « J'arrive avec ma vision et je refais la feuille de route la première semaine. » Je décide sans connaître les utilisateurs ni l'équipe, et je perds leur confiance d'entrée.

**Ma réponse en 30 secondes** :

> « Le premier mois, je comprends : une dizaine d'entretiens utilisateurs, les chiffres d'entonnoir et de rétention, l'équipe et les parties prenantes, et je lis les décisions passées. Le deuxième mois, je vise une victoire rapide, visible et peu risquée, choisie avec l'équipe, par exemple corriger l'étape où les nouveaux abandonnent le plus. Le troisième mois, je propose une feuille de route maintenant, ensuite, plus tard, avec un objectif de résultat, validée par l'équipe et la direction. Dès le début, je négocie avec mon responsable ce qu'il attend comme succès à 90 jours. »

**À relire** : [Les 90 premiers jours dans un nouveau rôle](../../knowledge/culture-entreprise.md#les-90-premiers-jours-dans-un-nouveau-role), [OKR](../../knowledge/culture-entreprise.md#okr)

## Questions de comportement

### « Raconte un produit ou une fonction qui a échoué »

**En clair.** ada a fait livrer un partage de recettes sur `recipe-app` sans tester si quelqu'un le voulait. Huit semaines après, 2 % des utilisateurs s'en servaient [chiffres d'exemple], et elle l'a retiré. Un vrai échec raconté honnêtement, avec ce qu'on a changé ensuite, rassure plus qu'un parcours sans faute.

- J'utilise la <span class="term" data-term="star-method">méthode STAR</span> : situation, tâche, action, résultat, puis ce que j'ai appris.
- Je choisis un vrai échec, dont j'étais responsable, pas un faux défaut (« je travaille trop »).
- Je montre ce que j'ai mesuré, comment j'ai décidé d'arrêter et ce que j'ai changé ensuite dans ma façon de faire.
- Exemple de forme : une fonction livrée sans test de valeur, utilisée par 2 % des utilisateurs, retirée après huit semaines ; depuis, je teste avec une fausse porte avant de construire [chiffres d'exemple].

**La phrase à éviter** : « Je n'ai jamais vraiment échoué. » ou « Mon défaut, c'est que je travaille trop. » Le recruteur entend quelqu'un qui n'apprend pas ou qui cache, et ne peut pas lui faire confiance.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : sur une application de recettes, j'ai poussé une fonction de partage de recettes parce que plusieurs utilisateurs la demandaient. J'étais responsable de cette décision, et je l'ai fait construire sans test de valeur. Huit semaines après la sortie, seuls 2 % des utilisateurs s'en servaient, chiffres d'exemple, alors j'ai proposé de la retirer pour alléger le produit. Depuis, je teste avec une fausse porte, un bouton qui mesure l'intérêt, avant de construire quoi que ce soit. »

**À relire** : [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star), [Prototypes et tests](../../knowledge/product-management.md#prototypes-et-tests-fausse-porte-concierge-magicien-doz)

### « Parle-moi d'un désaccord avec un ingénieur ou un designer »

**En clair.** alan voulait réécrire le module de paiement avant d'ajouter l'abonnement, ada voulait livrer l'abonnement d'abord. Ils ont fait un essai technique de deux jours pour mesurer le risque, et le résultat a tranché. Un bon désaccord porte sur le fond et se règle par un fait, pas par la hiérarchie.

- Je raconte un désaccord sur le fond (périmètre, dette, solution), pas un conflit de personnes.
- Je montre que j'ai écouté son risque avant de défendre le mien, et que nous avons cherché un fait qui départage (un spike, un test utilisateur).
- Je dis qui a décidé, et comment le perdant s'est engagé.
- Je finis par le résultat et ce que la relation y a gagné.

**La phrase à éviter** : « Je n'ai jamais de désaccord. » ou une histoire où l'autre avait tort. Le recruteur entend quelqu'un qui évite les conflits ou qui ne se remet pas en question.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : le tech lead voulait réécrire le module de paiement avant qu'on ajoute un abonnement, et moi je voulais livrer l'abonnement d'abord pour la rentrée. J'ai d'abord écouté son risque : le module cassait souvent. Nous avons fait un essai technique de deux jours pour mesurer ce risque. Il a montré qu'il fallait réparer une partie du module, pas tout, et j'ai accepté d'en faire le premier lot. Nous avons livré à temps, et depuis nous cherchons un fait qui départage avant de débattre. »

**À relire** : [Désaccord et engagement](../../knowledge/culture-entreprise.md#desaccord-et-engagement), [Le trio produit](../../knowledge/product-management.md#le-trio-produit), [Négocier la dette technique](../../knowledge/product-management.md#negocier-la-dette-technique)

### « Données ou intuition : raconte une décision prise sans données suffisantes »

**En clair.** ada doit choisir l'ordre des écrans d'inscription sans données. C'est réversible en une heure, donc elle décide vite et surveille le taux d'inscription. Pour un choix difficile à défaire, comme un changement de prix, elle chercherait d'abord un petit test. On adapte sa prudence à la possibilité de revenir en arrière.

- Je distingue les décisions réversibles des irréversibles (décisions de type 1 et de type 2, Jeff Bezos, lettre aux actionnaires de 2015).
- Pour une décision réversible, je décide vite avec ce que j'ai et je prévois la mesure qui me fera corriger.
- Pour une décision irréversible, je cherche un test bon marché qui produit la donnée manquante.
- Je dis ce qui m'aurait fait changer d'avis, et ce qui s'est passé.

**La phrase à éviter** : « Je ne décide jamais sans données. » L'équipe attend des semaines des chiffres qui n'existent pas, pour des décisions qu'on aurait pu corriger en un jour.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : je devais choisir l'ordre des écrans d'inscription, sans aucune donnée sur nos utilisateurs. La décision était réversible en une heure, donc j'ai décidé vite avec ce que j'avais, et j'ai prévu de suivre le taux d'inscription pendant deux semaines. J'avais écrit avant ce qui me ferait changer d'avis : une baisse du taux. Il a monté, chiffres à remplacer par les miens, donc j'ai gardé ce choix. Pour une décision difficile à défaire, je ne fais pas ça : je cherche d'abord un test bon marché qui produit la donnée manquante. »

**À relire** : [Décisions de type 1 et de type 2](../../knowledge/culture-entreprise.md#decisions-de-type-1-et-de-type-2), [Décider avec les données](../../knowledge/donnees-decision.md#decider-avec-les-donnees)

## Fonctions d'IA dans le produit

!!! info "Section rédigée en novembre 2026"
    Les modèles, leurs coûts et les obligations légales évoluent vite. Les dates et les noms d'outils sont à vérifier au moment de la lecture.

### « Ajouterais-tu une fonction d'IA à notre produit ? », « Comment mesures-tu sa qualité ? »

**En clair.** ada veut que `recipe-app` propose un menu à partir du frigo grâce à une IA. Si l'IA se trompe sur une recette, on rate un dîner ; si elle se trompait sur un remboursement, on perdrait de l'argent. On part d'une tâche utile, et plus l'erreur coûte cher, plus un humain vérifie.

- Je pars d'une opportunité, pas de la technologie : quelle tâche fréquente une réponse approximative aiderait-elle déjà ?
- Je demande ce que coûte une mauvaise réponse : une <span class="term" data-term="hallucination">hallucination</span> sur une recette coûte un dîner, sur un remboursement de l'argent.
- Plus l'erreur coûte cher, plus je garde un <span class="term" data-term="human-in-the-loop">humain dans la boucle</span>.
- Avant le lancement, une <span class="term" data-term="llm-eval">évaluation</span> sur de vraies questions, avec un seuil écrit ; je la rejoue à chaque changement de modèle.
- Après, je mesure la réussite de la tâche, pas le nombre de messages, avec un garde-fou (réclamations), le coût par requête et l'obligation d'informer l'utilisateur (AI Act, article 50, à partir du 2 août 2026, à vérifier).

**La phrase à éviter** : « Oui, tout le monde ajoute de l'IA. » Je pars de la technologie au lieu du besoin, et je lance sans savoir mesurer si les réponses sont bonnes.

**Ma réponse en 30 secondes** :

> « Je pars d'une opportunité, pas de la technologie : quelle tâche fréquente une réponse approximative aiderait-elle déjà ? Par exemple, proposer un menu avec ce qui reste dans le frigo. Je demande ce que coûte une mauvaise réponse : une invention de l'IA sur une recette coûte un dîner, sur un remboursement de l'argent, et plus l'erreur coûte cher, plus je garde un humain qui valide. Avant le lancement, j'évalue sur de vraies questions avec un seuil écrit, et je rejoue ce test à chaque changement de modèle. Après, je mesure la réussite de la tâche, pas le nombre de messages, avec les réclamations comme garde-fou, le coût par requête et l'obligation d'informer l'utilisateur. »

**À relire** : [Une fonction d'IA dans le produit](../../knowledge/product-management.md#une-fonction-dia-dans-le-produit), [Hallucination](../../knowledge/ia-agents.md#hallucination), [Tester un système à base d'agents](../../knowledge/ia-capacites.md#tester-un-systeme-a-base-dagents), [Les quatre niveaux de risque de l'AI Act](../../knowledge/ia-entreprise.md#les-quatre-niveaux-de-risque)

## Critères éliminatoires

Trois questions où une seule mauvaise réponse suffit à écarter un candidat PM.

| Question du recruteur | Réponse qui élimine | Ce que je réponds | À relire |
|---|---|---|---|
| « Comment sais-tu que ta fonction a réussi ? » | « Elle a été livrée à temps », ou « les utilisateurs l'ont aimée en démo ». | Par un changement de comportement mesuré contre une base, avec un garde-fou, lu à une date fixée avant le lancement ; et je dis ce que j'aurais fait si le chiffre n'avait pas bougé. | [Résultats plutôt que livrables](../../knowledge/product-management.md#resultats-plutot-que-livrables), [Métriques garde-fous](../../knowledge/product-management.md#metriques-garde-fous) |
| « Comment valides-tu une idée avec les utilisateurs ? » | « Je leur montre la maquette et je leur demande s'ils l'utiliseraient. » | Je fais raconter des faits passés selon le Mom Test, je teste l'hypothèse la plus risquée par une fausse porte ou un concierge, avec un critère écrit avant. | [The Mom Test](../../knowledge/product-management.md#interviewer-sans-biais-the-mom-test), [Prototypes et tests](../../knowledge/product-management.md#prototypes-et-tests-fausse-porte-concierge-magicien-doz) |
| « Qui décide de la solution technique et de l'estimation ? » | « Moi : je donne les spécifications détaillées et la date à l'équipe. » | L'équipe estime et le tech lead choisit la solution ; je donne le problème, le résultat et les contraintes, et je propose de couper du périmètre quand la fourchette dépasse l'appétit. | [Le trio produit](../../knowledge/product-management.md#le-trio-produit), [Estimation et découpage](../../knowledge/product-management.md#estimation-et-decoupage) |

## Les 3 choses qu'un PM fait en permanence

1. **Partir du problème des utilisateurs, entendu de leur bouche.** Je parle à des utilisateurs chaque semaine et j'écris le problème avant la solution. Exemple : « il nous faut une réservation » devient « les cyclistes du matin trouvent leur station vide ».
2. **Choisir, et dire ce qu'on ne fait pas.** Un objectif de résultat, une méthode de priorisation explicite, des refus motivés. Exemple : le mode sombre attend, parce qu'il ne fait pas bouger le deuxième trajet des nouveaux inscrits.
3. **Mesurer l'effet et corriger.** Base, cible, garde-fou, date de lecture, et le courage de retirer ce qui ne sert pas. Exemple : une fonction utilisée par 2 % des utilisateurs après huit semaines est retirée, et la leçon change la discovery suivante.

## Structure simple pour répondre à l'oral

Pour une question de comportement, je suis la méthode STAR et je finis par ce que j'ai appris ([Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star)). Pour une étude de cas, je déroule ce fil :

1. **Clarifier** : quel but, quelle contrainte, quel horizon ? Une ou deux questions, pas dix.
2. **Utilisateurs** : quel segment précis, et pourquoi lui ?
3. **Besoins** : quelles situations douloureuses, à quelle fréquence ?
4. **Options** : trois solutions, de la plus légère à la plus lourde.
5. **Choix** : laquelle, pourquoi, et ce que je ne fais pas.
6. **Mesure** : métrique principale, métrique d'entrée, garde-fou, base et cible.
7. **Risques et suite** : la limite de mon choix, et le test qui le vérifierait à bas coût.

L'idée centrale : un product manager ne se juge pas à la quantité de fonctions livrées. Il choisit le bon problème pour les bons utilisateurs, rend les hypothèses visibles, teste avant de construire, mesure l'effet et sait arrêter ce qui ne sert pas.

## Mesurer le succès

On me demande presque toujours « comment sais-tu que ça a marché ? ». Ma réponse suit la même forme pour chaque initiative : une **base** mesurée avant (par exemple, 22 % des nouveaux inscrits de `recipe-app` cuisinent deux recettes dans leurs 14 premiers jours), la **même mesure après**, sur les cohortes suivantes, et une **métrique garde-fou** qui ne doit pas se dégrader (le taux de désactivation des notifications, ou les tickets du support). Puis je donne, par solution, un <span class="term" data-term="sli">SLI</span> et un <span class="term" data-term="slo">SLO</span> interne ; un <span class="term" data-term="sla">SLA</span> n'a de sens que lorsqu'un client a signé une promesse.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| objectif de résultat trimestriel | part des paris livrés qui font bouger leur résultat dans le bon sens | au moins 1 sur 3 [À prendre avec précaution : ordre de grandeur d'exemple, selon le produit] | sans objet : pas de contrat externe |
| discovery continue | entretiens utilisateurs par trio et par semaine | au moins 1 par semaine, 10 semaines sur 12 [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| activation | part des nouveaux inscrits qui cuisinent 2 recettes en 14 jours | de 22 % à 30 % en un trimestre [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| engagement de date externe | part des dates promises à des partenaires tenues sur l'année | au moins 90 % [À prendre avec précaution : valeur d'exemple] | selon le contrat : une date promise à un partenaire peut avoir une pénalité |
| lancement d'une fonction | part des utilisateurs visés qui l'ont utilisée au moins une fois à 30 jours | au moins 15 % [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| fonction d'IA | part des questions résolues sans ticket, avec réclamations stables | au moins 40 % [À prendre avec précaution : valeur d'exemple, aucune norme externe] | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Sauter à la solution** : à « conçois un produit pour X », je décris des écrans dès la première minute. | Le recruteur ne voit ni le segment, ni le besoin, ni la raison du choix. | Je clarifie, je choisis un segment et un besoin, puis trois solutions ([Structure pour l'oral](#structure-simple-pour-repondre-a-loral)). |
| **Couvrir tout le monde** : je conçois pour « les étudiants » ou « les utilisateurs ». | La réponse reste générique et rien n'est priorisé. | Je choisis un segment précis et je dis pourquoi ([Sens produit](#sens-produit)). |
| **Mesurer la livraison** : je réponds « la fonction est sortie à temps ». | Critère éliminatoire : je montre que je juge l'output, pas le résultat. | Base, cible, garde-fou et date de lecture ([Mesurer le succès](#mesurer-le-succes)). |
| **Croire le score** : je classe le backlog au score RICE et je m'arrête là. | Le mode sombre passe devant ce qui sert l'objectif. | Le score ouvre la discussion, l'objectif tranche ([Priorisation](#priorisation-et-feuille-de-route)). |
| **Conclure sur la première cause** : « les actifs baissent, c'est la météo ». | Le vrai bug reste en production. | Réelle, externe ou interne, puis segmenter ([Métriques et analytique](#metriques-et-analytique)). |
| **Répondre au conditionnel** : je dis « je ferais » sans aucune histoire vécue. | La réponse ressemble à un livre récité. | Une histoire STAR par thème, avec mes chiffres ([Questions de comportement](#questions-de-comportement)). |
| **Promettre une date pour faire plaisir** : je donne au commercial la date qu'il veut. | La promesse devient ferme dans sa tête, et je la rate. | Une date avec sa confiance et ses conditions, périmètre variable ([Priorisation](#priorisation-et-feuille-de-route)). |
