# Entretien QA Engineer : les questions

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : QA Engineer, testeur ou testeuse, ingénieur en automatisation des tests (SDET), QA lead, développeur qui vise un poste orienté qualité.
    - **Usages** : j'ai un entretien QA dans une semaine et je veux revoir les questions thème par thème ; on me demande « comment testerais-tu ce champ ? » et je veux une démarche, pas une liste au hasard ; je veux savoir quelle page relire pour approfondir une réponse ; je prépare une histoire vécue par thème avant un entretien technique.

Cette page rassemble les questions posées en entretien pour un poste de QA Engineer, rangées par thème. Chaque question est citée comme le recruteur la pose, suivie d'une piste de réponse courte à la première personne, puis des sections à relire : la réponse complète, avec ses exemples, vit dans les pages Knowledge.

Comment je m'en sers :

1. Je lis la piste de réponse, sans chercher à la retenir mot pour mot.
2. J'ouvre les sections « À relire » pour comprendre le pourquoi et les limites de chaque notion.
3. Je prépare au moins une histoire vécue par thème : le contexte, ce que j'ai fait moi, le résultat avec un chiffre. Si je n'ai pas vécu le cas, je le présente comme hypothétique et je déroule mon raisonnement.
4. Je m'entraîne à voix haute sur les [exercices en direct](exercices.md) : beaucoup d'entretiens QA demandent de tester un formulaire, de réparer un test ou d'écrire un rapport de bug en direct.

En entretien QA, beaucoup de questions demandent en réalité « raconte-moi le bug le plus intéressant que tu as trouvé » ou « montre-moi comment tu testerais ce champ » : le recruteur attend une démarche visible, des cas de test précis et une histoire vraie.

## Stratégie de test et approche par les risques

### « Comment construis-tu la stratégie de test d'une nouvelle fonctionnalité ? »

**En clair.** grace livre des codes promo sur la boutique acme.example. Si je teste d'abord la couleur du bouton, je rate le client qui applique deux fois le même code et paie moitié prix. Je commence par ce qui coûterait cher si ça cassait, et je mets l'effort là.

- Je pars d'une liste de risques, pas d'une liste de cas : avec le PO et un développeur, je cherche ce qui coûterait cher si ça cassait (argent, données fausses, utilisateur bloqué, faille).
- Je note chaque risque en probabilité et en impact : c'est le <span class="term" data-term="risk-based-testing">test basé sur les risques</span> du syllabus ISTQB Foundation v4.0 (2023). Beaucoup d'effort sur les risques élevés, un test léger sur les faibles, et j'écris ce que je ne teste pas.
- Pour chaque risque, je choisis le niveau le plus bas qui le couvre, je réserve du temps d'exploratoire, et je vérifie avec les quadrants du test agile (Brian Marick, 2003) que je n'oublie pas une famille de tests.
- Je termine par des <span class="term" data-term="exit-criteria">critères de sortie</span> écrits et partagés, pour que la décision de livrer ne repose pas sur une impression.
- Exemple que je peux dérouler : les codes promo, où je teste en premier le code appliqué deux fois et deux commandes simultanées avec le même code, pas la couleur du bouton.

**La phrase à éviter** : « Je lis la spec et j'écris tous les cas de test possibles. » Je teste tout avec le même effort, donc je manque de temps sur le seul cas qui fait perdre de l'argent.

**Ma réponse en 30 secondes** :

> « Je pars des risques, pas des cas de test. Par exemple, pour des codes promo, je m'assois vingt minutes avec le PO et un développeur et on cherche ce qui coûterait cher : un code appliqué deux fois, deux commandes simultanées avec le même code. Je note chaque risque en probabilité et en impact, je mets beaucoup d'effort sur les risques élevés, un test léger sur les faibles, et j'écris ce que je ne teste pas. Pour chaque risque, je choisis le niveau de test le plus bas qui le couvre et je garde du temps pour l'exploratoire. Je termine par des critères de sortie écrits, pour que la décision de livrer ne repose pas sur une impression. »

