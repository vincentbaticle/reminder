# Entretien Software Engineer : les questions

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : développeur back-end, développeur full-stack, développeur qui vise un poste de Software Engineer, QA qui passe au développement, tech lead qui fait passer des entretiens.
    - **Usages** : je prépare un entretien technique et je veux voir en une page les questions qui reviennent (SOLID, N+1, race condition, revue de code) ; je relis la veille de l'entretien le plan de réponse de chaque thème ; je cherche quelle page du site explique en détail une notion qu'on m'a demandée ; je prépare une histoire vécue pour chaque thème ; je fais passer un entretien et je cherche des questions qui distinguent une réponse apprise d'une réponse d'expérience.

Cette page liste, thème par thème, les questions posées en entretien Software Engineer, telles que le recruteur les formule. Le poste est individuel et concret : on parle de mon code, de ma fonctionnalité, de mon équipe, pas de stratégie à l'échelle de l'entreprise.

Comment je m'en sers :

1. je lis le plan de réponse de la question, quelques lignes à la première personne ;
2. j'ouvre les sections **À relire**, qui donnent la réponse complète avec ses exemples ;
3. je prépare une histoire vécue pour chaque thème : le recruteur attend souvent « j'ai fait », avec une situation vraie et un résultat vérifiable (un bug évité, un temps de réponse divisé, une revue plus rapide) ;
4. je m'entraîne aux exercices en direct (refactoring, TDD, N+1, endpoint REST, cache LRU, double paiement) sur la page [exercices](exercices.md).

Les sources citées dans les plans sont datées : les citer montre que je connais l'état de l'art, sans réinventer. Les chiffres donnés sont des exemples.

## Code lisible et conception

### « Qu'est-ce qu'un code lisible, et comment le reconnais-tu ? »

**En clair.** grace ouvre la fonction `calc(d, t)` écrite par ada il y a six mois et doit l'appeler pour comprendre que `t` est le taux de TVA. Un code lisible, c'est un code qu'un collègue comprend seul, sans que l'auteur explique.

- Je pars du lecteur : un collègue (ou moi dans six mois) doit comprendre sans que l'auteur explique.
- Je regarde des noms qui disent l'intention métier, des fonctions qui font une seule chose, un flux aplati par des <span class="term" data-term="guard-clause">clauses de garde</span>.
- Je remplace les <span class="term" data-term="magic-number">nombres magiques</span> par des constantes nommées et je ne commente que le « pourquoi ».
- Mon test simple : si un relecteur doit me poser une question pour comprendre une fonction, elle n'est pas encore assez claire (« Clean Code », Robert C. Martin, 2008 ; quatre règles du design simple, Kent Beck, fin des années 1990).

**La phrase à éviter** : « Un code lisible, c'est un code bien commenté. » Le recruteur entend quelqu'un qui compense des noms flous par des commentaires qui vieillissent mal, au lieu de clarifier le code.

**Ma réponse en 30 secondes** :

> « Pour moi, un code est lisible quand un collègue le comprend sans me poser de question. Par exemple, une fonction `calc(d, t)` devient `price_with_vat(amount, vat_rate)`, et je remplace le `0.2` caché au milieu par une constante nommée. J'aplatis les `if` imbriqués avec des clauses de garde, c'est-à-dire des sorties rapides en haut de la fonction pour les cas invalides. Je ne commente que le pourquoi, jamais ce que le code dit déjà. Mon test simple : si un relecteur doit me demander ce que fait une fonction, elle n'est pas encore assez claire. »