**À relire** : [Test basé sur les risques](../../knowledge/conception-tests.md#test-base-sur-les-risques), [Critères de sortie et décision go/no-go](../../knowledge/conception-tests.md#criteres-de-sortie-et-decision-gono-go), [Dessiner le parcours comme un graphe](../../knowledge/conception-tests.md#dessiner-le-parcours-comme-un-graphe), [Les quadrants du test agile](../../knowledge/qualite.md#les-quadrants-du-test-agile-ne-pas-oublier-un-type-de-test), [Les sept principes du test (ISTQB)](../../knowledge/qualite.md#les-sept-principes-du-test-istqb)

### « Le temps manque avant une mise en production : que testes-tu en priorité ? »

**En clair.** La release du panier part demain à 10 h et il me reste trois heures. Je ne peux pas tout tester, donc je teste le paiement, la connexion, et les frais de port qui ont déjà cassé deux fois. Puis je dis clairement ce que je n'ai pas testé.

- Je reprends la liste des risques et je teste d'abord les chemins critiques : ceux qui rapportent de l'argent ou bloquent l'utilisateur s'ils cassent.
- J'ajoute les zones qui ont déjà eu des incidents : les défauts se regroupent (principe ISTQB du regroupement des défauts).
- Je lance un <span class="term" data-term="smoke-test">test de fumée</span> des parcours vitaux, puis je dis clairement ce qui n'a pas été testé et le risque résiduel.

**La phrase à éviter** : « Je fais au mieux et je valide. » Le PO croit que tout est couvert, et le jour où une zone non testée casse, ma parole ne vaut plus rien.

**Ma réponse en 30 secondes** :

> « Je reprends la liste des risques et je teste d'abord les parcours qui rapportent de l'argent ou bloquent l'utilisateur, comme le paiement et la connexion. J'ajoute les zones qui ont déjà eu des incidents, parce que les défauts se regroupent : si les frais de port ont cassé deux fois, je les reteste. Je lance un test de fumée, c'est-à-dire un passage rapide sur les parcours vitaux. Ensuite j'écris noir sur blanc ce qui n'a pas été testé et le risque qui reste, et je laisse le PO décider en connaissance de cause. Je ne signe jamais « validé » sur ce que je n'ai pas vu. »

**À relire** : [Test basé sur les risques](../../knowledge/conception-tests.md#test-base-sur-les-risques), [Les sept principes du test (ISTQB)](../../knowledge/qualite.md#les-sept-principes-du-test-istqb), [Concevoir les scénarios](../../knowledge/conception-tests.md#concevoir-les-scenarios)

### « À quel niveau places-tu un test : unitaire, API ou E2E ? Pyramide ou trophée ? »

**En clair.** L'équipe team-core a 40 tests E2E, des tests qui pilotent un vrai navigateur, juste pour vérifier les frais de port : ils sont lents et cassent souvent. Un calcul se vérifie en test unitaire en quelques millisecondes. Je place chaque vérification au niveau le plus bas qui voit le défaut.

- Pour chaque vérification, je me demande quel défaut elle doit attraper, puis je la place au niveau le plus bas qui voit ce défaut.
- Une règle de calcul va en <span class="term" data-term="unit-test">test unitaire</span> ; un contrat, une requête SQL ou une autorisation au niveau API ou intégration ; l'<span class="term" data-term="e2e-test">E2E</span> reste pour ce qui n'existe que tout assemblé, comme un parcours d'achat.
- La <span class="term" data-term="test-pyramid">pyramide</span> (Mike Cohn, 2009) ou le <span class="term" data-term="testing-trophy">trophée</span> (Kent C. Dodds, 2018) ne sont pas des quotas : la forme dépend du contexte, et ma règle est d'utiliser une vraie dépendance dès qu'elle peut prouver le comportement.
- Exemple : 40 E2E sur les frais de port deviennent 40 tests unitaires paramétrés, un test d'API et un seul E2E ; je retire les E2E seulement après avoir vu les nouveaux tests échouer sur un calcul cassé.

**La phrase à éviter** : « Je suis la pyramide : 70 % d'unitaires, 20 % d'intégration, 10 % d'E2E. » Je récite un quota au lieu de raisonner sur le défaut à attraper, et le recruteur entend une règle apprise, pas un choix.

**Ma réponse en 30 secondes** :

> « Pour chaque vérification, je me demande quel défaut elle doit attraper, puis je la place au niveau le plus bas qui le voit. Une règle de calcul va en test unitaire, une autorisation ou une requête SQL au niveau API, et je garde l'E2E pour ce qui n'existe qu'assemblé, comme un parcours d'achat. Par exemple, 40 E2E sur les frais de port peuvent devenir 40 tests unitaires paramétrés, un test d'API et un seul E2E. Je ne retire les anciens tests qu'après avoir vu les nouveaux échouer sur un calcul cassé exprès. La pyramide ou le trophée ne sont pas des quotas : la forme dépend du produit. »

**À relire** : [Pyramide, trophée, nid d'abeille](../../knowledge/qualite.md#pyramide-trophee-nid-dabeille-la-forme-dune-suite), [Choisir le bon niveau de test](../../knowledge/qualite.md#choisir-le-bon-niveau-de-test), [La règle](../../knowledge/qualite.md#la-regle), [La question à se poser](../../knowledge/qualite.md#la-question-a-se-poser)

### « Shift-left et shift-right : qu'est-ce que ça change concrètement pour un QA ? Teste-t-on en production ? »

**En clair.** ada, la PO, écrit « le code promo est valable un mois ». Si je demande au cadrage « un mois calendaire ou 30 jours ? », ça coûte cinq minutes ; si je le découvre en test, une semaine de correction. Ça, c'est tester plus tôt (shift-left) ; regarder ce qui se passe vraiment en production, c'est tester plus tard (shift-right).

- Le <span class="term" data-term="shift-left">shift-left</span> change le moment où j'interviens : je pose mes questions de test pendant le cadrage, quand une ambiguïté coûte cinq minutes et pas une semaine de correction, et je relis les tests unitaires des développeurs.
- Le <span class="term" data-term="shift-right">shift-right</span> part du constat qu'aucun environnement de test ne ressemble à la production : je regarde les erreurs remontées par la supervision et je propose des <span class="term" data-term="synthetic-monitoring">tests synthétiques</span> sur les parcours critiques.
- Oui, on teste en production, avec des règles : comptes de test dédiés, analyse canary, changements risqués derrière un <span class="term" data-term="feature-flag">feature flag</span> ouvert d'abord à 5 % des clients.
- Entre les deux, le test pendant le sprint reste nécessaire : les deux approches l'entourent, elles ne le remplacent pas.

**La phrase à éviter** : « Shift-left, ça veut dire que les développeurs testent à la place du QA. » Je décris ma propre disparition, alors que le shift-left change le moment où j'interviens, pas mon rôle.

**Ma réponse en 30 secondes** :

> « Le shift-left change le moment où j'interviens : je pose mes questions de test pendant le cadrage, quand une ambiguïté comme « valable un mois » coûte cinq minutes au lieu d'une semaine, et je relis les tests unitaires des développeurs. Le shift-right part du constat qu'aucun environnement de test ne ressemble à la production : je regarde les erreurs remontées par la supervision et je propose des tests synthétiques sur les parcours critiques. Oui, on teste en production, avec des règles : comptes de test dédiés, et changements risqués derrière un feature flag ouvert d'abord à 5 % des clients, par exemple. Les deux approches entourent le test pendant le sprint, elles ne le remplacent pas. »

**À relire** : [Shift-left et shift-right](../../knowledge/qualite.md#shift-left-et-shift-right-quand-tester), [Tester en production](../../knowledge/livraison.md#tester-en-production), [Tests synthétiques](../../knowledge/qualite.md#tests-synthetiques), [Feature flags : Unleash](../../knowledge/outils.md#feature-flags-unleash)

## Techniques de conception de tests

### « Comment choisis-tu les valeurs à tester pour un champ de saisie ? »

**En clair.** Le formulaire d'inscription d'acme.example accepte les âges de 18 à 65 ans inclus. Je ne teste pas 30, 31 et 32 : ils se comportent tous pareil. Les bugs se cachent aux bords, donc je teste 17, 18, 19 et 64, 65, 66.

- Je découpe les entrées en <span class="term" data-term="equivalence-partitioning">partitions d'équivalence</span>, valides et invalides, et je prends une valeur par partition.
- J'ajoute les <span class="term" data-term="boundary-value">valeurs limites</span> avec la méthode à trois valeurs (ISTQB Foundation v4.0, 2023) : pour « 18 à 65 ans inclus », je teste 17, 18, 19 et 64, 65, 66.
- J'ajoute les cas que les règles n'énoncent jamais : vide, espaces, zéro, décimal, texte très long, accents ; pour une date, le changement d'heure, le 29 février et le fuseau.
- Je vérifie la règle côté serveur, en envoyant la valeur directement à l'API, et je vérifie le message d'erreur, pas seulement le refus.
- Pour aller plus loin, le test par propriétés (QuickCheck, 2000 ; Hypothesis en Python) génère des centaines de valeurs par partition.

**La phrase à éviter** : « Je teste une valeur valide et une valeur invalide. » Je rate l'erreur la plus fréquente, un « plus grand que » au lieu d'un « plus grand ou égal », qui refuse justement les clients de 18 ans.

**Ma réponse en 30 secondes** :

> « Je découpe d'abord les entrées en groupes qui se comportent pareil, les partitions d'équivalence, valides et invalides, et je prends une valeur par groupe. Puis j'ajoute les valeurs limites : pour « 18 à 65 ans inclus », je teste 17, 18, 19 et 64, 65, 66, parce qu'une erreur de comparaison se voit là. J'ajoute ce que la règle ne dit jamais : vide, espaces, décimal, texte très long, et pour une date le 29 février ou le changement d'heure. Je vérifie la règle côté serveur en envoyant la valeur directement à l'API, car l'interface peut être contournée. Et je regarde le message d'erreur, pas seulement le refus. »

**À relire** : [Partitions d'équivalence et valeurs limites](../../knowledge/conception-tests.md#partitions-dequivalence-et-valeurs-limites), [Test par propriétés](../../knowledge/conception-tests.md#test-par-proprietes-property-based-testing)

### « Comment testes-tu une règle métier avec beaucoup de conditions, ou un objet qui change d'état ? »

**En clair.** Sur la boutique, la livraison est gratuite si le client est abonné ou si le panier dépasse 50 euros, sauf pour l'outre-mer. Trois conditions font huit combinaisons, et la story n'en décrit que cinq. Une table de décision montre les trois oubliées avant qu'un client ne les trouve.

- Quand plusieurs conditions se combinent, je fais une <span class="term" data-term="decision-table">table de décision</span> : une colonne par combinaison, l'action attendue en bas. Elle montre les combinaisons oubliées, que je fais trancher par le PO.
- Quand un objet a un cycle de vie (commande, abonnement), je dessine ses <span class="term" data-term="state-machine">états</span> et je teste chaque <span class="term" data-term="state-transition">transition</span> autorisée, puis les transitions interdites.
- Exemple : rembourser deux fois une commande doit renvoyer une erreur et laisser l'état intact en base, pas seulement renvoyer un code d'erreur.

**La phrase à éviter** : « Je teste les cas décrits dans la story. » Les combinaisons que personne n'a écrites partent en production sans décision, et c'est souvent là qu'est le bug.

**Ma réponse en 30 secondes** :

> « Quand plusieurs conditions se combinent, je fais une table de décision : une colonne par combinaison, l'action attendue en bas. Par exemple, abonné, panier au-dessus de 50 euros, outre-mer : trois conditions, huit colonnes, et je fais trancher par le PO celles que la story n'a pas prévues. Quand un objet a un cycle de vie, comme une commande, je dessine ses états, payée, expédiée, remboursée, et je teste chaque passage autorisé puis les passages interdits. Rembourser deux fois une commande doit renvoyer une erreur et laisser la base intacte, et je le vérifie en base, pas seulement dans la réponse. Pour une règle à une seule condition, je ne sors pas de table : deux tests suffisent. »

**À relire** : [Table de décision](../../knowledge/conception-tests.md#table-de-decision), [Transitions d'état](../../knowledge/conception-tests.md#transitions-detat), [Quelle technique pour quelle règle](../../knowledge/conception-tests.md#quelle-technique-pour-quelle-regle)

### « Comment testes-tu beaucoup de combinaisons sans toutes les tester ? »

**En clair.** La boutique tourne sur 4 navigateurs, en 3 langues, avec 3 moyens de paiement et 2 types de compte : 72 combinaisons, impossible à tout rejouer à chaque release. Le test par paires choisit une douzaine de cas où chaque couple de valeurs (Safari et PayPal, anglais et compte pro) apparaît au moins une fois.

- Je compte d'abord : 4 navigateurs, 3 langues, 3 moyens de paiement et 2 types de compte font déjà 72 combinaisons.
- J'utilise le <span class="term" data-term="pairwise-testing">test par paires</span> : un outil comme PICT génère une douzaine de cas où chaque couple de valeurs apparaît au moins une fois.
- Je m'appuie sur Kuhn, Wallace et Gallo (IEEE TSE, 2004) : sur les systèmes étudiés, la plupart des défauts venaient d'un ou deux paramètres. [À prendre avec précaution : mesuré sur peu de systèmes, rien de garanti pour un produit donné.]
- J'ajoute à la main les combinaisons que je sais risquées, et je garde l'exhaustif pour les paramètres où une erreur coûterait très cher.

**La phrase à éviter** : « Je teste toutes les combinaisons pour être sûr. » Je passe des jours sur 72 cas presque identiques, et je n'ai plus de temps pour les cas vraiment risqués.

**Ma réponse en 30 secondes** :

> « Je commence par compter : 4 navigateurs, 3 langues, 3 moyens de paiement et 2 types de compte font déjà 72 combinaisons. J'utilise le test par paires : un outil comme PICT génère une douzaine de cas où chaque couple de valeurs apparaît au moins une fois. Une étude de Kuhn, Wallace et Gallo (2004) montre que, sur les systèmes étudiés, la plupart des défauts venaient d'un ou deux paramètres, mais ce n'est pas une garantie pour mon produit. J'ajoute à la main les combinaisons que je sais risquées, comme Safari avec le paiement en trois fois. Et pour un paramètre où une erreur coûte très cher, je garde l'exhaustif. »

**À relire** : [Test par paires (pairwise)](../../knowledge/conception-tests.md#test-par-paires-pairwise), [Quelle technique pour quelle règle](../../knowledge/conception-tests.md#quelle-technique-pour-quelle-regle)

### « Pratiques-tu le TDD ? Comment modifies-tu un code legacy sans tests ? »

**En clair.** grace doit modifier le calcul de TVA d'un vieux module qui n'a aucun test. Si elle change le code directement, elle ne saura pas ce qu'elle a cassé. Elle fige d'abord ce que le code fait aujourd'hui avec quelques tests, puis elle change.

- Je pratique le TDD quand la règle est claire : un test rouge, le code minimal pour le passer au vert, puis le nettoyage (Kent Beck, « Test-Driven Development: By Example », 2002). Quand la règle est floue, je fais d'abord un essai jetable.
- Sur du code legacy, je cherche un point de test, je crée un seam minimal (passer l'horloge en paramètre par exemple), je fige le comportement actuel par des tests de caractérisation (Michael Feathers, 2004), puis je change.

**La phrase à éviter** : « Je n'ai pas le temps de faire du TDD, j'écris les tests après. » Le recruteur entend des tests écrits pour passer, jamais vus en échec, qui ne prouvent donc rien.

**Ma réponse en 30 secondes** :

> « Je pratique le TDD quand la règle est claire : j'écris un test qui échoue, le code minimal pour le faire passer, puis je nettoie, c'est le cycle décrit par Kent Beck (2002). Quand la règle est floue, je fais d'abord un essai jetable pour comprendre, puis je reprends proprement. Sur du code ancien sans tests, comme un calcul de TVA, je crée d'abord un point d'accroche minimal, par exemple passer l'horloge en paramètre. Je fige ensuite le comportement actuel avec des tests de caractérisation, qui décrivent ce que fait le code, même s'il a tort (Michael Feathers, 2004). Une fois ce filet en place, je change le code. »

**À relire** : [TDD en pratique](../../knowledge/conception-tests.md#tdd-en-pratique), [Tests de caractérisation et golden master](../../knowledge/conception-tests.md#tests-de-caracterisation-et-golden-master)

## Test exploratoire, bugs et triage

### « Qu'est-ce que le test exploratoire, et comment le rends-tu sérieux ? »

**En clair.** Avant la sortie du nouveau panier, je me donne une heure avec une consigne d'une phrase : « explorer le panier avec un réseau lent pour découvrir les doubles commandes ». Ce n'est pas cliquer au hasard : chaque chose que je vois guide mon test suivant, et je note tout.

- C'est apprendre le produit, concevoir des tests et les exécuter en même temps, en laissant chaque observation orienter le test suivant. Ce n'est pas cliquer au hasard.
- Je donne à chaque session une <span class="term" data-term="test-charter">charte</span> d'une phrase et une durée fixe : c'est le Session-Based Test Management de Jonathan Bach (2000), avec le modèle « Explorer ... avec ... pour découvrir ... » d'Elisabeth Hendrickson (« Explore It! », 2013).
- Je note ce que j'ai couvert, les bugs, les questions ; un débrief de dix minutes décide de la suite, et les trouvailles utiles deviennent des tests automatisés.
- Les tests automatisés vérifient ce qu'on sait déjà, l'exploratoire trouve ce qu'on ne savait pas (testing vs checking, James Bach et Michael Bolton, 2013).

**La phrase à éviter** : « L'exploratoire, c'est ce qu'on fait quand on n'a pas le temps d'écrire des cas de test. » Je le présente comme du test au hasard, et le recruteur pense que je n'ai pas de méthode.

**Ma réponse en 30 secondes** :

> « Le test exploratoire, c'est apprendre le produit, concevoir des tests et les exécuter en même temps, en laissant chaque observation guider le test suivant. Pour le rendre sérieux, je donne à chaque session une charte d'une phrase et une durée fixe, par exemple « explorer le panier avec un réseau lent pour découvrir les doubles commandes », pendant une heure. Je note ce que j'ai couvert, les bugs et les questions, puis un débrief de dix minutes décide de la suite. Les trouvailles utiles deviennent des tests automatisés. Les tests automatisés vérifient ce qu'on sait déjà, l'exploratoire trouve ce qu'on ne savait pas. »

**À relire** : [Session et charte (SBTM)](../../knowledge/conception-tests.md#session-et-charte-sbtm), [SFDIPOT : trouver des idées de test](../../knowledge/conception-tests.md#sfdipot-trouver-des-idees-de-test), [Tester ou vérifier](../../knowledge/conception-tests.md#tester-ou-verifier-testing-vs-checking)

### « Comment écris-tu un bon rapport de bug ? »

**En clair.** ada lit mon ticket à 9 h entre deux réunions. Si le titre dit « bug panier », elle doit venir me demander ; s'il dit « le total ignore le code promo quand le panier contient un article soldé », elle sait quoi, où et quand. Un bon rapport se lit en trente secondes et se reproduit en cinq minutes.

- Un bon rapport se lit en trente secondes et se reproduit en cinq minutes : un titre qui dit quoi, où et dans quelle condition.
- Je cherche d'abord la <span class="term" data-term="minimal-reproduction">reproduction minimale</span>, et j'isole le côté client ou serveur en regardant la réponse de l'API.
- J'écris des <span class="term" data-term="reproduction-steps">étapes de reproduction</span> numérotées avec les données exactes, l'attendu et l'obtenu sans deviner la cause, l'environnement, et une preuve (trace, capture, <span class="term" data-term="correlation-id">identifiant de corrélation</span>) nettoyée de ses secrets.
- Je propose une sévérité et je décris l'impact utilisateur ; les champs suivent la norme ISO/IEC/IEEE 29119-3 (2013, qui remplace IEEE 829).

**La phrase à éviter** : « Ça ne marche pas, voir capture. » Le développeur passe une heure à deviner les données et l'environnement, puis ferme le ticket en « non reproductible ».

**Ma réponse en 30 secondes** :

> « Je vise un rapport qui se lit en trente secondes et se reproduit en cinq minutes. Je cherche d'abord la reproduction minimale, et je regarde la réponse de l'API pour savoir si le problème vient du serveur ou de l'écran. Le titre dit quoi, où et dans quelle condition, par exemple « le total ignore le code promo quand le panier contient un article soldé ». Ensuite viennent des étapes numérotées avec les données exactes, l'attendu et l'obtenu sans deviner la cause, l'environnement, et une preuve comme l'identifiant de la requête, nettoyée de ses secrets. Je propose une sévérité et je décris l'impact pour l'utilisateur. »

**À relire** : [Le rapport de bug](../../knowledge/conception-tests.md#le-rapport-de-bug), [Scénario enregistré (Playwright Codegen)](../../knowledge/conception-tests.md#scenario-enregistre-playwright-codegen), [Relier les signaux entre eux](../../knowledge/observabilite.md#relier-les-signaux-entre-eux)

### « Comment débogues-tu un bug que tu ne sais pas reproduire ? »

**En clair.** Un client sur cent voit sa commande en double, et je n'y arrive pas sur mon poste. Plutôt que de cliquer au hasard, je compare les commandes en double aux commandes normales : même navigateur ? même heure ? même version ? La différence montre la piste.

- Je rassemble les faits (logs, trace, heure, version, compte) et je cherche ce qui distingue les cas qui échouent de ceux qui passent.
- Je teste une hypothèse à la fois, je réduis l'entrée, et j'écris un test qui reproduit le bug avant toute correction.
- Si le bug est apparu entre deux versions, `git bisect` trouve le commit en quelques essais.

**La phrase à éviter** : « Je le marque non reproductible et j'attends qu'il revienne. » Le bug reste en production et revient au pire moment, sans plus d'informations qu'avant.

**Ma réponse en 30 secondes** :

> « Je rassemble d'abord les faits : logs, trace, heure, version, compte concerné. Puis je cherche ce qui distingue les cas qui échouent de ceux qui passent, par exemple toutes les commandes en double viennent d'un réseau mobile lent. Je teste une seule hypothèse à la fois et je réduis l'entrée jusqu'au cas le plus simple. Si le bug est apparu entre deux versions, git bisect trouve le commit fautif en quelques essais. Et j'écris un test qui reproduit le bug avant toute correction, pour prouver que la correction marche. »

**À relire** : [Déboguer méthodiquement](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement), [Lire un échec : du rouge à la cause](../../knowledge/qualite.md#lire-un-echec-du-rouge-a-la-cause)

### « Quelle différence entre sévérité et priorité, et comment se passe un triage ? »

**En clair.** Une faute dans le nom de la marque sur la page d'accueil n'empêche personne d'acheter : peu sévère, mais on la corrige aujourd'hui. Un plantage d'un écran d'archivage utilisé une fois par an est grave, mais peut attendre. La sévérité mesure l'impact, la priorité dit quand on corrige.

- La <span class="term" data-term="bug-severity">sévérité</span> est un constat d'impact que je propose ; la <span class="term" data-term="bug-priority">priorité</span> est une décision d'urgence que prend le PO, selon les utilisateurs touchés, un <span class="term" data-term="workaround">contournement</span>, une date ou une obligation légale.
- Les deux divergent : une faute dans le nom de la marque sur la page d'accueil est peu sévère mais prioritaire ; un plantage d'un écran d'archivage utilisé une fois par an est sévère mais peut attendre.
- Le <span class="term" data-term="bug-triage">triage</span> est court et régulier : chaque bug en sort corrigé maintenant, planifié ou fermé, avec la raison écrite dans le ticket.

**La phrase à éviter** : « Un bug critique est toujours prioritaire. » Je confonds les deux, et je pousse l'équipe à corriger ce qui fait peur plutôt que ce qui gêne vraiment les clients.

**Ma réponse en 30 secondes** :

> « La sévérité, c'est l'impact du bug, et c'est moi qui la propose. La priorité, c'est l'urgence de la correction, et c'est le PO qui la décide, selon le nombre d'utilisateurs touchés, l'existence d'un contournement, une date ou une obligation légale. Les deux divergent souvent : une faute dans le nom de la marque sur la page d'accueil est peu sévère mais prioritaire, un plantage d'un écran utilisé une fois par an est sévère mais peut attendre. Le triage est une réunion courte et régulière d'où chaque bug sort corrigé maintenant, planifié ou fermé. La raison est écrite dans le ticket, pour qu'on ne refasse pas le débat. »

**À relire** : [Sévérité et priorité](../../knowledge/conception-tests.md#severite-et-priorite), [Triage et politique zéro bug](../../knowledge/conception-tests.md#triage-et-politique-zero-bug)

## Automatisation et architecture des tests

### « Comment choisis-tu ce qu'il faut automatiser ? »

**En clair.** Le test de fumée tourne à chaque déploiement, vingt fois par semaine : l'automatiser rapporte vite. Juger si un nouvel écran est agréable à lire demande un humain, et une page qui change chaque semaine casserait le test chaque semaine. J'automatise ce qui est fréquent, risqué et stable.

- J'automatise ce qui sera exécuté souvent, ce qui protège un risque élevé et ce qui est stable : test de fumée à chaque déploiement, <span class="term" data-term="regression">régressions</span> des règles métier, calculs fastidieux.
- Je garde au manuel ce qui demande du jugement (ergonomie, lisibilité), ce qui change chaque semaine, et ce qui n'arrivera qu'une fois.
- Je classe avec une grille simple (fréquence, risque, stabilité, coût) et je choisis toujours le niveau le plus bas : automatiser ne veut pas dire E2E. Brian Marick le résume dans « When Should a Test Be Automated? » (1998).
- Un test automatisé est du code qu'on maintient : s'il coûte plus qu'il ne rapporte, c'est une dette.

**La phrase à éviter** : « J'automatise tout ce que je peux. » Je crée des centaines de tests à maintenir, dont certains ne rapportent rien, et la suite devient une dette.

**Ma réponse en 30 secondes** :

> « J'automatise ce qui sera exécuté souvent, ce qui protège un risque élevé et ce qui est stable, comme le test de fumée à chaque déploiement ou les règles de calcul des prix. Je garde au manuel ce qui demande du jugement, comme l'ergonomie, ce qui change chaque semaine, et ce qui n'arrivera qu'une fois. Je classe les candidats avec une grille simple : fréquence, risque, stabilité, coût. Automatiser ne veut pas dire E2E : je choisis toujours le niveau le plus bas qui suffit. Un test automatisé est du code qu'on maintient, donc s'il coûte plus qu'il ne rapporte, je le supprime. »

**À relire** : [Choisir le bon niveau de test](../../knowledge/qualite.md#choisir-le-bon-niveau-de-test), [Tester ou vérifier](../../knowledge/conception-tests.md#tester-ou-verifier-testing-vs-checking), [Les familles de suites de test](../../knowledge/qualite.md#les-familles-de-suites-de-test), [Choisir ce qu'on automatise](../../knowledge/qualite.md#choisir-ce-quon-automatise)

### « Comment structures-tu une suite E2E Playwright pour qu'elle reste maintenable ? »

**En clair.** Le designer renomme le bouton « Payer » en « Valider ma commande ». Si le sélecteur, le chemin qui retrouve le bouton dans la page, est copié dans 60 tests, je modifie 60 fichiers ; s'il vit dans un seul Page Object, une classe qui décrit la page, j'en modifie un. Je sépare ce que le test veut dire de la façon de cliquer.

- Je sépare l'intention du test de la mécanique : les scénarios lisent comme une phrase métier, les <span class="term" data-term="selector">sélecteurs</span> vivent dans des <span class="term" data-term="page-object">Page Objects</span> (Martin Fowler, 2013).
- Je cible les éléments par rôle et libellé (`getByRole`), plus stables que le CSS, avec l'<span class="term" data-term="auto-wait">attente automatique</span> au lieu des pauses fixes.
- Je prépare l'état par des <span class="term" data-term="test-fixture">fixtures</span> : un utilisateur créé par l'API, une session connectée une fois et réutilisée avec <span class="term" data-term="storage-state">storageState</span>.
- Chaque test crée ses données et ne dépend d'aucun autre, donc la suite tourne en parallèle ; je mesure la durée avant et après.

**La phrase à éviter** : « J'enregistre les scénarios avec l'enregistreur et je les rejoue. » J'obtiens des sélecteurs fragiles copiés partout et des tests qui dépendent les uns des autres, que personne ne veut maintenir.

**Ma réponse en 30 secondes** :

> « Je sépare l'intention du test de la mécanique : le scénario se lit comme une phrase métier, et les sélecteurs vivent dans des Page Objects. Je cible les éléments par rôle et libellé, avec getByRole, plus stable que le CSS, et je laisse Playwright attendre tout seul au lieu de mettre des pauses fixes. Je prépare l'état par des fixtures : l'utilisateur est créé par l'API, et la session est connectée une fois puis réutilisée avec storageState. Chaque test crée ses propres données et ne dépend d'aucun autre, donc la suite tourne en parallèle. Je mesure la durée avant et après, pour prouver le gain. »

**À relire** : [Le vocabulaire des tests](../../knowledge/qualite.md#le-vocabulaire-des-tests), [Playwright, Cypress, Selenium](../../knowledge/outils.md#playwright-cypress-selenium), [Paralléliser sans casser](../../knowledge/qualite.md#paralleliser-sans-casser), [Le vocabulaire de l'authentification dans les tests](../../knowledge/qualite.md#le-vocabulaire-de-lauthentification-dans-les-tests), [Structurer une suite E2E maintenable](../../knowledge/qualite.md#structurer-une-suite-e2e-maintenable)

### « Appliques-tu SOLID et DRY à un framework de test ? DRY ou DAMP dans les tests ? »

**En clair.** Si le sélecteur du bouton de connexion est copié dans 50 tests, un changement d'écran casse 50 fichiers : là, je factorise (DRY, ne pas se répéter). Mais si chaque test cache ses données dans des fonctions partagées, plus personne ne voit ce qu'il vérifie : là, je préfère des tests lisibles, quitte à répéter (DAMP).

- Côté mécanique, je suis strict sur <span class="term" data-term="dry">DRY</span> : un sélecteur vit dans un seul Page Object, la connexion et la création de données dans des fixtures.
- Responsabilité unique : un Page Object manipule sa page, il ne décide pas si le test est réussi. Les fixtures appliquent l'inversion des dépendances : le test demande un panier rempli, il ne sait pas comment on le crée.
- Côté scénario, je préfère <span class="term" data-term="damp">DAMP</span> : les données et l'attendu restent visibles dans le test, quitte à répéter (Jay Fields, 2014 ; « Software Engineering at Google », 2020).
- J'évite une `BasePage` de 800 lignes dont tout hérite : je compose des composants de page.

**La phrase à éviter** : « Je factorise tout, zéro duplication dans les tests. » Les tests deviennent illisibles, et quand l'un d'eux échoue, il faut ouvrir cinq fichiers pour comprendre ce qu'il attendait.

**Ma réponse en 30 secondes** :

> « Je distingue la mécanique du scénario. Sur la mécanique, je suis strict sur DRY : un sélecteur vit dans un seul Page Object, la connexion et la création de données dans des fixtures. Un Page Object manipule sa page mais ne décide pas si le test est réussi, c'est la responsabilité unique, et le test demande un panier rempli sans savoir comment on le crée. Dans le scénario, je préfère DAMP : les données et l'attendu restent visibles dans le test, même si ça répète un peu. Et j'évite une classe de base de 800 lignes dont tout hérite : je compose de petits composants de page. »

**À relire** : [DAMP plutôt que DRY dans les tests](../../knowledge/conception-tests.md#damp-plutot-que-dry-dans-les-tests), [SOLID](../../knowledge/principes-conception.md#solid), [DRY, WET et AHA](../../knowledge/principes-conception.md#dry-wet-et-aha), [Structurer une suite E2E maintenable](../../knowledge/qualite.md#structurer-une-suite-e2e-maintenable)

### « Mock, stub ou fake : quelle différence, et quand mocker ? École de Londres ou de Detroit ? »

**En clair.** Mon service de commandes appelle un service de paiement externe. Un stub répond « paiement accepté » sans rien vérifier, un mock vérifie que l'appel a bien eu lieu, un fake est une vraie petite version qui marche, comme une base en mémoire. Je ne remplace que ce qui est lent ou hors de mon contrôle.

- Un stub renvoie une réponse préparée, un mock vérifie qu'un appel a eu lieu, un fake est une implémentation simplifiée qui marche (une base en mémoire).
- Par défaut je garde les voisins vrais et je vérifie le résultat (école de Detroit) ; je remplace seulement ce qui est lent ou hors de mon contrôle : réseau, horloge, service tiers.
- Je mocke quand l'échange est le comportement (« un e-mail est envoyé »), et je sais qu'un mock écrit à la main ment le jour où le partenaire change : le test de contrat comble ce trou.

**La phrase à éviter** : « Je mocke toutes les dépendances pour isoler l'unité. » Les tests restent verts alors que le vrai partenaire a changé son format, et je ne le découvre qu'en production.

**Ma réponse en 30 secondes** :

> « Un stub renvoie une réponse préparée, un mock vérifie qu'un appel a eu lieu, et un fake est une version simplifiée qui fonctionne, comme une base en mémoire. Par défaut je garde les vrais voisins et je vérifie le résultat, c'est l'école de Detroit. Je remplace seulement ce qui est lent ou hors de mon contrôle : le réseau, l'horloge, un service tiers comme le paiement. Je mocke quand l'échange est le comportement attendu, par exemple « un e-mail de confirmation est envoyé ». Mais un mock écrit à la main ment le jour où le partenaire change, donc je le complète par un test de contrat. »

**À relire** : [Double de test](../../knowledge/qualite.md#double-de-test-mock-stub-fake), [Écoles de Londres et de Detroit](../../knowledge/qualite.md#ecoles-de-londres-et-de-detroit-isoler-ou-non-lunite), [Le problème des mocks écrits à la main](../../knowledge/qualite.md#le-probleme-des-mocks-ecrits-a-la-main)

### « Comment gères-tu les données de test ? Quel pattern pour des données lisibles ? »

**En clair.** Deux tests utilisent le même client « ada » : l'un vide son panier pendant que l'autre paie, et les deux échouent au hasard. Si chaque test crée son propre client, par exemple « ada-7f3a », ils ne se gênent plus. Chaque test fabrique ce dont il a besoin, et rien de plus.

- Chaque test crée ses propres <span class="term" data-term="test-data">données de test</span>, juste ce dont il a besoin, par l'API ou en base, jamais en cliquant dans l'interface, et les nettoie.
- Je les rends uniques avec un suffixe pour que les tests tournent en parallèle ; le jeu de référence partagé reste en lecture seule.
- J'utilise un Test Data Builder (Nat Pryce, 2007), comme `an_order().paid().build()` : des valeurs par défaut valides, le test ne précise que ce qui compte pour lui.
- Des données venues de la production passent toujours par une <span class="term" data-term="data-anonymization">anonymisation</span>.

**La phrase à éviter** : « On a un jeu de données de recette partagé que tout le monde utilise. » Un test modifie une donnée, un autre échoue le lendemain, et personne ne sait pourquoi.

**Ma réponse en 30 secondes** :

> « Chaque test crée ses propres données, juste ce dont il a besoin, par l'API ou en base, jamais en cliquant dans l'interface, et il les nettoie. Je les rends uniques avec un suffixe, comme « ada-7f3a », pour que les tests tournent en parallèle sans se marcher dessus. Le jeu de référence partagé reste en lecture seule. Pour la lisibilité, j'utilise un Test Data Builder, par exemple an_order().paid().build() : il met des valeurs par défaut valides, et le test ne précise que ce qui compte pour lui. Et les données venues de la production passent toujours par une anonymisation. »

**À relire** : [Données de test : Builder, Object Mother, isolation](../../knowledge/conception-tests.md#donnees-de-test-builder-object-mother-isolation), [Builder (monteur)](../../knowledge/design-patterns.md#builder-monteur)

### « Comment traites-tu un test instable (flaky) ? Comment accélères-tu une suite E2E trop lente ? »

**En clair.** Le test de paiement échoue une fois sur dix, sans aucun changement de code. Au bout de trois semaines, l'équipe relance la CI sans lire le rouge, et le jour où il signale un vrai bug, personne ne le voit. Un test instable apprend à toute l'équipe à ignorer les alertes.

- Un <span class="term" data-term="flaky-test">test instable</span> est plus dangereux qu'un test absent : l'équipe apprend à ignorer le rouge.
- Je mesure son taux d'échec, je le mets en <span class="term" data-term="test-quarantine">quarantaine</span> avec un ticket et un responsable (Martin Fowler, « Eradicating Non-Determinism in Tests », 2011), puis je cherche la cause dans la trace : attente fixe, données partagées, ordre des tests, service tiers lent, ou vrai bug de concurrence.
- Un `sleep` ou des relances automatiques cachent le problème, et parfois un vrai bug.
- Pour une suite lente, je découpe en <span class="term" data-term="test-shard">shards</span> par compte et par tag, je prépare l'état par l'API, et je descends les vérifications qui n'ont rien à faire en E2E.

**La phrase à éviter** : « J'ajoute un sleep ou trois relances automatiques. » Le test redevient vert, mais je cache la cause, qui est parfois un vrai bug de concurrence que les clients verront.

**Ma réponse en 30 secondes** :

> « Un test instable est plus dangereux qu'un test absent, parce que l'équipe apprend à ignorer le rouge. Je mesure d'abord son taux d'échec, puis je le mets en quarantaine avec un ticket et un responsable, pour qu'il ne bloque plus la CI sans être oublié. Je cherche la cause dans la trace : attente fixe, données partagées, ordre des tests, service tiers lent, ou vrai bug de concurrence. Je n'ajoute ni pause ni relance, qui cachent le problème. Pour une suite trop lente, je la découpe en morceaux qui tournent en parallèle, je prépare l'état par l'API, et je descends au niveau API les vérifications qui n'ont rien à faire en E2E. »

**À relire** : [Stratégie face à un test instable](../../knowledge/qualite.md#strategie-face-a-un-test-instable), [Causes d'instabilité qui ne sont pas des bugs de test](../../knowledge/qualite.md#causes-dinstabilite-qui-ne-sont-pas-des-bugs-de-test), [Outils de diagnostic](../../knowledge/qualite.md#outils-de-diagnostic-ce-quils-montrent-vraiment), [Paralléliser sans casser](../../knowledge/qualite.md#paralleliser-sans-casser), [Mettre en quarantaine sans bloquer](../../knowledge/qualite.md#mettre-en-quarantaine-sans-bloquer), [La carte des sources de non-déterminisme](../../knowledge/determinisme.md#la-carte-des-sources), [Journaliser la graine](../../knowledge/determinisme.md#journaliser-la-graine-pour-rejouer-un-echec)

## Tests d'API, de contrat et de performance

### « Comment testes-tu une API REST ? »

**En clair.** Sur l'API de commandes, ada demande la commande 1043 avec son jeton et reçoit celle de grace, adresse comprise. La réponse est un beau 200 avec le bon schéma, et pourtant c'est la faille la plus grave des API. Tester une API, c'est surtout tester qui a le droit de voir quoi.

- Pour chaque endpoint : le cas nominal (statut, contenu, schéma), puis les erreurs client paramétrées, chacune avec un `4xx` précis et jamais un `500`.
- Je passe beaucoup de temps sur les autorisations : sans jeton, jeton expiré, et surtout la ressource d'un autre utilisateur, la faille <span class="term" data-term="bola">BOLA</span>, première de l'OWASP API Security Top 10 (édition 2023).
- Je vérifie les effets de bord en relisant la ressource ou la base, et je valide les réponses contre le fichier <span class="term" data-term="openapi">OpenAPI</span> s'il existe.
- Pour un `POST` rejoué (double clic, nouvelle tentative réseau), je vérifie qu'une <span class="term" data-term="idempotency-key">clé d'idempotence</span> évite le doublon.

**La phrase à éviter** : « Je vérifie que chaque endpoint répond 200 avec le bon JSON. » Je ne teste que le cas heureux, et je laisse passer un client qui lit les commandes des autres.

**Ma réponse en 30 secondes** :

> « Pour chaque endpoint, je teste le cas nominal, le statut, le contenu et le schéma, puis les erreurs client, chacune avec un code 4xx précis et jamais un 500. Je passe beaucoup de temps sur les autorisations : sans jeton, jeton expiré, et surtout la ressource d'un autre utilisateur, la faille BOLA, première du classement OWASP API Security de 2023. Par exemple, je demande la commande de grace avec le jeton d'ada, et j'attends un refus. Je vérifie aussi les effets de bord en relisant la ressource ou la base. Et pour un POST rejoué après un double clic, je vérifie qu'une clé d'idempotence évite la commande en double. »

**À relire** : [Tester une API REST](../../knowledge/api-rest-async.md#tester-une-api-rest), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse), [Les méthodes HTTP](../../knowledge/api-rest-async.md#les-methodes-http), [Les failles les plus courantes des API](../../knowledge/securite.md#les-failles-les-plus-courantes-des-api), [Simuler un tiers en erreur ou lent](../../knowledge/qualite.md#simuler-un-tiers-en-erreur-ou-lent)

### « Comment testes-tu un traitement asynchrone sans `sleep` fixe ? »

**En clair.** Après une commande, un service envoie la facture par e-mail quelques secondes plus tard. Si mon test attend 5 secondes fixes, il échoue en CI les jours lents et perd 5 secondes les jours rapides. J'attends la condition (« la facture existe »), avec un délai maximum.

- J'attends une condition avec un délai maximal (le message est traité, la ligne existe) au lieu d'une pause fixe qui est soit trop courte en CI, soit trop longue partout.
- Je teste aussi le message reçu deux fois (le consommateur doit être idempotent) et le message en échec qui part dans la file des messages morts.

**La phrase à éviter** : « J'ajoute un sleep de 10 secondes pour être tranquille. » La suite ralentit de minutes entières, et elle échoue quand même le jour où la CI est plus lente.

**Ma réponse en 30 secondes** :

> « Je n'attends jamais un temps fixe : j'attends une condition, avec un délai maximum. Par exemple, après une commande, je vérifie toutes les demi-secondes que la facture existe, et j'abandonne au bout de 30 secondes, ce sont des valeurs d'exemple. Une pause fixe est soit trop courte en CI, soit trop longue partout. Je teste aussi le message reçu deux fois : le consommateur doit être idempotent, c'est-à-dire ne pas envoyer deux factures. Et je vérifie qu'un message en échec part bien dans la file des messages morts, où quelqu'un pourra le reprendre. »

**À relire** : [Tester l'asynchrone](../../knowledge/api-rest-async.md#tester-lasynchrone), [Idempotence](../../knowledge/architecture.md#idempotence)

### « Qu'est-ce qu'un test de contrat, et quand l'utiliser plutôt qu'un E2E ? »

**En clair.** L'équipe team-core renomme le champ total en amount dans l'API de commandes, et l'appli mobile de l'équipe team-shop affiche « 0 euro ». Un test de contrat, rejoué dans la CI de team-core, aurait fait échouer sa MR avant la fusion. Il vérifie que deux services se comprennent encore, sans tout déployer.

- Le <span class="term" data-term="contract-test">test de contrat</span> répond à une question : le consommateur et le fournisseur se comprennent-ils encore ?
- Avec un <span class="term" data-term="consumer-driven-contract">contrat piloté par le consommateur</span> (Ian Robinson, 2006), le consommateur décrit ce qu'il envoie et les champs dont il a besoin ; le contrat est rejoué dans la CI du fournisseur, dont la MR échoue s'il renomme un champ utilisé.
- C'est plus rapide et plus précis qu'un E2E qui demande tous les services déployés. Je l'utilise dès que deux équipes font évoluer deux services à des rythmes différents ; il ne vérifie pas la logique du fournisseur.

**La phrase à éviter** : « On a des E2E qui couvrent tous les services ensemble, ça suffit. » Ils demandent tout l'environnement déployé, tournent tard, et cassent sans dire quel champ a changé.

**Ma réponse en 30 secondes** :

> « Un test de contrat répond à une seule question : le consommateur et le fournisseur se comprennent-ils encore ? Avec un contrat piloté par le consommateur, l'appli mobile décrit ce qu'elle envoie et les champs dont elle a besoin. Ce contrat est rejoué dans la CI du fournisseur, donc si l'équipe de l'API renomme total en amount, sa MR échoue avant la fusion. C'est plus rapide et plus précis qu'un E2E qui demande tous les services déployés. Je l'utilise dès que deux équipes font évoluer deux services à des rythmes différents, mais il ne vérifie pas la logique du fournisseur, qui garde ses propres tests. »

**À relire** : [Tests de contrat et mocks d'API](../../knowledge/qualite.md#tests-de-contrat-et-mocks-dapi), [Le test de contrat](../../knowledge/qualite.md#le-test-de-contrat), [Détecter que le partenaire a changé](../../knowledge/qualite.md#detecter-que-le-partenaire-a-change)

### « Comment conçois-tu un test de performance ? »

**En clair.** Le PO demande « est-ce que le site tiendra le Black Friday ? ». Sans chiffre, je ne peux pas répondre ; avec « 500 commandes par minute, 95 % des réponses en moins de 500 ms » (chiffres d'exemple), le test donne un oui ou un non. Un test de performance commence par une question chiffrée.

- Je pars d'une question chiffrée : « tenons-nous 500 commandes par minute au pic, avec 95 % des réponses en moins de 500 ms ? » (chiffres d'exemple). Sans objectif, un test de performance produit des graphiques, pas une décision.
- Je choisis le type (<span class="term" data-term="load-test">charge</span>, <span class="term" data-term="stress-test">stress</span>, <span class="term" data-term="soak-test">endurance</span>, pic), puis un scénario réaliste : vrai mélange de parcours, temps de réflexion, données variées pour ne pas tout servir depuis un cache.
- Je fixe des seuils sur le <span class="term" data-term="p95">p95</span> et le taux d'erreur, car la moyenne cache les utilisateurs lents.
- Pendant le test je regarde le serveur (CPU, base, files) et je vérifie que le <span class="term" data-term="load-generator">générateur de charge</span> ne sature pas, sinon je mesure la mauvaise chose.

**La phrase à éviter** : « Je lance JMeter avec 1 000 utilisateurs et je regarde ce qui se passe. » J'obtiens des graphiques mais aucune décision, et souvent je mesure la limite de ma machine de test, pas celle du site.

**Ma réponse en 30 secondes** :

> « Je pars d'une question chiffrée, par exemple : « tenons-nous 500 commandes par minute au pic, avec 95 % des réponses en moins de 500 millisecondes ? ». Je choisis le type de test, charge, stress, endurance ou pic, puis un scénario réaliste : le vrai mélange de parcours, des temps de réflexion, et des données variées pour ne pas tout servir depuis un cache. Je fixe des seuils sur le p95, la durée sous laquelle passent 95 % des requêtes, et sur le taux d'erreur, parce que la moyenne cache les utilisateurs lents. Pendant le test, je surveille le serveur, et je vérifie que le générateur de charge ne sature pas, sinon je mesure la mauvaise chose. »

**À relire** : [Test de performance](../../knowledge/qualite.md#test-de-performance), [k6, JMeter, Locust](../../knowledge/outils.md#k6-jmeter-locust), [Latence p95](../../knowledge/observabilite.md#latence-p95)

### « Comment vérifies-tu en base l'effet d'un test ? Deux clients réservent la dernière place en même temps : que se passe-t-il ? »

**En clair.** Il reste une place pour un concert. ada et grace cliquent en même temps : chaque requête lit « 1 place », décide « c'est bon », écrit, et on vend deux billets pour une place. C'est une course (race condition : deux traitements qui se doublent), et seul un test qui envoie deux requêtes en parallèle la révèle.

- Je relis la base avec un compte en lecture seule, ou j'enveloppe mon test dans `BEGIN ... ROLLBACK` sur une base de test.
- Je cherche les incohérences avec des requêtes types : doublons avec `GROUP BY ... HAVING COUNT(*) > 1`, orphelins avec `LEFT JOIN ... IS NULL`.
- Pour la concurrence, j'envoie deux requêtes en parallèle et je vérifie qu'une seule réussit : le motif lire, décider, écrire laisse passer une <span class="term" data-term="race-condition">course</span>, un `UPDATE ... WHERE seats_left > 0` atomique ou une contrainte d'unicité l'empêche.

**La phrase à éviter** : « Je vérifie que l'écran affiche bien la réservation. » L'écran peut être juste alors que la base contient deux réservations pour la même place.

**Ma réponse en 30 secondes** :

> « Pour vérifier l'effet d'un test, je relis la base avec un compte en lecture seule, ou j'enveloppe le test dans une transaction annulée à la fin, sur une base de test. Je cherche les incohérences avec des requêtes types : les doublons avec un GROUP BY et un HAVING COUNT supérieur à un, les orphelins avec un LEFT JOIN qui ne trouve rien. Pour la dernière place, j'envoie deux requêtes en parallèle et je vérifie qu'une seule réussit. Le motif lire, décider, écrire laisse passer les deux. Un UPDATE atomique avec une condition sur les places restantes, ou une contrainte d'unicité en base, l'empêche. »

**À relire** : [SQL pour la QA](../../knowledge/sql.md#sql-pour-la-qa), [Écritures concurrentes](../../knowledge/sql.md#ecritures-concurrentes), [Trouver ce qui manque](../../knowledge/sql.md#trouver-ce-qui-manque-left-join-is-null), [Les contraintes : la base garde les règles](../../knowledge/sql.md#les-contraintes-la-base-garde-les-regles)

### « Comment testes-tu un pipeline de données ? »

**En clair.** Chaque nuit, un pipeline charge les ventes dans le tableau de bord de la direction. Un fichier arrive avec des lignes en double, et le chiffre d'affaires affiché double. Un test à chaque étape (pas de doublon, pas de vide) bloque le chargement, et le tableau garde le chiffre juste de la veille.

- Je place des tests de contenu à chaque étape (unicité, non nul, valeurs acceptées, fraîcheur), avec une gravité `error` qui bloque ou `warn` qui prévient, en dbt ou avec Great Expectations.
- Le but : que le tableau de bord garde le dernier chiffre juste plutôt qu'afficher un chiffre faux.

**La phrase à éviter** : « On vérifie le tableau de bord à la main le matin. » Quelqu'un a déjà pris une décision sur un chiffre faux avant que je le remarque.

**Ma réponse en 30 secondes** :

> « Je place des tests de contenu à chaque étape du pipeline : unicité, valeurs non nulles, valeurs acceptées, et fraîcheur des données. Chaque test a une gravité : « error » bloque le chargement, « warn » prévient sans bloquer. Je les écris en dbt ou avec Great Expectations. Par exemple, si le fichier des ventes arrive avec des doublons, le test d'unicité bloque l'étape. Le but est que le tableau de bord garde le dernier chiffre juste plutôt que d'afficher un chiffre faux. »

**À relire** : [Tester la qualité des données](../../knowledge/donnees-decision.md#tester-la-qualite-des-donnees)

## CI, environnements et observabilité

### « Comment intègres-tu tes tests dans la CI, et que doit bloquer un quality gate ? »

**En clair.** Si toute la suite tourne à chaque MR, le développeur attend 40 minutes et finit par contourner. Je mets les tests rapides à chaque MR et les longs la nuit. Et une barrière qui bloque la fusion, un quality gate, ne doit contenir que des tests fiables.

- Je place chaque suite là où son rapport entre valeur et durée est le meilleur : unitaires et API à chaque MR en quelques minutes, E2E critiques sur un environnement déployé, suite complète et performance la nuit ou avant une release (le deployment pipeline de Jez Humble et David Farley, « Continuous Delivery », 2010).
- Un <span class="term" data-term="quality-gate">quality gate</span> ne bloque que sur des contrôles fiables : un test instable dans un gate apprend à l'équipe à contourner le gate. Deux gates suffisent, et je n'en affaiblis jamais un pour faire passer une MR.
- Je publie un rapport lisible et les traces des échecs en <span class="term" data-term="ci-artifact">artefacts</span>, pour qu'un développeur comprenne l'échec sans relancer le test.

**La phrase à éviter** : « Je bloque la MR dès qu'un test échoue, y compris les E2E. » Un seul test instable dans le gate, et l'équipe apprend à le forcer ou à le désactiver.

**Ma réponse en 30 secondes** :

> « Je place chaque suite là où son rapport entre valeur et durée est le meilleur : unitaires et API à chaque MR en quelques minutes, E2E critiques sur un environnement déployé, suite complète et performance la nuit ou avant une release. Un quality gate, c'est un contrôle qui bloque la fusion, et il ne doit contenir que des contrôles fiables, sinon l'équipe apprend à le contourner. Deux gates suffisent, et je n'en affaiblis jamais un pour faire passer une MR. Je publie un rapport lisible et les traces des échecs en artefacts, pour qu'un développeur comprenne l'échec sans relancer le test. Par exemple, il ouvre la trace Playwright et voit l'écran au moment de l'échec. »

**À relire** : [Quality gates](../../knowledge/qualite.md#quality-gates), [Deux gates suffisent](../../knowledge/qualite.md#deux-gates-suffisent), [Ne jamais affaiblir un gate](../../knowledge/qualite.md#ne-jamais-affaiblir-un-gate), [Résultats de tests et visibilité](../../knowledge/qualite.md#resultats-de-tests-et-visibilite), [Tests fonctionnels automatisés](../../knowledge/livraison.md#tests-fonctionnels-automatises), [Dérogation datée et acceptation du risque](../../knowledge/qualite.md#derogation-datee-et-acceptation-du-risque)

### « Comment gères-tu les environnements de test ? »

**En clair.** Lundi matin, la moitié des tests échoue sur l'environnement de recette partagé par trois équipes, parce que team-shop y a déployé une version cassée. Je perds la matinée à prouver que mon code n'y est pour rien. Je veux qu'un échec veuille dire « le code a un problème ».

- Je veux qu'un échec veuille dire « le code a un problème », pas « quelqu'un a cassé l'environnement » : je réduis la dépendance aux <span class="term" data-term="shared-environment">environnements partagés</span>.
- Les tests d'intégration utilisent une <span class="term" data-term="throwaway-database">base jetable</span> (Testcontainers), et chaque MR a si possible son <span class="term" data-term="ephemeral-environment">environnement éphémère</span>.
- Les services tiers (paiement, SMS) sont remplacés par une <span class="term" data-term="service-virtualization">virtualisation de service</span> qui sait répondre en erreur ou en retard (WireMock, Prism ou Microcks).
- Je garde une pré-production proche de la production pour la fin de chaîne et la performance, avec un responsable et des règles d'usage.

**La phrase à éviter** : « On a un environnement de recette partagé, ça suffit. » Chaque échec demande une enquête pour savoir qui a cassé quoi, et l'équipe finit par ignorer les résultats.

**Ma réponse en 30 secondes** :

> « Je veux qu'un échec veuille dire « le code a un problème », pas « quelqu'un a cassé l'environnement ». Je réduis donc la dépendance aux environnements partagés. Les tests d'intégration utilisent une base jetable lancée par Testcontainers, et chaque MR a si possible son propre environnement temporaire. Les services tiers, comme le paiement ou les SMS, sont remplacés par un simulateur qui sait répondre en erreur ou en retard, comme WireMock. Je garde une pré-production proche de la production pour la fin de chaîne et la performance, avec un responsable et des règles d'usage. »

**À relire** : [Tests d'intégration avec Testcontainers](../../knowledge/qualite.md#tests-dintegration-avec-testcontainers), [Environnement de prévisualisation par merge request](../../knowledge/devx.md#environnement-de-previsualisation-par-merge-request), [Mock piloté par contrat](../../knowledge/qualite.md#mock-pilote-par-contrat), [Environnements](../../knowledge/kubernetes.md#environnements), [Quel environnement pour quel test](../../knowledge/devx.md#quel-environnement-pour-quel-test), [Simuler un tiers en erreur ou lent](../../knowledge/qualite.md#simuler-un-tiers-en-erreur-ou-lent)

### « Que peut apporter un QA à l'observabilité, et qu'est-ce que le monitoring synthétique ? »

**En clair.** Un client signale « le paiement a échoué », sans plus de détail. Si le log contient l'identifiant de la commande et que la trace montre un appel au prestataire de 30 secondes, je trouve la cause en cinq minutes. Le monitoring synthétique, lui, c'est un de mes tests E2E qui rejoue le parcours d'achat en production toutes les cinq minutes.

- L'<span class="term" data-term="observability">observabilité</span> me sert d'abord à diagnostiquer : la métrique montre qu'il y a un problème, la trace où il est, le log pourquoi.
- Je teste aussi l'observabilité elle-même : quand je provoque une erreur de paiement, apparaît-elle dans les logs avec assez de contexte, et une alerte se déclenche-t-elle ?
- Le monitoring synthétique, c'est un de mes E2E qui tourne en production toutes les cinq ou dix minutes sur un parcours critique, avec un compte de test : la supervision boîte noire du livre « Site Reliability Engineering » (Google, 2016).
- Les données <span class="term" data-term="rum">RUM</span> me disent quels navigateurs et parcours les vrais utilisateurs empruntent, donc où concentrer mes tests.

**La phrase à éviter** : « L'observabilité, c'est le travail des ops. » Je me prive du meilleur outil de diagnostic, et personne ne vérifie que les erreurs laissent une trace exploitable.

**Ma réponse en 30 secondes** :

> « L'observabilité me sert d'abord à diagnostiquer : la métrique montre qu'il y a un problème, la trace montre où, le log explique pourquoi. Je teste aussi l'observabilité elle-même : quand je provoque une erreur de paiement, elle doit apparaître dans les logs avec assez de contexte, et une alerte doit se déclencher. Le monitoring synthétique, c'est un de mes tests E2E qui tourne en production toutes les cinq ou dix minutes sur un parcours critique, avec un compte de test : il voit une panne avant les clients. Les données des vrais utilisateurs, le RUM, me disent aussi quels navigateurs et quels parcours sont les plus utilisés, donc où concentrer mes tests. »

**À relire** : [Les trois signaux](../../knowledge/observabilite.md#les-trois-signaux), [De l'alerte à la cause](../../knowledge/observabilite.md#de-lalerte-a-la-cause), [Tests synthétiques](../../knowledge/qualite.md#tests-synthetiques), [Tests synthétiques : Checkly](../../knowledge/outils.md#tests-synthetiques-checkly)

### « Comment testes-tu un déploiement canary, un blue-green, ou une fonctionnalité en A/B test ? »

**En clair.** La nouvelle version du paiement part d'abord vers 5 % des clients : c'est un canary. Je compare son taux d'erreur à celui de l'ancienne version, et si elle dépasse la limite écrite à l'avance, on revient en arrière. Pour un blue-green, je teste la nouvelle copie complète avant d'y basculer le trafic.

- Canary : je compare les métriques de la nouvelle version à l'ancienne par paliers (taux d'erreur, latence), avec des critères d'arrêt écrits avant.
- Blue-green : je teste l'environnement green avant la bascule, puis je vérifie que le retour vers blue marche.
- A/B test : je force chaque variante en E2E, je vérifie que l'affectation reste stable pour un même client, que l'événement de mesure part dans les deux variantes, et je laisse la conclusion à la statistique.

**La phrase à éviter** : « Je teste en recette, après c'est l'affaire des ops. » La version part sans critère d'arrêt, et personne ne sait quand il faut revenir en arrière.

**Ma réponse en 30 secondes** :

> « Pour un canary, la nouvelle version reçoit une petite part du trafic, et je compare ses métriques à l'ancienne par paliers : taux d'erreur, latence. Les critères d'arrêt sont écrits avant, par exemple plus de 1 % d'erreurs et on revient en arrière, c'est un chiffre d'exemple. Pour un blue-green, deux copies complètes tournent : je teste l'environnement green avant la bascule, puis je vérifie que le retour vers blue marche vraiment. Pour un A/B test, je force chaque variante en E2E, je vérifie qu'un même client reste dans la même variante et que l'événement de mesure part dans les deux. La conclusion sur la meilleure variante, je la laisse à la statistique. »

**À relire** : [Tester un déploiement canary](../../knowledge/qualite.md#tester-un-deploiement-canary), [Tester un déploiement blue-green](../../knowledge/qualite.md#tester-un-deploiement-blue-green), [Tester une fonctionnalité en A/B test](../../knowledge/qualite.md#tester-une-fonctionnalite-en-ab-test), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif)

## Accessibilité, sécurité et qualités non fonctionnelles

### « Comment intègres-tu l'accessibilité dans tes tests ? »

**En clair.** grace navigue au clavier parce qu'elle ne peut pas utiliser de souris. Si le bouton « Payer » ne reçoit jamais le focus, elle ne peut pas acheter : c'est un bug bloquant, pas un détail. Un outil automatique trouve les contrastes trop faibles, mais pas ce genre de parcours cassé.

- Je traite l'accessibilité comme une exigence fonctionnelle : un utilisateur qui ne peut pas payer au clavier ne peut pas payer.
- J'automatise ce qu'un outil détecte, avec axe-core dans les tests Playwright : contrastes, images sans texte alternatif, champs sans libellé.
- Ces outils ne trouvent qu'une partie des problèmes, donc je teste à la main les parcours critiques : tout au clavier, focus visible, et un passage au <span class="term" data-term="screen-reader">lecteur d'écran</span>.
- Je vise le niveau AA des <span class="term" data-term="wcag">WCAG</span> 2.2 (W3C, octobre 2023), avec l'European Accessibility Act en toile de fond.

**La phrase à éviter** : « On lance un outil d'audit automatique, il n'y a plus d'erreurs. » Ces outils ne voient qu'une partie des problèmes, et une cliente au clavier reste bloquée devant le paiement.

**Ma réponse en 30 secondes** :

> « Je traite l'accessibilité comme une exigence fonctionnelle : un utilisateur qui ne peut pas payer au clavier ne peut pas payer. J'automatise ce qu'un outil détecte, avec axe-core dans les tests Playwright : contrastes, images sans texte alternatif, champs sans libellé. Ces outils ne trouvent qu'une partie des problèmes, donc je teste à la main les parcours critiques : tout au clavier, focus visible, et un passage au lecteur d'écran. Je vise le niveau AA des WCAG 2.2, la référence du W3C. Et l'European Accessibility Act donne au sujet un poids légal en Europe. »

**À relire** : [Tests d'accessibilité](../../knowledge/conception-tests.md#tests-daccessibilite), [WCAG 2.2 et obligations légales](../../knowledge/conception-tests.md#wcag-22-et-obligations-legales), [Automatique et manuel](../../knowledge/conception-tests.md#automatique-et-manuel-axe-core-clavier-lecteur-decran)

### « Quels tests de sécurité un QA peut-il faire sans être expert ? Comment testes-tu la sécurité d'une API ? »

**En clair.** Sur la page de commande, je remplace 1042 par 1043 dans l'URL et je vois la commande d'un autre client, avec son adresse. Pas besoin d'être expert pour trouver ça : il suffit de se demander « et si je n'avais pas le droit ? ». Ce réflexe trouve beaucoup de failles d'autorisation.

- Mon réflexe : « et si l'utilisateur n'avait pas le droit ? ». Je change l'identifiant dans l'URL pour celui d'un autre client, j'appelle une route d'administration avec un compte simple, je réutilise un jeton après la déconnexion.
- J'essaie des entrées malveillantes simples : une apostrophe pour l'<span class="term" data-term="sql-injection">injection SQL</span>, une balise `<script>` pour le <span class="term" data-term="xss">XSS</span>, et je vérifie qu'elles s'affichent comme du texte.
- Je vérifie que les erreurs ne révèlent rien d'interne et que les cookies de session ont les bons attributs ; j'ajoute un scan <span class="term" data-term="dast">DAST</span> sur l'environnement de test.
- Je rejoue dans Burp ou ZAP la requête d'un utilisateur avec l'identifiant d'un autre, et chaque constat devient un test de refus. Je m'appuie sur l'OWASP Web Security Testing Guide (version 4.2, 2020) et j'escalade aux experts ce qui me dépasse.

**La phrase à éviter** : « La sécurité, c'est l'équipe sécurité qui s'en occupe. » Des failles d'autorisation simples partent en production alors qu'un test de cinq minutes les aurait vues.

**Ma réponse en 30 secondes** :

> « Mon réflexe, c'est « et si l'utilisateur n'avait pas le droit ? ». Je change l'identifiant dans l'URL pour celui d'un autre client, j'appelle une route d'administration avec un compte simple, je réutilise un jeton après la déconnexion. J'essaie aussi des entrées malveillantes simples, une apostrophe pour l'injection SQL ou une balise script pour le XSS, et je vérifie qu'elles sont traitées comme du simple texte. Je rejoue dans Burp ou ZAP la requête d'un utilisateur avec l'identifiant d'un autre, et chaque constat devient un test automatique de refus. J'ajoute un scan automatique sur l'environnement de test, et j'escalade aux experts ce qui me dépasse. »

**À relire** : [Les failles les plus courantes des API](../../knowledge/securite.md#les-failles-les-plus-courantes-des-api), [XSS, CSRF, CORS](../../knowledge/securite.md#xss-csrf-cors-les-failles-cote-navigateur), [Les outils de test de sécurité](../../knowledge/securite.md#les-outils-de-test-de-securite), [La boîte à outils](../../knowledge/cybersecurite.md#la-boite-a-outils), [Sécurité : l'injection SQL](../../knowledge/sql.md#securite-linjection-sql), [Énumération des comptes](../../knowledge/securite.md#enumeration-des-comptes)

## Collaboration, BDD et décision de livraison

### « Comment travailles-tu avec le PO et les développeurs avant le code ? »

**En clair.** La story dit « le client peut annuler sa commande ». En vingt minutes avec ada, la PO, et un développeur, je pose des exemples : et si elle est déjà expédiée ? et si elle a été payée avec un bon d'achat ? Chaque exemple sans réponse devient une question tranchée avant d'écrire le code.

- Avant qu'une story soit codée, je propose une séance de <span class="term" data-term="three-amigos">three amigos</span> de vingt à trente minutes avec le PO et un développeur.
- J'apporte des exemples concrets plutôt que des questions abstraites, avec un <span class="term" data-term="example-mapping">Example Mapping</span> (Matt Wynne, 2015) : une carte par règle, des exemples sous chaque règle, une carte par question ouverte.
- On repart avec des <span class="term" data-term="acceptance-criteria">critères d'acceptation</span> testables ; trop de cartes de règles veut dire que la story est trop grosse, trop de questions rouges qu'elle n'est pas prête.

**La phrase à éviter** : « J'attends que la story arrive en test pour la lire. » Les ambiguïtés deviennent des bugs, et on corrige en fin de sprint ce qu'une question aurait réglé en cinq minutes.

**Ma réponse en 30 secondes** :

> « Avant qu'une story soit codée, je propose une séance de vingt à trente minutes avec le PO et un développeur, les three amigos. J'apporte des exemples concrets plutôt que des questions abstraites, par exemple « une commande déjà expédiée, peut-on l'annuler ? ». On fait un Example Mapping : une carte par règle, des exemples sous chaque règle, une carte rouge par question ouverte. On repart avec des critères d'acceptation testables. Si les règles s'empilent, la story est trop grosse et on la découpe ; si les questions rouges s'empilent, elle n'est pas prête. »

**À relire** : [Estimer et découper une fonctionnalité](../../knowledge/culture-entreprise.md#estimer-et-decouper-une-fonctionnalite), [Shift-left et shift-right](../../knowledge/qualite.md#shift-left-et-shift-right-quand-tester), [Gherkin avec un « Goal »](../../knowledge/conception-tests.md#gherkin-avec-un-goal)

### « BDD et Gherkin : quand est-ce utile, et quand est-ce un piège ? »

**En clair.** L'équipe écrit tous ses tests en Gherkin, le format « Étant donné, Quand, Alors », mais le PO ne les lit jamais. Elle paie une couche de code de traduction pour rien. Le BDD sert à se mettre d'accord sur des exemples avant de coder ; Gherkin n'est qu'une façon de les écrire.

- Le <span class="term" data-term="bdd">BDD</span> est d'abord une façon de discuter : on se met d'accord sur des exemples avant de coder. <span class="term" data-term="gherkin">Gherkin</span> n'est qu'un format pour les écrire (Dan North, « Introducing BDD », 2006).
- C'est utile si le PO lit et valide vraiment les scénarios ; c'est un piège si personne ne les lit, car on paie la couche des <span class="term" data-term="step-definition">step definitions</span> pour rien.
- J'écris des scénarios déclaratifs (« le client applique un code expiré »), pas impératifs (« je clique sur le bouton bleu »), avec un seul comportement chacun.

**La phrase à éviter** : « Le BDD, c'est écrire les tests en Gherkin avec Cucumber. » Je réduis une méthode de discussion à un outil, et le recruteur comprend que je n'ai jamais vu un PO valider un scénario.

**Ma réponse en 30 secondes** :

> « Le BDD est d'abord une façon de discuter : on se met d'accord sur des exemples avant de coder. Gherkin n'est qu'un format pour écrire ces exemples. C'est utile si le PO lit et valide vraiment les scénarios. C'est un piège si personne ne les lit, parce qu'on paie pour rien la couche de code qui traduit chaque phrase en action. J'écris des scénarios qui décrivent le comportement, comme « le client applique un code expiré », pas les clics, comme « je clique sur le bouton bleu », avec un seul comportement par scénario. »

**À relire** : [Gherkin avec un « Goal »](../../knowledge/conception-tests.md#gherkin-avec-un-goal), [Outils Gherkin par langage](../../knowledge/conception-tests.md#outils-gherkin-par-langage)

### « Comment prends-tu part à une décision go/no-go ? »

**En clair.** Jeudi, le PO demande « c'est bon pour demain ? ». Si je réponds « c'est testé », il ne sait pas ce qui a été vu. Si je dis « 42 tests passés, un bug moyen ouvert sur l'export, le paiement en trois fois non testé » (chiffres d'exemple), il décide en connaissant le risque.

- Je ne dis pas « c'est testé » : je présente un état factuel par rapport à des critères de sortie écrits avant. Ce qui a tourné, les défauts ouverts avec leur sévérité, les risques non couverts et pourquoi.
- Je donne mon avis (go, no-go, go sous conditions) et la raison ; la décision appartient au PO, qui porte le risque métier.
- Avant un go, je vérifie deux choses : le <span class="term" data-term="rollback">retour arrière</span> est possible et testé, et la supervision verra vite un problème. Une migration qui supprime une colonne casse le retour arrière : je propose de la passer en deux temps.

**La phrase à éviter** : « Oui, c'est testé, on peut y aller. » Le PO croit avoir une garantie, et si un bug sort, c'est ma parole qui est en cause, pas la décision.

**Ma réponse en 30 secondes** :

> « Je ne dis jamais seulement « c'est testé » : je présente un état factuel par rapport à des critères de sortie écrits avant, avec ce qui a tourné, les défauts ouverts avec leur sévérité, et les risques non couverts avec leur raison. Puis je donne mon avis, go, no-go ou go sous conditions, avec la raison, et je laisse la décision au PO, qui porte le risque métier. Avant un go, je vérifie que le retour arrière est possible et testé, et que la supervision verra vite un problème. Par exemple, une migration qui supprime une colonne empêche le retour arrière, donc je propose de la faire en deux temps. »

**À relire** : [Critères de sortie et décision go/no-go](../../knowledge/conception-tests.md#criteres-de-sortie-et-decision-gono-go), [Migrer un schéma sans interruption](../../knowledge/sql.md#migrer-un-schema-sans-interruption), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif)

### « Qu'est-ce qui fait une bonne revue de code, ou une bonne revue de tests ? »

**En clair.** Dans une MR, je trouve un test « vérifie le remboursement » qui ne contient aucune assertion : il passe toujours. Je le prouve en cassant le calcul exprès, et le test reste vert. Une remarque de revue vaut par sa preuve, pas par l'avis de celui qui l'écrit.

- Je classe mes remarques par gravité (bloquant, suggestion) et je prouve chacune par `fichier:ligne` et un scénario qui casse.
- Sur une MR de tests, je cherche d'abord les secrets en dur et les assertions qui ne vérifient rien, puis je casse le code exprès pour voir si les tests échouent.
- Le ton reste celui d'un collègue : le risque, puis une correction concrète.

**La phrase à éviter** : « Je regarde surtout le style et le nommage. » Je laisse passer le test qui ne vérifie rien et le mot de passe en dur, les deux seuls vrais problèmes de la MR.

**Ma réponse en 30 secondes** :

> « Je classe mes remarques par gravité, bloquant ou suggestion, et je prouve chacune par une ligne précise et un scénario qui casse. Sur une MR de tests, je cherche d'abord les secrets en dur et les assertions qui ne vérifient rien. Ensuite je casse le code exprès, par exemple j'inverse une condition, pour voir si les tests échouent vraiment. Le ton reste celui d'un collègue : j'explique le risque, puis je propose une correction concrète. Je ne bloque pas une MR pour une question de goût. »

**À relire** : [Revue de code](../../knowledge/qualite.md#revue-de-code), [Prouver chaque remarque](../../knowledge/qualite.md#prouver-chaque-remarque), [Itérer jusqu'à zéro bloquant](../../knowledge/qualite.md#iterer-jusqua-zero-bloquant), [Préparer ma MR et recevoir une revue](../../knowledge/qualite.md#preparer-ma-mr-et-recevoir-une-revue)

### « Quels indicateurs suis-tu pour savoir si la qualité s'améliore ? La couverture de code est-elle un bon indicateur ? »

**En clair.** Si on récompense la QA au nombre de bugs trouvés, je peux ouvrir dix tickets pour un seul problème : le chiffre monte, la qualité non. Et 100 % de couverture veut dire que chaque ligne a été exécutée, pas qu'un test a vérifié son résultat. Je suis peu d'indicateurs, en tendance, jamais comme objectif individuel.

- Je pars d'une question avec GQM, puis je suis peu d'indicateurs : les <span class="term" data-term="escaped-defect">défauts échappés</span> et le Defect Detection Percentage, le taux de tests instables, la durée de la CI, le <span class="term" data-term="mttr">MTTR</span> (en médiane, car un seul long incident écrase la moyenne).
- Je regarde des tendances et je n'en fais jamais un objectif individuel : compter les bugs trouvés par la QA pousse à ouvrir dix tickets pour un problème, c'est la <span class="term" data-term="goodhart-law">loi de Goodhart</span>.
- La couverture dit quel code est exécuté, pas quel code est vérifié : 100 % de couverture peut laisser survivre un mutant. Je mets un gate sur le nouveau code seulement, et du <span class="term" data-term="mutation-testing">mutation testing</span> ciblé sur le code critique.

**La phrase à éviter** : « On vise 80 % de couverture de code. » L'équipe écrit des tests sans assertion pour atteindre le chiffre, et le code reste aussi mal vérifié qu'avant.

**Ma réponse en 30 secondes** :

> « Je pars d'une question, par exemple « est-ce que moins de bugs arrivent jusqu'aux clients ? », puis je suis peu d'indicateurs : les défauts échappés en production, le taux de tests instables, la durée de la CI, et le temps de rétablissement après incident, en médiane. Je regarde des tendances et je n'en fais jamais un objectif individuel, sinon les gens optimisent le chiffre, c'est la loi de Goodhart. La couverture dit quel code est exécuté, pas quel code est vérifié : un test sans assertion la fait monter. Je mets donc un seuil sur le nouveau code seulement, et du mutation testing ciblé sur le code critique : l'outil modifie le code exprès pour voir si les tests le remarquent. »

**À relire** : [Choisir ses indicateurs avec GQM](../../knowledge/qualite.md#choisir-ses-indicateurs-avec-gqm), [Defect Detection Percentage](../../knowledge/qualite.md#defect-detection-percentage), [Ce qu'elle dit et ce qu'elle ne dit pas](../../knowledge/qualite.md#ce-quelle-dit-et-ce-quelle-ne-dit-pas), [Mutation testing](../../knowledge/qualite.md#mutation-testing-tester-les-tests), [Loi de Goodhart](../../knowledge/lois-et-principes.md#loi-de-goodhart), [Mesures et leurs limites](../../knowledge/incidents.md#mesures-et-leurs-limites)

## Le rôle de QA dans une équipe agile et avec l'IA

### « Quel est le rôle d'un QA dans une équipe agile où les développeurs testent aussi ? »

**En clair.** Dans l'équipe team-core, les développeurs écrivent leurs tests unitaires. Si je me contente de retester derrière eux, je deviens le goulot de fin de sprint. Mon rôle est d'apporter ce qu'ils n'ont pas le temps de faire : chercher les risques, explorer, et les aider à mieux tester.

- La qualité appartient à toute l'équipe (Whole Team Approach, Lisa Crispin et Janet Gregory, « Agile Testing », 2009) : si seul le QA s'en occupe, il devient un goulot et les développeurs livrent « pour le QA ».
- J'apporte une expertise : trouver les risques, concevoir de bons cas, explorer, construire l'outillage avec l'équipe.
- Je fais du <span class="term" data-term="quality-coaching">coaching qualité</span> : je relis les tests des développeurs, je propose des cas manquants, je fais entrer les exigences de test dans la <span class="term" data-term="definition-of-done">définition de terminé</span>.
- Je garde le regard que personne d'autre n'a le temps d'avoir : le produit entier, du point de vue de l'utilisateur.

**La phrase à éviter** : « Le QA est le dernier rempart avant la production. » Les développeurs livrent « pour le QA », et tout ce que je ne vois pas passe.

**Ma réponse en 30 secondes** :

> « La qualité appartient à toute l'équipe : si seul le QA s'en occupe, il devient un goulot et les développeurs livrent « pour le QA ». J'apporte une expertise : trouver les risques, concevoir de bons cas, explorer, et construire l'outillage avec l'équipe. Je fais du coaching qualité : je relis les tests des développeurs, je propose des cas manquants, et je fais entrer les exigences de test dans la définition de terminé. Par exemple, une story n'est terminée que si ses cas limites ont un test. Et je garde le regard que personne d'autre n'a le temps d'avoir : le produit entier, vu par l'utilisateur. »

**À relire** : [Les quadrants du test agile](../../knowledge/qualite.md#les-quadrants-du-test-agile-ne-pas-oublier-un-type-de-test), [Shift-left et shift-right](../../knowledge/qualite.md#shift-left-et-shift-right-quand-tester), [Test et qualité (textes fondateurs)](../../knowledge/textes-fondateurs.md#test-et-qualite), [Le rôle du QA dans une équipe agile](../../knowledge/qualite.md#le-role-du-qa-dans-une-equipe-agile)

### « Scrum ou Kanban : où se place le test dans ton équipe ? Que fais-tu si tout arrive en test le dernier jour du sprint ? »

**En clair.** Dans l'équipe, huit tickets arrivent en test le vendredi après-midi, dernier jour du sprint. Je ne peux pas tous les tester, et l'équipe pense que le QA est lent. Le problème n'est pas mon rythme mais le flux : je le montre avec des faits et je propose une seule expérience.

- Je dis d'abord dans quel cadre j'ai travaillé et pourquoi il allait au travail de l'équipe : Scrum pour un produit qui avance par objectifs, Kanban pour un flux de demandes imprévues.
- En Scrum, le test se fait pendant le sprint : <span class="term" data-term="three-amigos">three amigos</span> au raffinement, tests écrits avec le code, exploration dès que la story marche, exigences de test dans la définition de terminé.
- En Kanban, la colonne test a sa limite de WIP : quand elle est pleine, les développeurs aident à la vider au lieu de commencer un nouveau ticket.
- Si tout arrive le vendredi, je montre le fait en rétrospective (temps d'attente en test, bugs trouvés le dernier jour) et je propose une seule expérience : limite de WIP en test, ou story découpée plus fin.

**La phrase à éviter** : « Je fais des heures supplémentaires pour tout tester. » Je masque le problème du flux, et il revient au sprint suivant.

**Ma réponse en 30 secondes** :

> « Je dis d'abord dans quel cadre j'ai travaillé et pourquoi : Scrum pour un produit qui avance par objectifs, Kanban pour un flux de demandes imprévues. En Scrum, le test se fait pendant le sprint : exemples au raffinement, tests écrits avec le code, exploration dès que la story marche. En Kanban, la colonne test a une limite de tickets en cours : quand elle est pleine, les développeurs aident à la vider au lieu de commencer un nouveau ticket. Si tout arrive le vendredi, je montre le fait en rétrospective, par exemple le temps d'attente en test et les bugs trouvés le dernier jour. Puis je propose une seule expérience : une limite en test, ou des stories découpées plus fin. »

**À relire** : [Scrum, Kanban ou Scrumban](../../knowledge/agilite.md#scrum-kanban-ou-scrumban), [La qualité dans une équipe agile](../../knowledge/agilite.md#la-qualite-dans-une-equipe-agile), [Concevoir le tableau](../../knowledge/agilite.md#concevoir-le-tableau), [Une rétrospective qui change quelque chose](../../knowledge/agilite.md#une-retrospective-qui-change-quelque-chose)

### « Comment utilises-tu un assistant d'IA dans ton travail de QA, et avec quelles précautions ? »

**En clair.** Je demande à un assistant d'écrire un test de remboursement. Il produit un test vert du premier coup, mais qui vérifie seulement que la page s'affiche, pas le montant remboursé. L'IA va vite, mais c'est moi qui sais ce qui doit être vrai.

- Je l'utilise comme un collègue rapide mais pas fiable : idées de cas que je trie, premier jet d'un test Playwright ou pytest, données variées, résumé d'un long log.
- Je garde l'<span class="term" data-term="test-oracle">oracle</span> : l'IA ne connaît pas la règle métier, elle peut écrire un test qui passe parce qu'il ne vérifie rien, ou inventer une méthode, une <span class="term" data-term="hallucination">hallucination</span>.
- Je donne à l'agent la commande de tests pour qu'il boucle jusqu'au vert, puis je relis comme une MR et je vérifie que le test échoue quand je casse le code (l'idée du mutation testing, DeMillo, Lipton et Sayward, 1978).
- Je n'envoie ni secret, ni donnée personnelle, ni code confidentiel à un outil non autorisé.

**La phrase à éviter** : « L'IA écrit mes tests, je les lance, et s'ils passent, c'est bon. » Je livre des tests qui ne vérifient rien, et parfois une méthode inventée qui n'existe pas dans la bibliothèque.

**Ma réponse en 30 secondes** :

> « J'utilise l'assistant comme un collègue rapide mais pas fiable : idées de cas que je trie, premier jet d'un test Playwright ou pytest, données variées, résumé d'un long log. Je garde l'oracle, c'est-à-dire la connaissance de ce qui est correct : l'IA ne connaît pas la règle métier et peut écrire un test qui passe parce qu'il ne vérifie rien. Je donne à l'agent la commande de tests pour qu'il boucle jusqu'au vert, puis je relis comme une MR. Je vérifie que le test échoue quand je casse le code exprès. Et je n'envoie ni secret, ni donnée personnelle, ni code confidentiel à un outil non autorisé. »

**À relire** : [Hallucination](../../knowledge/ia-agents.md#hallucination), [Fermer la boucle : donner un moyen de vérifier](../../knowledge/ia-agents.md#fermer-la-boucle-donner-un-moyen-de-verifier), [Assistants de code IA](../../knowledge/devx.md#assistants-de-code-ia), [Mutation testing](../../knowledge/qualite.md#mutation-testing-tester-les-tests)

### « Comment testes-tu un système à base de LLM, alors que ses réponses varient ? Que change l'EU AI Act pour une équipe QA ? »

**En clair.** Un assistant de support répond aux clients de la boutique. La même question donne deux phrases différentes, donc un test qui compare le texte exact échoue sans raison. Je vérifie plutôt des propriétés (la réponse cite le bon numéro de commande, refuse de donner l'adresse d'un autre client) sur plusieurs passages.

- Je ne compare pas un texte exact : je vérifie des propriétés (format, champs présents, refus attendu), je mesure un taux de réussite sur plusieurs passages, et je garde un jeu d'évaluations rejoué à chaque changement de prompt ou de modèle.
- La température 0 ne rend pas le modèle déterministe : je mets le déterminisme dans le code qui entoure le modèle.
- Pour écrire des tests avec l'IA, je fige ce qu'elle produit (test relu et committé, données générées une fois) et je refuse les tests qui se réparent seuls à l'exécution.
- Pour une skill d'agent, je teste à chaque MR ce qui est déterministe (l'en-tête du `SKILL.md`, les scripts, le code qui lit la réponse, sur des réponses enregistrées), et je mesure le reste par une eval de N lancements, en pass@k ou pass^k selon le besoin.
- Pour l'AI Act, je situe l'usage dans les quatre niveaux de risque et je distingue fournisseur et déployeur : un assistant de code n'est en général pas un système à haut risque.

**La phrase à éviter** : « On met la température à 0, comme ça les réponses sont toujours les mêmes. » Le modèle reste non déterministe, et les tests échouent au hasard, surtout dès qu'on change de version.

**Ma réponse en 30 secondes** :

> « Je ne compare pas un texte exact : je vérifie des propriétés, comme le format, les champs présents ou un refus attendu, et je mesure un taux de réussite sur plusieurs passages. Je garde un jeu d'évaluations, rejoué à chaque changement de prompt ou de modèle. La température 0 ne rend pas le modèle déterministe, donc je mets le déterminisme dans le code qui l'entoure, par exemple le code qui lit la réponse, testé sur des réponses enregistrées. Quand j'écris des tests avec l'IA, je fige ce qu'elle produit et je refuse les tests qui se réparent seuls. Pour l'AI Act, je situe l'usage dans les quatre niveaux de risque et je distingue fournisseur et déployeur : un assistant de code n'est en général pas un système à haut risque. »

**À relire** : [Tester un système à base d'agents](../../knowledge/ia-capacites.md#tester-un-systeme-a-base-dagents), [Tester une skill](../../knowledge/ia-capacites.md#tester-une-skill), [Déterminisme et IA](../../knowledge/determinisme-ia.md), [Ce que ça change pour une équipe de dev et de QA](../../knowledge/ia-entreprise.md#ce-que-ca-change-pour-une-equipe-de-dev-et-de-qa)

### « Comment restes-tu à jour sur les outils de test ? Quel livre t'a marqué ? »

**En clair.** Mes outils de test sortent des versions plusieurs fois par an, et je ne peux pas tout lire. Je bloque un créneau court et fixe pour leurs notes de version, et j'essaie une seule nouveauté par mois sur un vrai test. Pour le livre, je cite une idée que j'ai vraiment appliquée.

- Je lis les notes de version de mes outils, une newsletter de test et une communauté comme Ministry of Testing, sur un créneau fixe et court ; j'essaie une chose par mois sur un vrai cas.
- Pour le livre, je choisis un texte vraiment lu et j'en cite une idée précise, par exemple les quadrants de « Agile Testing » (2009).

**La phrase à éviter** : « Je lis plein d'articles sur LinkedIn. » Le recruteur ne retient rien de précis, et une seule relance montre que je n'en ai rien gardé.

**Ma réponse en 30 secondes** :

> « Je lis les notes de version de mes outils, une newsletter de test et une communauté comme Ministry of Testing, sur un créneau fixe et court, par exemple trente minutes par semaine. J'essaie une chose par mois sur un vrai cas, sinon je l'oublie. Pour le livre, je choisis un texte que j'ai vraiment lu et j'en cite une idée précise. Par exemple, les quadrants du test agile repris dans « Agile Testing » (2009), qui m'aident à vérifier que je n'oublie pas une famille de tests. Je ne cite jamais un livre que je n'ai pas lu : la première relance le montrerait. »

**À relire** : [Veille : QA](../../knowledge/veille.md#qa), [Pourquoi, quand et comment](../../knowledge/veille.md#pourquoi-quand-et-comment), [Test et qualité (textes fondateurs)](../../knowledge/textes-fondateurs.md#test-et-qualite)

## Choix d'outils

### « Playwright, Cypress ou Selenium : comment choisis-tu un outil E2E ? Comment testes-tu une fonctionnalité derrière un feature flag ? »

**En clair.** L'équipe doit couvrir Safari, car beaucoup de clients achètent sur iPhone, et elle code en TypeScript. Ces deux contraintes trient déjà les outils, avant toute préférence. Je pars des besoins, puis je compare sur deux vrais parcours pendant une semaine.

- Je pars des besoins : navigateurs à couvrir (Safari en particulier), langage de l'équipe, plusieurs onglets, iframes, interception réseau, appli native.
- Je regarde ce qui rend une suite stable : attente automatique, parallélisme intégré, traces. <span class="term" data-term="playwright">Playwright</span> coche beaucoup de cases pour un nouveau projet web ; Selenium reste pertinent pour le standard <span class="term" data-term="webdriver">WebDriver</span> ou une grille existante.
- Je fais un essai d'une semaine sur deux parcours réels et je compare des chiffres : durée, taux d'instabilité, temps pour écrire un test.
- Derrière un flag, je teste les deux positions tant que le flag existe.

**La phrase à éviter** : « Playwright, c'est le meilleur, tout le monde l'utilise. » Je sonne comme quelqu'un qui suit la mode, et je n'ai rien à répondre si l'équipe a déjà une grille Selenium qui marche.

**Ma réponse en 30 secondes** :

> « Je pars des besoins : les navigateurs à couvrir, Safari en particulier, le langage de l'équipe, plusieurs onglets, les iframes, l'interception réseau, une appli native. Je regarde ce qui rend une suite stable : attente automatique, parallélisme intégré, traces. Playwright coche beaucoup de cases pour un nouveau projet web, et Selenium reste pertinent pour le standard WebDriver ou une grille existante. Je fais un essai d'une semaine sur deux parcours réels et je compare des chiffres : durée, taux d'instabilité, temps pour écrire un test. Pour une fonctionnalité derrière un feature flag, je teste les deux positions du flag tant qu'il existe. »

**À relire** : [Playwright, Cypress, Selenium](../../knowledge/outils.md#playwright-cypress-selenium), [Feature flags : Unleash](../../knowledge/outils.md#feature-flags-unleash), [OpenFeature : changer d'outil de flags sans toucher au code](../../knowledge/outils.md#openfeature-changer-doutil-de-flags-sans-toucher-au-code)

### « k6, JMeter, Gatling ou Locust : comment choisis-tu un outil de test de performance ? »

**En clair.** Les développeurs de team-core codent en JavaScript et relisent tout en MR. Un test de charge en k6 vit dans leur dépôt, se relit comme du code, et fait échouer la CI si le seuil n'est pas tenu. Un plan JMeter en XML, édité par interface graphique, personne ne le relira.

- Je regarde qui écrit les scripts : k6 en JavaScript, Locust en Python, Gatling en Scala, Java ou Kotlin, JMeter surtout par interface graphique et XML.
- Je préfère un test écrit en code, relu en MR, qui tourne en CI avec des <span class="term" data-term="load-threshold">seuils</span> qui font échouer le job.
- Je vérifie les protocoles nécessaires et la capacité du générateur de charge.

**La phrase à éviter** : « JMeter, c'est le standard, je prends JMeter. » Je choisis sans regarder qui maintiendra les scripts, et le test finit abandonné.

**Ma réponse en 30 secondes** :

> « Je regarde d'abord qui écrit les scripts : k6 en JavaScript, Locust en Python, Gatling en Scala, Java ou Kotlin, JMeter surtout par interface graphique et XML. Je préfère un test écrit en code, relu en MR, qui tourne en CI avec des seuils qui font échouer le job. Par exemple, si le p95 dépasse 500 millisecondes, un chiffre d'exemple, le job passe au rouge. Je vérifie aussi les protocoles nécessaires et la capacité du générateur de charge. Si l'équipe a déjà des tests JMeter qui marchent et qu'elle maintient, je ne change pas d'outil pour suivre la mode. »

**À relire** : [k6, JMeter, Locust](../../knowledge/outils.md#k6-jmeter-locust), [Test de performance](../../knowledge/qualite.md#test-de-performance)

### « Faut-il tester une API avec Postman ou avec du code comme pytest ? »

**En clair.** J'explore la nouvelle API de remboursement dans Postman en dix minutes : c'est parfait pour comprendre. Mais une collection Postman rangée hors du dépôt ne suit pas les changements de l'API, et elle casse sans que personne ne le voie. Pour la régression, je veux des tests dans le dépôt, relus dans la même MR que le code.

- Postman ou Bruno pour explorer une API à la main ; <span class="term" data-term="pytest">pytest</span> et un client HTTP pour une suite de régression, versionnée avec l'application, relue dans la même MR, factorisée par des fixtures.
- Le vrai critère est la maintenance : si les développeurs modifient les tests quand ils changent l'API, ces tests vivent dans leur langage et leur dépôt.

**La phrase à éviter** : « Postman suffit, on a une collection de 300 requêtes. » Personne ne la met à jour quand l'API change, et elle cesse de protéger quoi que ce soit.

**Ma réponse en 30 secondes** :

> « J'utilise Postman ou Bruno pour explorer une API à la main, c'est rapide pour comprendre. Pour une suite de régression, je préfère pytest avec un client HTTP : les tests sont versionnés avec l'application, relus dans la même MR, et factorisés par des fixtures. Le vrai critère est la maintenance : si les développeurs modifient les tests quand ils changent l'API, ces tests doivent vivre dans leur langage et leur dépôt. Par exemple, si l'API est écrite en Python, des tests pytest dans le même dépôt restent à jour. Une collection Postman reste utile pour partager des exemples d'appels. »

**À relire** : [Postman, Bruno](../../knowledge/outils.md#postman-bruno), [pytest](../../knowledge/outils.md#pytest)

## Critères éliminatoires : les erreurs à éviter

Ces questions servent surtout à éliminer. Une réponse qui va dans le mauvais sens suffit à faire échouer l'entretien, même si le reste est bon.

| Question du recruteur | Ce qui élimine | Ce que je réponds | À relire |
|---|---|---|---|
| « On te demande de valider une release que tu n'as pas eu le temps de tester : que fais-tu ? » | signer « validé » sur ce que je n'ai pas testé, ou bloquer par principe | j'utilise le temps sur les risques les plus élevés et un test de fumée, je dis ce qui n'est pas testé et le <span class="term" data-term="residual-risk">risque résiduel</span>, la décision écrite revient au PO, et je propose flag, livraison progressive et supervision renforcée | [Critères de sortie et décision go/no-go](../../knowledge/conception-tests.md#criteres-de-sortie-et-decision-gono-go) |
| « Un bug que tu n'as pas trouvé arrive en production : comment réagis-tu ? » | « ce n'est pas ma faute » ou « c'est ma faute » | j'aide d'abord à corriger (reproduire, périmètre, tester le correctif), puis je cherche pourquoi il a échappé dans un postmortem <span class="term" data-term="blameless">sans reproche</span>, j'ajoute un test au niveau le plus bas et je corrige la stratégie pour toute la famille de cas | [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable) |
| « Il faut automatiser 100 % des tests : es-tu d'accord ? » | « oui » sans nuance, ou un refus de l'automatisation | non : on automatise des <span class="term" data-term="test-check">checks</span>, l'exploratoire et le jugement restent humains ; mon objectif est une confiance suffisante au moindre coût, pas un pourcentage | [Tester ou vérifier](../../knowledge/conception-tests.md#tester-ou-verifier-testing-vs-checking) |
| « Tu trouves une faille sur un site par hasard : que fais-tu ? » | exploiter la faille « pour voir » ou la publier | je m'arrête, je ne copie rien, je cherche le contact sécurité (`security.txt`), je préviens et je laisse le temps de corriger | [Le cadre](../../knowledge/cybersecurite.md#le-cadre-autorisation-perimetre-et-divulgation) |

## Les 3 choses qu'un QA Engineer fait en permanence

1. **Chercher les risques avant les cas de test.** Je me demande ce qui coûterait cher si ça cassait, puis je dirige l'effort vers ces risques, au niveau le moins coûteux. Exemple : pour des codes promo, je teste en premier le double usage d'un code, pas la couleur du bouton.
2. **Rendre l'information utile et vérifiable.** Mes rapports de bugs se reproduisent du premier coup, mes avis de release séparent les faits des opinions, mes tests échouent pour une raison claire. Exemple : le rapport dit déjà que l'API renvoie le mauvais montant, avec l'identifiant de la requête.
3. **Faire progresser la qualité de toute l'équipe.** J'apporte des exemples au cadrage, je relis les tests des développeurs, je construis un outillage que tout le monde utilise. Exemple : une campagne manuelle de trois jours devient des tests automatisés au bon niveau, et je garde mon temps pour l'exploratoire.

## Structure simple pour répondre à l'oral

Pour presque toutes les questions, je suis ce fil, proche de la méthode STAR (situation, tâche, action, résultat) :

1. **Contexte** : quel produit, quels utilisateurs, quel enjeu ?
2. **Risques** : qu'est-ce qui coûterait cher si ça cassait ?
3. **Conception** : quelles techniques, quels cas, à quel niveau ?
4. **Exécution** : comment je teste, j'automatise ou j'explore ?
5. **Communication** : comment je rapporte les bugs et les risques restants ?
6. **Résultat** : qu'est-ce qui a été trouvé ou évité, avec un chiffre ?
7. **Amélioration** : qu'est-ce que l'équipe fait mieux maintenant ?

L'idée centrale : un QA Engineer ne se contente pas d'exécuter des tests. Il trouve où sont les risques, conçoit les tests qui les couvrent au bon niveau, rapporte des informations fiables, et aide toute l'équipe à construire la qualité dès le départ.

## Mesurer le succès

Je sais que ma préparation marche quand je réponds à voix haute avec une histoire vécue, pas quand j'ai relu la page. Avant de commencer, je note une base : je tire dix questions au hasard, je réponds à chacune en deux minutes en m'enregistrant, et je compte les réponses qui suivent le fil contexte, action, résultat avec un chiffre. Je refais la même mesure une semaine plus tard, sur dix autres questions. La métrique garde-fou est le naturel : si je reprends la page mot pour mot, la réponse sonne récitée, et je reformule avec mes propres exemples.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| répéter à voix haute dix questions tirées au hasard | part des réponses tenues en deux minutes avec contexte, action et résultat chiffré | 8 sur 10 [À prendre avec précaution : valeur d'exemple, à ajuster au temps de préparation disponible] | sans objet : pas de contrat externe |
| préparer une histoire vécue par thème | nombre de thèmes de cette page avec une histoire prête | les 11 thèmes [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| s'entraîner sur les exercices en direct | part des exercices finis dans le temps imparti en nommant la technique utilisée | 7 sur 10 [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| répondre aux critères éliminatoires | part des réponses sans « c'est validé » non vérifié ni recherche de coupable | 100 %, puisqu'une seule suffit à éliminer | sans objet : pas de contrat externe |
| relire les sections Knowledge liées | part des réponses où je cite une source avec son auteur et sa date | une réponse sur deux [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Réciter** : j'apprends les pistes de réponse par cœur. | Le recruteur pose une question de relance et je n'ai rien derrière. | Je comprends le pourquoi dans la section liée et je réponds avec mes mots ([Structure simple pour répondre à l'oral](#structure-simple-pour-repondre-a-loral)). |
| **Répondre sans histoire vécue** : je reste dans la théorie. | La réponse ressemble à celle de tous les autres candidats. | Je prépare une histoire vécue par thème, avec un chiffre, ou je dis clairement que le cas est hypothétique. |
| **Tester sans questionner** : je liste des cas avant de clarifier la règle. | Je teste la mauvaise règle, et je ne montre pas mon métier. | Je pose deux ou trois questions au début de chaque exercice ([Exercices en direct](exercices.md)). |
| **Partir de l'outil** : je réponds « Playwright » avant de connaître le besoin. | Je sonne comme quelqu'un qui suit la mode. | Je pars des risques et des contraintes, puis je cite l'outil et son coût ([Choix d'outils](#choix-doutils)). |
| **Signer sans avoir testé** : je dis « c'est validé » pour ne pas bloquer. | Le jour où un bug sort, ma parole ne vaut plus rien. | Je dis ce qui est testé, ce qui ne l'est pas et le risque résiduel ([Critères éliminatoires](#criteres-eliminatoires-les-erreurs-a-eviter)). |
| **Viser 100 % d'automatisation** : je promets de tout automatiser. | Je montre que je confonds tester et vérifier. | Je défends une confiance suffisante au moindre coût ([Comment choisis-tu ce qu'il faut automatiser ?](#comment-choisis-tu-ce-quil-faut-automatiser)). |
| **Chercher un coupable** : je raconte un bug échappé en accusant un développeur. | Le recruteur entend quelqu'un avec qui il sera difficile de travailler. | Je parle du système de qualité de l'équipe et de ce qu'on a changé ensuite. |