**À relire** : [Clauses de garde](../../knowledge/principes-conception.md#clauses-de-garde), [Les quatre règles du design simple](../../knowledge/principes-conception.md#les-quatre-regles-du-design-simple), [Modules profonds](../../knowledge/principes-conception.md#modules-profonds), [Pas de valeur magique](../../knowledge/qualite.md#pas-de-valeur-magique), [Nommer selon l'intention](../../knowledge/principes-conception.md#nommer-selon-lintention), et l'[exercice 1](exercices.md#exercice-1-refactorer-une-fonction-longue-sans-changer-son-comportement).

### « Explique SOLID, avec un exemple pour chaque lettre. Comment l'appliques-tu sans tomber dans la sur-ingénierie ? »

**En clair.** Dans la boutique de team-core, la classe `Order` calcule le prix, envoie l'e-mail et écrit en base : elle change dès que le marketing, la compta ou l'équipe base de données demande quelque chose. SOLID, ce sont cinq principes qui soignent ce genre de douleur, à appliquer quand elle existe, pas par avance.

- Pour chaque lettre, je donne le symptôme qu'elle soigne : une classe qui change pour trois raisons (S), une sous-classe qui casse l'appelant (L), une dépendance à la base au milieu de la règle métier (D).
- J'utilise <span class="term" data-term="solid">SOLID</span> pour réagir à une douleur réelle, pas comme une checklist.
- Je n'ajoute une interface que pour une deuxième implémentation réelle ou un faux en test : sinon, c'est de la <span class="term" data-term="over-engineering">sur-ingénierie</span>.
- En revue, je repère l'inverse, les défauts d'un code <span class="term" data-term="stupid-code">STUPID</span> (William Durand, 2013, date à vérifier) : Singleton, couplage fort, duplication.

**La phrase à éviter** : « J'applique SOLID partout, chaque classe a son interface. » Le code se remplit d'interfaces à une seule implémentation, plus dur à lire, sans aucun gain.

**Ma réponse en 30 secondes** :

> « Je présente chaque lettre par le symptôme qu'elle soigne. S : une classe `Order` qui change pour trois raisons, le prix, l'e-mail et la base, je la découpe. O et I : j'ajoute un nouveau moyen de paiement sans modifier le code existant, et je ne force pas une classe à implémenter des méthodes dont elle n'a pas besoin. L : une sous-classe qui casse l'appelant, je revois l'héritage ; D : la règle métier ne dépend pas directement de la base, elle reçoit un dépôt que je peux remplacer en test. Je n'ajoute une interface que s'il existe une deuxième implémentation réelle ou un faux en test, sinon c'est de la sur-ingénierie. Donc SOLID me sert à réagir à une douleur réelle, pas comme une checklist à cocher. »

**À relire** : [SOLID](../../knowledge/principes-conception.md#solid), [STUPID : les six odeurs à éviter](../../knowledge/principes-conception.md#stupid-les-six-odeurs-a-eviter), [D : inversion des dépendances](../../knowledge/principes-conception.md#d-inversion-des-dependances), et l'[exercice 11](exercices.md#exercice-11-reperer-les-defauts-de-conception-dune-classe-et-la-refactorer).

### « Peux-tu expliquer le principe de substitution de Liskov, et comment le viole-t-on sans s'en rendre compte ? »

**En clair.** Dans la boutique, `GiftCard` hérite de `PaymentMethod` pour réutiliser son code, mais sa méthode `refund` lève « non supporté » : le premier retour de commande payé par carte cadeau plante. Une sous-classe doit pouvoir remplacer sa parente sans que l'appelant le remarque.

- Une sous-classe respecte le contrat de sa parente : elle n'exige pas plus en entrée, elle ne promet pas moins en sortie (Barbara Liskov, 1987, puis avec Jeannette Wing, 1994).
- On la viole quand on hérite pour réutiliser du code : une méthode redéfinie qui lève « non supporté », ou un appelant qui teste le type avec `isinstance`.
- Mon exemple : une `GiftCard` qui hérite de `refund` sans savoir rembourser, et qui plante au premier retour de commande.
- Je corrige en séparant les capacités (`Chargeable`, `Refundable`) ou en composant, et je lance les mêmes tests de contrat sur chaque sous-classe.

**La phrase à éviter** : « Liskov, c'est juste : une sous-classe hérite de toutes les méthodes. » Hériter des méthodes ne suffit pas, c'est le comportement promis qui compte, et cette réponse laisse passer exactement le bug de la carte cadeau.

**Ma réponse en 30 secondes** :

> « Le principe de Liskov dit qu'une sous-classe doit pouvoir remplacer sa parente sans surprise pour l'appelant : elle n'exige pas plus en entrée et ne promet pas moins en sortie. Mon exemple : une `GiftCard` qui hérite de `PaymentMethod` mais ne sait pas rembourser, et qui plante au premier retour de commande. On le viole souvent sans s'en rendre compte en héritant juste pour réutiliser du code. Deux signaux d'alerte : une méthode redéfinie qui lève « non supporté », ou un appelant qui teste le type avec `isinstance`. Je corrige en séparant les capacités, `Chargeable` et `Refundable`, et je lance les mêmes tests de contrat sur chaque sous-classe. »

**À relire** : [L : substitution de Liskov](../../knowledge/principes-conception.md#l-substitution-de-liskov), [I : ségrégation des interfaces](../../knowledge/principes-conception.md#i-segregation-des-interfaces), [Conception par contrat](../../knowledge/principes-conception.md#conception-par-contrat).

### « DRY, KISS, YAGNI : quand une duplication vaut-elle mieux qu'une abstraction ? »

**En clair.** ada voit que le calcul des frais de port et celui des frais d'emballage ont trois lignes identiques et les fusionne ; un mois plus tard, la fonction commune a cinq paramètres booléens. DRY veut dire une règle métier écrite à un seul endroit, pas zéro ligne qui se ressemble.

- Pour moi, <span class="term" data-term="dry">DRY</span> veut dire « une règle métier écrite à un seul endroit » (Hunt et Thomas, « The Pragmatic Programmer », 1999), pas « jamais deux lignes identiques ».
- Deux codes qui se ressemblent mais changeront pour des raisons différentes restent séparés.
- J'applique la <span class="term" data-term="rule-of-three">règle de trois</span> : je factorise au troisième cas réel, quand je vois ce qui varie.
- Une fonction commune qui a pris cinq booléens est une <span class="term" data-term="wrong-abstraction">mauvaise abstraction</span> : je réintroduis la duplication, puis je refactorise (Sandi Metz, « The Wrong Abstraction », 2016).

**La phrase à éviter** : « DRY, ça veut dire ne jamais dupliquer une ligne. » Je fusionne des codes qui évolueront différemment, et la fonction commune finit pleine de `if` que personne n'ose toucher.

**Ma réponse en 30 secondes** :

> « Pour moi, DRY veut dire qu'une règle métier est écrite à un seul endroit, comme le taux de TVA, pas qu'aucune ligne n'est jamais dupliquée. Si les frais de port et les frais d'emballage se ressemblent aujourd'hui mais changeront pour des raisons différentes, je les laisse séparés. J'applique la règle de trois : j'attends le troisième cas réel pour factoriser, parce qu'alors je vois ce qui varie vraiment. Quand une fonction commune a pris cinq booléens, c'est une mauvaise abstraction : je remets la duplication, puis je refactorise proprement. En revanche, une même règle métier copiée à deux endroits, je la factorise tout de suite. »

**À relire** : [DRY, WET et AHA](../../knowledge/principes-conception.md#dry-wet-et-aha), [YAGNI et règle de trois](../../knowledge/principes-conception.md#yagni-et-regle-de-trois), [KISS](../../knowledge/principes-conception.md#kiss).

### « Composition ou héritage : comment choisis-tu ? Quand préférer Strategy à Template Method ? »

**En clair.** La boutique calcule des frais de port standard et express ; au lieu de deux sous-classes de `Order`, la commande reçoit un calculateur de frais qu'elle appelle. Par défaut je compose, c'est-à-dire que je donne à l'objet un collaborateur, et je garde l'héritage pour une vraie relation « est un ».

- Par défaut je compose : l'objet reçoit un collaborateur et lui délègue, ce qui se teste avec un faux et se combine librement (« Design Patterns », Gamma et coauteurs, 1994).
- J'hérite pour une vraie relation « est un » qui respecte Liskov, sur un niveau, ou quand le framework l'impose.
- Je passe à Strategy dès que l'héritage dépasse un niveau ou qu'une variante change beaucoup d'étapes.
- J'applique la <span class="term" data-term="law-of-demeter">loi de Déméter</span> : pas de `order.customer.address.city` pour décider à la place des objets voisins.

**La phrase à éviter** : « J'utilise l'héritage pour réutiliser du code. » Trois niveaux plus tard, changer la classe de base casse des sous-classes lointaines, et rien ne se teste isolément.

**Ma réponse en 30 secondes** :

> « Par défaut, je compose : par exemple, une commande reçoit un calculateur de frais de port et lui délègue le calcul. Ça se teste avec un faux calculateur, et je combine les variantes librement. J'hérite seulement pour une vraie relation « est un » qui respecte Liskov, sur un seul niveau, ou quand le framework l'impose. Template Method, c'est une classe mère qui fixe les étapes et des sous-classes qui en remplissent certaines ; Strategy, c'est un objet échangeable passé en paramètre. Je passe à Strategy dès que l'héritage dépasse un niveau ou qu'une variante change beaucoup d'étapes. »

**À relire** : [Composition plutôt qu'héritage](../../knowledge/principes-conception.md#composition-plutot-quheritage), [Loi de Déméter et Tell, don't ask](../../knowledge/principes-conception.md#loi-de-demeter-et-tell-dont-ask), [Strategy](../../knowledge/design-patterns-comportement.md#strategy-strategie), [Template Method](../../knowledge/design-patterns-comportement.md#template-method-patron-de-methode).

### « Quels design patterns utilises-tu au quotidien ? Pourquoi dit-on que le Singleton est un anti-pattern ? »

**En clair.** Dans la boutique, un Singleton `Config` garde le taux de TVA : un test le passe à 0 %, et le test suivant, qui ne s'y attend pas, échoue au hasard. Un pattern est une solution connue à un problème courant ; le Singleton pose problème parce qu'il crée un état global impossible à remplacer en test.

- Je pars d'un cas réel : Strategy pour des frais de port standard et express, Builder pour des données de test lisibles (`an_order().paid().build()`), Adapter devant une API tierce.
- Le Singleton crée un état global partagé entre les tests et impossible à remplacer par un double : je laisse le conteneur d'<span class="term" data-term="dependency-injection">injection de dépendances</span> garder l'instance unique.
- Je dis toujours quand je n'utiliserais pas le pattern : un `if` suffit tant qu'il n'y a que deux cas stables.

**La phrase à éviter** : « J'utilise le Singleton pour la config et la connexion à la base, c'est pratique. » Les tests se contaminent entre eux et je ne peux pas substituer un faux, donc la suite devient instable.

**Ma réponse en 30 secondes** :

> « J'utilise les patterns quand un cas réel les appelle. Par exemple, Strategy pour des frais de port standard et express, Builder pour écrire des données de test lisibles comme `an_order().paid().build()`, et Adapter devant une API tierce pour ne pas répandre son format dans mon code. Le Singleton est vu comme un anti-pattern parce qu'il crée un état global partagé entre les tests, impossible à remplacer par un faux. Je préfère que le conteneur d'injection de dépendances garde l'instance unique, et que chaque classe la reçoive en paramètre. Et je ne mets pas de pattern quand un simple `if` suffit, tant qu'il n'y a que deux cas stables. »

**À relire** : [Singleton](../../knowledge/design-patterns.md#singleton), [Injection de dépendances](../../knowledge/design-patterns.md#injection-de-dependances), [Builder](../../knowledge/design-patterns.md#builder-monteur), [Adapter](../../knowledge/design-patterns.md#adapter-adaptateur).

### « Observer ou appels directs ? Qu'est-ce qu'un middleware ? »

**En clair.** Quand une commande est payée, orders-service publie un événement et trois abonnés réagissent : facture, e-mail, points de fidélité. Ajouter un abonné devient facile, mais si l'e-mail part avant que la facture ait réussi, rien dans le code ne l'empêche.

- Avec Observer, l'émetteur ne connaît plus ses abonnés : ajouter un traitement est facile, mais l'ordre et la gestion d'erreur ne sont plus écrits nulle part.
- Quand la facturation doit réussir avant l'e-mail, je garde des appels directs.
- Un middleware est une chaîne de responsabilité : chaque maillon traite ce qui le concerne puis passe la main ou coupe court, et l'ordre de la chaîne est testé.

**La phrase à éviter** : « Observer, c'est toujours mieux, ça découple. » Je perds l'ordre et la gestion d'erreur, et un client reçoit un e-mail de confirmation pour une facture qui a échoué.

**Ma réponse en 30 secondes** :

> « Avec Observer, l'émetteur publie un événement sans connaître ses abonnés : ajouter un traitement est facile. Le prix, c'est que l'ordre d'exécution et la gestion des erreurs ne sont écrits nulle part. Par exemple, quand la facturation doit réussir avant l'envoi de l'e-mail, je garde des appels directs, dans cet ordre. Un middleware, c'est une chaîne de maillons, comme l'authentification, puis la journalisation, puis le contrôleur : chaque maillon traite sa part, puis passe la main ou coupe court. Je teste l'ordre de la chaîne, parce qu'un maillon mal placé peut laisser passer une requête non authentifiée. »

**À relire** : [Observer](../../knowledge/design-patterns-comportement.md#observer-observateur), [Chain of Responsibility](../../knowledge/design-patterns-comportement.md#chain-of-responsibility-chaine-de-responsabilite).

### « Comment empêches-tu qu'une commande expédiée soit payée une deuxième fois ? »

**En clair.** Dans la boutique, la commande 42 est déjà expédiée quand grace clique deux fois sur « Payer », et deux requêtes arrivent en même temps. Une table des transitions autorisées dit ce qui est permis, et la base le garantit même quand deux requêtes se croisent.

- Je modélise les statuts comme une machine à états : une table des transitions autorisées, testée ligne par ligne.
- Je double la règle en base (mise à jour conditionnelle sur le statut), parce que deux requêtes simultanées passent à travers un simple `if`.
- Pour une action rejouée depuis une file, je garde un identifiant d'action déjà traitée.

**La phrase à éviter** : « Je mets un `if` qui vérifie le statut avant de débiter. » Deux requêtes simultanées lisent toutes les deux l'ancien statut, passent le `if`, et le client est débité deux fois.

**Ma réponse en 30 secondes** :

> « Je modélise les statuts comme une machine à états : une table qui dit, par exemple, qu'une commande passe de « créée » à « payée » puis à « expédiée », mais jamais de « expédiée » à « payée ». Je teste cette table ligne par ligne. Comme deux requêtes simultanées passent à travers un simple `if`, je double la règle en base avec une mise à jour conditionnelle : `UPDATE orders SET status = 'paid' WHERE id = 42 AND status = 'created'`. Si aucune ligne n'est modifiée, je refuse le paiement. Et pour une action rejouée depuis une file de messages, je garde l'identifiant des actions déjà traitées pour ne pas les refaire. »

**À relire** : [State](../../knowledge/design-patterns-comportement.md#state-etat), [Command](../../knowledge/design-patterns-comportement.md#command-commande), et l'[exercice 7](exercices.md#exercice-7-deboguer-un-double-paiement).

### « Comment gères-tu les erreurs dans ton code ? Exceptions ou type résultat ? »

**En clair.** Dans orders-service, « stock insuffisant » est une réponse normale qu'on montre au client, alors que « base injoignable » est une panne. Je traite les deux différemment : la première fait partie du contrat, la seconde remonte et déclenche une alerte.

- Je sépare les erreurs métier attendues (stock insuffisant), qui font partie du contrat, des pannes (base injoignable), que je laisse remonter.
- J'applique l'<span class="term" data-term="fail-fast">échec rapide</span> : une entrée invalide est refusée dès l'entrée de la fonction (Jim Shore, IEEE Software, 2004).
- Je n'avale jamais une exception ; à la frontière, je traduis en code HTTP ou en message utile, sans fuite d'information.
- Je journalise une seule fois, avec un <span class="term" data-term="correlation-id">identifiant de corrélation</span>.

**La phrase à éviter** : « J'entoure tout d'un `try/except` pour que l'application ne plante jamais. » L'erreur est avalée, le client voit une commande validée qui n'existe pas, et personne n'a de trace pour comprendre.

**Ma réponse en 30 secondes** :

> « Je sépare deux familles d'erreurs. Les erreurs métier attendues, comme un stock insuffisant, font partie du contrat : je les renvoie clairement, par une exception dédiée ou un type résultat, selon les conventions du projet. Les pannes, comme une base injoignable, je les laisse remonter jusqu'à la frontière. Je refuse une entrée invalide dès le début de la fonction, c'est l'échec rapide. Je n'avale jamais une exception : à la frontière, je la traduis en code HTTP ou en message utile, sans fuite d'information, et je la journalise une seule fois avec un identifiant de corrélation, c'est-à-dire un numéro qui suit la requête d'un service à l'autre. »

**À relire** : [Gestion des erreurs](../../knowledge/principes-conception.md#gestion-des-erreurs), [Pas de valeur de repli qui masque un trou](../../knowledge/qualite.md#pas-de-valeur-de-repli-qui-masque-un-trou), [Format d'erreur](../../knowledge/api-rest-async.md#format-derreur).

### « Comment conçois-tu une bibliothèque ou une CLI interne qui évolue sans casser ses utilisateurs ? »

**En clair.** team-core publie une bibliothèque `money-utils` utilisée par six équipes ; ada renomme une fonction dans une version mineure, et trois builds cassent le lendemain. Le numéro de version doit prévenir les utilisateurs : une rupture, c'est une version majeure annoncée.

- Je publie chaque version avec un numéro SemVer et un changelog : une rupture, une version majeure.
- Je pars du principe que tout comportement visible finira par être utilisé par quelqu'un (loi de Hyrum).
- Je déprécie avant de retirer, et je garde des dépendances sans cycle, tournées vers plus stable que moi.

**La phrase à éviter** : « Je fais attention à ne rien casser. » Sans numéro de version qui l'annonce ni période de dépréciation, chaque équipe découvre la rupture au moment où son build casse.

**Ma réponse en 30 secondes** :

> « Je publie chaque version avec un numéro SemVer et un changelog : correctif, ajout compatible ou rupture, et une rupture veut dire version majeure. Par exemple, si je veux renommer une fonction de `money-utils`, je garde l'ancien nom qui appelle le nouveau, je le marque déprécié avec un avertissement, et je ne le retire qu'à la version majeure suivante. Je pars du principe que tout comportement visible finira par être utilisé par quelqu'un, même un message d'erreur : c'est la loi de Hyrum. Je garde aussi des dépendances sans cycle, tournées vers des modules plus stables que le mien. Pour un script jetable que je suis seul à utiliser, je ne mets pas tout ce processus. »

**À relire** : [Principes des composants](../../knowledge/principes-conception.md#principes-des-composants), [Principe de moindre surprise](../../knowledge/principes-conception.md#principe-de-moindre-surprise), [Loi de Hyrum](../../knowledge/lois-et-principes.md#loi-de-hyrum), [SemVer](../../knowledge/api-rest-async.md#semver-ce-que-dit-le-numero-de-version), [Points d'extension par plugins](../../knowledge/principes-conception.md#points-dextension-par-plugins).

## Tester son propre code

### « Comment décides-tu quoi tester, et à quel niveau ? Pyramide ou trophée ? »

**En clair.** Dans la boutique, une erreur dans le calcul des remises coûte de l'argent à chaque commande, alors qu'un pied de page mal aligné ne coûte presque rien. Je teste d'abord ce qui coûterait cher si ça cassait, au niveau le plus bas qui peut le prouver.

- Je pars du risque : qu'est-ce qui coûterait cher si ça cassait ?
- La logique métier (prix, validation) part en <span class="term" data-term="unit-test">tests unitaires</span> nombreux, avec les cas limites ; les requêtes SQL et transactions en <span class="term" data-term="integration-test">tests d'intégration</span> sur une vraie base jetable ; quelques tests de bout en bout pour les parcours critiques.
- La forme dépend du contexte (pyramide de Mike Cohn, 2009 ; trophée de Kent C. Dodds, 2018) : ma règle, une vraie requête dès qu'elle peut prouver le comportement.
- Je teste ce que fait le code, pas comment il le fait, pour pouvoir refactorer sans réécrire les tests.

**La phrase à éviter** : « Je vise 100 % de tests unitaires partout. » J'écris beaucoup de tests sur du code sans risque, et je rate la requête SQL fausse qu'aucun test unitaire ne voit.

**Ma réponse en 30 secondes** :

> « Je pars du risque : qu'est-ce qui coûterait cher si ça cassait ? Par exemple, le calcul des remises part en nombreux tests unitaires, avec les cas limites comme une remise à 0 % ou à 100 %. Les requêtes SQL et les transactions, je les teste en intégration sur une vraie base jetable, parce qu'un faux ne verrait pas une jointure fausse. Je garde quelques tests de bout en bout pour les parcours critiques, comme passer une commande. Pyramide ou trophée, la forme dépend du projet ; ma règle, c'est de tester ce que fait le code et pas comment il le fait, pour pouvoir refactorer sans réécrire les tests. »

**À relire** : [Pyramide, trophée, nid d'abeille](../../knowledge/qualite.md#pyramide-trophee-nid-dabeille-la-forme-dune-suite), [Choisir le bon niveau de test](../../knowledge/qualite.md#choisir-le-bon-niveau-de-test), [Test basé sur les risques](../../knowledge/conception-tests.md#test-base-sur-les-risques), [Partitions d'équivalence et valeurs limites](../../knowledge/conception-tests.md#partitions-dequivalence-et-valeurs-limites).

### « Pratiques-tu le TDD, et quand ne le fais-tu pas ? »

**En clair.** ada doit écrire la fonction qui calcule les frais de port selon le poids et le pays : la règle est claire, donc elle écrit d'abord un test qui échoue, puis le code qui le fait passer. Le TDD, c'est écrire le test avant le code ; il marche bien quand je sais ce que je veux, moins quand j'explore.

- J'utilise le <span class="term" data-term="tdd">TDD</span> quand la règle est claire et la logique riche : calcul, validation, parseur, correction de bug (Kent Beck, 2002 ; « Canon TDD », 2023).
- Je commence par la liste des scénarios, puis je les transforme un par un en test qui échoue.
- Quand je ne sais pas encore ce que je construis, je fais un <span class="term" data-term="spike">spike</span> jetable, puis je reprends proprement avec des tests.
- Pour un bug, j'écris toujours d'abord le test qui le reproduit.

**La phrase à éviter** : « Je fais toujours du TDD, sans exception. » Le recruteur entend un dogme : sur un prototype où je découvre encore le besoin, j'écris des tests que je jetterai le lendemain.

**Ma réponse en 30 secondes** :

> « J'utilise le TDD, c'est-à-dire écrire le test avant le code, quand la règle est claire et la logique riche : un calcul, une validation, un parseur. Par exemple, pour les frais de port, je liste d'abord les scénarios, colis léger en France, colis lourd à l'étranger, poids nul, puis je les transforme un par un en test qui échoue avant d'écrire le code. Pour un bug, j'écris toujours d'abord le test qui le reproduit. Je ne fais pas de TDD quand je ne sais pas encore ce que je construis : je fais un spike, un prototype jetable, puis je reprends proprement avec des tests. »

**À relire** : [TDD en pratique](../../knowledge/conception-tests.md#tdd-en-pratique), et l'[exercice 3](exercices.md#exercice-3-ecrire-une-fonction-pure-en-tdd).

### « Quand utiliser un mock, et quand une vraie dépendance ? Quelle différence entre mock, stub et fake ? »

**En clair.** orders-service appelle une API de paiement externe et sa propre base PostgreSQL : en test, je remplace l'API externe par un faux, mais je garde une vraie base. Je double ce que je ne contrôle pas, et je teste pour de vrai ce qui m'appartient.

- Je double ce qui sort de mon contrôle : API tierce, e-mail, horloge, aléatoire.
- Je préfère un <span class="term" data-term="fake-object">fake</span> simple à un <span class="term" data-term="mock">mock</span> qui vérifie chaque appel : le fake teste le résultat, pas la manière (Martin Fowler, « Mocks Aren't Stubs », 2007).
- Je ne mocke pas ma propre base : une requête fausse ou une contrainte oubliée ne se voient qu'avec une vraie base, démarrée par <span class="term" data-term="testcontainers">Testcontainers</span>.
- Je choisis par voisin : école de Detroit par défaut, un mock quand l'échange est le comportement ; « don't mock what you don't own » (Freeman et Pryce, 2009).

**La phrase à éviter** : « Je mocke toutes les dépendances, base comprise, pour avoir des tests rapides. » Les tests passent alors qu'une requête SQL est fausse ou qu'une contrainte manque, et le bug n'apparaît qu'en production.

**Ma réponse en 30 secondes** :

> « Je remplace par un double ce qui sort de mon contrôle : une API tierce, l'envoi d'e-mail, l'horloge, l'aléatoire. Un stub renvoie une réponse préparée, un fake est une petite implémentation qui marche vraiment, comme un dépôt en mémoire, et un mock vérifie les appels qu'il reçoit. Je préfère un fake, parce qu'il teste le résultat et pas la manière, donc il survit à un refactoring. Je ne mocke pas ma propre base : je lance une vraie base jetable avec Testcontainers, sinon une contrainte oubliée passe inaperçue. Je prends un mock seulement quand l'échange est le comportement à tester, par exemple vérifier qu'un e-mail part bien une seule fois. »

**À relire** : [Double de test](../../knowledge/qualite.md#double-de-test-mock-stub-fake), [Écoles de Londres et de Detroit](../../knowledge/qualite.md#ecoles-de-londres-et-de-detroit-isoler-ou-non-lunite), [Tests d'intégration avec Testcontainers](../../knowledge/qualite.md#tests-dintegration-avec-testcontainers), [Tests de contrat et mocks d'API](../../knowledge/qualite.md#tests-de-contrat-et-mocks-dapi).

### « Comment rends-tu un test fiable et lisible ? Que fais-tu d'un test instable ? »

**En clair.** Le test « refuse un code promo expiré » passe toute la journée et échoue chaque soir après 23 h, parce qu'il lit l'heure réelle. Un test fiable contrôle tout ce qui varie, et un test instable est un bug à traiter, pas un test à relancer.

- Je contrôle tout ce qui varie : j'injecte une horloge au lieu d'appeler `now()`, je fixe la graine de l'aléatoire, je ne dépends ni de l'ordre ni des données d'un autre test.
- Un test, un comportement, un nom qui le dit (« refuse un code promo expiré »), et la forme préparer, agir, vérifier.
- J'attends un état, jamais un délai fixe.
- Un <span class="term" data-term="flaky-test">test instable</span> est un bug : je le mets en quarantaine avec un ticket, puis je trouve si le test est faux ou s'il révèle une vraie course dans le code (principes FIRST, cités dans « Clean Code », 2008).

**La phrase à éviter** : « Un test instable, je le relance jusqu'à ce qu'il passe. » L'équipe apprend à ignorer le rouge, et une vraie race condition dans le code finit en production.

**Ma réponse en 30 secondes** :

> « Je rends un test fiable en contrôlant tout ce qui varie : j'injecte une horloge au lieu d'appeler `now()`, je fixe la graine de l'aléatoire, et je ne dépends ni de l'ordre des tests ni des données d'un autre test. Chaque test vérifie un seul comportement, avec un nom qui le dit, comme « refuse un code promo expiré », et la forme préparer, agir, vérifier. J'attends un état, jamais un délai fixe. Un test instable, c'est un test qui passe ou échoue sans changement de code : je le mets en quarantaine avec un ticket. Puis je cherche si c'est le test qui est faux ou s'il révèle une vraie course dans le code. »

**À relire** : [Test instable](../../knowledge/qualite.md#test-instable-flaky), [Stratégie face à un test instable](../../knowledge/qualite.md#strategie-face-a-un-test-instable), [Données de test](../../knowledge/conception-tests.md#donnees-de-test-builder-object-mother-isolation), [DAMP plutôt que DRY dans les tests](../../knowledge/conception-tests.md#damp-plutot-que-dry-dans-les-tests), [Pousser le non-déterminisme aux bords](../../knowledge/determinisme.md#pousser-le-non-determinisme-aux-bords), [Horloge injectée](../../knowledge/determinisme.md#horloge-injectee).

### « La couverture de code est-elle un bon indicateur ? 100 %, c'est suffisant ? »

**En clair.** grace atteint 100 % de couverture sur le module de remises avec des tests qui appellent le code sans rien vérifier. La couverture dit quel code a été exécuté, pas quel code a été vérifié.

- La couverture dit quel code a été exécuté, pas quel code a été vérifié.
- Je pose un gate sur le nouveau code seulement, pas un objectif global qui pousse à écrire des tests sans assertion.
- Le mutation testing montre un mutant qui survit malgré 100 % de couverture ; je le réserve au code critique, parce qu'il coûte du temps de calcul.

**La phrase à éviter** : « Oui, on vise 100 % de couverture. » L'objectif pousse à écrire des tests sans assertion, le chiffre monte et les bugs restent.

**Ma réponse en 30 secondes** :

> « La couverture me dit quel code a été exécuté par les tests, pas quel code a été vérifié. Par exemple, un test qui appelle la fonction de remise sans regarder le résultat donne 100 % de couverture et ne protège rien. Je pose donc un seuil sur le nouveau code seulement, pas un objectif global qui pousse à tricher. Pour savoir si les tests vérifient vraiment, j'utilise le mutation testing : un outil modifie le code, par exemple un `>` en `>=`, et si aucun test n'échoue, il manque une vérification. Je le réserve au code critique, parce qu'il coûte cher en temps de calcul. »

**À relire** : [Ce qu'elle dit et ce qu'elle ne dit pas](../../knowledge/qualite.md#ce-quelle-dit-et-ce-quelle-ne-dit-pas), [Mutation testing](../../knowledge/qualite.md#mutation-testing-tester-les-tests), [Deux gates suffisent](../../knowledge/qualite.md#deux-gates-suffisent), [Loi de Goodhart](../../knowledge/lois-et-principes.md#loi-de-goodhart).

### « Comment testes-tu un traitement asynchrone sans `sleep` fixe ? »

**En clair.** Après une commande, un worker envoie l'e-mail de confirmation en arrière-plan ; le test fait `sleep(2)` puis vérifie, et il échoue les jours où la CI est lente. J'attends une condition avec un délai maximal, au lieu d'une pause fixe.

- J'attends une condition avec un délai maximal, au lieu d'une pause fixe qui est soit trop longue, soit trop courte.
- Je teste aussi le message reçu deux fois et le message qui part en file des messages morts.

**La phrase à éviter** : « J'ajoute un `sleep` un peu plus long. » La suite devient lente pour tout le monde, et elle échoue quand même le jour où la CI est encore plus lente.

**Ma réponse en 30 secondes** :

> « Une pause fixe est soit trop longue, et la suite ralentit, soit trop courte, et le test échoue au hasard. Donc j'attends une condition, par exemple « l'e-mail est arrivé dans la boîte de test », en vérifiant toutes les 100 millisecondes, avec un délai maximal de 5 secondes (chiffres d'exemple). Le test se termine dès que la condition est vraie. Je teste aussi deux cas souvent oubliés : le même message reçu deux fois, qui ne doit pas envoyer deux e-mails, et le message qui échoue et part en file des messages morts, la file où l'on range les messages impossibles à traiter. »

**À relire** : [Tester l'asynchrone](../../knowledge/api-rest-async.md#tester-lasynchrone).

### « Qu'est-ce qu'un code déterministe, et où est-ce indispensable ? »

**En clair.** Le rapport de chiffre d'affaires de la boutique donne un total différent à chaque recalcul, parce qu'il lit l'heure courante et parcourt les données dans un ordre qui change. Un code déterministe donne la même sortie pour les mêmes entrées ; l'heure, le hasard et le réseau lui sont passés en paramètres.

- Déterministe : les mêmes entrées donnent la même sortie ; l'heure, le hasard, l'ordre et le réseau arrivent en paramètres au lieu d'être lus par le cœur du code.
- Dans les tests, ça supprime les tests instables ; dans certains domaines, c'est une condition de fonctionnement : le rejeu d'un workflow durable, la réplication par machine à états, le lockstep d'un jeu en réseau, le recalcul d'un rapport réglementaire.
- En embarqué temps réel, le déterminisme porte aussi sur le temps : tenir l'échéance dans le pire cas.

**La phrase à éviter** : « Déterministe, ça veut dire sans bug. » C'est une confusion : un code peut être faux de façon parfaitement reproductible, et le recruteur voit que je ne connais pas la notion.

**Ma réponse en 30 secondes** :

> « Un code est déterministe quand les mêmes entrées donnent toujours la même sortie. Pour y arriver, je fais entrer l'heure, le hasard, l'ordre et le réseau en paramètres, au lieu que le cœur du code les lise lui-même. Dans les tests, ça supprime une grande partie des tests instables. Dans certains domaines, c'est une condition de fonctionnement : rejouer un workflow durable, garder plusieurs copies d'un système synchronisées, faire tourner un jeu en réseau à l'identique chez chaque joueur, ou recalculer un rapport réglementaire au centime près. En embarqué temps réel, le déterminisme porte aussi sur le temps : tenir l'échéance même dans le pire cas. »

**À relire** : [Déterminisme](../../knowledge/determinisme.md), [Le déterminisme par domaine](../../knowledge/determinisme.md#le-determinisme-par-domaine), [Déterminisme et rejeu](../../knowledge/architecture.md#determinisme-et-rejeu), [Déterminisme et IA](../../knowledge/determinisme-ia.md), [Systèmes embarqués et temps réel](../../knowledge/temps-reel.md).

## Code existant, refactoring et dette technique

### « Comment modifies-tu un code legacy qui n'a pas de tests ? »

**En clair.** ada doit ajouter une remise dans une fonction de 400 lignes sans aucun test, qui appelle directement la base et l'API de paiement. Je ne réécris pas tout : je fige d'abord ce que le code fait aujourd'hui, puis je fais pousser la nouvelle logique à côté, testée.

- Je ne réécris pas : je cherche le plus petit endroit à changer et un point d'où observer le comportement.
- Si le code est trop couplé, je crée un <span class="term" data-term="seam">seam</span> minimal, par exemple la dépendance gênante passée en paramètre avec une valeur par défaut.
- J'écris des <span class="term" data-term="characterization-test">tests de caractérisation</span> qui figent ce que le code fait aujourd'hui, même si c'est bizarre.
- Je fais pousser la nouvelle logique dans une fonction testée (Sprout Method), appelée depuis l'ancien code (Michael Feathers, « Working Effectively with Legacy Code », 2004).

**La phrase à éviter** : « Je réécris le module proprement. » La réécriture prend des semaines, perd des comportements que personne n'avait documentés, et casse des clients qui en dépendaient.

**Ma réponse en 30 secondes** :

> « Je ne réécris pas : je cherche le plus petit endroit à changer et un point d'où observer le comportement. Si le code est trop couplé, je crée une couture, par exemple je passe la connexion à la base en paramètre avec une valeur par défaut, pour pouvoir la remplacer en test. J'écris ensuite des tests de caractérisation, qui figent ce que le code fait aujourd'hui, même si c'est bizarre. Puis je fais pousser la nouvelle règle de remise dans une petite fonction testée, appelée depuis l'ancien code. La réécriture complète, je ne l'envisage que si le code est petit et bien compris. »

**À relire** : [Modifier du code legacy](../../knowledge/principes-conception.md#modifier-du-code-legacy), [Tests de caractérisation et golden master](../../knowledge/conception-tests.md#tests-de-caracterisation-et-golden-master).

### « Quand refactores-tu, et comment le fais-tu sans casser le comportement ? »

**En clair.** ada doit ajouter un mode de livraison, mais le calcul des frais est un `if` géant ; elle extrait d'abord le calcul dans une fonction propre, puis ajoute le mode. Je refactore au moment où je dois toucher le code, en petits pas, sans changer le comportement.

- Je refactore au moment où je dois toucher le code : « make the change easy, then make the easy change » (Kent Beck, 2012).
- Je traite les <span class="term" data-term="code-smell">odeurs de code</span> qui gênent ce changement précis, pas toutes celles du fichier.
- Petits pas (renommer, extraire, déplacer), tests lancés après chaque étape, refactorings automatiques de l'IDE.
- Je sépare un commit `refactor:` sans changement de comportement du commit `feat:` ou `fix:` (catalogue de Martin Fowler, « Refactoring », 1999, 2e édition 2018).

**La phrase à éviter** : « Je refactore tout le fichier pendant que j'y suis. » La MR devient énorme, le relecteur ne voit plus le vrai changement, et un bug se glisse dans le lot.

**Ma réponse en 30 secondes** :

> « Je refactore au moment où je dois toucher le code : d'abord je rends le changement facile, puis je fais le changement facile. Par exemple, avant d'ajouter un mode de livraison, j'extrais le calcul des frais dans une fonction, sans changer son comportement. Je ne traite que les défauts qui gênent ce changement précis, pas tout le fichier. J'avance en petits pas, renommer, extraire, déplacer, avec les refactorings automatiques de l'IDE, et je lance les tests après chaque étape. Je mets le refactoring dans un commit `refactor:` séparé du commit `feat:`, pour que le relecteur voie clairement ce qui change de comportement. »

**À relire** : [Refactoring en petits pas](../../knowledge/principes-conception.md#refactoring-en-petits-pas), [Extraire au lieu d'empiler](../../knowledge/qualite.md#extraire-au-lieu-dempiler), et l'[exercice 1](exercices.md#exercice-1-refactorer-une-fonction-longue-sans-changer-son-comportement).

### « Tu trouves un bout de code que personne ne comprend : tu le supprimes ? »

**En clair.** Dans orders-service, grace trouve une fonction `legacy_fix_rounding` que personne ne semble appeler et que personne ne comprend. Avant d'enlever une barrière, je cherche pourquoi elle a été posée : c'est la barrière de Chesterton.

- Je cherche d'abord pourquoi il est là : historique Git, ticket lié, appelants.
- Je le retire par étapes réversibles : un log ou une métrique pour voir s'il est appelé, puis la suppression derrière une MR courte.

**La phrase à éviter** : « Oui, s'il n'est pas compris, je le supprime. » Ce code corrigeait peut-être un arrondi pour un client précis, et la suppression casse ses factures en silence.

**Ma réponse en 30 secondes** :

> « Je ne le supprime pas tout de suite : je cherche d'abord pourquoi il est là. Je regarde l'historique Git avec `git log` et `git blame`, le ticket lié au commit, et qui appelle ce code, y compris par un nom écrit dans un fichier de configuration. Si je ne trouve rien de clair, je le retire par étapes réversibles : j'ajoute un log ou une métrique pour voir s'il est appelé en production pendant quelque temps. Si rien ne l'appelle, je le supprime dans une MR courte, facile à annuler. Pour du code mort évident, comme une fonction privée sans aucun appelant, je supprime directement. »

**À relire** : [Barrière de Chesterton](../../knowledge/lois-et-principes.md#barriere-de-chesterton), [Je cherche qui a écrit une ligne](../../knowledge/git.md#je-cherche-qui-a-ecrit-une-ligne-ou-quand-un-bug-est-apparu).

### « Comment parles-tu de dette technique à ton équipe et au Product Owner ? »

**En clair.** Chaque nouvelle règle de prix prend trois jours à team-core au lieu d'un, parce que le module de prix est un enchevêtrement (chiffres d'exemple). La dette technique, c'est ce que coûte aujourd'hui un raccourci pris hier ; au PO, je la présente en jours perdus et en bugs, pas en « code sale ».

- Je ne dis pas « le code est sale », je dis ce que la <span class="term" data-term="technical-debt">dette technique</span> coûte : « chaque règle de prix prend trois jours au lieu d'un, et deux bugs de calcul ce trimestre » (chiffres d'exemple).
- Je ne parle que de la dette des zones souvent modifiées, les points chauds (Adam Tornhill, 2015).
- Je propose un remboursement par tranches dans les fonctionnalités qui touchent la zone, et je note chaque dette avec son impact dans le backlog (Ward Cunningham, OOPSLA, 1992).

**La phrase à éviter** : « Le code est sale, il nous faut un sprint de refactoring. » Le PO n'entend aucun gain pour l'utilisateur et refuse, et la dette continue de coûter.

**Ma réponse en 30 secondes** :

> « Je ne dis pas « le code est sale », je dis ce que la dette coûte. Par exemple : « chaque nouvelle règle de prix nous prend trois jours au lieu d'un, et on a eu deux bugs de calcul ce trimestre », avec des chiffres d'exemple. Je ne parle que de la dette des zones souvent modifiées, parce qu'une dette dans un code que personne ne touche ne coûte presque rien. Je propose de la rembourser par tranches, dans les fonctionnalités qui touchent déjà la zone, plutôt qu'un gros chantier à part. Et je note chaque dette avec son impact dans le backlog, pour que le PO puisse arbitrer. »

**À relire** : [Dette technique](../../knowledge/principes-conception.md#dette-technique), [Présenter un compromis technique en termes métier](../../knowledge/culture-entreprise.md#presenter-un-compromis-technique-en-termes-metier).

## Revue de code et Git

### « Comment fais-tu une bonne revue de code ? »

**En clair.** grace relit la MR d'ada qui ajoute un code promo : elle lit d'abord le ticket, puis vérifie qu'un code expiré est bien refusé, avant de regarder les noms de variables. Une bonne revue cherche d'abord ce qui casse, et prouve chaque remarque.

- Je lis d'abord la description et le ticket : sans l'intention, je ne peux pas juger si la <span class="term" data-term="merge-request">MR</span> fait bien ce qu'elle veut.
- Dans l'ordre : justesse (cas limites, erreurs, concurrence), tests, sécurité, lisibilité ; le style, je le laisse au lint.
- Je classe chaque remarque (bloquant, suggestion, question, <span class="term" data-term="nit">nit</span>) et je la prouve par `fichier:ligne` et un scénario qui casse.
- Je commente le code, pas la personne, je propose une solution, et je réponds dans la journée (Google Engineering Practices, 2019).

**La phrase à éviter** : « Je regarde surtout le style et le nommage. » Le lint le fait déjà, et le vrai bug, une remise appliquée deux fois, passe la revue.

**Ma réponse en 30 secondes** :

> « Je lis d'abord la description et le ticket, parce que sans l'intention, je ne peux pas juger si la MR fait ce qu'elle veut. Ensuite je regarde dans l'ordre : la justesse, avec les cas limites, les erreurs et la concurrence, puis les tests, la sécurité, et enfin la lisibilité ; le style, je le laisse au lint. Je classe chaque remarque, bloquant, suggestion, question ou détail, et je la prouve avec `fichier:ligne` et un scénario qui casse, par exemple « un code promo expiré hier passe encore ». Je commente le code, pas la personne, et je propose une solution. Et je réponds dans la journée, pour ne pas bloquer mon collègue. »

**À relire** : [Revue de code](../../knowledge/qualite.md#revue-de-code), [Prouver chaque remarque](../../knowledge/qualite.md#prouver-chaque-remarque), [Itérer jusqu'à zéro bloquant](../../knowledge/qualite.md#iterer-jusqua-zero-bloquant), [Préparer ma MR et recevoir une revue](../../knowledge/qualite.md#preparer-ma-mr-et-recevoir-une-revue), et l'[exercice 9](exercices.md#exercice-9-revue-de-code-dune-mr-de-developpeur-junior).

### « Comment réagis-tu aux remarques de revue sur ton propre code ? »

**En clair.** grace laisse sur la MR d'ada la remarque « je ne comprends pas ce `if` » ; au lieu d'expliquer dans un commentaire, ada renomme la condition en `is_eligible_for_free_shipping`. Si un relecteur n'a pas compris, le prochain lecteur ne comprendra pas non plus.

- Je rends la revue facile : une MR courte, une description qui dit le pourquoi et comment tester, une relecture de mon propre diff avant de demander un relecteur.
- Si le relecteur n'a pas compris, le prochain lecteur ne comprendra pas : souvent, je clarifie le code au lieu d'expliquer en commentaire.
- Je réponds à chaque remarque ; en désaccord, j'argumente avec un fait, et après deux échanges sans accord, on en parle de vive voix.
- Je ne suis pas mon code (Gerald Weinberg, « The Psychology of Computer Programming », 1971).

**La phrase à éviter** : « Je défends mon code, j'ai mes raisons. » Le recruteur imagine des revues interminables et un collègue qui prend chaque remarque comme une attaque.

**Ma réponse en 30 secondes** :

> « D'abord, je rends la revue facile : une MR courte, une description qui dit le pourquoi et comment tester, et je relis mon propre diff avant de demander un relecteur. Quand une remarque dit « je ne comprends pas », je clarifie souvent le code plutôt que d'expliquer en commentaire, parce que le prochain lecteur aura la même question. Je réponds à chaque remarque. En cas de désaccord, j'argumente avec un fait, une mesure ou un test, et après deux échanges sans accord, on en parle de vive voix. Une remarque porte sur mon code, pas sur moi. »

**À relire** : [Revue de code](../../knowledge/qualite.md#revue-de-code), [Je veux nettoyer mes commits avant la review](../../knowledge/git.md#je-veux-nettoyer-mes-commits-avant-la-review), [Désaccord et engagement](../../knowledge/culture-entreprise.md#desaccord-et-engagement), [Préparer ma MR et recevoir une revue](../../knowledge/qualite.md#preparer-ma-mr-et-recevoir-une-revue).

### « Quel workflow Git utilises-tu, et comment écris-tu tes commits ? »

**En clair.** ada travaille sur le code promo dans une branche qui vit deux jours, rebasée chaque matin sur `main`, avec des commits comme `feat(cart): refuse expired promo codes`. Des branches courtes et des commits qui expliquent le pourquoi évitent les gros conflits et aident le relecteur.

- Des branches courtes, de un à trois jours, rebasées souvent sur `main` : c'est proche du <span class="term" data-term="trunk-based-development">trunk-based development</span>.
- Des commits atomiques qui laissent les tests verts, avec des messages <span class="term" data-term="conventional-commits">Conventional Commits</span> (spécification 1.0.0, 2019) et un corps qui explique le pourquoi.
- Je peux nettoyer mes commits locaux, jamais une branche partagée, et je pousse avec `--force-with-lease` plutôt que `--force`.

**La phrase à éviter** : « Je fais un commit `wip` en fin de journée, et je fusionne quand tout est fini. » Le relecteur reçoit trois semaines de travail en un bloc, et l'historique n'explique rien.

**Ma réponse en 30 secondes** :

> « Je travaille avec des branches courtes, de un à trois jours, que je rebase souvent sur `main` : c'est proche du trunk-based development, où tout le monde intègre très souvent sur la branche principale. Chaque commit est atomique, il laisse les tests verts, et son message suit Conventional Commits, par exemple `fix(cart): refuse expired promo codes`, avec un corps qui explique le pourquoi. Je peux réécrire mes commits locaux pour les rendre lisibles avant la revue, mais jamais une branche partagée. Et quand je dois pousser après un rebase, j'utilise `--force-with-lease`, qui refuse d'écraser un travail qu'un collègue aurait poussé entre-temps. »

**À relire** : [J'écris un bon message de commit](../../knowledge/git.md#jecris-un-bon-message-de-commit-conventional-commits-specification-10-de-2019), [Trunk-based development](../../knowledge/livraison.md#trunk-based-development), [Je dois pousser après un rebase](../../knowledge/git.md#je-dois-pousser-apres-un-rebase).

### « Merge ou rebase ? Quelle différence entre `reset` et `revert` ? »

**En clair.** ada a fusionné sur `main` un commit qui casse le paiement ; si elle fait `reset` et force le push, l'historique de tous ses collègues ne correspond plus. Sur `main`, j'annule avec `revert`, qui ajoute un commit inverse sans réécrire l'histoire.

- Je <span class="term" data-term="git-rebase">rebase</span> ma branche quand je suis seul dessus, je merge sur une branche partagée.
- `reset` réécrit l'historique et reste local ; `revert` ajoute un commit inverse, sans danger sur `main`, donc c'est ce que j'utilise pour annuler un commit déjà fusionné.
- Ma règle : tout ce qui réécrit est sans danger sur ma branche seule, et dangereux dès qu'elle est partagée.

**La phrase à éviter** : « Je fais un `git reset --hard` puis un push forcé sur `main`. » Les collègues qui avaient déjà récupéré `main` se retrouvent avec des commits fantômes, et du travail peut être perdu.

**Ma réponse en 30 secondes** :

> « Je rebase ma branche quand je suis seul dessus, pour garder un historique propre, et je merge sur une branche partagée. `reset` déplace la branche en arrière et réécrit l'historique, donc je ne l'utilise que sur mon travail local. `revert` ajoute un nouveau commit qui fait l'inverse d'un ancien, sans rien réécrire. Par exemple, si un commit déjà fusionné sur `main` casse le paiement, je fais `git revert` et je pousse normalement. Ma règle : tout ce qui réécrit l'historique est sans danger sur ma branche seule, et dangereux dès qu'elle est partagée. »

**À relire** : [Ma branche est en retard sur main : merge ou rebase ?](../../knowledge/git.md#ma-branche-est-en-retard-sur-main-merge-ou-rebase), [Je me suis trompé : quelle commande ?](../../knowledge/git.md#je-me-suis-trompe-quelle-commande), [J'ai perdu un commit](../../knowledge/git.md#jai-perdu-un-commit-apres-un-reset-ou-un-rebase-rate).

### « Comment résous-tu un conflit, et un conflit dans un lockfile ? »

**En clair.** ada rebase sa branche et Git signale un conflit dans `package-lock.json`, un fichier de milliers de lignes généré par l'outil. Je ne fusionne pas ce fichier à la main : je prends une version et je laisse le gestionnaire de paquets le régénérer.

- Je lis les marqueurs et je rappelle le sens de « ours » et « theirs », qui s'inverse entre merge et rebase.
- Je ne fusionne pas un lockfile à la main : je prends une des deux versions et je le régénère avec le gestionnaire de paquets.

**La phrase à éviter** : « Je garde les deux côtés du conflit dans le lockfile. » Le fichier devient incohérent, et l'installation échoue ou installe des versions que personne n'a choisies.

**Ma réponse en 30 secondes** :

> « Pour un conflit de code, je lis les marqueurs, je comprends ce que fait chaque côté avant de choisir ou de combiner, puis je relance les tests. Attention : « ours » et « theirs » s'inversent entre merge et rebase ; pendant un rebase, « ours » désigne la branche sur laquelle je rejoue mes commits, donc souvent `main`. Pour un lockfile, le fichier qui fige les versions exactes des dépendances, je ne fusionne jamais à la main. Je prends une des deux versions, je vérifie que le manifeste est bien fusionné, puis je relance l'installation, par exemple `npm install`, qui régénère un lockfile cohérent. »

**À relire** : [J'ai un conflit](../../knowledge/git.md#jai-un-conflit), [Manifeste et lockfile](../../knowledge/gestionnaires-paquets.md#manifeste-et-lockfile).

### « Un mot de passe a été poussé dans le dépôt : que fais-tu ? »

**En clair.** ada pousse par erreur le mot de passe de la base dans `config.py` ; elle le retire au commit suivant, mais il reste dans l'historique et dans chaque clone. La première action est de changer le mot de passe, pas de nettoyer Git.

- Je change le secret d'abord : il reste dans l'historique et dans tous les clones, même après un commit qui le retire.
- `.gitignore` et `git rm --cached` évitent seulement la suite ; je préviens l'équipe et je vérifie les journaux d'accès.

**La phrase à éviter** : « Je fais un commit qui supprime le fichier, et c'est réglé. » Le secret reste lisible dans l'historique, et quiconque a cloné le dépôt peut encore l'utiliser.

**Ma réponse en 30 secondes** :

> « Je change le secret d'abord, parce qu'il reste dans l'historique et dans tous les clones, même après un commit qui le retire. Par exemple, si le mot de passe de la base est dans `config.py`, je génère un nouveau mot de passe et je mets à jour les services qui l'utilisent. Ensuite, j'empêche que ça recommence : j'ajoute le fichier à `.gitignore` et je le retire du suivi avec `git rm --cached`, mais ça ne protège que la suite. Je préviens l'équipe et je vérifie les journaux d'accès pour voir si le secret a été utilisé. Enfin, je fais lire le secret depuis l'environnement ou un gestionnaire de secrets. »

**À relire** : [Je veux ignorer un fichier](../../knowledge/git.md#je-veux-ignorer-un-fichier), [Les secrets](../../knowledge/securite.md#les-secrets).

## API et bases de données

### « Comment conçois-tu un endpoint REST propre ? »

**En clair.** La boutique doit créer une commande : `POST /orders` renvoie `201` avec l'adresse de la nouvelle commande, et `422` si le panier est vide. Je pars de ce que le client veut faire, et chaque cas a un code HTTP précis.

- Je pars de ce que le client veut faire, pas de mes tables : des ressources au pluriel (`/orders/42`), l'action portée par la méthode HTTP.
- Des <span class="term" data-term="http-status-code">codes HTTP</span> précis : `201` avec `Location`, `404`, `422` pour des données invalides, `409` pour un conflit (RFC 9110, 2022).
- Je valide les entrées à la frontière, je vérifie les droits, et je ne renvoie jamais un objet de base tel quel.
- Je décris le contrat dans un fichier <span class="term" data-term="openapi">OpenAPI</span> (3.1, 2021), et j'ajoute des champs sans en retirer, pour un client Tolerant Reader (Martin Fowler, 2011).

**La phrase à éviter** : « Je fais `POST /createOrder` et je renvoie toujours `200` avec un champ `error`. » Les clients et les outils de supervision ne voient pas les erreurs, et chaque client doit lire le corps pour savoir si ça a marché.

**Ma réponse en 30 secondes** :

> « Je pars de ce que le client veut faire, pas de mes tables : des ressources au pluriel comme `/orders/42`, et l'action portée par la méthode HTTP. Pour créer une commande, `POST /orders` répond `201` avec l'en-tête `Location`, qui donne l'adresse de la nouvelle commande, `422` si les données sont invalides, `409` en cas de conflit, et `404` si la ressource n'existe pas. Je valide les entrées à la frontière, je vérifie les droits, et je ne renvoie jamais l'objet de base tel quel, pour ne pas exposer de champs internes. Je décris le contrat dans un fichier OpenAPI. Et je fais évoluer la réponse en ajoutant des champs sans en retirer, pour ne pas casser les clients existants. »

**À relire** : [Ressource et URL](../../knowledge/api-rest-async.md#ressource-et-url), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse), [OpenAPI](../../knowledge/api-rest-async.md#openapi), [Tolerant Reader](../../knowledge/api-rest-async.md#tolerant-reader-un-client-qui-ne-casse-pas), et l'[exercice 5](exercices.md#exercice-5-concevoir-un-petit-endpoint-rest-avec-erreurs-et-pagination).

### « Quelle différence entre `PUT` et `PATCH` ? Comment rendre un `POST` rejouable sans risque ? »

**En clair.** grace paie sa commande, le réseau coupe avant la réponse, et son appli renvoie le même `POST /payments` : sans précaution, elle est débitée deux fois. Avec une clé d'idempotence, le serveur reconnaît la requête déjà traitée et renvoie la même réponse.

- `PUT` remplace toute la ressource et est idempotent ; `PATCH` modifie une partie et ne l'est pas forcément.
- Pour un `POST` de paiement, le client envoie une <span class="term" data-term="idempotency-key">clé d'idempotence</span> ; le serveur garde la réponse liée à cette clé et la renvoie si la requête revient.

**La phrase à éviter** : « `PUT` sert à modifier, `PATCH` aussi, c'est pareil. » Le recruteur voit que je ne sais pas quelles requêtes se rejouent sans risque, et c'est justement ce qu'il cherche.

**Ma réponse en 30 secondes** :

> « `PUT` remplace toute la ressource : l'envoyer deux fois donne le même résultat, il est donc idempotent. `PATCH` modifie une partie, et il ne l'est pas forcément, par exemple « ajoute 1 à la quantité ». Un `POST` de paiement n'est pas idempotent : si le réseau coupe et que l'appli renvoie la requête, le client risque d'être débité deux fois. Donc le client envoie une clé d'idempotence, un identifiant unique qu'il génère pour ce paiement. Le serveur garde la réponse liée à cette clé, et si la même clé revient, il renvoie la réponse enregistrée sans débiter à nouveau. »

**À relire** : [Les méthodes HTTP](../../knowledge/api-rest-async.md#les-methodes-http), [Idempotence](../../knowledge/architecture.md#idempotence).

### « Comment renvoies-tu les erreurs et pagines-tu une liste dans une API ? `401` ou `403` ? »

**En clair.** grace est connectée mais demande la facture d'un autre client : elle reçoit `403`, alors qu'un appel sans jeton reçoit `401`. Je renvoie les erreurs dans un seul format, et je pagine toute liste avec une limite fixée par le serveur.

- Un seul format d'erreur, <span class="term" data-term="problem-details">Problem Details</span> (RFC 9457, 2023), avec un `type` stable et la liste des champs en erreur ; jamais de trace d'exception au client.
- `401` quand je ne sais pas qui appelle, `403` quand je le sais mais qu'il n'a pas le droit.
- Je pagine toujours, avec une limite maximale côté serveur ; je passe à la <span class="term" data-term="cursor-pagination">pagination par curseur</span> dès que la liste est grande ou reçoit des insertions en continu.

**La phrase à éviter** : « `401` et `403`, c'est pareil, je renvoie `401` dès que c'est refusé. » Le client relance la connexion en boucle alors que le problème est un droit manquant, et le support reçoit des tickets incompréhensibles.

**Ma réponse en 30 secondes** :

> « J'utilise un seul format d'erreur, Problem Details, avec un `type` stable que le client peut tester et la liste des champs en erreur, et jamais de trace d'exception renvoyée au client. `401` veut dire « je ne sais pas qui appelle », par exemple un jeton absent ou expiré. `403` veut dire « je sais qui appelle, mais il n'a pas le droit », comme grace qui demande la facture d'un autre client. Je pagine toujours, avec une limite maximale côté serveur, par exemple 100 éléments. Et je passe à la pagination par curseur, où le client renvoie un repère du dernier élément vu, dès que la liste est grande ou reçoit des insertions en continu. »

**À relire** : [Format d'erreur](../../knowledge/api-rest-async.md#format-derreur), [Pagination](../../knowledge/api-rest-async.md#pagination), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse).

### « Comment fais-tu évoluer une API sans casser ses clients ? »

**En clair.** L'appli mobile de la boutique lit le champ `total` ; si orders-service le renomme en `amount`, les téléphones qui n'ont pas été mis à jour affichent un total vide. J'ajoute sans retirer, et une vraie rupture passe par une nouvelle version annoncée à l'avance.

- J'ajoute sans retirer ; pour une rupture, je fais un expand / contract annoncé par les en-têtes `Deprecation` et `Sunset`, et je monte la version majeure.
- Je pars du principe que tout comportement visible est utilisé : je garde des codes d'erreur stables.

**La phrase à éviter** : « Je préviens les clients par e-mail et je change le champ. » Les vieilles versions de l'appli continuent d'appeler l'API pendant des mois, et elles cassent le jour du changement.

**Ma réponse en 30 secondes** :

> « Ma première règle : j'ajoute sans retirer. Par exemple, si je veux renommer `total` en `amount`, j'ajoute `amount` et je garde `total` pour l'instant. Pour une vraie rupture, je fais un expand / contract : j'ajoute le nouveau champ, j'annonce le retrait de l'ancien avec les en-têtes `Deprecation` et `Sunset`, qui donnent la date de fin, je surveille qui l'utilise encore, puis je le retire et je monte la version majeure. Je pars du principe que tout comportement visible est utilisé par quelqu'un, donc je garde aussi les codes d'erreur stables. Pour une API interne qui n'a qu'un client, déployé en même temps qu'elle, je peux aller plus vite. »

**À relire** : [Versionner](../../knowledge/api-rest-async.md#versionner), [Loi de Hyrum](../../knowledge/lois-et-principes.md#loi-de-hyrum), [Principe de robustesse](../../knowledge/lois-et-principes.md#principe-de-robustesse-loi-de-postel).

### « Comment modélises-tu une table, et comment choisis-tu tes index ? »

**En clair.** La table `orders` de la boutique est interrogée surtout par « les commandes du client 7, les plus récentes d'abord » ; un index sur `(customer_id, created_at)` sert exactement cette requête. Je mets les règles dans la base, et j'indexe d'après les requêtes réelles, pas au hasard.

- Je modélise le métier, je <span class="term" data-term="db-normalization">normalise</span> par défaut, et je mets les règles dans la base : clé primaire, `NOT NULL`, unicité, <span class="term" data-term="foreign-key">clés étrangères</span>. Le code peut avoir un bug, la contrainte tient toujours.
- J'indexe d'après les requêtes réelles (colonnes du `WHERE`, des jointures, du `ORDER BY`), l'égalité d'abord puis la plage ou le tri dans un index composite (Markus Winand, « SQL Performance Explained », 2012).
- Je vérifie avec le <span class="term" data-term="execution-plan">plan d'exécution</span>, et je n'indexe pas tout : chaque index ralentit les écritures.

**La phrase à éviter** : « Je mets un index sur chaque colonne, comme ça c'est rapide. » Chaque insertion devient plus lente, et la plupart de ces index ne servent à aucune requête.

**Ma réponse en 30 secondes** :

> « Je modélise le métier et je normalise par défaut, c'est-à-dire que chaque information est stockée à un seul endroit. Je mets les règles dans la base, clé primaire, `NOT NULL`, unicité, clés étrangères, parce que le code peut avoir un bug mais la contrainte tient toujours. Pour les index, je pars des requêtes réelles : par exemple, « les commandes du client 7, les plus récentes d'abord » appelle un index composite sur `customer_id` puis `created_at`, l'égalité d'abord, puis le tri. Je vérifie avec le plan d'exécution, que la base donne avec `EXPLAIN`, que l'index est bien utilisé. Et je n'indexe pas tout, parce que chaque index ralentit les écritures. »

**À relire** : [Quand un index aide](../../knowledge/sql.md#quand-un-index-aide), [EXPLAIN](../../knowledge/sql.md#explain), [Index et contraintes sans bloquer](../../knowledge/sql.md#index-et-contraintes-sans-bloquer), [Modéliser une table](../../knowledge/sql.md#modeliser-une-table), [Les formes normales, en clair](../../knowledge/sql.md#les-formes-normales-en-clair), [Les contraintes : la base garde les règles](../../knowledge/sql.md#les-contraintes-la-base-garde-les-regles), [Quand dénormaliser](../../knowledge/sql.md#quand-denormaliser), [Index composite : l'ordre des colonnes et l'index couvrant](../../knowledge/sql.md#index-composite-lordre-des-colonnes-et-lindex-couvrant).

### « Quelle différence entre INNER JOIN et LEFT JOIN ? Comment trouver les clients qui n'ont jamais commandé ? »

**En clair.** La boutique a trois clients, dont ada qui n'a jamais commandé : un `INNER JOIN` avec les commandes ne la montre pas, un `LEFT JOIN` la garde avec des colonnes de commande vides. Pour trouver ceux qui n'ont jamais commandé, je garde justement les lignes où la commande est vide.

- Je donne le nombre de lignes renvoyées sur un petit exemple : `INNER JOIN` garde ce qui existe des deux côtés, `LEFT JOIN` garde toute la table de gauche.
- Pour ce qui manque : `LEFT JOIN ... WHERE o.id IS NULL`.
- Pour les trois dernières commandes de chaque client, une fonction de fenêtre `ROW_NUMBER() OVER (PARTITION BY ...)`.

**La phrase à éviter** : « J'utilise `NOT IN (SELECT customer_id FROM orders)`. » Si une seule commande a un `customer_id` nul, la requête ne renvoie plus rien, et je conclus à tort que tous les clients ont commandé.

**Ma réponse en 30 secondes** :

> « Je réponds sur un petit exemple : trois clients, dont un qui n'a jamais commandé. `INNER JOIN` entre clients et commandes ne garde que ce qui existe des deux côtés, donc ce client disparaît. `LEFT JOIN` garde toute la table de gauche, les clients, et met des valeurs vides quand il n'y a pas de commande. Pour trouver les clients qui n'ont jamais commandé, j'écris `LEFT JOIN orders o ON o.customer_id = c.id WHERE o.id IS NULL`. Et si on me demande les trois dernières commandes de chaque client, j'utilise une fonction de fenêtre, `ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC)`. »

**À relire** : [Joindre des tables](../../knowledge/sql.md#joindre-des-tables), [Trouver ce qui manque](../../knowledge/sql.md#trouver-ce-qui-manque-left-join-is-null), [Fonctions de fenêtre](../../knowledge/sql.md#fonctions-de-fenetre).

### « Qu'est-ce que le problème N+1, et comment l'évites-tu ? »

**En clair.** La page « mes commandes » liste 50 commandes et, pour chacune, l'ORM lit le client avec une requête séparée : 51 requêtes au lieu de 2. En local, avec dix lignes, personne ne le remarque ; en production, la page rame.

- Le <span class="term" data-term="n-plus-one">problème N+1</span> arrive surtout avec un ORM : une boucle sur des commandes qui lit `order.customer` fait une requête par ligne, invisible en local avec dix lignes.
- Je le détecte en comptant les requêtes par page, dans les logs SQL ou l'APM.
- Je le corrige par un <span class="term" data-term="eager-loading">chargement anticipé</span> (jointure, ou seconde requête `IN (...)`), et j'ajoute un test qui vérifie que le nombre de requêtes reste fixe.

**La phrase à éviter** : « J'ajoute un cache devant la page. » Le cache masque le symptôme, les 51 requêtes reviennent à chaque expiration, et le problème grandit avec les données.

**Ma réponse en 30 secondes** :

> « Le problème N+1, c'est une requête pour charger une liste, puis une requête de plus pour chaque élément. Par exemple, une boucle sur 50 commandes qui lit `order.customer` avec un ORM fait 51 requêtes, et personne ne le voit en local avec dix lignes. Je le détecte en comptant les requêtes par page, dans les logs SQL ou dans l'outil de suivi des performances. Je le corrige par un chargement anticipé : soit une jointure, soit une seconde requête `WHERE id IN (...)` qui charge tous les clients d'un coup, ce qui fait deux requêtes au total. Et j'ajoute un test qui vérifie que le nombre de requêtes reste fixe, quelle que soit la taille de la liste. »

**À relire** : [Le problème N+1](../../knowledge/sql.md#le-probleme-n1), [Chargement paresseux ou anticipé](../../knowledge/sql.md#chargement-paresseux-ou-anticipe), et l'[exercice 4](exercices.md#exercice-4-corriger-une-requete-n1).

### « Quand utilises-tu une transaction, et quel niveau d'isolation choisis-tu ? »

**En clair.** Passer une commande dans la boutique, c'est créer la commande et décrémenter le stock : si la seconde écriture échoue, la première ne doit pas rester. Une transaction regroupe ces écritures en tout ou rien, et je la garde courte.

- J'ouvre une <span class="term" data-term="db-transaction">transaction</span> dès que plusieurs écritures forment une seule opération métier, et je la garde courte : jamais d'appel HTTP au milieu.
- Je connais le <span class="term" data-term="isolation-level">niveau d'isolation</span> par défaut : `READ COMMITTED` pour PostgreSQL, `REPEATABLE READ` pour MySQL InnoDB.
- Pour une lecture suivie d'une écriture qui en dépend, je protège : `SELECT ... FOR UPDATE`, mise à jour conditionnelle, ou `SERIALIZABLE` avec nouvelle tentative contre l'<span class="term" data-term="write-skew">écriture biaisée</span> (Kleppmann, « Designing Data-Intensive Applications », 2017).

**La phrase à éviter** : « J'ouvre une transaction et j'appelle l'API de paiement au milieu. » Si le prestataire met 30 secondes à répondre, les verrous restent posés et les autres commandes attendent ou échouent.

**Ma réponse en 30 secondes** :

> « J'ouvre une transaction dès que plusieurs écritures forment une seule opération métier, comme créer la commande et décrémenter le stock : tout passe ou rien ne passe. Je la garde courte, jamais d'appel HTTP au milieu, sinon les verrous restent posés pendant l'attente. Je connais le niveau d'isolation par défaut, c'est-à-dire ce qu'une transaction voit des autres : `READ COMMITTED` pour PostgreSQL, `REPEATABLE READ` pour MySQL InnoDB. Pour une lecture suivie d'une écriture qui en dépend, comme « je lis le stock, puis je le décrémente », je protège avec `SELECT ... FOR UPDATE`, une mise à jour conditionnelle, ou `SERIALIZABLE` avec une nouvelle tentative en cas d'échec. Je ne passe pas tout en `SERIALIZABLE` par défaut, parce que les échecs et les nouvelles tentatives ont un coût. »

**À relire** : [Ce qu'une transaction garantit (ACID)](../../knowledge/sql.md#ce-quune-transaction-garantit-acid), [Niveaux d'isolation](../../knowledge/sql.md#niveaux-disolation), [Verrou pessimiste](../../knowledge/sql.md#verrou-pessimiste-for-update).

### « Comment renommes-tu une colonne en production sans interruption ? »

**En clair.** team-core veut renommer `orders.amount` en `orders.total_amount` alors que l'ancienne version de l'application tourne encore pendant le déploiement. Un renommage direct casse ces instances : je passe par une période où les deux colonnes existent.

- Je déroule expand / contract : ajouter la nouvelle colonne, écrire dans les deux, recopier par lots, lire la nouvelle, puis retirer l'ancienne dans une livraison séparée.
- Chaque étape garde le retour arrière possible, et je pose un `lock_timeout` pour ne pas bloquer la table.

**La phrase à éviter** : « Je fais un `ALTER TABLE ... RENAME COLUMN` dans la migration. » Pendant le déploiement, les anciennes instances lisent une colonne qui n'existe plus et renvoient des erreurs aux clients.

**Ma réponse en 30 secondes** :

> « Je ne renomme pas en une fois, parce que pendant un déploiement l'ancienne et la nouvelle version de l'application tournent en même temps. Je déroule expand / contract : j'ajoute la nouvelle colonne, l'application écrit dans les deux, je recopie les anciennes données par lots, puis l'application lit la nouvelle colonne. Enfin, dans une livraison séparée, je retire l'ancienne. Chaque étape garde le retour arrière possible. Et je pose un `lock_timeout`, une durée maximale d'attente de verrou, pour que la migration abandonne plutôt que de bloquer toute la table. »

**À relire** : [Expand / contract](../../knowledge/sql.md#expand-contract), [Backfill par lots](../../knowledge/sql.md#backfill-par-lots), [Les verrous : lock_timeout](../../knowledge/sql.md#les-verrous-lock_timeout).

## Concurrence, performance et cache

### « Comment évites-tu une race condition sur une donnée partagée ? Deux personnes réservent la dernière place en même temps. »

**En clair.** Il reste une place pour le concert : ada et grace cliquent en même temps, les deux requêtes lisent « stock = 1 », les deux décrémentent, et la salle vend deux billets pour une place. C'est une race condition : lire, décider, écrire sans protection ; la base doit faire les trois d'un seul coup.

- Je cherche le motif lire, décider, écrire (`if stock > 0: stock -= 1`) : c'est la <span class="term" data-term="race-condition">race condition</span> classique.
- Ma première option est une <span class="term" data-term="atomic-operation">opération atomique</span> en base : `UPDATE ... SET stock = stock - 1 WHERE stock > 0`.
- Sinon, je choisis le <span class="term" data-term="optimistic-locking">verrou optimiste</span> (colonne `version`) quand les conflits sont rares, le verrou pessimiste quand ils sont fréquents (Kung et Robinson, 1981).
- Pour « une seule fois », une <span class="term" data-term="unique-constraint">contrainte d'unicité</span>, vraie même avec dix serveurs ; un verrou en mémoire ne protège que son processus. Je le prouve par un test qui lance des appels en parallèle.

**La phrase à éviter** : « Je mets un verrou dans le code, avec un `Lock`. » Ce verrou ne protège que son processus : avec trois serveurs, la double vente continue.

**Ma réponse en 30 secondes** :

> « Je cherche le motif lire, décider, écrire, comme `if stock > 0: stock -= 1` : entre la lecture et l'écriture, une autre requête peut passer. Ma première option, c'est une opération atomique en base : `UPDATE seats SET stock = stock - 1 WHERE id = 1 AND stock > 0`, et si aucune ligne n'est modifiée, la place est déjà prise. Sinon, je prends un verrou optimiste, une colonne `version` vérifiée à l'écriture, quand les conflits sont rares, ou un verrou pessimiste avec `SELECT ... FOR UPDATE` quand ils sont fréquents. Pour une règle « une seule fois », une contrainte d'unicité tient même avec dix serveurs, alors qu'un verrou en mémoire ne protège que son processus. Et je le prouve avec un test qui lance des appels en parallèle. »

**À relire** : [Race condition et mise à jour perdue](../../knowledge/sql.md#race-condition-et-mise-a-jour-perdue), [Verrou optimiste](../../knowledge/sql.md#verrou-optimiste-colonne-version), [Verrou pessimiste](../../knowledge/sql.md#verrou-pessimiste-for-update), [Les contraintes : la base garde les règles](../../knowledge/sql.md#les-contraintes-la-base-garde-les-regles), [Contrainte d'exclusion : pas de créneaux qui se chevauchent](../../knowledge/sql.md#contrainte-dexclusion-pas-de-creneaux-qui-se-chevauchent), et l'[exercice 7](exercices.md#exercice-7-deboguer-un-double-paiement).

### « Comment trouves-tu la cause d'une lenteur dans ton code ? Un export est passé de 10 secondes à 4 minutes. »

**En clair.** L'export des commandes de la boutique passe de 10 secondes à 4 minutes après une livraison ; une trace montre que presque tout le temps part dans une seule requête SQL. Je mesure où part le temps avant de toucher au code.

- Je définis la lenteur par un chiffre : quel endpoint, quel <span class="term" data-term="p95">p95</span>, depuis quand.
- Je regarde une trace pour voir où part le temps entre code, base et appels externes : le plus souvent, une requête SQL ou un appel réseau.
- Si c'est le code, je lance un <span class="term" data-term="profiler">profileur</span> et je lis le <span class="term" data-term="flame-graph">flame graph</span> (Brendan Gregg, 2011).
- Je corrige une cause à la fois, je remesure, et j'arrête dès que l'objectif est atteint (Knuth, 1974 : optimiser les 3 % critiques, une fois mesurés).

**La phrase à éviter** : « J'ajoute un cache et du parallélisme. » Je complique le code sans connaître la cause, et le vrai problème, par exemple un index supprimé, reste.

**Ma réponse en 30 secondes** :

> « Je commence par définir la lenteur avec un chiffre : quel endpoint, quel temps de réponse, depuis quand, par exemple depuis la livraison de mardi. Ensuite je regarde une trace, qui montre où part le temps entre mon code, la base et les appels externes ; le plus souvent, c'est une requête SQL ou un appel réseau. Si c'est vraiment mon code, je lance un profileur et je lis le flame graph, un graphique où les fonctions les plus larges sont celles qui prennent le plus de temps. Je corrige une cause à la fois et je remesure après chaque correction. Je m'arrête dès que l'objectif est atteint, sans optimiser ce que je n'ai pas mesuré. »

**À relire** : [Trouver la cause d'une lenteur](../../knowledge/observabilite.md#trouver-la-cause-dune-lenteur-profileur-et-flame-graph), [Latence p95](../../knowledge/observabilite.md#latence-p95), [Rendre une requête rapide : la boucle](../../knowledge/sql.md#rendre-une-requete-rapide-la-boucle).

### « Quand ajoutes-tu un cache, et comment l'invalides-tu ? »

**En clair.** La page produit de la boutique lit le prix en base à chaque visite ; avec un cache de 60 secondes, la base respire, mais un changement de prix peut mettre une minute à apparaître (durée d'exemple). Un cache échange de la fraîcheur contre de la vitesse, et cet échange se décide avec le métier.

- Je mesure d'abord : le <span class="term" data-term="cache-data">cache</span> traite un symptôme, la cause est parfois un index manquant.
- J'utilise le plus souvent <span class="term" data-term="cache-aside">cache-aside</span> : je lis le cache, sinon la source, puis je remplis le cache.
- Je fixe avec le métier la fraîcheur acceptable, je mets toujours un <span class="term" data-term="ttl">TTL</span>, et je supprime l'entrée à l'écriture quand j'en ai la main.
- La clé contient tout ce qui fait varier la réponse (langue, devise, utilisateur pour une donnée personnelle) ; contre la ruée sur une clé populaire, regroupement des requêtes et gigue.

**La phrase à éviter** : « J'ajoute Redis devant la base, et c'est réglé. » Sans durée d'expiration ni invalidation, un client voit un ancien prix et paie un montant différent de celui affiché ailleurs.

**Ma réponse en 30 secondes** :

> « Je mesure d'abord, parce que le cache traite un symptôme et que la cause est parfois un index manquant. Le plus souvent, j'utilise cache-aside : je lis le cache, sinon la base, puis je remplis le cache. Je fixe avec le métier la fraîcheur acceptable, par exemple un prix vieux de 60 secondes au plus (chiffre d'exemple), je mets toujours un TTL, c'est-à-dire une durée de vie de l'entrée, et je supprime l'entrée quand j'écris la donnée moi-même. La clé contient tout ce qui fait varier la réponse, comme la langue, la devise, ou l'utilisateur pour une donnée personnelle, sinon un client peut voir le panier d'un autre. Contre la ruée sur une clé populaire qui expire, je regroupe les requêtes simultanées et j'ajoute un peu de hasard aux durées d'expiration. »

**À relire** : [Où placer un cache](../../knowledge/architecture.md#ou-placer-un-cache), [Lire et écrire avec un cache](../../knowledge/architecture.md#lire-et-ecrire-avec-un-cache), [Invalidation et ruée sur le cache](../../knowledge/architecture.md#invalidation-et-ruee-sur-le-cache), [Cache : Redis](../../knowledge/outils.md#cache-redis), et l'[exercice 6](exercices.md#exercice-6-coder-un-cache-lru).

### « Pourquoi le p95 plutôt que la moyenne ? Quelle différence entre logs, métriques et traces ? »

**En clair.** Sur 100 requêtes, 95 prennent 50 ms et 5 prennent 3 s : la moyenne dit environ 200 ms, ce que personne n'a vécu, alors que le p95 montre la lenteur des clients malchanceux (exemple). Le p95, c'est le temps sous lequel passent 95 % des requêtes.

- La moyenne ne ressemble à aucune requête : 95 requêtes à 50 ms et 5 à 3 s font une moyenne de 200 ms (exemple).
- La métrique montre qu'il y a un problème, la trace où il est, le log pourquoi.

**La phrase à éviter** : « La moyenne est bonne, donc les utilisateurs sont contents. » La moyenne cache les 5 % de clients qui attendent 3 secondes, et ce sont eux qui abandonnent leur panier ou appellent le support.

**Ma réponse en 30 secondes** :

> « Le p95, c'est le temps sous lequel passent 95 % des requêtes. Je le préfère à la moyenne, parce que la moyenne ne ressemble à aucune requête réelle : par exemple, 95 requêtes à 50 ms et 5 à 3 secondes font une moyenne d'environ 200 ms, que personne n'a vécue. Pour les signaux, la métrique, un chiffre suivi dans le temps, me dit qu'il y a un problème, par exemple le taux d'erreur qui monte. La trace, le chemin d'une requête à travers les services, me dit où il est. Et le log, une ligne écrite par le code, me dit pourquoi. »

**À relire** : [Latence p95](../../knowledge/observabilite.md#latence-p95), [Les trois signaux](../../knowledge/observabilite.md#les-trois-signaux).

## Sécurité, débogage et production

### « Quels réflexes de sécurité appliques-tu dans ton code au quotidien ? »

**En clair.** Dans la recherche de la boutique, ada colle le texte tapé par le visiteur dans la requête SQL ; un visiteur tape `' OR 1=1` et voit tous les produits cachés. Mes réflexes : jamais de texte utilisateur collé dans du SQL ou du HTML, jamais de secret dans le dépôt.

- Toute requête SQL est paramétrée, jamais concaténée, contre l'<span class="term" data-term="sql-injection">injection SQL</span>.
- Toute donnée affichée passe par l'échappement du moteur de templates, contre le <span class="term" data-term="xss">XSS</span>.
- Les <span class="term" data-term="secret-credential">secrets</span> viennent de l'environnement ou d'un gestionnaire, jamais du dépôt ni des logs ; les mots de passe sont hachés avec Argon2id ou bcrypt.
- Je laisse la CI faire sa part : analyse des dépendances et <span class="term" data-term="sast">SAST</span> (OWASP Top 10, édition 2021, nouvelle édition à vérifier).

**La phrase à éviter** : « La sécurité, c'est le travail de l'équipe sécurité. » Le recruteur entend que mes MR peuvent introduire une injection SQL que personne ne verra avant l'attaque.

**Ma réponse en 30 secondes** :

> « J'ai quelques réflexes à chaque ligne. Toute requête SQL est paramétrée, jamais construite en collant du texte, sinon un visiteur peut taper `' OR 1=1` et lire ce qu'il ne doit pas voir : c'est l'injection SQL. Toute donnée affichée passe par l'échappement du moteur de templates, pour qu'un commentaire contenant un script ne s'exécute pas chez les autres visiteurs : c'est le XSS. Les secrets viennent de l'environnement ou d'un gestionnaire de secrets, jamais du dépôt ni des logs, et les mots de passe sont hachés avec Argon2id ou bcrypt. Enfin, je laisse la CI faire sa part, avec l'analyse des dépendances vulnérables et l'analyse statique du code. »

**À relire** : [Injection](../../knowledge/securite.md#injection), [XSS, CSRF, CORS](../../knowledge/securite.md#xss-csrf-cors-les-failles-cote-navigateur), [Les secrets](../../knowledge/securite.md#les-secrets), [Stocker un mot de passe](../../knowledge/securite.md#stocker-un-mot-de-passe), [Sécurité : l'injection SQL](../../knowledge/sql.md#securite-linjection-sql).

### « Comment vérifies-tu les droits d'accès dans ton code ? Qu'est-ce que le BOLA ? »

**En clair.** grace est connectée et ouvre `GET /invoices/1234`, sa facture ; elle tape 1235 et voit la facture d'un autre client. C'est le BOLA : l'API vérifie qui appelle, mais pas si cet objet précis lui appartient.

- L'<span class="term" data-term="authentication">authentification</span> dit qui appelle, l'<span class="term" data-term="authorization">autorisation</span> s'il a le droit de toucher cet objet précis.
- Le <span class="term" data-term="bola">BOLA</span>, premier risque de l'OWASP API Security Top 10 (édition 2023) : `GET /invoices/1234` rend la facture à quiconque change le numéro.
- Je vérifie l'appartenance à chaque requête côté serveur, idéalement dans la requête SQL, dans une couche commune qu'un nouvel endpoint ne peut pas oublier, en refus par défaut.
- Je teste les accès refusés, pas seulement les accès autorisés.

**La phrase à éviter** : « L'utilisateur est authentifié, donc il a accès. » Être connecté ne dit pas à qui appartient la facture, et n'importe quel client peut lire celles des autres en changeant un numéro.

**Ma réponse en 30 secondes** :

> « L'authentification dit qui appelle, l'autorisation dit s'il a le droit de toucher cet objet précis. Le BOLA est le premier risque du classement OWASP API Security, édition 2023 : par exemple, `GET /invoices/1234` rend la facture à quiconque change le numéro dans l'adresse. Je vérifie l'appartenance à chaque requête côté serveur, idéalement dans la requête SQL elle-même, avec une condition du type `WHERE id = 1234 AND customer_id = <l'appelant>`. Je mets ce contrôle dans une couche commune qu'un nouvel endpoint ne peut pas oublier, et je refuse par défaut. Et je teste les accès refusés, pas seulement les accès autorisés. »

**À relire** : [Les failles les plus courantes des API](../../knowledge/securite.md#les-failles-les-plus-courantes-des-api), [Où appliquer les contrôles](../../knowledge/securite.md#ou-appliquer-les-controles), [Modéliser les droits](../../knowledge/securite.md#modeliser-les-droits-rbac-abac-rebac).

### « Qu'y a-t-il dans un JWT, et que doit vérifier l'API ? »

**En clair.** L'appli mobile de la boutique envoie un JWT signé par le serveur d'authentification ; orders-service doit vérifier la signature, l'émetteur, le destinataire et la date d'expiration avant de croire ce qu'il contient. N'importe qui peut lire un JWT ; c'est la signature vérifiée qui le rend digne de confiance.

- Je cite `iss`, `aud`, `exp`, `scope` et la signature : l'API vérifie chacun avant de faire confiance au jeton.
- Un bearer token sert à quiconque le possède : je lui donne une durée de vie courte et je n'en écris jamais dans les logs.

**La phrase à éviter** : « Je décode le JWT et je lis l'identifiant de l'utilisateur. » Décoder n'est pas vérifier : n'importe qui peut fabriquer un jeton avec l'identifiant d'un autre client.

**Ma réponse en 30 secondes** :

> « Un JWT, c'est un jeton en trois parties : un en-tête, des informations appelées claims, et une signature. L'API vérifie d'abord la signature avec la clé de l'émetteur, sinon n'importe qui peut fabriquer un jeton. Puis elle vérifie les claims : `iss`, qui a émis le jeton, `aud`, à quel service il est destiné, `exp`, sa date d'expiration, et `scope`, ce qu'il autorise. C'est un bearer token, un jeton au porteur : il marche pour quiconque le possède, comme un billet de concert. Donc je lui donne une durée de vie courte et je ne l'écris jamais dans les logs. »

**À relire** : [JWT](../../knowledge/securite.md#jwt-a-quoi-ressemble-un-jeton), [Bearer token](../../knowledge/securite.md#bearer-token-le-jeton-au-porteur).

### « Comment débogues-tu un bug que tu ne comprends pas, ou que tu ne sais pas reproduire ? »

**En clair.** Un client se plaint d'un total faux une fois sur cent ; ada n'arrive pas à le reproduire, jusqu'à ce qu'elle remarque que ça n'arrive qu'avec deux codes promo et un article soldé. Je reproduis d'abord, puis je réduis le problème de moitié en moitié jusqu'à la cause.

- Je reproduis d'abord, idéalement par un test qui échoue.
- Je lis l'erreur et la trace en entier, puis je formule une hypothèse et l'expérience qui peut la réfuter, une variable à la fois.
- Si je ne trouve pas, je coupe en deux : la donnée minimale qui déclenche, le commit fautif avec <span class="term" data-term="git-bisect">git bisect</span>.
- Je corrige la cause, je garde le test, et je note ce que j'ai appris (David J. Agans, « Debugging: The 9 Indispensable Rules », 2002).

**La phrase à éviter** : « J'ajoute des `print` un peu partout et je relance. » Je change plusieurs choses à la fois sans hypothèse, et je peux passer la journée sans rien apprendre.

**Ma réponse en 30 secondes** :

> « Je commence par reproduire, idéalement avec un test qui échoue. Je lis l'erreur et la trace en entier, puis je formule une hypothèse et l'expérience qui peut la contredire, en changeant une seule chose à la fois. Si je ne trouve pas, je coupe en deux : je réduis la donnée jusqu'au cas minimal qui déclenche le bug, par exemple deux codes promo et un article soldé. Si le bug est apparu récemment, `git bisect` me fait tester un commit au milieu de l'historique, puis au milieu de la moitié restante, jusqu'au commit fautif. Je corrige la cause, je garde le test, et je note ce que j'ai appris. »

**À relire** : [Trouver la cause : déboguer méthodiquement](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement), [Je cherche qui a écrit une ligne, ou quand un bug est apparu](../../knowledge/git.md#je-cherche-qui-a-ecrit-une-ligne-ou-quand-un-bug-est-apparu), et l'[exercice 2](exercices.md#exercice-2-corriger-un-bug-a-partir-dun-test-qui-echoue).

### « Ta mise en production casse quelque chose : que fais-tu ? Raconte un incident que tu as géré. »

**En clair.** Après la livraison de 14 h, le taux d'erreur du paiement de la boutique passe de 0,1 % à 8 % (chiffres d'exemple). La première chose est de rétablir le service, par un retour arrière ou en éteignant le feature flag, pas d'écrire un correctif dans l'urgence.

- Je préviens l'équipe tout de suite et je dis ce que je fais.
- J'atténue d'abord : <span class="term" data-term="rollback">rollback</span> ou désactivation du <span class="term" data-term="feature-flag">feature flag</span>, pas un correctif écrit dans l'urgence.
- Je vérifie avec les métriques que le taux d'erreur revient à la normale, puis je cherche la cause dans les logs et les traces.
- Je corrige avec un test qui reproduit, et j'écris un <span class="term" data-term="postmortem">postmortem</span> court et <span class="term" data-term="blameless">sans reproche</span> (« Site Reliability Engineering », Google, 2016).

**La phrase à éviter** : « Je cherche la cause et je pousse un correctif au plus vite. » Pendant que je cherche, les clients n'arrivent pas à payer, et un correctif écrit sous pression peut casser autre chose.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : un mardi, juste après ma livraison, le taux d'erreur du paiement est passé de 0,1 % à 8 % (chiffres d'exemple). J'étais l'auteur du changement, donc j'ai prévenu l'équipe tout de suite en disant ce que je faisais. J'ai éteint le feature flag de la nouvelle fonctionnalité, et j'ai vérifié sur les métriques que le taux d'erreur revenait à la normale en quelques minutes. Ensuite, dans les logs et les traces, j'ai trouvé une devise non gérée, que j'ai corrigée avec un test qui reproduit le cas. J'ai écrit un postmortem court et sans reproche, et l'équipe a ajouté ce cas aux tests du parcours de paiement. »

**À relire** : [Le cycle de vie d'un incident](../../knowledge/incidents.md#le-cycle-de-vie-dun-incident), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif), [De l'alerte à la cause](../../knowledge/observabilite.md#de-lalerte-a-la-cause), [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star).

## Organisation du travail, produit et IA

### « Comment estimes-tu et découpes-tu une fonctionnalité ? Pourquoi nos projets dépassent-ils toujours ? »

**En clair.** Le PO demande « un export des commandes » ; selon qu'il veut un CSV par jour ou un tableau de bord en temps réel, c'est deux jours ou deux mois. Je pose d'abord les questions qui changent la taille, puis je découpe en tranches livrables seules.

- Je n'estime pas une demande floue : je pose d'abord les questions qui changent la taille.
- Je découpe en <span class="term" data-term="vertical-slice">tranches verticales</span>, livrables et testables seules (critères INVEST, Bill Wake, 2003).
- Je donne une fourchette par tranche et je nomme les inconnues ; une inconnue trop grosse justifie un spike limité dans le temps.
- Je pars des durées réelles de projets passés plutôt que de la somme des tâches, et je préviens dès qu'une hypothèse tombe.

**La phrase à éviter** : « Je donne une date tout de suite pour rassurer. » La date est fausse dès qu'une question oubliée refait surface, et l'équipe passe pour peu fiable.

**Ma réponse en 30 secondes** :

> « Je n'estime pas une demande floue : je pose d'abord les questions qui changent la taille. Par exemple, pour « un export des commandes », je demande quel format, quelle fréquence et quel volume. Ensuite je découpe en tranches verticales, chacune livrable et testable seule, comme un premier CSV des commandes du jour, puis les filtres, puis l'envoi automatique. Je donne une fourchette par tranche et je nomme les inconnues ; une inconnue trop grosse justifie un spike, une exploration limitée dans le temps. Les projets dépassent souvent parce qu'on additionne des tâches au lieu de regarder la durée réelle des projets passés, donc je pars de cet historique, et je préviens dès qu'une hypothèse tombe. »

**À relire** : [Estimer et découper une fonctionnalité](../../knowledge/culture-entreprise.md#estimer-et-decouper-une-fonctionnalite), [Erreur de planification](../../knowledge/lois-et-principes.md#erreur-de-planification), [Loi de Hofstadter](../../knowledge/lois-et-principes.md#loi-de-hofstadter), et l'[exercice 10](exercices.md#exercice-10-estimer-et-decouper-une-fonctionnalite).

### « Que penses-tu des story points ? Comment réponds-tu à "c'est pour quand ?" »

**En clair.** Le manager de team-core demande « c'est pour quand ? » ; au lieu d'une date unique, ada répond « 85 % de chances d'ici 12 semaines », à partir du nombre d'éléments terminés chaque semaine (chiffres d'exemple). Les points servent à l'équipe pour discuter ; une date se prévoit avec le débit réel.

- Les <span class="term" data-term="story-points">points</span> servent à l'équipe : le vote en planning poker fait sortir les risques oubliés quand deux votes divergent.
- La <span class="term" data-term="velocity">vélocité</span> aide à savoir combien prendre au prochain sprint ; dès qu'elle devient un objectif, les estimations gonflent (loi de Goodhart).
- Pour une date, je découpe en petits éléments de taille comparable, puis je donne une prévision probabiliste tirée du débit réel des semaines passées : « 85 % de chances d'ici 12 semaines », plutôt qu'une date unique.
- Je refais la prévision quand le périmètre ou l'équipe change.

**La phrase à éviter** : « On a 40 points de vélocité, donc on finira au sprint 6. » La vélocité devient une promesse, l'équipe gonfle ses estimations pour la tenir, et la date reste fausse.

**Ma réponse en 30 secondes** :

> « Pour moi, les points servent surtout à l'équipe : quand deux personnes votent très différemment au planning poker, la discussion fait sortir un risque oublié. La vélocité, le nombre de points terminés par sprint, aide à savoir combien prendre au prochain sprint ; dès qu'elle devient un objectif, les estimations gonflent. Pour répondre à « c'est pour quand ? », je découpe en petits éléments de taille comparable, puis je regarde combien l'équipe en termine chaque semaine. J'en tire une prévision en probabilité, par exemple « 85 % de chances d'ici 12 semaines » (chiffres d'exemple), plutôt qu'une date unique. Et je refais la prévision quand le périmètre ou l'équipe change. »

**À relire** : [Points d'histoire, planning poker et vélocité](../../knowledge/agilite.md#points-dhistoire-planning-poker-et-velocite), [NoEstimates](../../knowledge/agilite.md#noestimates-compter-plutot-questimer), [Prévoir avec une simulation de Monte Carlo](../../knowledge/agilite.md#prevoir-avec-une-simulation-de-monte-carlo), [Loi de Goodhart](../../knowledge/lois-et-principes.md#loi-de-goodhart)

### « Scrum, Kanban : qu'as-tu pratiqué, et qu'est-ce qui marchait ou pas ? »

**En clair.** Dans team-core, la rétro finit chaque fois par « mieux communiquer », et rien ne change ; elle devient utile le jour où elle se termine par une action avec un nom et une date. Je parle des vrais éléments de Scrum et de Kanban, de ce qui servait vraiment et de ce qui tournait au rituel.

- Je décris le cadre avec ses vrais éléments : responsabilités, événements, artefacts pour Scrum ; tableau, limites de WIP et mesures du flux pour Kanban.
- Je dis ce qui servait vraiment (un objectif de sprint écrit en une phrase, une rétro qui finit par une action datée) et ce qui tournait au rituel.
- Je cite une dérive précise avec un fait, comme des incréments jamais mis en production, et ce que j'ai proposé.
- Je rappelle que Scrum et Kanban organisent le travail, et que les pratiques XP (tests, intégration continue, binôme) gardent le code facile à changer.

**La phrase à éviter** : « On faisait du Scrum, avec les daily et les sprints, ça marchait bien. » Le recruteur n'apprend rien sur mon jugement, et il voit que je ne distingue pas la pratique du rituel.

**Ma réponse en 30 secondes** :

> « En Scrum, je décris les vrais éléments : les responsabilités, les événements comme le sprint et la rétro, et les artefacts comme le backlog. En Kanban : un tableau, une limite du nombre de tâches en cours, et des mesures du flux comme le temps que met une tâche à traverser le tableau. Ce qui servait vraiment, par exemple : un objectif de sprint écrit en une phrase, et une rétro qui finit par une action avec un nom et une date. Une dérive que je cite avec un fait : des incréments terminés à chaque sprint mais jamais mis en production, et ma proposition de livrer à la fin de chaque sprint. Enfin, Scrum et Kanban organisent le travail, alors que les pratiques XP, tests, intégration continue, binôme, gardent le code facile à changer. »

**À relire** : [Scrum](../../knowledge/agilite.md#scrum), [Kanban en profondeur](../../knowledge/agilite.md#kanban-en-profondeur), [Extreme Programming](../../knowledge/agilite.md#extreme-programming), [Quand l'agilité dérape](../../knowledge/agilite.md#quand-lagilite-derape)

### « Comment travailles-tu avec le Product Owner quand une demande te paraît mal posée ? »

**En clair.** Le PO demande à ada un bouton « exporter en Excel » ; en creusant, le vrai besoin est que la compta vérifie les remboursements du mois, et un rapport envoyé chaque lundi suffit. Je cherche le problème derrière la solution demandée, puis je propose des options et je laisse le PO décider.

- Le <span class="term" data-term="product-owner">PO</span> connaît le besoin mieux que moi, je connais mieux le coût des solutions.
- Je demande le problème derrière la solution : quel utilisateur, quelle situation, qu'est-ce qui le gêne aujourd'hui.
- Je rends la discussion concrète avec des exemples (Example Mapping, Matt Wynne, 2015), je propose des options chiffrées et je laisse le PO décider.
- J'écris les règles retenues en <span class="term" data-term="acceptance-criteria">critères d'acceptation</span>.

**La phrase à éviter** : « Je fais ce que le PO demande, c'est lui qui décide. » Je livre un bouton que personne n'utilise, alors qu'une question de cinq minutes aurait trouvé le vrai besoin.

**Ma réponse en 30 secondes** :

> « Le PO connaît le besoin mieux que moi, et je connais mieux le coût des solutions, donc on a besoin des deux. Quand une demande me paraît mal posée, je demande le problème derrière la solution : quel utilisateur, quelle situation, qu'est-ce qui le gêne aujourd'hui. Par exemple, derrière « un bouton d'export Excel », je découvre que la compta veut vérifier les remboursements du mois. Je rends la discussion concrète avec des exemples, je propose deux ou trois options avec leur coût, et je laisse le PO décider. Ensuite j'écris les règles retenues en critères d'acceptation, qui servent de base aux tests. »

**À relire** : [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done), [Gherkin avec un « Goal »](../../knowledge/conception-tests.md#gherkin-avec-un-goal), [Estimer et découper une fonctionnalité](../../knowledge/culture-entreprise.md#estimer-et-decouper-une-fonctionnalite).

### « Comment utilises-tu un assistant de code IA de façon responsable ? »

**En clair.** L'assistant de code propose à ada une fonction de calcul de TVA qui a l'air parfaite, mais elle appelle une méthode de bibliothèque qui n'existe pas. L'outil écrit vite ; c'est moi qui reste responsable de ce que je fusionne.

- Je reste l'auteur du code fusionné : je relis chaque ligne proposée comme une MR, et je ne garde pas ce que je ne sais pas expliquer.
- Je vérifie par des tests, idéalement écrits ou relus par moi avant le code généré, parce qu'une <span class="term" data-term="hallucination">hallucination</span> passe bien une relecture rapide.
- Je donne à l'agent une tâche précise et la commande de tests ou de lint pour qu'il boucle jusqu'au vert.
- Aucun secret ni donnée client dans un outil que l'équipe n'a pas validé (OWASP Top 10 for LLM Applications, édition 2025, à vérifier).

**La phrase à éviter** : « L'IA écrit le code, je vérifie que ça compile. » Une hallucination, un code plausible mais faux, part en production, et je ne sais pas l'expliquer en revue.

**Ma réponse en 30 secondes** :

> « Je reste l'auteur du code que je fusionne : je relis chaque ligne proposée comme la MR d'un collègue, et je ne garde pas ce que je ne sais pas expliquer. Je vérifie par des tests, idéalement écrits ou relus par moi avant le code généré, parce qu'une hallucination, un code plausible mais faux, passe bien une relecture rapide. Par exemple, je donne à l'agent une tâche précise, « refuse les codes promo expirés », avec la commande de tests et de lint, pour qu'il corrige jusqu'à ce que tout soit vert. Je ne mets aucun secret ni aucune donnée client dans un outil que l'équipe n'a pas validé. Et pour un code critique, comme un calcul de paiement, je relis encore plus lentement. »

**À relire** : [Hallucination](../../knowledge/ia-agents.md#hallucination), [Écrire un bon prompt de tâche](../../knowledge/ia-agents.md#ecrire-un-bon-prompt-de-tache), [Fermer la boucle](../../knowledge/ia-agents.md#fermer-la-boucle-donner-un-moyen-de-verifier), [Assistants de code IA](../../knowledge/devx.md#assistants-de-code-ia).

### « Comment fais-tu ta veille technique ? Quelles sources suis-tu ? »

**En clair.** ada garde trente minutes le vendredi matin pour lire trois sources, note une ligne par sujet retenu, et essaie une seule nouveauté par mois sur un vrai cas. Une veille utile est courte, régulière, et finit par un essai concret.

- Un créneau fixe et court, trois sources que je lis vraiment, une ligne de trace par sujet retenu.
- J'essaie une chose par mois sur un vrai cas et je partage avec l'équipe.

**La phrase à éviter** : « Je suis plein de newsletters et de comptes sur les réseaux. » Le recruteur entend une lecture passive, sans rien qui change ma façon de travailler.

**Ma réponse en 30 secondes** :

> « Je garde un créneau fixe et court, par exemple trente minutes le vendredi matin (durée d'exemple). Je suis trois sources que je lis vraiment, comme les notes de version de mon langage et un blog d'ingénierie reconnu, plutôt que vingt que je survole. Pour chaque sujet retenu, j'écris une ligne : ce que c'est, et si ça peut servir à mon équipe. Une fois par mois, j'essaie une chose sur un vrai cas, comme un nouvel outil de test sur un petit module. Et je partage le résultat avec l'équipe, même quand la conclusion est « ça ne vaut pas le coup ». »

**À relire** : [Pourquoi, quand et comment](../../knowledge/veille.md#pourquoi-quand-et-comment), [Développeur](../../knowledge/veille.md#developpeur).

## Conception de système et questions comportementales

### « Comment concevrais-tu un raccourcisseur d'URL ? Comment abordes-tu un exercice de system design ? »

**En clair.** acme.example veut transformer une longue adresse comme `https://acme.example/promo/chaussures-ete` en `acme.example/x7Kp2aQ`, et chaque clic doit rediriger vite. En system design, je clarifie les besoins, je fais un calcul rapide de volume, je propose la conception la plus simple, et je finis par ses limites.

- Je clarifie : liens créés par jour, clics, expiration, statistiques.
- Je fais un <span class="term" data-term="back-of-envelope">calcul de coin de table</span> : 1 million de liens par jour et 100 clics par lien, c'est un service lu cent fois plus qu'il n'est écrit (exemple).
- Conception simple : `POST /links`, `GET /{code}` qui renvoie une <span class="term" data-term="http-redirect">redirection</span> ; un identifiant unique encodé en <span class="term" data-term="base62">base62</span> (7 caractères, environ 3 500 milliards de codes) ; un cache devant la base.
- Je finis par les limites : abus, énumération des codes, <span class="term" data-term="rate-limit">limitation de débit</span> à la création (Alex Xu, « System Design Interview », 2020).

**La phrase à éviter** : « Je pars sur Kafka, Cassandra et des microservices. » Je propose une architecture lourde sans avoir demandé le volume, et le recruteur voit que je ne sais pas dimensionner.

**Ma réponse en 30 secondes** :

> « Je commence par clarifier : combien de liens créés par jour, combien de clics, est-ce que les liens expirent, faut-il des statistiques. Puis je fais un calcul de coin de table : avec 1 million de liens par jour et 100 clics par lien (chiffres d'exemple), le service est lu cent fois plus qu'il n'est écrit. Conception simple : `POST /links` crée le lien, `GET /{code}` renvoie une redirection vers l'adresse longue, et un cache devant la base sert les liens populaires. Le code vient d'un identifiant unique encodé en base62, lettres minuscules, majuscules et chiffres : 7 caractères donnent environ 3 500 milliards de codes. Je finis par les limites : les abus, quelqu'un qui essaie les codes un par un, et une limitation de débit à la création. »

**À relire** : [Estimer la capacité](../../knowledge/architecture.md#estimer-la-capacite), [QPS moyen et pic](../../knowledge/architecture.md#qps-moyen-et-pic), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse), [Où placer un cache](../../knowledge/architecture.md#ou-placer-un-cache), [Exemple : un raccourcisseur d'URL](../../knowledge/architecture.md#exemple-un-raccourcisseur-durl).

### « Conçois un limiteur de débit pour une API ouverte à des partenaires. »

**En clair.** Le partenaire `shop-partner` envoie 5 000 requêtes par seconde à l'API de acme.example et ralentit tous les autres ; on veut le limiter à 100 par seconde (chiffres d'exemple). Comme l'API tourne sur plusieurs instances, le compteur doit être partagé, ici dans Redis.

Contexte donné par le recruteur : chaque partenaire a une clé d'API, l'API tourne sur plusieurs instances derrière un répartiteur de charge, et un Redis est déjà disponible.

- Je compare fenêtre fixe, fenêtre glissante et seau à jetons.
- Avec plusieurs instances, je partage le compteur dans Redis (`INCR` atomique et expiration).
- Je renvoie `429` avec `Retry-After`, et je vérifie d'abord si la passerelle d'API ne le fait pas déjà.

**La phrase à éviter** : « Je compte les requêtes dans la mémoire de chaque serveur. » Avec cinq instances derrière le répartiteur, chaque partenaire obtient cinq fois sa limite, et la limite ne protège rien.

**Ma réponse en 30 secondes** :

> « Je compare trois algorithmes : la fenêtre fixe, simple mais qui peut laisser passer le double de la limite à la jonction de deux fenêtres ; la fenêtre glissante, plus juste ; et le seau à jetons, qui accepte de petites rafales. Comme l'API tourne sur plusieurs instances, je partage le compteur dans le Redis existant, avec une clé par partenaire et par fenêtre, incrémentée par `INCR`, qui est atomique, et une expiration. Quand la limite est atteinte, je renvoie `429` avec l'en-tête `Retry-After`, qui dit au partenaire quand réessayer. Mais avant de coder, je vérifie si la passerelle d'API ne propose pas déjà cette limitation. Si elle le fait, je la configure plutôt que de la réécrire. »

**À relire** : [Limitation de débit](../../knowledge/architecture.md#limitation-de-debit), [Passerelle d'API](../../knowledge/outils.md#passerelle-dapi-krakend-nginx), [Isolation multi-locataires et voisin bruyant](../../knowledge/architecture.md#isolation-multi-locataires-et-voisin-bruyant), et l'[exercice 8](exercices.md#exercice-8-conception-un-limiteur-de-debit-pour-une-api).

### « Un service dont tu dépends devient lent : que fais-tu ? Comment éviter qu'un retry débite deux fois ? »

**En clair.** orders-service appelle le service de paiement, qui met soudain 30 secondes à répondre ; sans délai maximal, toutes les requêtes d'orders-service restent bloquées en attente et la boutique entière tombe. Je limite l'attente, je réessaie prudemment, et je ne réessaie un paiement que s'il porte une clé d'idempotence.

- J'empile un timeout, un retry avec backoff et gigue, un disjoncteur, et une dégradation contrôlée.
- Un retry n'est sûr que si l'appel est idempotent : clé d'idempotence côté appelé.

**La phrase à éviter** : « Je mets des retries en boucle jusqu'à ce que ça passe. » Je multiplie la charge sur un service déjà lent, et chaque nouvelle tentative peut débiter le client une fois de plus.

**Ma réponse en 30 secondes** :

> « J'empile plusieurs protections. D'abord un timeout, un délai maximal d'attente, par exemple 2 secondes (chiffre d'exemple). Puis un retry avec backoff et gigue : j'attends de plus en plus longtemps entre deux essais, avec un peu de hasard pour que tous les clients ne réessaient pas au même moment. Ensuite un disjoncteur, qui arrête d'appeler le service pendant un moment quand il échoue trop, et une dégradation contrôlée, comme afficher « paiement en cours de vérification ». Un retry n'est sûr que si l'appel est idempotent : pour un paiement, j'envoie une clé d'idempotence, et le service de paiement reconnaît la deuxième tentative et ne débite pas deux fois. »

**À relire** : [Résilience](../../knowledge/architecture.md#resilience), [Retry, backoff exponentiel et gigue](../../knowledge/architecture.md#retry-backoff-exponentiel-et-gigue), [Idempotence](../../knowledge/architecture.md#idempotence), [Simuler un tiers en erreur ou lent](../../knowledge/qualite.md#simuler-un-tiers-en-erreur-ou-lent).

### « Raconte une erreur que tu as faite, et ce que tu en as tiré. »

**En clair.** ada a lancé une migration qui a verrouillé la table des commandes pendant dix minutes ; elle raconte surtout comment elle l'a détectée, réparée, et ce qu'elle a changé ensuite (exemple fictif). Le recruteur ne cherche pas quelqu'un qui ne se trompe jamais, mais quelqu'un qui apprend.

- Je choisis une vraie erreur, avec un impact réel mais maîtrisé, pas un faux défaut.
- Je la raconte avec la <span class="term" data-term="star-method">méthode STAR</span>, en disant « j'ai » et non « on a ».
- Je passe peu de temps sur l'erreur, plus sur la détection, la correction et ce que j'ai changé ensuite (un test, une checklist, une habitude).

**La phrase à éviter** : « Mon plus grand défaut, c'est que je suis trop perfectionniste. » Le recruteur reconnaît une fausse erreur et conclut que je ne sais pas parler de mes échecs.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : j'ai livré une migration qui ajoutait un index sur la table des commandes, et elle a bloqué les écritures pendant dix minutes en pleine journée. J'ai vu les erreurs de commande monter, j'ai arrêté la migration et prévenu l'équipe. Mon erreur était de ne pas avoir vérifié la taille de la table ni le verrou pris par la commande. J'ai refait la migration avec une création d'index qui ne bloque pas les écritures, et un `lock_timeout`. Depuis, j'ai ajouté à notre checklist de revue la ligne « cette migration verrouille-t-elle une grosse table ? », et elle a déjà arrêté deux migrations risquées. »

**À relire** : [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [Culture de l'apprentissage](../../knowledge/culture-entreprise.md#culture-de-lapprentissage), [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star).

### « Raconte un désaccord technique avec un collègue, et comment il s'est résolu. »

**En clair.** ada veut un cache Redis pour accélérer la page produit, grace pense qu'un index suffit ; au lieu de débattre une heure, elles mesurent la requête avec l'index, qui passe de 800 ms à 40 ms (exemple fictif). Je règle un désaccord technique avec des critères partagés et un fait, pas avec celui qui parle le plus fort.

- Je reformule la position de mon collègue jusqu'à ce qu'il soit d'accord avec ma reformulation.
- On s'accorde sur les <span class="term" data-term="decision-criteria">critères de décision</span> avant les options, puis on cherche un fait : un prototype, une mesure, un test (« Getting to Yes », Fisher et Ury, 1981).
- Si les faits ne tranchent pas, l'équipe ou le lead décide, et je m'engage dans la décision (disagree and commit).

**La phrase à éviter** : « J'ai expliqué pourquoi j'avais raison, et il a fini par accepter. » Le recruteur entend quelqu'un qui gagne des débats au lieu de chercher la meilleure solution.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : un collègue voulait ajouter un cache Redis devant la page produit, et je pensais qu'un index suffisait. J'ai d'abord reformulé sa position, la page est lente aux heures de pointe et il veut un résultat rapide, jusqu'à ce qu'il soit d'accord avec ma reformulation. On s'est mis d'accord sur les critères avant les options : un temps de réponse sous 200 ms, et si possible aucun nouveau composant à exploiter. J'ai testé l'index sur une copie de la base, la requête est passée de 800 ms à 40 ms (chiffres d'exemple), donc on a gardé l'index. Si les faits n'avaient pas tranché, j'aurais laissé décider le lead et je me serais engagé dans sa décision. »

**À relire** : [Désaccord et engagement](../../knowledge/culture-entreprise.md#desaccord-et-engagement), [Décisions de type 1 et de type 2](../../knowledge/culture-entreprise.md#decisions-de-type-1-et-de-type-2), [Sécurité psychologique](../../knowledge/culture-entreprise.md#securite-psychologique), [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star).

### « Comment apprends-tu une nouvelle technologie, ou un code que tu ne connais pas ? »

**En clair.** ada arrive dans team-core et doit comprendre orders-service ; elle suit le parcours « passer une commande » du point d'entrée HTTP jusqu'à la base, avec un débogueur. J'apprends un code inconnu en suivant un cas concret, pas en lisant tous les fichiers.

- Je pars d'un objectif concret : je suis une fonctionnalité simple du point d'entrée à la base, avec un débogueur ou des logs.
- Pour une bibliothèque, j'écris des <span class="term" data-term="learning-test">tests d'apprentissage</span> (cités dans « Clean Code », 2008) qui me préviendront si une mise à jour change son comportement.
- Je note ce qui m'a surpris et je l'ajoute à la documentation du projet, et je pose mes questions tôt.

**La phrase à éviter** : « Je lis toute la documentation avant de toucher au code. » La documentation est souvent incomplète ou dépassée, et je passe une semaine sans rien livrer.

**Ma réponse en 30 secondes** :

> « Je pars d'un objectif concret : je suis une fonctionnalité simple du point d'entrée à la base, par exemple « passer une commande », avec un débogueur ou des logs. Ça me montre les couches, les conventions et les endroits importants en peu de temps. Pour une nouvelle bibliothèque, j'écris des tests d'apprentissage : des petits tests qui vérifient ce que j'ai compris de son comportement, et qui me préviendront si une mise à jour le change. Je note ce qui m'a surpris et je l'ajoute à la documentation du projet, pour le prochain arrivant. Et je pose mes questions tôt, plutôt que de rester bloqué une journée. »

**À relire** : [Onboarding](../../knowledge/devx.md#onboarding), [Documentation](../../knowledge/devx.md#documentation), [Apprendre un code ou une bibliothèque inconnus](../../knowledge/devx.md#apprendre-un-code-ou-une-bibliotheque-inconnus).

### « Quel livre ou quel article technique t'a le plus marqué ? »

**En clair.** Un candidat cite « Working Effectively with Legacy Code » de Michael Feathers (2004) et explique que les tests de caractérisation lui ont permis de modifier un vieux module sans peur. Je choisis un texte que j'ai vraiment lu, avec une idée précise qui a changé ma façon de travailler.

- Je choisis un texte que j'ai vraiment lu, je cite l'auteur et l'année, et une idée précise qui a changé ma façon de travailler.

**La phrase à éviter** : « Clean Code, c'est la base. » Sans idée précise ni exemple, le recruteur pose une question sur un chapitre et voit que je ne l'ai pas lu.

**Ma réponse en 30 secondes** :

> « Je choisis un texte que j'ai vraiment lu, par exemple « Working Effectively with Legacy Code » de Michael Feathers, publié en 2004. L'idée qui m'a marqué : avant de modifier un code sans tests, j'écris des tests de caractérisation qui figent ce qu'il fait aujourd'hui. Concrètement, ça a changé ma façon d'aborder un vieux module : je ne le réécris plus, je le protège d'abord, puis je le modifie par petits pas. Je cite toujours l'auteur et l'année, et une situation où j'ai appliqué l'idée. »

**À relire** : [Par où commencer](../../knowledge/textes-fondateurs.md#par-ou-commencer).

## Choix d'outils

### « ORM ou SQL écrit à la main : comment choisis-tu ? Active Record ou Data Mapper ? »

**En clair.** team-core utilise l'ORM pour créer et lire des commandes, mais le rapport mensuel du chiffre d'affaires, plein d'agrégations, est écrit en SQL à la main. Je choisis l'outil selon la requête, avec une règle d'équipe claire.

- L'<span class="term" data-term="orm">ORM</span> pour le CRUD courant ; le SQL paramétré pour le reporting, les agrégations et les requêtes critiques, dont je lis le plan.
- J'active les logs SQL en développement : un ORM qu'on ne regarde jamais finit par générer des N+1.
- Active Record : l'objet s'enregistre lui-même ; Data Mapper : une session enregistre un objet qui ignore la base (Martin Fowler, 2002).
- Ce qui compte, c'est une règle d'équipe claire pour savoir quand passer au SQL.

**La phrase à éviter** : « L'ORM, c'est lent, j'écris tout en SQL. » Je réécris à la main des centaines de requêtes simples, avec plus de risques d'erreur et moins de lisibilité.

**Ma réponse en 30 secondes** :

> « J'utilise l'ORM, l'outil qui transforme les lignes de la base en objets, pour le CRUD courant : créer, lire, modifier une commande. J'écris du SQL paramétré pour le reporting, les agrégations et les requêtes critiques, dont je lis le plan d'exécution. J'active les logs SQL en développement, parce qu'un ORM qu'on ne regarde jamais finit par générer des N+1. Pour les deux styles : avec Active Record, l'objet s'enregistre lui-même, `order.save()` ; avec Data Mapper, un objet séparé enregistre une commande qui ignore tout de la base. Ce qui compte surtout, c'est une règle d'équipe claire pour savoir quand passer au SQL. »

**À relire** : [ORM, query builder ou SQL écrit à la main](../../knowledge/sql.md#orm-query-builder-ou-sql-ecrit-a-la-main), [Active Record ou Data Mapper](../../knowledge/sql.md#active-record-ou-data-mapper), [Repository](../../knowledge/design-patterns.md#repository-depot).

### « Feature flag ou branche longue : comment livres-tu une fonctionnalité qui prend trois semaines ? »

**En clair.** ada développe un nouveau tunnel de paiement pendant trois semaines ; au lieu d'une branche à part, elle fusionne chaque jour du code caché derrière un flag éteint, puis l'allume pour l'équipe, puis pour 5 % des clients (chiffre d'exemple). Un feature flag sépare le moment où je déploie le code de celui où je l'active.

- Je fusionne chaque jour du code désactivé derrière un flag plutôt que garder une <span class="term" data-term="long-lived-branch">branche longue</span>, qui accumule les conflits et cache les problèmes d'intégration.
- J'active pour l'équipe, puis pour une partie des utilisateurs, et je peux éteindre en une seconde.
- Je teste les deux positions du flag, et je crée le ticket de retrait en même temps que le flag (Pete Hodgson, « Feature Toggles », 2017).

**La phrase à éviter** : « Je garde une branche pendant trois semaines et je fusionne à la fin. » La fusion finale apporte des dizaines de conflits et des bugs d'intégration découverts au dernier moment.

**Ma réponse en 30 secondes** :

> « Je fusionne chaque jour du code désactivé derrière un feature flag, un interrupteur qui décide pendant l'exécution si la fonctionnalité est visible. Une branche longue, au contraire, accumule les conflits et cache les problèmes d'intégration jusqu'à la fin. Par exemple, pour un nouveau tunnel de paiement, j'active d'abord pour l'équipe, puis pour une petite partie des clients, et je peux éteindre en une seconde si le taux d'erreur monte. Je teste les deux positions du flag, allumé et éteint. Et je crée le ticket de retrait du flag en même temps que le flag, sinon le code se remplit de vieux interrupteurs que personne n'ose supprimer. »

**À relire** : [Trunk-based development](../../knowledge/livraison.md#trunk-based-development), [Séparer déployer et activer](../../knowledge/architecture.md#separer-deployer-et-activer), [Feature flags : Unleash](../../knowledge/outils.md#feature-flags-unleash), [OpenFeature : changer d'outil de flags sans toucher au code](../../knowledge/outils.md#openfeature-changer-doutil-de-flags-sans-toucher-au-code).

### « Comment choisis-tu une bibliothèque externe à ajouter au projet ? À quoi sert un lockfile ? »

**En clair.** ada veut ajouter une bibliothèque pour mettre la première lettre d'un mot en majuscule, alors que trois lignes suffisent ; à l'inverse, pour lire des fichiers Excel, une bibliothèque en bonne santé vaut son coût. Chaque dépendance apporte du code que je ne contrôle pas, et le lockfile fige ce qui est vraiment installé.

- Je me demande si la <span class="term" data-term="dependency-software">dépendance</span> vaut son coût : pour trois lignes de code, non.
- Je regarde sa santé (versions, mainteneurs, vitesse de correction des failles, OpenSSF Scorecard, lancé en 2020), sa licence et ses <span class="term" data-term="transitive-dependency">dépendances transitives</span>.
- Si elle est au cœur du métier, je l'enveloppe dans un adaptateur à moi.
- Je fixe la version dans le <span class="term" data-term="lockfile">lockfile</span> (le manifeste dit ce que j'accepte, le lockfile ce qui a été choisi) et un robot comme Renovate propose les mises à jour.

**La phrase à éviter** : « Je prends la bibliothèque qui a le plus d'étoiles sur GitHub. » La popularité ne dit rien des correctifs de sécurité ni des dizaines de dépendances qu'elle tire avec elle.

**Ma réponse en 30 secondes** :

> « Je me demande d'abord si la dépendance vaut son coût : pour trois lignes de code, non. Sinon, je regarde sa santé, versions récentes, nombre de mainteneurs, vitesse de correction des failles, par exemple avec OpenSSF Scorecard, puis sa licence et ses dépendances transitives, c'est-à-dire tout ce qu'elle installe avec elle. Si elle est au cœur du métier, je l'enveloppe dans un adaptateur à moi, pour pouvoir la remplacer. Le manifeste dit les versions que j'accepte, par exemple toute version 2, et le lockfile fige la version exacte choisie, pour que la CI et mes collègues installent la même chose. Un robot comme Renovate propose ensuite les mises à jour en MR. »

**À relire** : [Choisir une dépendance](../../knowledge/securite.md#choisir-une-dependance), [Manifeste et lockfile](../../knowledge/gestionnaires-paquets.md#manifeste-et-lockfile), [Versions et plages](../../knowledge/gestionnaires-paquets.md#versions-et-plages), [Mettre à jour les dépendances](../../knowledge/gestionnaires-paquets.md#mettre-a-jour-les-dependances).

## Critères éliminatoires

Ces questions testent le jugement plus que la technique. Une réponse de principe, dans un sens ou dans l'autre, élimine.

| Question du recruteur | À éviter | Ce que je réponds | À relire |
|---|---|---|---|
| « Livrerais-tu sans tests pour tenir une date ? » | « Oui, on testera plus tard », ou « jamais, la qualité n'est pas négociable », sans regarder le contexte. | Je pars du risque : je garde les tests qui protègent l'argent et les données, quitte à réduire le <span class="term" data-term="feature-scope">périmètre</span> ; un raccourci sur le reste est écrit, visible et suivi d'un ticket, et le PO connaît le compromis. | [Test basé sur les risques](../../knowledge/conception-tests.md#test-base-sur-les-risques), [Dette technique](../../knowledge/principes-conception.md#dette-technique) |
| « Un collègue a cassé la production : comment en parles-tu ? » | Nommer et blâmer la personne en public, ou dire « ça ne serait pas arrivé avec moi ». | Je parle du système : si une MR a pu casser la production, plusieurs filets ont manqué. J'aide à rétablir, puis je participe au postmortem ; en privé, je rappelle que tout le monde l'a fait un jour. | [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [Culture juste](../../knowledge/culture-entreprise.md#culture-juste) |
| « Que penses-tu du code que tu as écrit il y a deux ans ? » | « Il est très bien, je le referais pareil », ou « il est horrible » sans dire pourquoi. | Je cite un ou deux points concrets que je ferais autrement (tests trop liés à l'implémentation, abstraction trop tôt), puis ce qui m'a fait changer : une revue, un incident, un livre. | [Culture de l'apprentissage](../../knowledge/culture-entreprise.md#culture-de-lapprentissage), [YAGNI et règle de trois](../../knowledge/principes-conception.md#yagni-et-regle-de-trois) |

## Les 3 choses qu'un Software Engineer fait en permanence

1. **Écrire du code que les autres peuvent lire, tester et modifier** : je nomme selon l'intention, je sépare la logique pure des effets de bord, et je laisse des tests qui documentent les règles.
2. **Vérifier par des faits plutôt que supposer** : je reproduis un bug par un test avant de le corriger, je mesure avant d'optimiser, je lis le plan d'exécution avant d'ajouter un index, et je relis le code généré par un assistant comme celui d'un collègue.
3. **Prendre la responsabilité de mon code jusqu'en production** : je pense aux erreurs, à la concurrence, à la sécurité et au retour arrière avant de livrer, je surveille ma mise en production, et je réagis vite et calmement quand quelque chose casse. Par exemple, une migration rétrocompatible garde le rollback possible, et je regarde les métriques dans l'heure qui suit le déploiement.

## Structure simple pour répondre à l'oral

Pour presque toutes les questions, je suis ce fil, proche de la méthode STAR (situation, tâche, action, résultat) :

1. **Clarifier** : quel est le besoin, quelles contraintes (volume, délai, risque) ?
2. **Proposer simple** : la solution la plus simple qui répond au besoin.
3. **Vérifier** : comment je prouve qu'elle marche (tests, mesure, revue).
4. **Limites** : cas limites, erreurs, concurrence, sécurité.
5. **Livrer** : comment je la mets en production sans risque (petites MR, flag, rollback).
6. **Résultat** : ce qui a changé, chiffre à l'appui.
7. **Apprendre** : ce que je referais autrement, ce que l'équipe garde.

Je privilégie les exemples que j'ai vécus. Quand je n'ai pas vécu un cas, je le présente comme hypothétique et j'explique mon raisonnement : un recruteur préfère une méthode honnête à une histoire inventée.

## Mesurer le succès

Ma préparation marche quand je réponds juste et vite, avec une histoire vécue, pas quand j'ai lu toutes les pages. Avant de commencer, je note une base : sur une simulation d'entretien de 45 minutes avec un collègue, combien de questions de cette page je traite en moins de deux minutes avec un exemple concret. Je refais la même simulation, avec d'autres questions tirées au hasard, deux semaines plus tard. La métrique garde-fou est la justesse : une réponse rapide mais fausse, ou une histoire inventée, compte comme un échec.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| plan de réponse appris pour chaque question | part des questions tirées au hasard auxquelles je réponds en moins de deux minutes | au moins 8 questions sur 10 | sans objet : pas de contrat externe |
| une histoire vécue par thème | nombre de thèmes pour lesquels j'ai une histoire avec un résultat chiffré | 11 thèmes sur 11 | sans objet : pas de contrat externe |
| exercices en direct chronométrés | part des exercices terminés et testés dans le temps imparti (20 à 40 minutes) | au moins 3 exercices sur 4 | sans objet : pas de contrat externe |
| relecture des sections À relire | part des notions citées dans mes réponses que je sais définir avec un exemple | 100 % des notions que je cite, puisqu'une notion citée sans la comprendre se voit à la question suivante | sans objet : pas de contrat externe |
| simulations d'entretien avec un pair | nombre de remarques « réponse apprise, pas vécue » par simulation | au plus une par simulation | sans objet : pas de contrat externe |

[À prendre avec précaution : ordres de grandeur d'exemple, à adapter au poste visé et au temps disponible]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Réciter la définition** : je donne les cinq lettres de SOLID sans exemple. | Le recruteur voit une réponse apprise et creuse jusqu'à ce que je bloque. | Je donne le symptôme, un exemple vécu, puis le cas où le principe ne s'applique pas ([SOLID](../../knowledge/principes-conception.md#solid)). |
| **Dire « on »** : je raconte ce que l'équipe a fait. | Le recruteur ne sait pas ce que j'ai fait moi-même. | Je dis « j'ai », avec mon action et son résultat ([Structure simple pour répondre à l'oral](#structure-simple-pour-repondre-a-loral)). |
| **Coder tout de suite** : je fonce sur l'exercice sans poser de question. | Je résous un autre problème que celui posé, ou j'oublie un cas limite. | Je pose deux ou trois questions et j'écris un exemple ou un test d'abord ([exercices](exercices.md)). |
| **Optimiser avant de mesurer** : je propose un cache dès qu'on parle de lenteur. | Je traite un symptôme, et la vraie cause (un index manquant, un N+1) reste. | Je mesure, je trouve la cause, puis je corrige une chose à la fois ([Trouver la cause d'une lenteur](../../knowledge/observabilite.md#trouver-la-cause-dune-lenteur-profileur-et-flame-graph)). |
| **Répondre par principe** : « jamais sans tests », « toujours des microservices ». | Je montre que je ne sais pas peser un compromis. | Je donne mes critères, puis ce que je choisirais dans le cas posé ([Critères éliminatoires](#criteres-eliminatoires)). |
| **Inventer une histoire** : je présente un cas hypothétique comme vécu. | Une question de détail suffit à la faire tomber, et la confiance avec. | Je dis que le cas est hypothétique et j'explique mon raisonnement. |
| **Blâmer quelqu'un** : je raconte un incident en accusant un collègue. | Le recruteur imagine comment je parlerai de lui. | Je parle du système qui a permis l'erreur et de ce qui a changé ensuite ([Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable)). |
