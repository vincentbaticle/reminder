# Entretien Workplace Engineer : les questions

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : workplace engineer (ou corporate engineer, IT engineer), administrateur systèmes qui vise un poste d'ingénierie, responsable support IT qui automatise, ingénieur sécurité tourné vers les postes et l'identité, ingénieur plateforme qui reprend l'IT interne.
    - **Usages** : je prépare un entretien de workplace engineer dans une semaine et je veux la liste des questions avec un plan de réponse ; la veille, je relis un seul thème, comme l'identité ; je cherche quelle page Knowledge explique une notion que je veux citer, comme SCIM ; je prépare une histoire vécue par thème, comme un départ dont j'ai automatisé la coupure des accès.

Cette page liste, thème par thème, les questions qu'on pose à un Workplace Engineer, telles que le recruteur les formule. Pour chaque question, je lis le plan de réponse (quelques lignes, à la première personne), puis j'ouvre la section Knowledge liée, qui donne l'explication complète, les exemples et les pièges. Le plan ne se récite pas : il sert à structurer **une histoire vécue**, avec mes propres chiffres (arrivants prêts le premier jour, délai de coupure au départ, tickets évités). Quand je n'ai pas vécu un cas, je le présente comme un scénario et j'explique mon raisonnement.

Le poste mêle trois métiers : l'identité et les accès, les postes de travail, et le support. Le recruteur cherche quelqu'un qui traite ces trois sujets **comme du code** (versionné, relu, testé, mesuré) et les salariés comme les utilisateurs d'un produit. L'entreprise `acme.example`, l'équipe `team-core` et les personnes `ada` et `grace` sont fictives ; les chiffres sont des exemples. Les exercices en direct, avec scripts, requêtes et plans corrigés, sont dans [Entretien Workplace Engineer : les exercices](exercices.md).

## Le rôle et l'IT comme produit

### « Qu'est-ce qu'un workplace engineer, et en quoi diffère-t-il du support ou de l'exploitation IT ? »

**En clair.** Le workplace engineer est responsable de tout ce qu'un salarié utilise pour travailler : son compte, son ordinateur, ses outils en ligne, le réseau du bureau, le support. Il fait tourner ces services, les fait évoluer, règle les pannes difficiles, gère les fournisseurs, et arbitre entre sécurité, coût et confort des salariés. L'automatisation est l'un de ses moyens, pas la définition du métier.

- Le périmètre : identité et accès, postes de travail, outils collaboratifs et SaaS, réseau du bureau, support, hors du produit que l'entreprise vend.
- Administrer et faire évoluer ces services : un nouveau SaaS branché proprement, une migration de messagerie, une nouvelle règle d'accès.
- Garantir leur disponibilité et régler les incidents complexes, ceux que le support ne peut pas résoudre (une connexion SSO cassée, un profil qui coupe le Wi-Fi).
- Gérer les fournisseurs et les contrats, et accompagner les changements auprès des salariés.
- Arbitrer : la règle la plus sûre n'est pas toujours la bonne si elle coûte une heure par jour à chacun.
- L'automatisation, là où elle améliore le service : chaque demande qui revient est le signe qu'il manque une règle, un formulaire ou une page en libre-service.

**Exemple concret.** Une semaine type d'un workplace engineer chez acme.example [exemple] :

| Jour | Ce qu'il fait | Le rôle derrière |
|---|---|---|
| lundi | règle avec l'éditeur un SSO cassé depuis le renouvellement du certificat de l'outil de paie | résoudre un incident complexe |
| mardi | compare deux offres de MDM et négocie la clause de sortie du contrat actuel | gérer les fournisseurs |
| mercredi | écrit la règle qui crée les comptes depuis le SIRH, avec son test | automatiser |
| jeudi | présente au comité le passage aux passkeys, et ce qu'il coûte aux commerciaux en déplacement | accompagner le changement, arbitrer |
| vendredi | vérifie les sauvegardes de la configuration du fournisseur d'identité et le runbook de panne | garantir la disponibilité |

Le support, lui, traite les demandes une par une ; l'exploitation fait tourner l'existant. Le workplace engineer fait les deux à un niveau plus large, et améliore le service.

**La phrase à éviter** : « Mon métier, c'est d'automatiser pour supprimer les tickets. » C'est une partie du travail, pas tout : le recruteur cherche aussi quelqu'un qui tient les services en marche, règle les pannes difficiles et gère les fournisseurs.

**Ma réponse en 30 secondes** :

> « Le workplace engineer est responsable de tout ce qu'un salarié utilise pour travailler, hors du produit vendu : son identité, son ordinateur, ses outils en ligne, le réseau du bureau et le support. Je fais tourner ces services et je les fais évoluer, je règle les incidents que le support ne peut pas résoudre, et je gère les fournisseurs et leurs contrats. J'arbitre en permanence entre sécurité, coût et confort des salariés : une règle très sûre qui fait perdre une heure par jour à chacun n'est pas une bonne règle. J'automatise là où ça améliore le service, par exemple la création des comptes depuis le SIRH, avec un test. Et j'accompagne chaque changement, parce qu'une bonne configuration que personne ne comprend génère des tickets. »

**À relire** : [Le métier : workplace engineering](../../knowledge/workplace.md#le-metier-workplace-engineering), [Vocabulaire](../../knowledge/workplace.md#vocabulaire)

### « Comment traites-tu l'IT interne comme un produit ? », « Comment sais-tu si les salariés sont contents de l'IT ? »

**En clair.** Les salariés sont mes clients. Si ada attend trois jours un accès à l'outil de paie, c'est du temps perdu pour l'entreprise, même si aucun serveur n'est en panne. Je mesure ce temps perdu comme une équipe produit mesure ses utilisateurs.

- Mes utilisateurs sont les salariés, et leur temps perdu est mon premier indicateur.
- Je pars de leurs tâches fréquentes (arriver, obtenir un accès, remplacer un portable) plutôt que des outils que j'administre.
- Je publie une promesse mesurable, comme la <span class="term" data-term="day-one-readiness">préparation du premier jour</span> : 95 % des arrivants prêts à 9 h [chiffre d'exemple].
- Je mesure par catégorie de tickets, par une question courte après chaque ticket fermé et par une enquête semestrielle, et je publie trois actions après chaque enquête.
- Une équipe qui contourne l'IT (un outil acheté par carte) me donne un signal produit, pas un manque de discipline.

**Exemple concret.** Le tableau de bord que je publie chaque mois chez acme.example [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · tableau de bord IT du mois" }
Arrivants prêts à 9 h       : 46 sur 50 (92 %, promesse 95 %)
Délai moyen d'un accès      : 3 jours en janvier, 4 h en juin (formulaire automatisé)
Satisfaction après ticket   : 4,3 sur 5 (312 réponses)
Première catégorie          : « accès à l'outil de paie », 18 % des tickets
Signal produit              : 3 équipes paient un outil de notes par carte bancaire
Actions publiées            : accès paie en libre-service, offre groupée pour l'outil de notes
```

**La phrase à éviter** : « Les salariés sont contents, on a peu de plaintes. » Peu de plaintes peut vouloir dire que les gens contournent l'IT, pas qu'ils sont satisfaits.

**Ma réponse en 30 secondes** :

> « Je traite l'IT comme un produit dont les utilisateurs sont les salariés. Je pars de leurs tâches fréquentes, arriver, obtenir un accès, remplacer un portable, et pas des outils que j'administre. Je publie une promesse mesurable, par exemple 95 % des arrivants prêts à 9 h le premier jour. Pour la satisfaction, je pose une question courte après chaque ticket et je fais une enquête deux fois par an, puis je publie trois actions. Et si une équipe achète un outil par carte bancaire sans passer par moi, je le prends comme un signal produit, pas comme une faute. »

**À relire** : [Le métier : workplace engineering](../../knowledge/workplace.md#le-metier-workplace-engineering), [Arrivée et départ comme un produit](../../knowledge/workplace.md#arrivee-et-depart-comme-un-produit), [Jobs to be done](../../knowledge/culture-entreprise.md#jobs-to-be-done)

### « Que ferais-tu pendant tes trois premiers mois ? »

**En clair.** Le piège est d'arriver avec une liste d'outils à changer. Je commence par regarder comment se passent vraiment dix arrivées et dix départs, puis je montre un premier gain, puis je propose un plan.

- Mois 1, comprendre : je suis dix arrivées et dix départs réels, je lis un mois de tickets par catégorie, je liste les outils d'administration et qui y a accès.
- Je relève une mesure de départ : délai de coupure au départ, part des postes chiffrés et à jour, part des SaaS sous SSO.
- Mois 2, prouver : un gain rapide et peu risqué, comme un formulaire qui automatise la demande d'accès la plus fréquente.
- Mois 3, orienter : une feuille de route de trois à cinq chantiers chiffrés, validée avec la sécurité et la RH, avec ce que je ne ferai pas.
- Je vérifie aussi tout de suite deux risques graves : les comptes de secours (des comptes administrateur de dernier recours, voir [plus bas](#quest-ce-quun-compte-de-secours-et-comment-le-proteges-tu)) existent-ils, et les administrateurs ont-ils une MFA forte ?

**Exemple concret.** Mes 90 jours chez acme.example, sous forme de calendrier [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · mes 90 premiers jours" }
Semaine 1      : je vérifie les 2 comptes de secours et la MFA des 6 administrateurs
Semaines 1 à 4 : je suis 10 arrivées et 10 départs, je classe 380 tickets par catégorie
Fin du mois 1  : point de départ : coupure au départ en 2 jours, 70 % des SaaS sous SSO
Mois 2         : gain rapide : la demande d'accès la plus fréquente passe par un formulaire
Mois 3         : feuille de route de 4 chantiers chiffrés, validée par la sécurité et la RH
                 et ce que je ne fais pas : pas de changement de MDM cette année
```

**La phrase à éviter** : « Je migre tout vers mon outil préféré dès le premier mois. » Je change des choses avant de comprendre ce qui casse vraiment, et je perds la confiance des équipes.

**Ma réponse en 30 secondes** :

> « Le premier mois, je comprends : je suis dix arrivées et dix départs réels, je lis un mois de tickets par catégorie, et je mesure un point de départ, comme le délai de coupure des accès au départ. Tout de suite, je vérifie deux risques graves : les comptes de secours existent-ils, et les administrateurs ont-ils une MFA forte ? Le deuxième mois, je prouve avec un gain rapide et peu risqué, par exemple un formulaire qui automatise la demande d'accès la plus fréquente. Le troisième mois, je propose trois à cinq chantiers chiffrés, validés avec la sécurité et la RH, en disant aussi ce que je ne ferai pas. »

**À relire** : [Les 90 premiers jours dans un nouveau rôle](../../knowledge/culture-entreprise.md#les-90-premiers-jours-dans-un-nouveau-role), [Mesurer le succès (workplace)](../../knowledge/workplace.md#mesurer-le-succes), [Comptes de secours](../../knowledge/workplace.md#comptes-de-secours-break-glass)

## Identité et accès

### « Quelle différence entre SSO et SCIM ? Entre SAML et OIDC ? »

**En clair.** ada arrive et ouvre l'outil de gestion de projet. Le SSO vérifie que c'est bien elle. Mais si personne n'a créé son compte dans cet outil, elle tombe sur « compte inexistant » : créer et fermer ce compte, c'est le rôle de SCIM.

- Le <span class="term" data-term="sso">SSO</span> dit **qui** se connecte : l'application délègue la connexion au fournisseur d'identité.
- <span class="term" data-term="scim">SCIM</span> (RFC 7643 et 7644, publiées en 2015) **crée et ferme** les comptes dans l'application, par une API REST standard ; sans lui, ada tombe sur « compte inexistant » et grace garde son compte après son départ.
- <span class="term" data-term="saml">SAML 2.0</span> (OASIS, 2005) fait passer par le navigateur une assertion XML signée par le fournisseur d'identité ; OpenID Connect (2014) un jeton JWT au-dessus d'OAuth 2.0.
- En pratique : SAML pour beaucoup de SaaS établis, OIDC pour les applications récentes et mobiles ; je vérifie surtout si l'éditeur réserve le SSO à son offre la plus chère.

**Exemple concret.** Ce que vivent ada et grace dans l'outil de gestion de projet, selon ce qui est branché :

| Ce qui est branché | ada arrive lundi | grace part vendredi |
|---|---|---|
| ni SSO ni SCIM | un mot de passe de plus, et un compte créé à la main par ticket | son mot de passe marche encore lundi |
| SSO seul | elle se connecte, puis tombe sur « compte inexistant » (sauf si l'éditeur crée le compte à la première connexion) | elle ne peut plus se connecter, mais son compte reste, avec sa licence payée et ses jetons d'API |
| SSO et SCIM | son compte existe avant 9 h, dans les bons groupes | son compte est désactivé à 18 h ; la licence est libérée si l'application le fait à la désactivation, sinon un contrôle mensuel la récupère |

**La phrase à éviter** : « Avec le SSO, le départ est géré. » Le SSO bloque la connexion, mais le compte reste ouvert dans l'application, avec sa licence payée et parfois un jeton d'API encore valide.

**Ma réponse en 30 secondes** :

> « Le SSO répond à la question « qui se connecte » : l'application délègue la connexion au fournisseur d'identité. SCIM répond à « qui a un compte » : il crée, modifie et ferme les comptes dans l'application par une API standard. Sans SCIM, ada arrive et n'a pas de compte, et grace part et garde le sien. SAML et OIDC sont deux façons de faire du SSO : SAML passe par le navigateur une assertion XML signée par le fournisseur d'identité, OIDC un jeton JWT. En pratique, beaucoup de SaaS établis parlent SAML, les applications récentes OIDC, et je vérifie surtout si l'éditeur réserve le SSO à son offre la plus chère. »

**À relire** : [Fournisseur d'identité et SSO](../../knowledge/workplace.md#fournisseur-didentite-et-sso), [Provisioning automatique : SCIM](../../knowledge/workplace.md#provisioning-automatique-scim), [OpenID Connect](../../knowledge/securite.md#openid-connect-oidc-savoir-qui-est-connecte)

### « Une personne quitte l'entreprise ce soir à 18 h. Décris tout ce qui se passe. »

**En clair.** grace part ce soir. Bloquer son mot de passe ne suffit pas : si elle est déjà connectée sur son téléphone, elle le reste tant que sa session n'est pas coupée. Un départ, c'est une chaîne d'étapes déclenchée par le SIRH, et une vérification le lendemain.

- Le <span class="term" data-term="hris">SIRH</span> est la source de vérité : le départ y est saisi avec son heure, et c'est lui qui déclenche.
- À 18 h, le fournisseur d'identité suspend le compte et révoque ses sessions et ses jetons ; SCIM désactive les comptes des applications ; le MDM verrouille le portable s'il n'est pas rendu.
- Révoquer dans le fournisseur d'identité ne coupe pas tout : chaque application garde sa propre session, parfois des heures, et certains jetons (API, OAuth) vivent jusqu'à leur expiration. Pour les applications sensibles, j'appelle aussi leur propre révocation, et je vérifie leur comportement réel une fois, à froid.
- Les applications sans SSO ouvrent chacune une tâche nominative ; les fichiers et la boîte mail passent au manager selon la politique.
- Tout est journalisé, et une vérification à J+1 confirme qu'il ne reste aucun accès.
- Pour un départ conflictuel (licenciement, soupçon de fraude), la coupure se déclenche à la main pendant l'entretien de départ, coordonnée avec la RH et le manager, sans attendre 18 h.

**Exemple concret.** Le journal du départ de grace, tel que je veux pouvoir le relire le lendemain [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · départ de grace, journal du soir" }
17:30      RH : départ de grace saisi dans le SIRH, effet 18:00
18:00      fournisseur d'identité : compte suspendu, 4 sessions et 2 jetons révoqués
18:01      SCIM : 11 applications, comptes désactivés (9 licences libérées d'office, 2 à libérer à la main)
18:02      MDM : portable non rendu, verrouillage envoyé
18:02      2 tâches ouvertes : outil de comptabilité et outil de signature (sans SSO)
18:05      fichiers et boîte mail : transfert à ada (sa manager) lancé
J+1 09:00  vérification : 0 session, 0 compte actif, 2 tâches fermées : OK
```

Si la vérification de J+1 trouve un compte encore actif, elle ouvre un ticket à mon nom au lieu de passer inaperçue.

**La phrase à éviter** : « Je désactive son compte dans le fournisseur d'identité, c'est tout. » C'est le critère éliminatoire classique : sessions ouvertes, jetons d'API et applications sans SSO restent utilisables.

**Ma réponse en 30 secondes** :

> « Tout part du SIRH : la RH y saisit le départ avec son heure, et c'est lui qui déclenche. À 18 h, le fournisseur d'identité suspend le compte de grace et révoque ses sessions et ses jetons. Mais chaque application garde sa propre session, donc pour les applications sensibles j'appelle aussi leur révocation. SCIM désactive ses comptes dans les applications, le MDM verrouille son portable s'il n'est pas rendu. Les quelques applications sans SSO ouvrent chacune une tâche nominative, et ses fichiers passent à son manager selon la politique. Tout est journalisé, et le lendemain une vérification confirme qu'il ne lui reste aucun accès. »

**À relire** : [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration), [Départ : conserver et transférer les données](../../knowledge/workplace.md#depart-conserver-et-transferer-les-donnees), [Exercice 1 : arrivées et départs](exercices.md#exercice-1-automatiser-arrivees-et-departs-depuis-le-sirh)

### « Comment gères-tu un changement d'équipe ? », « Comment évites-tu qu'une personne accumule les droits ? »

**En clair.** ada passe de la finance à l'équipe data. On lui ajoute les accès data, mais personne ne pense à retirer ceux de la finance. Après trois changements, elle peut lire la paie, les contrats et les données clients : c'est le cas le plus souvent raté.

- Le mover du cycle <span class="term" data-term="joiner-mover-leaver">joiner, mover, leaver</span> est le cas le plus souvent raté : on ajoute les nouveaux accès et on oublie de retirer les anciens.
- Je ne donne jamais un accès à une personne : je le donne à un groupe calculé depuis un attribut du SIRH (équipe, métier, pays), donc changer d'équipe retire l'ancien groupe le jour même.
- Pour les accès sur demande, une <span class="term" data-term="access-review">revue d'accès</span> trimestrielle par le propriétaire de l'accès, avec la dernière connexion affichée.
- Exemple : après trois changements d'équipe, ada cumulait les droits de trois équipes ; avec des groupes calculés, elle n'a plus que ceux de `team-data`.

**Exemple concret.** Le parcours d'ada, avec et sans groupes calculés :

| Étape | Accès donnés à la main | Groupes calculés depuis le SIRH |
|---|---|---|
| arrivée en finance | groupe finance ajouté par ticket | entre dans `team-finance` (règle « équipe égale finance ») |
| passage en data | data ajouté, finance oublié | sort de `team-finance` et entre dans `team-data` le jour même |
| passage au produit | produit ajouté, finance et data oubliés | sort de `team-data` et entre dans `team-product` |
| résultat | trois jeux de droits, dont la paie | un seul jeu de droits, celui de son équipe actuelle |

**La phrase à éviter** : « Je donne les accès à la demande, au cas par cas. » Chaque accès donné à la main reste après le changement d'équipe, et personne ne sait plus pourquoi il existe.

**Ma réponse en 30 secondes** :

> « Le changement d'équipe est le cas le plus souvent raté : on ajoute les nouveaux accès et on oublie de retirer les anciens. Donc je ne donne jamais un accès à une personne. Je le donne à un groupe calculé depuis le SIRH, par exemple « équipe égale data ». Quand la RH change l'équipe d'ada, elle sort du groupe finance et entre dans le groupe data le jour même, sans ticket. Pour les accès donnés sur demande, le propriétaire de l'accès fait une revue chaque trimestre, avec la date de dernière connexion sous les yeux. »

**À relire** : [Groupes, rôles et revues d'accès](../../knowledge/workplace.md#groupes-roles-et-revues-dacces), [Modéliser les droits : RBAC](../../knowledge/securite.md#modeliser-les-droits-rbac-abac-rebac)

### « Quelle MFA choisirais-tu, et pour qui en premier ? », « Faut-il changer les mots de passe tous les 90 jours ? »

**En clair.** Un code SMS se recopie : un faux site demande le code à ada, elle le tape, l'attaquant l'utilise dans la minute. Une passkey ou une clé FIDO2 ne marche que sur le vrai site, donc le faux site n'obtient rien.

- Une <span class="term" data-term="phishing-resistant-mfa">MFA résistante au phishing</span> (clé FIDO2 ou <span class="term" data-term="passkey">passkey</span>) lie la preuve au vrai nom de domaine, donc un faux site n'obtient rien ; SMS et codes se recopient.
- Les administrateurs du fournisseur d'identité, du MDM et de la messagerie d'abord, puis tout le monde, groupe par groupe.
- Deux méthodes inscrites par personne, et une récupération qui suit une procédure de vérification d'identité écrite avec la sécurité et la RH (canal enregistré à l'avance, rôle autorisé, code à usage unique), jamais un simple appel au support.
- Non aux changements tous les 90 jours : le NIST SP 800-63B (2017, confirmé en 2025) demande de changer seulement en cas de compromission.

**Exemple concret.** Le même faux site, deux résultats :

1. ada reçoit un mail « votre session expire » avec un lien vers `acme-example-login.com`, une copie parfaite de la page de connexion.
2. Avec un code SMS : elle tape son mot de passe et le code, le faux site les rejoue aussitôt sur le vrai, et l'attaquant est connecté.
3. Avec sa passkey : le navigateur ne trouve aucune passkey enregistrée pour ce nom de domaine, rien n'est envoyé, l'attaquant n'a que le mot de passe, qui ne suffit pas.
4. Mon ordre de déploiement : les 12 administrateurs la semaine 1, `team-core` la semaine 2, puis un service par semaine [chiffres d'exemple].

**La phrase à éviter** : « On a la MFA par SMS, on est protégés. » Le SMS et les codes à six chiffres tombent face à un simple faux site de connexion.

**Ma réponse en 30 secondes** :

> « Je choisis une MFA résistante au phishing : une passkey ou une clé FIDO2. Elle est liée au vrai nom de domaine, donc un faux site ne peut rien en faire, alors qu'un code SMS se recopie. Je commence par les administrateurs du fournisseur d'identité, du MDM et de la messagerie, puis tout le monde, groupe par groupe. Chaque personne inscrit deux méthodes, et la récupération suit une procédure de vérification d'identité approuvée, jamais un simple appel au support. Et non, je ne fais pas changer les mots de passe tous les 90 jours : le NIST demande de les changer seulement en cas de compromission. »

**À relire** : [MFA résistante au phishing](../../knowledge/workplace.md#mfa-resistante-au-phishing), [Idée reçue : changer son mot de passe tous les 90 jours](../../knowledge/workplace.md#idee-recue-changer-son-mot-de-passe-tous-les-90-jours), [Ingénierie sociale](../../knowledge/cybersecurite.md#ingenierie-sociale)

### « Qu'est-ce qu'un compte de secours, et comment le protèges-tu ? »

**En clair.** Un lundi, une règle d'accès mal écrite bloque tous les administrateurs, moi compris. Sans compte de secours, plus personne ne peut corriger la règle. Ce compte est la clé de secours rangée dans un coffre.

- Un <span class="term" data-term="break-glass-account">compte de secours</span> est un compte administrateur exclu des règles d'accès conditionnel, gardé sous clé, pour réparer quand une règle fausse ou une panne de MFA bloque tout le monde.
- Deux comptes, non rattachés à une personne, protégés par des clés FIDO2 rangées dans un coffre.
- Toute connexion déclenche une alerte immédiate à la sécurité.
- Je le teste chaque trimestre : un compte jamais testé ne marche pas le jour où il sert, un compte sans alerte est une porte dérobée.

**Exemple concret.** Le lundi où il sert, pas à pas :

1. 9 h : j'active une règle d'accès conditionnel qui exige une méthode MFA que personne n'a encore inscrite. Tout le monde est bloqué, moi compris.
2. grace et moi ouvrons le coffre et prenons la clé FIDO2 du compte `breakglass-01`.
3. Je me connecte : la sécurité reçoit l'alerte dans la minute et m'appelle pour confirmer que c'est voulu.
4. Je désactive la règle, tout le monde se reconnecte ; l'incident a duré 25 minutes [chiffre d'exemple].
5. Je referme : clé remise au coffre, connexion justifiée dans le ticket, et la règle repart en mode rapport seulement.

**La phrase à éviter** : « On a un compte admin partagé dont tout le monde connaît le mot de passe. » C'est une porte dérobée : personne ne sait qui l'utilise, et rien n'alerte quand il sert.

**Ma réponse en 30 secondes** :

> « Un compte de secours est un compte administrateur qui échappe aux règles d'accès conditionnel. Il sert quand une règle fausse ou une panne de MFA bloque tout le monde, moi compris. J'en garde deux, rattachés à aucune personne, protégés par des clés FIDO2 rangées dans un coffre. Toute connexion déclenche une alerte immédiate à la sécurité. Et je le teste chaque trimestre : un compte jamais testé ne marche pas le jour où on en a besoin. »

**À relire** : [Comptes de secours (break-glass)](../../knowledge/workplace.md#comptes-de-secours-break-glass)

### « Une application refuse la connexion SSO depuis ce matin, les autres marchent. Comment cherches-tu ? »

**En clair.** Toutes les applications marchent sauf une. Le fournisseur d'identité fonctionne donc. Le problème est très probablement entre lui et cette application, dans un réglage qui ne correspond plus des deux côtés.

- Une seule application touchée : c'est très probablement un écart de configuration de cette application, pas une panne du fournisseur d'identité ; je jette quand même un œil à la page de statut de l'éditeur.
- Je lis l'<span class="term" data-term="saml-assertion">assertion SAML</span> dans le journal du fournisseur d'identité ou avec une extension de navigateur, et je compare champ par champ.
- Les causes fréquentes : <span class="term" data-term="clock-skew">décalage d'horloge</span>, audience ou adresse de retour qui ne correspond pas, certificat de signature renouvelé d'un seul côté, identifiant au mauvais format.
- Je ne « répare » pas en désactivant la vérification de signature ni en montant la tolérance d'horloge à une heure.
- Pour l'avenir, une liste des applications SAML avec l'échéance de leur certificat et une alerte 30 jours avant.

**Exemple concret.** L'assertion de ce matin, comparée champ par champ au réglage de l'application d'achats :

| Champ | Ce que l'application attend | Ce que l'assertion contient | Verdict |
|---|---|---|---|
| audience | `https://achats.example/saml` | `https://achats.example/saml` | identique |
| adresse de retour | `https://achats.example/acs` | `https://achats.example/acs` | identique |
| identifiant | adresse mail | adresse mail | identique |
| certificat de signature | empreinte `3F:A2` (l'ancien) | signée avec `9C:41` (renouvelé hier) | **la cause** |

Correctif : je charge le nouveau certificat dans l'application, sans toucher à la vérification de signature. L'alerte 30 jours avant l'échéance aurait évité la panne.

**La phrase à éviter** : « Je désactive la vérification de signature pour débloquer tout le monde. » La connexion remarche, mais n'importe qui peut fabriquer une fausse assertion et se connecter.

**Ma réponse en 30 secondes** :

> « Une seule application touchée, donc c'est très probablement un réglage de cette application, pas une panne du fournisseur d'identité ; je jette quand même un œil à la page de statut de l'éditeur. Je lis l'assertion SAML dans le journal du fournisseur d'identité ou avec une extension de navigateur, et je la compare au réglage de l'application, champ par champ. Les causes fréquentes : un certificat de signature renouvelé d'un seul côté, une horloge décalée, une adresse de retour ou un identifiant au mauvais format. Je ne répare pas en désactivant la vérification de signature. Pour l'avenir, je tiens la liste des applications SAML avec l'échéance de leur certificat, et une alerte 30 jours avant. »

**À relire** : [Déboguer une connexion SAML](../../knowledge/workplace.md#deboguer-une-connexion-saml), [Exercice 2 : connexion SAML](exercices.md#exercice-2-deboguer-une-connexion-saml-qui-echoue)

## Gestion des appareils

### « Comment fais-tu pour que 50 nouveaux arrivants soient prêts le même lundi ? », « Une recrue travaille à distance, comment reçoit-elle son portable ? »

**En clair.** ada travaille depuis Bordeaux et commence lundi. Personne de l'IT ne touche son Mac : il est livré sous film chez elle. Au premier démarrage, il demande à Apple « à qui j'appartiens ? ». Apple Business Manager, le registre où l'entreprise retrouve tous ses Mac par numéro de série, répond « à acme.example, va chez son MDM ». Le MDM le configure alors tout seul. C'est l'enrôlement zero-touch.

- L'<span class="term" data-term="zero-touch-enrollment">enrôlement zero-touch</span> : le portable est rattaché à l'entreprise par numéro de série dès l'achat (Apple Business Manager ou Windows Autopilot), livré emballé chez la personne, et s'inscrit seul au MDM au premier démarrage.
- Les comptes sont créés depuis le SIRH dix jours avant, désactivés jusqu'à la veille, avec les groupes de l'équipe.
- La promesse : à 9 h, poste chiffré, compte actif, passkey à inscrire en deux minutes, applications de l'équipe installées.
- Je mesure la part des arrivants prêts à 9 h, et je conviens avec la RH d'un délai de saisie minimum.

**Exemple concret.** L'arrivée d'ada, depuis sa fiche RH jusqu'à 9 h [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · arrivée d'ada à distance" }
J-14       RH saisit l'arrivée d'ada dans le SIRH (délai minimum convenu : 10 jours ouvrés)
J-10       compte ada@acme.example créé, désactivé, dans team-core
J-7        Mac commandé, numéro de série visible dans Apple Business Manager
J-3        Mac livré chez ada à Bordeaux, encore emballé
J-1 18:00  compte activé
J 08:50    ada allume le Mac : enrôlement au MDM, FileVault, 9 applications de l'équipe
J 09:00    ada inscrit sa passkey en 2 minutes : prête
```

Ce lundi-là, 48 arrivants sur 50 sont prêts à 9 h ; les 2 autres ont été saisis la veille par la RH, ce qui alimente ma discussion sur le délai minimum.

**La phrase à éviter** : « L'IT prépare chaque portable à la main la semaine d'avant. » À 50 arrivants, ça ne tient pas, et chaque poste préparé à la main est un peu différent.

**Ma réponse en 30 secondes** :

> « J'utilise l'enrôlement zero-touch. Quand l'entreprise achète un Mac chez un revendeur agréé, son numéro de série arrive tout seul dans Apple Business Manager, le registre d'Apple qui dit à qui appartient chaque appareil et vers quel MDM l'envoyer. Le Mac est livré emballé chez la personne ; au premier démarrage, il consulte ce registre et s'inscrit tout seul au MDM, qui le configure. Sur Windows, c'est le même principe avec Autopilot. Les comptes sont créés depuis le SIRH dix jours avant, désactivés jusqu'à la veille, avec les groupes de l'équipe. Ma promesse : à 9 h, poste chiffré, compte actif, passkey à inscrire en deux minutes, applications de l'équipe installées. Je mesure la part des arrivants prêts à 9 h, et je conviens avec la RH d'un délai de saisie minimum, parce qu'une arrivée saisie la veille casse la promesse. »

**À relire** : [Enrôlement zero-touch](../../knowledge/workplace.md#enrolement-zero-touch), [Arrivée et départ comme un produit](../../knowledge/workplace.md#arrivee-et-depart-comme-un-produit), [Onboarding (DevX)](../../knowledge/devx.md#onboarding), [Exercice 4 : arrivée à distance](exercices.md#exercice-4-concevoir-larrivee-zero-touch-dune-recrue-a-distance)

### « Qu'est-ce qu'un MDM, et qu'est-ce que la gestion déclarative change ? »

**En clair.** Un MDM, c'est la télécommande de l'IT sur les portables de l'entreprise : il installe des réglages et des applications, et peut verrouiller ou effacer un portable perdu. La gestion déclarative change la façon de donner les ordres : je décris l'état voulu, le portable s'en occupe.

- Un <span class="term" data-term="mdm">MDM</span> garde un lien avec chaque appareil inscrit : il pousse des profils de configuration, des applications et des commandes (verrouiller, effacer), et reçoit un inventaire.
- Avec la <span class="term" data-term="declarative-device-management">gestion déclarative</span> d'Apple (2021, étendue au Mac en 2022), le serveur envoie un état voulu, l'appareil l'applique et le maintient seul, puis signale ses changements.
- C'est la même idée que GitOps : je décris le résultat, pas les étapes.
- Je vérifie ce que mon outil supporte avant de planifier une migration, et je surveille l'échéance annuelle du certificat de notification Apple.

**Exemple concret.** Une mise à jour de macOS à imposer avant vendredi, avec les deux façons de donner l'ordre :

| Situation | MDM par commandes | Gestion déclarative |
|---|---|---|
| ce que le serveur envoie | une commande « installe la mise à jour », puis il redemande l'état plus tard | un état voulu : « macOS en version 15.2 au plus tard vendredi 18 h » [version d'exemple] |
| ada repousse la mise à jour | le serveur renvoie des commandes et interroge le Mac jusqu'à ce que ça passe | le Mac affiche lui-même les rappels et installe à l'échéance |
| je veux savoir où en est le parc | j'attends le prochain inventaire | le Mac signale de lui-même son changement de version |

Les déclarations disponibles dépendent de la version de macOS et de mon MDM : à vérifier avant de promettre une date.

**La phrase à éviter** : « Un MDM, c'est un antivirus. » Le MDM configure et inventorie les appareils ; détecter les attaques, c'est le rôle de l'EDR.

**Ma réponse en 30 secondes** :

> « Un MDM garde un lien avec chaque appareil inscrit. Il pousse des profils de configuration, des applications et des commandes, comme verrouiller ou effacer, et il reçoit un inventaire en retour. Avec la gestion déclarative d'Apple, le serveur n'envoie plus une suite d'ordres : il envoie un état voulu, par exemple « tel logiciel installé et à jour », et l'appareil l'applique, le maintient seul et signale ses changements. C'est la même idée que GitOps : je décris le résultat, pas les étapes. Avant de migrer, je vérifie ce que mon outil supporte vraiment. »

**À relire** : [MDM et profils de configuration](../../knowledge/workplace.md#mdm-et-profils-de-configuration), [Gestion déclarative des appareils Apple](../../knowledge/workplace.md#gestion-declarative-des-appareils-apple)

### « Les développeurs veulent Linux, et les commerciaux leur téléphone personnel. Que réponds-tu ? »

**En clair.** Je ne réponds ni oui ni non. Je demande : est-ce que je peux prouver que cet appareil est chiffré, à jour et verrouillé ? Si oui, il a accès ; sinon, il n'accède pas aux applications sensibles.

- Linux : oui si je sais prouver les mêmes contrôles (chiffrement, mises à jour, écran verrouillé) avec un outil de configuration et un agent d'inventaire comme osquery ; sinon un Mac ou un environnement de développement distant.
- Téléphone personnel (<span class="term" data-term="byod">BYOD</span>) : pas de prise de contrôle complète, mais un mode d'inscription qui sépare les données de l'entreprise (inscription utilisateur sur iPhone, profil professionnel sur Android). Ce que je peux effacer sans toucher au reste dépend du système, du mode d'inscription et du MDM : je le vérifie avant de le promettre. Sur un ordinateur personnel, cette séparation n'existe souvent pas : je donne plutôt l'accès par le navigateur, en lecture seule, ou par un poste virtuel.
- L'accès conditionnel refuse les applications sensibles aux appareils non conformes.
- J'écris ce que l'entreprise voit sur un appareil personnel, pour la confiance et le RGPD.

**Exemple concret.** Quatre demandes, une seule question : qu'est-ce que je peux prouver ?

| Demande | Ce que je peux prouver | Ma réponse |
|---|---|---|
| grace, développeuse, veut une distribution Linux courante | disque chiffré, mises à jour, écran verrouillé, remontés par osquery | oui, mêmes accès qu'avec un Mac |
| un développeur veut une distribution que mon agent ne sait pas inventorier | rien | un Mac ou un environnement de développement distant |
| ada, commerciale, veut ses mails sur son téléphone personnel | inscription utilisateur : données de l'entreprise séparées, code de verrouillage | oui pour le mail et l'agenda ; à son départ, seules les données de l'entreprise sont effacées |
| le même téléphone, non inscrit | rien | mail refusé par l'accès conditionnel, avec une page qui explique comment s'inscrire |

**La phrase à éviter** : « Non, la politique l'interdit. » Les développeurs installent Linux quand même, et l'IT ne voit plus rien.

**Ma réponse en 30 secondes** :

> « Pour Linux, je dis oui si je sais prouver les mêmes contrôles qu'ailleurs, chiffrement, mises à jour, écran verrouillé, avec un outil de configuration et un agent comme osquery. Sinon, je propose un Mac ou un environnement de développement distant. Pour le téléphone personnel des commerciaux, je ne prends pas le contrôle complet de l'appareil : un mode d'inscription qui sépare les données de l'entreprise, et je vérifie ce que mon MDM sait vraiment effacer sans toucher au reste avant de le promettre. L'accès conditionnel refuse les applications sensibles à un appareil qui ne prouve pas sa conformité. Et j'écris noir sur blanc ce que l'entreprise voit sur un appareil personnel, pour la confiance et pour le RGPD. »

**À relire** : [Linux et appareils personnels (BYOD)](../../knowledge/workplace.md#linux-et-appareils-personnels-byod), [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel)

### « Quel MDM choisirais-tu pour un parc mixte macOS, Windows et Linux ? »

**En clair.** Il n'y a pas de meilleur MDM dans l'absolu. Je pars de ce que l'entreprise utilise déjà, Microsoft 365 ou Google Workspace, et de la part de Mac, de PC et de Linux dans le parc.

- Je pars de la suite en place : avec Microsoft 365 et Entra ID, Intune s'impose pour Windows ; sur Google Workspace sans Microsoft, un outil tout-en-un comme JumpCloud réunit annuaire, SSO et MDM pour les trois systèmes.
- Un outil spécialisé Apple (Jamf, Kandji) va plus loin sur les Mac ; je le choisis quand ils sont majoritaires.
- Je vérifie la gestion déclarative des Mac, l'enrôlement zero-touch et ce qui est vraiment géré sur Linux (souvent l'inventaire et quelques réglages).
- Un seul MDM par plateforme, et la conformité de l'appareil remontée au fournisseur d'identité pour l'accès conditionnel.
- Quel que soit le MDM choisi, Apple Business Manager reste nécessaire pour les Mac : ce n'est pas un MDM, c'est le registre d'Apple qui envoie chaque Mac neuf vers le MDM choisi. JumpCloud, Jamf ou Intune se branchent tous de la même façon sur ABM.

**Exemple concret.** Trois parcs fictifs, trois réponses différentes [chiffres d'exemple] :

| Parc décrit | Mon choix | Pourquoi pas l'autre option |
|---|---|---|
| 300 postes, 80 % Windows, Microsoft 365 et Entra ID | Intune | souvent inclus dans la licence Microsoft (à vérifier selon l'offre), et la conformité remonte directement à Entra ID ; JumpCloud ajouterait un annuaire de plus |
| 150 postes sur Google Workspace, 40 % Mac, 40 % Windows, 20 % Linux | JumpCloud | Jamf ne gère que les appareils Apple, il me faudrait un second outil pour 90 postes |
| 120 postes sur Google Workspace, 90 % Mac | Jamf ou Kandji | un outil tout-en-un va en général moins loin sur les Mac (gestion déclarative, applications), à vérifier sur la version du moment |

Dans les trois cas, les Mac arrivent par Apple Business Manager, branché sur le MDM choisi.

**La phrase à éviter** : « Jamf, c'est le meilleur. » Le recruteur entend un nom d'outil, pas une réponse au parc décrit, qui compte aussi des PC et du Linux.

**Ma réponse en 30 secondes** :

> « Je pars de la suite déjà en place. Avec Microsoft 365 et Entra ID, Intune s'impose pour Windows. Sur Google Workspace sans Microsoft, un outil tout-en-un comme JumpCloud réunit annuaire, SSO et MDM pour les trois systèmes. Si les Mac sont majoritaires, un outil spécialisé Apple comme Jamf ou Kandji va plus loin sur eux. Je vérifie trois points : la gestion déclarative des Mac, l'enrôlement zero-touch, et ce qui est vraiment géré sur Linux, souvent seulement l'inventaire. Et la conformité de l'appareil doit remonter au fournisseur d'identité pour l'accès conditionnel. »

**À relire** : [MDM et profils de configuration](../../knowledge/workplace.md#mdm-et-profils-de-configuration), [Choisir ses outils](../../knowledge/workplace.md#choisir-ses-outils)

## Sécurité des postes et conformité

### « Comment sais-tu que tous les disques sont chiffrés ? »

**En clair.** Un portable volé dans un train : s'il est chiffré, c'est une perte de matériel ; s'il ne l'est pas, c'est une fuite de données. La question cache un piège : le rapport du MDM ne voit que les postes inscrits au MDM.

- Le MDM impose le <span class="term" data-term="disk-encryption">chiffrement du disque</span> (FileVault, BitLocker) et séquestre la clé de récupération, lisible par peu de personnes et journalisée.
- Je vérifie de deux façons : le rapport du MDM, et une requête <span class="term" data-term="osquery">osquery</span> sur tout le parc, qui attrape aussi les postes sortis du MDM.
- Je compare l'inventaire du MDM à celui des achats : un portable absent des deux est le plus dangereux.
- L'accès conditionnel refuse l'application de paie à un poste non chiffré, et la preuve est exportée chaque mois pour l'audit.

**Exemple concret.** Le rapprochement que je fais chaque mois entre trois sources [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · rapprochement mensuel achats, MDM, osquery" }
Achats (factures)       : 412 portables
MDM, inscrits           : 405, dont 405 chiffrés (le rapport dit 100 %)
osquery, agents actifs  : 408, dont 406 chiffrés
Écarts :
  3 portables vus par osquery mais pas par le MDM : sortis du MDM, dont 2 non chiffrés
  4 portables achetés, vus par aucun des deux : 2 en stock, 1 volé et déclaré, 1 introuvable
```

Les 2 postes non chiffrés n'ouvrent déjà plus la paie grâce à l'accès conditionnel ; le portable introuvable, le plus dangereux, devient un ticket au nom de son dernier utilisateur.

**La phrase à éviter** : « Le MDM me dit 100 %. » Il dit 100 % des postes qu'il connaît. Un portable sorti du MDM ou jamais inscrit n'apparaît pas.

**Ma réponse en 30 secondes** :

> « Le MDM impose le chiffrement, FileVault sur Mac et BitLocker sur Windows, et il garde la clé de récupération dans un coffre journalisé. Mais je ne me fie pas qu'à son rapport : il ne voit que les postes qu'il gère. Je lance aussi une requête osquery sur tout le parc, et je compare l'inventaire du MDM à celui des achats. Le portable le plus dangereux est celui qui n'apparaît dans aucun des deux. Enfin, l'accès conditionnel refuse l'application de paie à un poste non chiffré, et j'exporte la preuve chaque mois pour l'audit. »

**À relire** : [Chiffrement du disque](../../knowledge/workplace.md#chiffrement-du-disque), [EDR et osquery](../../knowledge/workplace.md#edr-et-osquery), [Exercice 3 : osquery](exercices.md#exercice-3-trouver-les-postes-non-conformes-avec-osquery)

### « Comment organises-tu les correctifs ? Une faille activement exploitée est publiée ce matin, que fais-tu ? »

**En clair.** Une faille est déjà utilisée par des attaquants. La vraie question n'est pas « faut-il mettre à jour » mais « combien de postes sont exposés, et en combien de temps je les corrige ».

- La <span class="term" data-term="patch-management">gestion des correctifs</span> fixe des délais selon le risque (NIST SP 800-40, révision 4, 2022) : par exemple 48 h pour une faille du catalogue <span class="term" data-term="kev">KEV</span> de la CISA, 14 jours pour une mise à jour ordinaire, 60 à 90 jours pour une version majeure [délais d'exemple].
- Pour la faille du jour : je mesure l'exposition avec osquery (combien de postes ont la version vulnérable), je pousse le correctif en accéléré, avec un redémarrage imposé après préavis.
- Pour le reste : anneaux, puis échéance avec un nombre limité de reports.
- Je mesure la part des postes à jour à J+14, et je publie la liste des retardataires à leurs managers.

**Exemple concret.** La matinée de la faille, heure par heure [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · faille du navigateur inscrite au catalogue KEV" }
08:30      alerte : faille du navigateur ajoutée au catalogue KEV, version corrigée publiée
08:45      osquery : 214 postes sur 410 ont une version vulnérable
09:30      correctif poussé à l'anneau 0 (équipe IT, 12 postes), je teste la visio et le SSO
11:00      correctif poussé à tout le parc, préavis : redémarrage imposé ce soir à 19 h
J+1 09:00  osquery : 9 postes encore vulnérables, tous éteints hier ; liste envoyée aux managers
J+2 08:30  échéance de 48 h : 0 poste vulnérable
```

**La phrase à éviter** : « J'attends le cycle de mise à jour du mois prochain. » Une faille activement exploitée n'attend pas : les délais dépendent du risque, pas du calendrier.

**Ma réponse en 30 secondes** :

> « Je fixe des délais selon le risque, par exemple 48 heures pour une faille déjà exploitée, inscrite au catalogue KEV de la CISA, et 14 jours pour une mise à jour ordinaire ; ces chiffres sont des exemples à fixer avec la sécurité. Pour la faille de ce matin, je mesure d'abord l'exposition : une requête osquery me dit combien de postes ont la version vulnérable. Puis je pousse le correctif en accéléré, avec un redémarrage imposé après un préavis. Pour les mises à jour ordinaires, je passe par anneaux, puis une échéance avec un nombre limité de reports. Je mesure la part des postes à jour à J+14 et je donne la liste des retardataires à leurs managers. »

**À relire** : [Correctifs : cadence et délais](../../knowledge/workplace.md#correctifs-cadence-et-delais), [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux), [Exercice 5 : version majeure de macOS](exercices.md#exercice-5-planifier-une-montee-de-version-majeure-de-macos)

### « Les développeurs veulent être administrateurs de leur poste, que réponds-tu ? »

**En clair.** Un commercial installe un outil par trimestre, un développeur en installe chaque semaine. Leur donner la même règle, c'est soit bloquer le développeur, soit ouvrir trop large pour le commercial.

- Je ne réponds ni « jamais » ni « oui à tous » : les <span class="term" data-term="local-admin-rights">droits administrateur locaux</span> se donnent selon l'usage réel.
- Un commercial qui installe un outil par trimestre : un catalogue d'applications en libre-service, sans droits.
- Un développeur qui installe des outils chaque semaine : droits temporaires à la demande, par exemple 30 minutes, journalisés.
- Une équipe qui a besoin de pilotes ou de machines virtuelles : droits permanents avec <span class="term" data-term="edr">EDR</span> et justification revue chaque année.
- Je pilote le changement avec des développeurs volontaires avant de serrer pour tous.

**Exemple concret.** Trois profils chez acme.example, trois réponses [chiffres d'exemple] :

| Qui | Usage réel | Ce que je donne | Pourquoi pas l'option voisine |
|---|---|---|---|
| ada, commerciale | un outil par trimestre | le catalogue en libre-service | des droits temporaires ouvriraient une porte dont elle n'a pas besoin |
| grace, développeuse | 3 ou 4 outils par semaine | des droits de 30 minutes à la demande, journalisés | avec le seul catalogue, il lui manquerait la moitié des outils, donc 4 tickets par semaine |
| `team-core`, pilotes et machines virtuelles | réglages système tous les jours | des droits permanents, un EDR, une revue annuelle | 30 minutes, à redemander dix fois par jour : l'équipe contournerait |

Pilote : 10 développeurs volontaires pendant un mois, en moyenne 3 demandes de droits par semaine chacun, aucun bloqué plus de 2 minutes.

**La phrase à éviter** : « Jamais d'admin, c'est la règle. » Les développeurs perdent des heures en tickets ou contournent avec une machine personnelle.

**Ma réponse en 30 secondes** :

> « Je ne réponds ni « jamais » ni « oui à tous » : je donne les droits administrateur selon l'usage réel. Un commercial qui installe un outil par trimestre a un catalogue d'applications en libre-service, sans droits. Un développeur qui installe des outils chaque semaine obtient des droits temporaires à la demande, par exemple 30 minutes, journalisés. Une équipe qui a besoin de pilotes ou de machines virtuelles garde des droits permanents, avec un EDR et une justification revue chaque année. Je teste d'abord avec des développeurs volontaires avant de l'appliquer à tous. »

**À relire** : [Référentiels CIS et droits administrateur](../../knowledge/workplace.md#referentiels-cis-et-droits-administrateur), [EDR et osquery](../../knowledge/workplace.md#edr-et-osquery)

### « Qu'est-ce que le zero trust pour les salariés ? Faut-il garder le VPN ? »

**En clair.** Un VPN, c'est un badge qui ouvre tout l'immeuble : une fois connecté, le portable voit tous les serveurs internes. Si un attaquant vole le mot de passe de grace, il entre partout. Le zero trust remplace ce badge unique par un contrôle à la porte de chaque application : qui es-tu, ton portable est-il celui de l'entreprise et à jour, as-tu droit à cette application ?

- Le zero trust (BeyondCorp, Google, 2014) : être « dans le réseau » ne donne plus aucun droit. Chaque application vérifie, à chaque connexion, la personne et son appareil.
- Trois questions à chaque connexion : qui est-ce (MFA, passkey) ; l'appareil est-il géré, chiffré et à jour (la <span class="term" data-term="device-trust">confiance de l'appareil</span>, remontée par le MDM) ; cette personne a-t-elle droit à cette application. L'<span class="term" data-term="conditional-access">accès conditionnel</span> est la règle qui combine ces trois réponses.
- Exemple : ada ouvre la paie depuis un café avec son Mac de l'entreprise : accès accordé. Depuis l'ordinateur familial : refusé, l'appareil n'est pas géré. Au bureau sans sa passkey : refusé aussi, le réseau ne compte plus.
- Le <span class="term" data-term="vpn">VPN</span>, je le garde au début, puis je le retire application par application. Une vieille application qui ne marche qu'en interne, comme l'intranet RH, passe derrière un <span class="term" data-term="ztna">ZTNA</span> : un portier placé devant cette seule application, au lieu d'ouvrir tout le réseau.
- J'active chaque nouvelle règle d'abord en <span class="term" data-term="report-only-mode">mode rapport seulement</span> : une semaine à voir qui aurait été bloqué, sans bloquer personne.

**Exemple concret.** Ce qui change si le mot de passe de grace est volé :

| | VPN | Zero trust (accès conditionnel et ZTNA) |
|---|---|---|
| ce qui est vérifié | le mot de passe, une fois, à la connexion | la personne et son appareil, à chaque application |
| ce que je vois une fois connecté | tout le réseau interne | seulement les applications auxquelles j'ai droit |
| le mot de passe de grace est volé | l'attaquant atteint tous les serveurs internes | il est bloqué : son ordinateur n'est pas un appareil géré, et il n'a pas la passkey |

**La phrase à éviter** : « Le zero trust, c'est un produit : on achète un ZTNA et on coupe le VPN lundi. » Ce n'est pas un produit, c'est une règle (chaque accès vérifie la personne et l'appareil), et la vieille application qui ne marche qu'en interne casse le lundi matin.

**Ma réponse en 30 secondes** :

> « Avec un VPN, une fois connecté, mon portable voit tout le réseau interne : si un attaquant vole un mot de passe, il entre partout. Le zero trust, c'est l'idée de Google avec BeyondCorp : être dans le réseau ne donne plus aucun droit. Chaque application vérifie à chaque connexion trois choses : qui je suis, avec une MFA forte, si mon appareil est géré et à jour, d'après le MDM, et si j'ai droit à cette application. Par exemple, ada ouvre la paie depuis un café avec son Mac de l'entreprise, ça passe ; depuis l'ordinateur familial, c'est refusé. Le VPN, je ne le coupe pas d'un coup : je le retire application par application, et une vieille application interne passe derrière un ZTNA, un portier placé devant elle seule. Chaque nouvelle règle tourne d'abord en mode rapport seulement, pour voir qui elle aurait bloqué. »

**À relire** : [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel), [Réseau du bureau](../../knowledge/workplace.md#reseau-du-bureau), [Zero trust](../../knowledge/securite.md#zero-trust-et-identite-entre-services)

### « Comment prépares-tu un audit ISO 27001 ou SOC 2 ? », « Jusqu'où peut-on surveiller les postes des salariés ? »

**En clair.** L'auditeur ne croit pas une phrase, il veut une preuve datée : la liste des départs du trimestre avec l'heure de coupure de chaque compte. Si je la cherche la semaine de l'audit, les journaux ont souvent déjà disparu.

- <span class="term" data-term="iso-27001">ISO 27001</span> et <span class="term" data-term="soc2">SOC 2</span> demandent des preuves datées tirées des systèmes : départs, revues d'accès, MFA, chiffrement, changements.
- Je produis ces preuves en continu (export mensuel), pas la semaine de l'audit ; le <span class="term" data-term="audit-log">journal d'audit</span> est exporté hors des consoles, dont la conservation par défaut est courte.
- Côté <span class="term" data-term="gdpr">RGPD</span>, ce que collectent l'EDR, le MDM et la DLP doit être nécessaire, annoncé aux salariés et conservé une durée limitée.
- J'écris ce qui est collecté, pourquoi, qui le lit et combien de temps : c'est ce qui permet de dire non à une demande de surveillance excessive.

**Exemple concret.** Le dossier de preuves exporté chaque mois, prêt avant que l'auditeur le demande [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · dossier de preuves du mois" }
preuves/2026-11/
├── departs.csv          14 départs, heure de saisie RH et heure de coupure
├── revues-acces.pdf     6 revues signées par les propriétaires des accès
├── mfa.csv              100 % des comptes, 2 méthodes ou plus
├── chiffrement.csv      export du MDM et résultat de la requête osquery
└── journal-audit/       journal du fournisseur d'identité, gardé 13 mois
```

Côté surveillance : la direction demande des captures d'écran des postes. Mon document dit que l'EDR collecte les processus et les connexions réseau, pas l'écran ; la demande sort du but annoncé, donc je dis non et je propose les journaux qui existent déjà.

**La phrase à éviter** : « On prépare l'audit le mois d'avant. » Les consoles gardent les journaux peu de temps : les preuves de l'an dernier n'existent plus.

**Ma réponse en 30 secondes** :

> « ISO 27001 et SOC 2 demandent des preuves datées, tirées des systèmes : départs, revues d'accès, MFA, chiffrement, changements. Je les produis en continu, avec un export mensuel, pas la semaine de l'audit, et j'exporte le journal d'audit hors des consoles, parce que leur conservation par défaut est courte. Pour la surveillance des salariés, le RGPD demande que ce que collectent l'EDR, le MDM ou la DLP soit nécessaire, annoncé et conservé une durée limitée. J'écris ce qui est collecté, pourquoi, qui le lit et combien de temps. C'est ce document qui me permet de dire non à une demande de surveillance excessive. »

**À relire** : [Conformité et preuves](../../knowledge/workplace.md#conformite-et-preuves), [Données personnelles et RGPD](../../knowledge/securite.md#donnees-personnelles-et-rgpd-dans-larchitecture), [SIEM](../../knowledge/securite.md#siem-centraliser-et-correler-les-journaux-de-securite)

## Automatisation et workplace as code

### « Pourquoi mettre la configuration du fournisseur d'identité ou du MDM dans Git ? »

**En clair.** Un vendredi, quelqu'un retire par erreur un groupe dans la console web, et 80 personnes perdent l'accès à l'outil de paie. Personne ne sait qui a cliqué ni quoi remettre. Avec la configuration dans Git, le changement aurait été relu avant, et on saurait le défaire.

- Dans une console web, personne ne sait qui a changé quoi, et un clic faux ne se relit pas.
- En <span class="term" data-term="infrastructure-as-code">infrastructure as code</span> (Terraform avec les fournisseurs Okta ou Entra ID, Fleet en YAML), chaque changement passe par une merge request : la CI lance le <span class="term" data-term="terraform-plan">plan</span>, un collègue le relit, la fusion applique.
- Un `plan` chaque nuit détecte la <span class="term" data-term="configuration-drift">dérive</span> faite à la main.
- Je protège les ressources critiques par `prevent_destroy`, et le jeton de Terraform vit dans un gestionnaire de secrets.
- Exemple : un groupe calculé par règle au lieu d'une liste de personnes, qui ne garde plus personne après un départ.

**Exemple concret.** Le vendredi du groupe retiré, rejoué avec la configuration dans Git :

1. grace ouvre une merge request qui retire un groupe qu'elle croit inutile.
2. La CI affiche le plan : `Plan: 0 to add, 0 to change, 1 to destroy`, sur le groupe `paie-utilisateurs` (80 membres) [chiffre d'exemple].
3. ada relit, voit « destroy » et demande pourquoi : ce groupe ouvre l'outil de paie. La merge request est fermée, personne n'a perdu l'accès.
4. Si quelqu'un fait le même retrait à la main dans la console, le plan de la nuit signale l'écart le lendemain matin, et je recrée le groupe en appliquant le code.
5. Avec `prevent_destroy` sur ce groupe, même une fusion faite par erreur échoue au lieu de le supprimer.

**La phrase à éviter** : « La console web suffit, elle a un historique. » L'historique dit qui a cliqué, pas pourquoi, et rien n'est relu avant d'être appliqué.

**Ma réponse en 30 secondes** :

> « Dans une console web, un clic faux part en production sans relecture. Donc je décris la configuration en code, par exemple avec Terraform et le fournisseur Okta ou Entra ID. Chaque changement passe par une merge request : la CI affiche le plan, un collègue le relit, la fusion applique. Un plan lancé chaque nuit détecte ce qui a été changé à la main. Et je protège les ressources critiques contre la suppression, avec un jeton Terraform rangé dans un gestionnaire de secrets. »

**À relire** : [La configuration dans Git](../../knowledge/workplace.md#la-configuration-dans-git), [Gestionnaires de secrets](../../knowledge/securite.md#gestionnaires-de-secrets-pour-les-machines-et-pour-les-humains), [Exercice 9 : Terraform](exercices.md#exercice-9-gerer-les-groupes-du-fournisseur-didentite-en-terraform)

### « Comment écris-tu un script qui touche aux comptes sans risque ? »

**En clair.** Un script qui touche aux comptes agit sur des centaines de personnes en quelques secondes, donc une petite erreur devient une grosse panne. Trois accidents typiques : une adresse mal copiée fait suspendre un directeur au lieu de grace ; l'export du SIRH revient vide à cause d'une panne, et le script croit que les 800 salariés sont partis ; le script plante à la moitié d'un départ, et grace garde la moitié de ses accès. Chaque garde-fou de la réponse répond à l'un de ces accidents.

**Exemple concret.** Chaque garde-fou, face à l'accident qu'il évite :

| Garde-fou | L'accident qu'il évite | Concrètement |
|---|---|---|
| l'entrée vient du SIRH, par identifiant de salarié | j'écris `ada.martin` au lieu de `ada.martini`, et je suspends la mauvaise personne | le script lit la fiche RH de départ et prend son identifiant stable (`E1042`), jamais une adresse tapée à la main |
| contrôle de cohérence de l'entrée | l'export du SIRH revient vide ou à moitié, et tout le monde a l'air parti | si l'export compte moins de 95 % des salariés de la veille [seuil d'exemple], le script s'arrête avant de toucher quoi que ce soit |
| <span class="term" data-term="dry-run">mode simulation</span> d'abord | je découvre ce que fait le script après qu'il l'a fait | il affiche la liste des actions prévues sans rien modifier, et un collègue la relit avant l'exécution réelle |
| plafond de comptes touchés | un filtre faux touche tout le monde avant que je comprenne | au-delà de 10 comptes en une exécution [seuil d'exemple], il s'arrête et demande une validation humaine |
| liste d'exclusion | il suspend un compte de service ou un compte de secours, qui n'ont pas de fiche RH | ces comptes sont listés à part et le script ne les touche jamais |
| suspendre avant de supprimer | une erreur efface des données pour de bon | suspendre se défait en un clic ; la suppression vient 30 à 90 jours plus tard, par une autre tâche |
| étapes <span class="term" data-term="idempotency">idempotentes</span> | le script plante à l'étape 4 sur 7 : relancé, il plante sur l'étape 1 déjà faite, ou la refait en double | chaque étape vérifie d'abord l'état (« déjà suspendu ? je passe »), donc je relance sans risque |
| journal et ticket en cas d'erreur | un échec silencieux : grace garde ses accès et personne ne le sait | chaque action est écrite (qui, quoi, quand, résultat), et une erreur ouvre un ticket au lieu d'arrêter le script en silence |
| compte de service aux droits limités | une erreur du script a tous les droits du tenant | le script tourne avec un compte qui peut suspendre et révoquer les sessions, rien de plus, et jamais avec mon compte d'administrateur |

Ce que le mode simulation affiche avant un départ :

``` { .text .ex-illus title="Illustration · sortie du mode simulation" }
$ offboard --employee E1042 --dry-run
[simulation] salarié E1042 : grace.durand@acme.example (fiche RH : départ le 02/12 à 18:00)
[simulation] suspendre le compte grace.durand@acme.example
[simulation] révoquer 3 sessions et 2 jetons OAuth
[simulation] verrouiller le portable C02Y (MDM)
[simulation] transférer les fichiers et la boîte à ada.martin@acme.example (manager)
[simulation] ouvrir 1 ticket : compte local dans l'outil de comptabilité
[simulation] 1 compte touché, plafond 10 : OK. Rien n'a été modifié.
```

**La phrase à éviter** : « Je teste mon script en production sur un compte, et s'il marche je le lance sur tout le monde. » Un seul compte ne révèle ni l'export vide, ni le filtre faux, ni la panne à mi-chemin : la première vraie exécution peut suspendre 800 personnes.

**Ma réponse en 30 secondes** :

> « Je pars des accidents possibles. Pour ne pas toucher la mauvaise personne, le script lit le SIRH et prend l'identifiant de salarié, jamais une adresse tapée à la main. Pour éviter qu'un export vide fasse croire que tout le monde est parti, il vérifie que l'export compte à peu près autant de salariés que la veille, et il s'arrête au-delà d'un plafond, par exemple dix comptes touchés d'un coup. Je le lance d'abord en mode simulation : il affiche la liste des actions, un collègue la relit, puis seulement je l'exécute. Il suspend avant de supprimer, ne touche jamais les comptes de service ni les comptes de secours, et chaque étape vérifie l'état avant d'agir, donc je peux le relancer après une panne. Enfin, il tourne avec un compte aux droits limités, il journalise chaque action, et une erreur ouvre un ticket au lieu de passer inaperçue. »

**À relire** : [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration), [Idempotence](../../knowledge/architecture.md#idempotence), [Webhook](../../knowledge/api-rest-async.md#webhook), [Exercice 1 : arrivées et départs](exercices.md#exercice-1-automatiser-arrivees-et-departs-depuis-le-sirh)

### « Comment déploies-tu une nouvelle configuration sur tout le parc sans tout casser ? »

**En clair.** Un nouveau profil pare-feu part sur 300 portables en dix minutes. S'il bloque l'outil de visio, toute l'entreprise est coupée de ses clients. Je le déploie donc par étapes, comme une mise en production.

- Un profil faux part sur tout le parc en quelques minutes : je le traite comme une mise en production.
- Je l'applique par <span class="term" data-term="rollout-ring">anneaux</span> : l'équipe IT, puis des volontaires d'un service sur chaque métier, puis la moitié du parc, puis le reste.
- Les critères d'arrêt sont écrits avant : nombre de tickets liés, outil métier cassé.
- Le retour arrière est préparé (retirer le profil du groupe) et testé sur l'anneau 0.
- Exemple : un profil pare-feu qui aurait coupé l'outil de visio des commerciaux, arrêté à l'anneau 1.

**Exemple concret.** Le profil pare-feu, anneau par anneau, avec un critère d'arrêt écrit avant : plus de 5 tickets liés [chiffres d'exemple] :

| Anneau | Qui | Ce qui s'est passé |
|---|---|---|
| 0 | équipe IT, 12 postes, 2 jours | rien de cassé ; retour arrière testé : profil retiré du groupe en 10 minutes |
| 1 | volontaires de chaque métier, 30 postes dont 10 commerciaux | 6 tickets « visio coupée » chez les commerciaux : critère atteint, profil retiré le jour même |
| 1 bis | les mêmes, profil corrigé (port de l'outil de visio ouvert) | aucun ticket en 3 jours |
| 2 et 3 | la moitié du parc, puis le reste | déploiement terminé en 2 semaines |

Sans anneaux, les 300 portables auraient perdu la visio le même matin.

**La phrase à éviter** : « Je le pousse à tout le parc, c'est plus rapide. » Une erreur touche tout le monde à la fois, souvent avant le premier ticket.

**Ma réponse en 30 secondes** :

> « Je traite un profil comme une mise en production, parce qu'un profil faux atteint tout le parc en quelques minutes. Je l'applique par anneaux : l'équipe IT, puis des volontaires de chaque métier, puis la moitié du parc, puis le reste. J'écris avant de commencer les critères d'arrêt, par exemple un outil métier cassé ou plus de cinq tickets liés. Le retour arrière, retirer le profil du groupe, est préparé et testé sur le premier anneau. Exemple : un profil pare-feu qui coupait la visio des commerciaux a été arrêté au deuxième anneau, sur une dizaine de personnes. »

**À relire** : [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif), [Exercice 5 : version majeure de macOS](exercices.md#exercice-5-planifier-une-montee-de-version-majeure-de-macos)

### « Comment testes-tu un changement de configuration avant la production ? »

**En clair.** Il n'y a pas de recette unique : un groupe Terraform, un script, une règle d'accès et un profil de poste se testent chacun à leur façon. La réponse montre que je connais un test pour chaque type de changement.

- Je relis le plan en merge request : « 1 groupe ajouté, 0 détruit » ; un plan qui détruit doit être expliqué.
- J'applique d'abord dans une organisation de test du fournisseur d'identité, peuplée de comptes fictifs.
- Pour un script, des tests unitaires avec un faux client d'API, et le mode simulation sur des données réelles.
- Pour une règle d'accès conditionnel, le mode rapport seulement pendant une semaine, puis la liste de qui aurait été bloqué.
- Pour un profil de poste, l'anneau 0 sur des machines de l'équipe.

**Exemple concret.** Un test par type de changement, et ce que chacun a attrapé avant la production [chiffres d'exemple] :

| Changement | Test | Ce que le test a attrapé |
|---|---|---|
| ressource d'un groupe renommée dans le code Terraform | plan relu en merge request | `1 to add, 1 to destroy` : le groupe et ses accès auraient été supprimés puis recréés ; j'ajoute un bloc `moved` |
| nouvelle règle de groupe dans le fournisseur d'identité | organisation de test peuplée de comptes fictifs | la règle ajoutait aussi les stagiaires au groupe finance |
| script de départ | tests unitaires avec un faux client d'API | une fiche RH sans manager faisait planter le transfert des fichiers |
| règle d'accès conditionnel | une semaine en mode rapport seulement | 23 connexions auraient été bloquées, dont le compte de service de la paie |
| profil de proxy | anneau 0 sur les postes de l'équipe IT | il cassait la mise à jour automatique de l'outil de visio |

**La phrase à éviter** : « Je teste sur mon propre compte. » Mon compte d'administrateur ne ressemble à aucun compte de salarié, donc le test ne prouve presque rien.

**Ma réponse en 30 secondes** :

> « Ça dépend de ce que je change. Pour Terraform, je relis le plan en merge request : un plan qui détruit quelque chose doit être expliqué. Pour le fournisseur d'identité, j'applique d'abord dans une organisation de test peuplée de comptes fictifs. Pour un script, des tests unitaires avec un faux client d'API, puis le mode simulation sur les vraies données. Pour une règle d'accès conditionnel, une semaine en mode rapport seulement, puis je regarde qui aurait été bloqué. Pour un profil de poste, le premier anneau sur les machines de l'équipe IT. »

**À relire** : [La configuration dans Git](../../knowledge/workplace.md#la-configuration-dans-git), [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel)

### « Script, Terraform ou outil no-code : comment choisis-tu ? »

**En clair.** Les trois outils ne sont pas concurrents : dans une même entreprise, je les utilise tous les trois, chacun pour un type de travail. Terraform décrit **ce qui doit exister** (les groupes, les règles d'accès). Un script fait **une suite d'actions** risquées dans un ordre précis (un départ). Un outil no-code enchaîne **quelques étapes simples autour d'une validation humaine** (une demande de licence), et le helpdesk peut le modifier sans développeur.

Pour choisir, je me pose trois questions, dans cet ordre :

1. **Est-ce un état qui doit rester vrai dans le temps ?** Par exemple « le groupe `team-data` existe et donne accès à l'entrepôt de données ». Alors Terraform : il compare chaque nuit ce qui existe à ce qui est écrit, et signale la différence.
2. **Est-ce une suite d'actions, déclenchée par un événement, où une erreur coûte cher ?** Par exemple le départ de grace : suspendre, couper les sessions, verrouiller le portable, transférer les fichiers. Alors un script versionné, testé, avec mode simulation.
3. **Est-ce une petite chaîne de quelques API autour d'une validation humaine ?** Par exemple ada demande une licence Figma, grace valide dans le chat, ada est ajoutée au groupe. Alors un outil de <span class="term" data-term="workflow-automation">workflow</span> no-code comme n8n ou Okta Workflows.

**Exemple concret.** Les trois outils chez acme.example :

| Outil | Fait pour | Exemple chez acme.example | Pourquoi pas les deux autres |
|---|---|---|---|
| Terraform | décrire ce qui doit exister, relu en merge request | les 40 groupes, la règle « équipe égale data », la règle d'accès conditionnel de la paie | un script ne voit pas qu'un administrateur a modifié un groupe à la main ; un workflow no-code n'a pas de plan relu avant d'appliquer |
| script | une suite d'actions ponctuelles, dans un ordre, testée et rejouable | le départ de grace en 7 étapes, l'import de 50 arrivants un lundi | Terraform ne sait pas « faire » une action ponctuelle (verrouiller un portable, transférer des fichiers) ; un workflow no-code se teste mal et n'a pas de mode simulation |
| workflow no-code | quelques API en réponse à une demande, avec une validation humaine | ada demande Figma dans le portail, grace valide dans le chat, ada entre dans `figma-users`, le ticket se ferme | Terraform ne réagit pas à une demande ; un script oblige à appeler un développeur pour changer un libellé du formulaire |

**Comment ils travaillent ensemble.** Sur l'exemple de Figma, les trois outils se partagent le travail. Terraform crée le groupe `figma-users` et le branche à l'application Figma en SSO. Le workflow no-code ajoute ou retire les membres, à la demande. Le script de départ retire grace de tous ses groupes le jour où elle part. La règle qui évite les conflits : **chaque objet a un seul outil qui le modifie.** Si Terraform listait aussi les membres de `figma-users`, il retirerait ada chaque nuit, parce qu'elle n'est pas écrite dans son code. Donc Terraform gère le groupe, pas ses membres.

- Dans tous les cas : un compte de service aux droits limités par outil, un journal de chaque exécution, et un propriétaire nommé.
- Le workflow no-code est exporté en JSON dans Git quand l'outil le permet, pour garder un historique.

**La phrase à éviter** : « Je choisis un seul outil pour tout, c'est plus simple. » Tout en script, et personne ne voit qu'un groupe a été modifié à la main ; tout en no-code, et un départ en 7 étapes devient impossible à tester ; tout en Terraform, et je ne sais pas verrouiller un portable.

**Ma réponse en 30 secondes** :

> « Les trois sont complémentaires, et j'utilise les trois. Terraform pour ce qui doit exister et rester juste, comme les groupes et les règles d'accès : chaque nuit, il compare la réalité à ce qui est écrit. Un script testé, avec mode simulation, pour une suite d'actions risquées dans un ordre précis, comme le départ de grace. Un outil no-code comme n8n pour les petites demandes avec validation humaine, comme une licence Figma validée dans le chat, parce que le helpdesk peut le modifier lui-même. Ils travaillent ensemble : Terraform crée le groupe Figma, le workflow y ajoute les gens à la demande, le script les en retire au départ. Ma règle : chaque objet n'a qu'un seul outil qui le modifie, sinon ils se battent, par exemple Terraform qui retire chaque nuit ce que le workflow a ajouté. »

**À relire** : [Workflows no-code et low-code](../../knowledge/workplace.md#workflows-no-code-et-low-code), [La configuration dans Git](../../knowledge/workplace.md#la-configuration-dans-git), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration)

### « Écris-tu du PowerShell ? Comment rends-tu un script d'administration sûr ? »

**En clair.** Sur un parc Microsoft, PowerShell est l'outil du quotidien. Le recruteur veut surtout savoir si mes scripts peuvent tourner sans casser : simulation, droits limités, journal.

- Sur Windows et Microsoft 365, <span class="term" data-term="powershell">PowerShell</span> avec le module Microsoft Graph ; sur Google Workspace, l'Admin SDK en Python ou l'outil GAM.
- `-WhatIf` (ou un mode simulation) avant toute exécution réelle, relu par un collègue.
- La portée de droits la plus étroite qui suffit, une identité de service en production, et chaque action journalisée.
- Chaque étape rejouable sans effet de bord, et un échec qui ouvre un ticket plutôt que de laisser un état partiel.

**Exemple concret.** Un script qui retire les licences inutilisées, lancé d'abord en simulation [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · script de licences lancé avec -WhatIf" }
PS> .\Remove-UnusedLicense.ps1 -InactiveDays 90 -WhatIf
WhatIf : retirer la licence de grace@acme.example (dernière connexion il y a 124 jours)
WhatIf : retirer la licence de ada@acme.example (dernière connexion il y a 97 jours)
Total prévu : 17 licences sur 17 comptes, plafond 20 : OK. Rien n'a été modifié.
Identité utilisée : application « licences-auto », droits limités aux utilisateurs et licences
```

En vrai, une coupure réseau l'arrête au 9e compte : relancé, il passe les 8 déjà faits (« licence déjà retirée, je passe ») et ouvre un ticket pour le 9e au lieu de s'arrêter en silence.

**La phrase à éviter** : « Oui, je lance mes scripts avec mon compte admin global. » Une erreur de script a alors tous les droits du tenant.

**Ma réponse en 30 secondes** :

> « Oui : sur Windows et Microsoft 365, j'utilise PowerShell avec le module Microsoft Graph ; sur Google Workspace, l'Admin SDK en Python ou l'outil GAM. Avant toute exécution réelle, je lance le script avec `-WhatIf`, ou un mode simulation, et un collègue le relit. Je lui donne la portée de droits la plus étroite qui suffit, avec une identité de service en production, pas mon compte. Chaque étape peut être rejouée sans effet de bord, et un échec ouvre un ticket plutôt que de laisser un état à moitié fait. »

**À relire** : [PowerShell, Microsoft Graph et GAM](../../knowledge/workplace.md#powershell-microsoft-graph-et-gam), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration)

## SaaS et outils collaboratifs

### « Les équipes achètent des SaaS sans passer par l'IT, que fais-tu ? »

**En clair.** L'équipe marketing paie un outil de sondage par carte bancaire. Si je l'interdis, elle ouvre des comptes personnels et je perds toute visibilité. Je préfère savoir qu'il existe et le brancher proprement.

- Je ne commence pas par interdire : le <span class="term" data-term="shadow-it">shadow IT</span> interdit se déplace vers des comptes personnels, encore moins visibles.
- Je découvre les outils par les dépenses (cartes, notes de frais), les connexions « Se connecter avec Google ou Microsoft » et les <span class="term" data-term="oauth-consent">consentements OAuth</span> accordés par les salariés.
- Pour chaque outil : un propriétaire, une décision (brancher au SSO et à SCIM, remplacer par l'outil déjà payé, fermer), une revue avant renouvellement.
- J'offre une voie d'achat rapide pour les petits outils sans données sensibles.

**Exemple concret.** Ce que je trouve en un mois chez acme.example, et ce que je décide [chiffres d'exemple] :

| Outil trouvé | Comment je l'ai trouvé | Ma décision |
|---|---|---|
| outil de sondage du marketing, 12 comptes, payé par carte | note de frais | remplacé par l'outil de formulaires déjà payé, réponses exportées avant fermeture |
| outil de diagrammes, 45 utilisateurs | consentements OAuth « Se connecter avec Google » | gardé, branché au SSO et à SCIM, propriétaire nommé : grace |
| extension PDF qui lit tout Drive, 3 utilisateurs | consentements OAuth | fermée, consentements retirés, ada reçoit une alternative validée |

La voie rapide : un outil à moins de 500 € par an et sans données sensibles [seuil d'exemple] est validé en 48 heures. Passer par l'IT devient plus court que payer avec sa carte.

**La phrase à éviter** : « J'interdis tout achat hors IT. » Le shadow IT se déplace vers des comptes personnels, encore moins visibles.

**Ma réponse en 30 secondes** :

> « Je ne commence pas par interdire, parce que le shadow IT interdit se cache encore mieux. Je découvre les outils par les dépenses, cartes et notes de frais, par les connexions « Se connecter avec Google ou Microsoft », et par les consentements OAuth accordés par les salariés. Pour chaque outil, je nomme un propriétaire et je décide : le brancher au SSO et à SCIM, le remplacer par un outil déjà payé, ou le fermer. Et j'offre une voie d'achat rapide pour les petits outils sans données sensibles, pour que passer par l'IT soit plus simple que contourner. »

**À relire** : [Prolifération SaaS et shadow IT](../../knowledge/workplace.md#proliferation-saas-et-shadow-it), [Construire, acheter ou s'associer](../../knowledge/culture-entreprise.md#construire-acheter-ou-sassocier)

### « Comment réduis-tu le coût des licences ? »

**En clair.** L'entreprise paie 200 licences d'un outil de dessin, mais seulement 120 personnes s'y sont connectées ce mois-ci [chiffres d'exemple]. Les 80 autres sont souvent d'anciens salariés ou des comptes oubliés.

- Je compare licences payées et comptes actifs dans les 30 derniers jours, outil par outil.
- SCIM désactive le compte au départ ; selon l'application et son contrat, la licence est libérée tout de suite ou reste comptée tant que le compte existe. Sans SCIM, je paie des mois de comptes fantômes ; avec, je vérifie quand même chaque mois licences payées contre comptes actifs.
- Je repère les outils en double (trois outils de sondage) et je regroupe au renouvellement.
- Une licence d'archivage plutôt qu'une licence complète pour un compte suspendu qu'on garde.
- Exemple : 40 licences d'un outil de dessin sans connexion depuis trois mois [chiffre d'exemple], libérées après un message aux personnes concernées.

**Exemple concret.** La revue trimestrielle d'un outil de dessin, ligne par ligne [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · revue des licences d'un outil de dessin" }
licences payées                       200
actives sur les 30 derniers jours     120   gardées
inactives depuis 1 à 3 mois            15   gardées, revues au trimestre suivant
inactives depuis plus de 3 mois        40   message aux personnes, sans réponse sous 15 jours : retirées
comptes d'anciens salariés (sans SCIM) 25   retirées, dont 3 sous conservation légale : licence d'archivage
au renouvellement : 135 licences complètes et 3 d'archivage, au lieu de 200
```

La ligne des anciens salariés est la plus parlante : elle disparaît pour de bon le jour où l'outil est branché à SCIM.

**La phrase à éviter** : « Je négocie une remise avec l'éditeur. » Je paie moins cher des licences dont personne ne se sert.

**Ma réponse en 30 secondes** :

> « Je compare, outil par outil, les licences payées et les comptes actifs sur les 30 derniers jours. SCIM désactive le compte au départ, mais selon l'application la licence n'est pas toujours libérée d'office, donc je garde ce contrôle mensuel. Je repère aussi les outils en double, comme trois outils de sondage, et je regroupe au renouvellement. Pour un compte suspendu qu'on doit garder, une licence d'archivage coûte moins cher qu'une licence complète. Exemple : 40 licences sans connexion depuis trois mois, libérées après un message aux personnes concernées. »

**À relire** : [Prolifération SaaS et shadow IT](../../knowledge/workplace.md#proliferation-saas-et-shadow-it), [Coût total de possession](../../knowledge/culture-entreprise.md#cout-total-de-possession)

### « Que deviennent les fichiers et la boîte mail d'une personne qui part ? »

**En clair.** grace part. Son manager a besoin des contrats qu'elle suivait, mais sa boîte contient aussi des échanges privés et RH. Je ferme l'accès tout de suite, je transfère ce que la politique prévoit, et je ne supprime qu'après avoir vérifié les obligations légales.

- Suspendre tout de suite, sans supprimer : les données restent, la porte d'entrée est fermée.
- Transférer la propriété des fichiers au manager dans la semaine, rediriger ou partager la boîte quelques semaines, selon la politique écrite.
- Vérifier la <span class="term" data-term="legal-hold">conservation légale</span> avant toute suppression.
- Archiver ou supprimer après la durée fixée, par exemple 30 à 90 jours.
- Limiter le transfert à ce que la politique prévoit : une boîte peut contenir des échanges privés ou RH.

**Exemple concret.** Le départ de grace, manager : ada, vu sur trois mois :

1. Jour 0, 18 h : compte suspendu, sessions coupées ; une réponse automatique indique d'écrire à ada.
2. Jour 3 : la propriété de ses fichiers (1 200 fichiers [chiffre d'exemple]) passe à ada, rangée dans un dossier « Archive grace ». Les contrats suivis par grace restent partagés avec l'équipe sans interruption.
3. Jour 3 : la boîte est redirigée 30 jours vers ada, comme le prévoit la politique ; le dossier des échanges RH n'est pas transmis (la façon de l'exclure dépend de l'outil, à vérifier).
4. Jour 7 : le juridique signale que grace est citée dans un litige avec un fournisseur : une conservation légale est posée, la suppression est bloquée.
5. Jour 90 : sans ce litige, le compte aurait été supprimé ; ici, il reste suspendu avec une licence d'archivage jusqu'à la levée de la conservation.

**La phrase à éviter** : « Je supprime le compte le jour du départ. » Les fichiers partagés disparaissent pour toute l'équipe, et une éventuelle obligation de conservation est violée.

**Ma réponse en 30 secondes** :

> « Je suspends tout de suite, sans supprimer : les données restent, mais la porte d'entrée est fermée. Dans la semaine, je transfère la propriété de ses fichiers au manager, et je redirige ou partage la boîte quelques semaines, selon la politique écrite. Avant toute suppression, je vérifie qu'aucune conservation légale ne s'applique, par exemple un contentieux en cours. J'archive ou je supprime ensuite après la durée fixée, par exemple 30 à 90 jours. Et je limite le transfert à ce que la politique prévoit, parce qu'une boîte peut contenir des échanges privés ou RH. »

**À relire** : [Départ : conserver et transférer les données](../../knowledge/workplace.md#depart-conserver-et-transferer-les-donnees), [Exercice 8 : départ côté SaaS](exercices.md#exercice-8-concevoir-le-depart-cote-saas-avec-transfert-des-donnees)

### « Comment administres-tu Slack ? »

**En clair.** Slack suit la même règle que les autres outils : il obéit au fournisseur d'identité. Les points propres à Slack sont la conservation des messages, les canaux partagés avec d'autres entreprises et les applications installées.

- SSO obligatoire et provisioning SCIM, pour que Slack suive le fournisseur d'identité à l'arrivée comme au départ.
- Une durée de conservation des messages validée par le juridique.
- Les canaux partagés avec d'autres entreprises (<span class="term" data-term="slack-connect">Slack Connect</span>) validés par un administrateur et revus chaque trimestre ; des comptes invités pour les prestataires.
- L'installation d'applications soumise à validation, parce qu'une application peut lire tous les canaux où elle est ajoutée.

**Exemple concret.** Quatre situations chez acme.example, sans et avec le réglage :

| Situation | Sans le réglage | Avec le réglage |
|---|---|---|
| grace part un vendredi | son compte Slack reste actif, elle lit encore #ventes depuis son téléphone | SCIM désactive Slack dès sa suspension dans le fournisseur d'identité |
| un commercial ajoute un bot de résumé à #clients | le bot lit tous les messages et fichiers du canal, personne ne le sait | la demande arrive à l'IT, je regarde les droits demandés avant de valider |
| un canal Slack Connect avec un prestataire, mission finie depuis six mois | le prestataire voit encore les nouveaux messages | la revue trimestrielle le repère, je ferme le canal |
| le juridique cherche un message d'il y a trois ans | il a été supprimé, ou il est gardé sans règle claire | la durée de conservation validée dit s'il existe encore |

**La phrase à éviter** : « Tout le monde peut installer les applications qu'il veut. » Une application ajoutée à un canal lit tous ses messages, y compris les fichiers partagés.

**Ma réponse en 30 secondes** :

> « Je rends le SSO obligatoire et j'active SCIM, pour que Slack suive le fournisseur d'identité à l'arrivée comme au départ. Je fixe une durée de conservation des messages validée par le juridique. Les canaux partagés avec d'autres entreprises, Slack Connect, sont validés par un administrateur et revus chaque trimestre, et les prestataires ont des comptes invités. Enfin, l'installation d'applications passe par une validation, parce qu'une application peut lire tous les canaux où elle est ajoutée. »

**À relire** : [Administrer Slack](../../knowledge/workplace.md#administrer-slack)

### « Quels réglages vérifies-tu en premier dans Google Workspace ou Microsoft 365 ? »

**En clair.** Quatre réglages laissés par défaut causent la plupart des fuites : le partage de documents vers l'extérieur, les applications tierces connectées, le transfert automatique des mails, et l'absence de règles de conservation.

- Le partage externe des documents : interdit par défaut, ouvert à certains groupes avec avertissement.
- Les applications tierces connectées par OAuth : une liste autorisée, les autres bloquées.
- Le transfert automatique des mails vers l'extérieur : interdit, avec alerte, parce que c'est une technique classique après une compromission.
- Les durées de conservation, et une <span class="term" data-term="dlp">DLP</span> en mode audit d'abord pour mesurer les faux positifs.
- Je ferme ce qui est dangereux et j'offre une voie validée pour le besoin réel, comme un espace partagé avec un partenaire.

**Exemple concret.** Ce que je constate le premier jour sur le tenant d'acme.example, et ce que je règle [chiffres d'exemple] :

| Réglage | Constaté par défaut | Ce que je règle | La voie offerte pour le vrai besoin |
|---|---|---|---|
| partage externe | 2 300 fichiers ouverts à « toute personne disposant du lien » | interdit par défaut, autorisé au groupe `partenaires` avec avertissement | un drive partagé avec le partenaire, créé sur demande |
| applications OAuth | 140 applications connectées, aucune classée | liste autorisée des 20 plus utilisées, le reste bloqué | un formulaire de demande d'application |
| transfert automatique | 14 règles qui transfèrent vers des adresses externes | interdit, avec alerte | aucune : le transfert externe n'a pas d'usage légitime ici |
| DLP | aucune règle | règle « numéros de carte bancaire » en mode audit un mois | je lis les faux positifs avant de bloquer |

**La phrase à éviter** : « Je bloque le partage externe pour tout le monde. » Les équipes qui travaillent avec des partenaires passent par des comptes personnels.

**Ma réponse en 30 secondes** :

> « Je regarde d'abord le partage externe des documents : interdit par défaut, ouvert à certains groupes, avec un avertissement. Puis les applications tierces connectées par OAuth : une liste autorisée, les autres bloquées. Puis le transfert automatique des mails vers l'extérieur : interdit avec alerte, parce que c'est le premier geste d'un attaquant après une compromission. Enfin les durées de conservation, et une DLP en mode audit d'abord pour mesurer les faux positifs. À chaque fois, je ferme ce qui est dangereux et j'offre une voie validée pour le besoin réel, comme un espace partagé avec un partenaire. »

**À relire** : [Administrer Google Workspace ou Microsoft 365](../../knowledge/workplace.md#administrer-google-workspace-ou-microsoft-365), [Prévention des fuites de données (DLP)](../../knowledge/workplace.md#prevention-des-fuites-de-donnees-dlp), [Durcir un tenant : la liste de contrôle](../../knowledge/workplace.md#durcir-un-tenant-la-liste-de-controle)

## Google Workspace

### « Comment organises-tu les unités organisationnelles et les groupes d'un tenant ? »

**En clair.** Dans Google Workspace, une unité organisationnelle sert à appliquer des réglages, un groupe sert à partager. Le piège est de recopier l'organigramme dans les unités : à chaque réorganisation, des réglages changent sans que personne ne l'ait voulu.

- Une personne appartient à une seule <span class="term" data-term="organizational-unit">unité organisationnelle</span> ; les réglages descendent dans l'arbre, et une UO fille peut les remplacer.
- Je crée une UO par **besoin de réglages** (prestataires, finance, comptes de service, anciens salariés), pas par équipe : sinon chaque réorganisation change des réglages sans que personne ne l'ait voulu.
- Les équipes deviennent des groupes, alimentés depuis le fournisseur d'identité ou le SIRH, pour le partage, les listes et certains réglages transverses.
- Peu de super-administrateurs (au moins deux), avec clé de sécurité ; des rôles délégués pour le support.

**Exemple concret.** L'arbre d'acme.example, puis ce qui se passe quand ada change d'équipe :

``` { .text .ex-illus title="Illustration · unités et groupes d'acme.example" }
acme.example                  (réglages communs : validation en deux étapes, partage interne)
|-- salaries                  (tout le monde, quelle que soit l'équipe)
|   |-- finance               (partage externe fermé, DLP plus stricte)
|-- prestataires              (pas de Drive personnel, accès limité dans le temps)
|-- comptes-de-service        (pas de connexion interactive)
|-- anciens-salaries          (comptes suspendus, licence d'archivage)
groupes : team-ventes, team-data, team-core (alimentés par le SIRH)
```

ada passe des ventes à la data : le SIRH la retire de `team-ventes` et l'ajoute à `team-data`. Elle reste dans `salaries`, donc aucun réglage de sécurité ne change. Avec une unité par équipe, ce déménagement lui aurait appliqué d'autres règles de partage sans que personne ne le décide.

**La phrase à éviter** : « Une unité par équipe, comme l'organigramme. » Une réorganisation déplace des gens d'unité et leur change des réglages de sécurité par accident.

**Ma réponse en 30 secondes** :

> « Une personne appartient à une seule unité organisationnelle, et les réglages descendent dans l'arbre. Je crée donc une unité par besoin de réglages, prestataires, finance, comptes de service, anciens salariés, et pas par équipe. Sinon, chaque réorganisation change des réglages sans que personne ne l'ait décidé. Les équipes deviennent des groupes, alimentés depuis le fournisseur d'identité ou le SIRH, pour le partage et les listes. Et je garde peu de super-administrateurs, au moins deux, avec clé de sécurité, plus des rôles délégués pour le support. »

**À relire** : [Console d'administration, unités organisationnelles et groupes](../../knowledge/workplace.md#console-dadministration-unites-organisationnelles-et-groupes)

### « Tu reprends un tenant Google Workspace, que durcis-tu en premier ? »

**En clair.** J'hérite d'un tenant que personne n'a durci. Avant de changer quoi que ce soit, je mesure son état par un script, pour savoir par où commencer et pouvoir montrer le progrès ensuite.

- Je mesure d'abord par un script sur l'API Directory, pas en cliquant : super-administrateurs, comptes sans validation en deux étapes, applications tierces, liens publics.
- Puis l'ordre « risque réduit sur gêne causée » : super-administrateurs, validation en deux étapes, SPF, DKIM et DMARC, transfert automatique interdit, applications tierces classées, partage externe, Vault, alertes.
- Chaque changement passe d'abord sur une UO pilote, avec un article et une procédure pour le helpdesk.
- Je m'appuie sur la liste de contrôle de Google et le référentiel CIS, et je refais l'audit chaque trimestre.

**Exemple concret.** La sortie de mon script d'audit, le premier jour puis trois mois plus tard [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · audit du tenant, avant et après" }
                                    jour 1          jour 90
super-administrateurs               9               3
comptes sans validation en 2 étapes 180 sur 600     0 (hors comptes de service listés)
applications tierces connectées     140, 0 classée  25 approuvées, le reste bloqué
fichiers publics par lien           2 300           180, tous avec un propriétaire qui les a confirmés
transfert automatique externe       autorisé        interdit, alerte active
DMARC                               absent          p=quarantine, p=reject prévu au trimestre suivant
```

C'est ce tableau que je montre au comité : il prouve le progrès sans phrase vague.

**La phrase à éviter** : « Je change les réglages un par un dans la console. » Je ne peux ni prouver le progrès, ni savoir quel changement a cassé quoi.

**Ma réponse en 30 secondes** :

> « Je mesure d'abord, par un script sur l'API Directory et pas en cliquant : nombre de super-administrateurs, comptes sans validation en deux étapes, applications tierces, liens publics. Puis je traite dans l'ordre « beaucoup de risque retiré pour peu de gêne » : super-administrateurs, validation en deux étapes, SPF, DKIM et DMARC, transfert automatique interdit, applications tierces, partage externe, puis conservation et alertes. Chaque changement passe d'abord sur une unité pilote, avec un article et une procédure pour le helpdesk. Je m'appuie sur la liste de contrôle de Google et le référentiel CIS, et je refais l'audit chaque trimestre. »

**À relire** : [Durcir un tenant : la liste de contrôle](../../knowledge/workplace.md#durcir-un-tenant-la-liste-de-controle), [Exercice 10 : durcir un tenant](exercices.md#exercice-10-durcir-un-tenant-google-workspace-herite)

### « Qu'est-ce que SPF, DKIM et DMARC ? Comment passes-tu DMARC en rejet ? »

**En clair.** Un fraudeur envoie un mail qui semble venir de compta@acme.example et demande un virement. SPF, DKIM et DMARC permettent aux messageries de vérifier que le mail vient vraiment de chez nous, et de rejeter les faux.

- <span class="term" data-term="spf">SPF</span> liste les serveurs qui ont le droit d'envoyer pour le domaine ; <span class="term" data-term="dkim">DKIM</span> signe chaque mail ; <span class="term" data-term="dmarc">DMARC</span> dit quoi faire d'un mail qui échoue et où envoyer les rapports.
- Je publie DMARC en `p=none` avec rapports, j'inventorie les outils qui envoient au nom du domaine (paie, marketing, support), je les ajoute à SPF ou je les fais signer en DKIM.
- Puis `p=quarantine` sur une part des mails, puis `p=reject`, avec un critère de passage écrit avant.
- Je cite les exigences de Gmail et Yahoo pour les gros expéditeurs depuis février 2024.

**Exemple concret.** Le passage en rejet du domaine acme.example, semaine par semaine [durées d'exemple] :

``` { .text .ex-illus title="Illustration · calendrier du passage de DMARC en rejet" }
semaine 1   _dmarc.acme.example  TXT  "v=DMARC1; p=none; rua=mailto:dmarc@acme.example"
semaine 2   les rapports montrent 3 sources : Google (aligné), outil marketing (échec), outil de paie (échec)
semaine 3   l'outil marketing signe en DKIM avec notre domaine, l'outil de paie est ajouté à SPF
semaine 5   critère atteint (99 % des mails légitimes alignés pendant deux semaines) : p=quarantine; pct=25
semaine 7   p=quarantine; pct=100
semaine 9   p=reject : le faux mail de compta@acme.example est refusé avant d'arriver chez le client
```

Sans les semaines 1 à 3, les bulletins de paie auraient été rejetés le jour du passage en rejet. Le paramètre `pct`, qui applique la règle à une part des mails, pourrait disparaître de la prochaine version de DMARC (à vérifier).

**La phrase à éviter** : « Je passe DMARC en rejet directement. » Les mails de la paie ou du marketing, envoyés par des outils oubliés, sont rejetés eux aussi.

**Ma réponse en 30 secondes** :

> « SPF liste les serveurs qui ont le droit d'envoyer pour mon domaine. DKIM signe chaque mail. DMARC dit aux messageries quoi faire d'un mail qui échoue, et où m'envoyer les rapports. Je commence par DMARC en `p=none` pour recevoir les rapports, j'inventorie les outils qui envoient en notre nom, paie, marketing, support, et je les ajoute à SPF ou je les fais signer en DKIM. Puis je passe en `p=quarantine` sur une part des mails, puis en `p=reject`, avec un critère de passage écrit avant. Depuis février 2024, Gmail et Yahoo l'exigent des gros expéditeurs. »

**À relire** : [Gmail : authentifier le domaine et bloquer l'hameçonnage](../../knowledge/workplace.md#gmail-authentifier-le-domaine-et-bloquer-lhameconnage)

### « Comment gères-tu la conservation des données et une demande de conservation légale ? »

**En clair.** L'entreprise est attaquée en justice. Le juridique demande de garder tous les mails de trois personnes, même si la règle normale les supprime au bout d'un an. La conservation légale passe avant toutes les autres règles.

- Des règles de conservation Vault par service, validées par écrit par le juridique, parce qu'une règle qui supprime est irréversible.
- Une <span class="term" data-term="legal-hold">conservation légale</span> sur les personnes visées par un contentieux : elle passe avant toute règle.
- Je ne supprime pas le compte d'un ancien salarié tant qu'une règle l'exige : je le garde suspendu, avec une licence d'archivage.
- Les enregistrements Meet et les fichiers des drives partagés entrent dans les mêmes règles.

**Exemple concret.** Le juridique pose une conservation légale sur grace et deux collègues ; la règle normale supprime les mails au bout d'un an :

| Situation | Règle normale | Avec la conservation légale |
|---|---|---|
| un mail de grace de l'an dernier | supprimé à un an | gardé tant que le juridique ne lève pas la conservation |
| un mail d'ada, qui n'est pas visée | supprimé à un an | supprimé à un an : la conservation ne touche que les personnes visées |
| grace quitte l'entreprise pendant le litige | compte supprimé à 90 jours | compte suspendu, licence d'archivage, rien n'est supprimé |
| l'enregistrement Meet d'une réunion de grace avec le fournisseur | supprimé avec ses fichiers Drive | gardé, il entre dans la même conservation (couverture exacte à vérifier dans Vault) |

**La phrase à éviter** : « Je règle une suppression automatique à un an pour faire de la place. » Une suppression est irréversible : si un contentieux arrive, les preuves ont disparu.

**Ma réponse en 30 secondes** :

> « Je crée des règles de conservation Vault par service, validées par écrit par le juridique, parce qu'une règle qui supprime ne se rattrape pas. Quand une personne est visée par un contentieux, je pose une conservation légale sur elle : elle passe avant toute autre règle. Je ne supprime pas le compte d'un ancien salarié tant qu'une règle l'exige ; je le garde suspendu, avec une licence d'archivage. Et les enregistrements Meet et les fichiers des drives partagés entrent dans les mêmes règles. »

**À relire** : [Vault : conservation et conservation légale](../../knowledge/workplace.md#vault-conservation-et-conservation-legale), [Départ : conserver et transférer les données](../../knowledge/workplace.md#depart-conserver-et-transferer-les-donnees)

### « Comment contrôles-tu les applications tierces et l'accès depuis des appareils non gérés ? »

**En clair.** ada clique sur « Autoriser » pour une extension de productivité, qui peut alors lire toute sa boîte mail. Personne à l'IT ne le sait. Je veux savoir quelles applications ont ces droits, et décider lesquelles restent.

- Dans les contrôles d'accès aux API, je classe les applications : approuvées, limitées, bloquées, et je décide du sort de celles que personne n'a classées.
- Je commence par la liste des applications connectées et leur nombre d'utilisateurs, je classe les plus utilisées, puis je bloque le reste avec une voie de demande.
- L'<span class="term" data-term="context-aware-access">accès contextuel</span> conditionne Drive ou Gmail à l'état de l'appareil, comme l'accès conditionnel du fournisseur d'identité.
- Les alertes du centre d'alertes vont dans l'outil de la sécurité, pas dans une console que personne n'ouvre.

**Exemple concret.** Qui fait quoi, pas à pas, chez acme.example [chiffres d'exemple] :

1. J'exporte la liste : 140 applications connectées ; 15 d'entre elles couvrent 90 % des utilisateurs.
2. Je classe ces 15 avec la sécurité : 12 approuvées, 2 limitées (lecture seule de l'agenda), 1 bloquée.
3. J'annonce une date, puis je bloque les 125 autres. ada voit son extension de productivité refusée, avec un lien vers le formulaire de demande.
4. ada fait la demande ; la sécurité voit que l'extension lit toute la boîte mail, propose une application déjà approuvée, ada l'adopte.
5. Le même mois, grace ouvre Drive depuis son ordinateur familial : l'accès contextuel refuse, parce que l'appareil n'est pas géré, et affiche la procédure pour passer par son portable de l'entreprise.

**La phrase à éviter** : « Je bloque toutes les applications tierces d'un coup. » Les outils dont les équipes se servent tous les jours cassent le lendemain.

**Ma réponse en 30 secondes** :

> « Je commence par la liste des applications connectées et leur nombre d'utilisateurs. Je classe les plus utilisées en approuvées, limitées ou bloquées, puis je bloque le reste, avec une voie pour demander une application. Pour les appareils non gérés, l'accès contextuel conditionne Drive ou Gmail à l'état de l'appareil, comme l'accès conditionnel du fournisseur d'identité. Et les alertes du centre d'alertes partent dans l'outil de la sécurité, pas dans une console que personne n'ouvre. »

**À relire** : [Applications tierces, accès contextuel et centre d'alertes](../../knowledge/workplace.md#applications-tierces-acces-contextuel-et-centre-dalertes), [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel)

### « Comment suis-tu les nouveautés de Google Workspace, et que fais-tu quand une fonction arrive ? »

**En clair.** Google ajoute une fonction le mardi, les salariés la voient le mercredi et posent des questions au support le jeudi. Je veux la voir avant eux, et décider si elle est sans danger.

- L'équipe IT et des volontaires en Rapid Release, le reste en Scheduled Release : l'IT voit les nouveautés avant que les questions arrivent.
- Je lis chaque semaine le blog Google Workspace Updates et je classe chaque nouveauté : sans effet, à annoncer, à désactiver, à étudier.
- Pour une nouveauté qui change les habitudes, un article et un court message aux salariés ; pour une fonction risquée (un nouveau type de partage), je la désactive le temps de l'étudier.

**Exemple concret.** Le tri d'une semaine du blog des nouveautés, sur des nouveautés fictives qui montrent la forme :

| Nouveauté (fictive) | Mon classement | Ce que je fais |
|---|---|---|
| nouvelle mise en page de l'agenda | à annoncer | un message court aux salariés la veille de l'arrivée en Scheduled Release |
| nouveau mode de partage d'un dossier avec des personnes hors du domaine | à désactiver | je le coupe pour tous, j'étudie avec la sécurité, je l'ouvre ensuite au groupe `partenaires` |
| raccourci clavier ajouté dans Docs | sans effet | rien |
| assistant qui résume les mails | à étudier | je vérifie avec le juridique ce qu'il lit et où vont les données, l'équipe IT le teste en Rapid Release |

Le jeudi, quand les questions arrivent au support, l'article existe déjà.

**La phrase à éviter** : « Je découvre les nouveautés quand les salariés m'en parlent. » Une fonction risquée, comme un nouveau type de partage, est active depuis des semaines.

**Ma réponse en 30 secondes** :

> « L'équipe IT et quelques volontaires reçoivent les nouveautés en avance, en Rapid Release, et le reste de l'entreprise en Scheduled Release. Je lis chaque semaine le blog Google Workspace Updates et je classe chaque nouveauté : sans effet, à annoncer, à désactiver, ou à étudier. Pour une nouveauté qui change les habitudes, j'écris un article et un court message aux salariés. Pour une fonction risquée, comme un nouveau type de partage, je la désactive le temps de l'étudier. »

**À relire** : [Suivre les nouveautés : canaux de publication](../../knowledge/workplace.md#suivre-les-nouveautes-canaux-de-publication)

## Support et ITSM

### « Incident, demande, problème, changement : quelle différence ? »

**En clair.** « Mon Wi-Fi ne marche plus » est un incident. « Il me faut un écran » est une demande. « Le Wi-Fi du 3e tombe tous les lundis » est un problème. « Nouveau profil Wi-Fi mardi » est un changement. Chacun se traite différemment.

- Un incident : ce qui marchait ne marche plus, je rétablis vite, même par contournement.
- Une <span class="term" data-term="service-request">demande de service</span> : un besoin prévu, qui mérite un circuit standard, idéalement en libre-service.
- Un problème : la cause inconnue de plusieurs incidents, que je cherche et supprime.
- Un changement : une modification planifiée, avec risque évalué et retour arrière.
- J'utilise ces quatre mots d'<span class="term" data-term="itil">ITIL</span> 4 (2019) sans la lourdeur : pas de comité d'approbation pour chaque profil.

**Exemple concret.** Le même Wi-Fi du 3e étage, à travers les quatre mots :

1. Lundi, ada : « plus de Wi-Fi ». C'est un **incident** : le helpdesk la fait passer sur le réseau invité, elle travaille dans les cinq minutes.
2. Quatre lundis de suite, six personnes du 3e ouvrent le même ticket. Le helpdesk ouvre un **problème** qui relie ces 24 incidents [chiffre d'exemple].
3. grace, en N3, trouve la cause : la borne du 3e redémarre chaque lundi à 9 h pour une mise à jour automatique.
4. La correction est un **changement** : déplacer la mise à jour au dimanche soir, avec un retour arrière écrit, appliqué mardi.
5. Pendant ce temps, team-core demande un écran pour une recrue : c'est une **demande**, servie par le formulaire du portail, sans aucun diagnostic.

**La phrase à éviter** : « Tout est un ticket. » Si je ne distingue pas incident et problème, je répare le même Wi-Fi tous les lundis sans jamais chercher pourquoi.

**Ma réponse en 30 secondes** :

> « Ce sont les quatre mots d'ITIL. Un incident, c'est ce qui marchait et ne marche plus : je rétablis vite, même par un contournement. Une demande est un besoin prévu, comme un écran ou un accès : elle mérite un circuit standard, idéalement en libre-service. Un problème est la cause inconnue de plusieurs incidents, comme un Wi-Fi qui tombe tous les lundis : je la cherche et je la supprime. Un changement est une modification planifiée, avec un risque évalué et un retour arrière. J'utilise ces mots sans la lourdeur : pas de comité pour chaque profil. »

**À relire** : [ITIL 4 : incident, demande, problème, changement](../../knowledge/workplace.md#itil-4-incident-demande-probleme-changement)

### « Le support reçoit 400 tickets par mois, comment les fais-tu baisser ? »

**En clair.** Les tickets les plus nombreux ne sont pas forcément ceux qui coûtent le plus. 100 réinitialisations de mot de passe de 2 minutes pèsent moins que 20 installations de poste de 2 heures.

- Je trie un mois de tickets par catégorie, avec le temps de traitement : la fréquence seule ne suffit pas.
- Je cherche les gestes répétitifs : souvent un tiers des tickets demande un accès, signe que les groupes calculés ne couvrent pas les besoins.
- Je traite d'abord les catégories où fréquence fois durée est le plus grand, par le <span class="term" data-term="pareto-principle">principe de Pareto</span>.
- Selon la cause : groupe calculé, formulaire avec validation automatique, article de la <span class="term" data-term="knowledge-base">base de connaissances</span>, ou problème à corriger.
- Je mesure la <span class="term" data-term="ticket-deflection">déviation des tickets</span> et je surveille la satisfaction pour vérifier que je n'ai pas seulement déplacé la charge.

**Exemple concret.** Un mois de tickets, trié par temps total plutôt que par nombre [chiffres d'exemple] :

| Catégorie | Nombre | Temps par ticket | Temps total | Ma réponse |
|---|---|---|---|---|
| demande d'accès | 130 | 20 min | 43 h | groupes calculés par équipe, formulaire avec validation du propriétaire |
| installation de poste | 20 | 2 h | 40 h | inscription automatique dans le MDM, zero-touch |
| autres | 120 | 15 min | 30 h | je relis à la main pour trouver la catégorie suivante |
| Wi-Fi | 30 | 30 min | 15 h | un problème à corriger, pas un article |
| mot de passe | 100 | 5 min | 8 h | réinitialisation en libre-service, mais en dernier |

Trois mois plus tard : 50 demandes d'accès au lieu de 130, et la satisfaction ne baisse pas.

**La phrase à éviter** : « J'automatise la catégorie la plus fréquente. » Je peux gagner peu de temps si ces tickets se traitent en deux minutes.

**Ma réponse en 30 secondes** :

> « Je trie un mois de tickets par catégorie, avec le temps passé sur chacune, parce que la fréquence seule trompe. Je traite d'abord les catégories où le nombre multiplié par la durée est le plus grand. Souvent, un tiers des tickets demande un accès : c'est le signe que les groupes calculés ne couvrent pas les besoins. Selon la cause, je réponds par un groupe calculé, un formulaire avec validation automatique, un article, ou un problème à corriger. Je mesure les tickets évités, et je surveille la satisfaction pour vérifier que je n'ai pas seulement déplacé la charge. »

**À relire** : [Files de tickets, portail en libre-service et base de connaissances](../../knowledge/workplace.md#files-de-tickets-portail-en-libre-service-et-base-de-connaissances), [Exercice 7 : export de tickets](exercices.md#exercice-7-choisir-quoi-automatiser-a-partir-dun-export-de-tickets)

### « Comment fais-tu vivre une base de connaissances et un portail en libre-service ? »

**En clair.** Une base de connaissances meurt quand ses articles sont faux ou introuvables : les gens ouvrent alors un ticket, ou écrivent directement à quelqu'un de l'IT. La faire vivre, c'est écrire à partir des vrais tickets et supprimer ce qui ne sert pas.

- J'écris les articles à partir des tickets les plus fréquents, en réponse courte, avec un propriétaire et une date de relecture.
- Le <span class="term" data-term="shift-left-support">shift left du support</span> résout la demande le plus tôt possible, mais il ne marche que si le libre-service est vraiment plus rapide que le ticket.
- Le <span class="term" data-term="chatops">ChatOps</span> amène les demandes courantes dans l'outil de discussion, avec la validation du propriétaire et un journal.
- Je garde une entrée « je ne sais pas » triée par un humain, sinon les gens contournent par message direct.
- Je mesure les recherches sans résultat et les articles jamais lus, et je supprime ce qui est faux.

**Exemple concret.** Ce que me disent les chiffres du portail un mois donné, et ce que j'en fais [chiffres d'exemple] :

| Signal | Ce que je fais |
|---|---|
| « imprimante » cherché 60 fois sans résultat | j'écris un article court, « Ajouter l'imprimante du 2e », à partir des tickets du mois |
| l'article « Configurer l'ancien VPN » jamais lu depuis six mois, et faux | je le supprime |
| l'article sur les passkeys lu 300 fois, mais 40 tickets sur le même sujet ensuite | je le relis avec une recrue : l'étape 3 montre un écran qui a changé, je la corrige |
| 25 messages directs à grace pour une licence Figma | je mets la demande dans l'outil de discussion, avec validation du propriétaire et journal |

**La phrase à éviter** : « J'écris un article pour chaque outil. » Les articles décrivent les outils, pas les questions que les gens se posent, et personne ne les lit.

**Ma réponse en 30 secondes** :

> « J'écris les articles à partir des tickets les plus fréquents, avec une réponse courte, un propriétaire et une date de relecture. Le libre-service ne marche que s'il est vraiment plus rapide que le ticket. J'amène aussi les demandes courantes dans l'outil de discussion, avec la validation du propriétaire et un journal. Je garde une entrée « je ne sais pas » triée par un humain, sinon les gens contournent par message direct. Et je mesure les recherches sans résultat et les articles jamais lus, pour écrire ce qui manque et supprimer ce qui est faux. »

**À relire** : [Shift left et ChatOps](../../knowledge/workplace.md#shift-left-et-chatops), [Files de tickets](../../knowledge/workplace.md#files-de-tickets-portail-en-libre-service-et-base-de-connaissances)

### « Qu'attends-tu d'un support de niveau 3 ? », « Comment écris-tu une procédure pour le helpdesk ? »

**En clair.** Le niveau 3 règle les cas difficiles, mais son vrai travail est de faire en sorte que le même cas ne remonte plus jusqu'à lui : chaque solution trouvée descend sous forme de procédure ou d'article.

- Le N3 règle ce qui touche à la configuration du système et aux causes racines ; il passe par le ticket, pas en direct avec les salariés.
- Chaque cas réglé en N3 **descend** : une procédure pour le N1, un article pour le N0, ou un problème à éliminer.
- Une procédure de helpdesk a un but en titre, le rôle requis, la vérification d'identité, des étapes numérotées, la vérification du résultat et le critère d'escalade.
- Chaque article a un propriétaire et une date de relecture ; une nouveauté qui change un écran déclenche la relecture.

**Exemple concret.** Un cas remonte six fois en N3 en un mois [chiffre d'exemple] : une salariée a perdu le téléphone qui portait sa passkey. grace le règle, puis écrit la procédure ; le mois suivant, aucun cas ne remonte.

``` { .text .ex-illus title="Illustration · procédure de helpdesk" }
But : rétablir l'accès d'une personne qui a perdu sa passkey
Rôle requis : helpdesk N1, rôle « gestion des méthodes MFA »
Vérification d'identité : selon la procédure écrite (canal enregistré par la RH, ou validation du manager par téléphone)
Étapes : 1. retirer l'ancienne passkey  2. donner un code d'accès temporaire de 1 h  3. faire inscrire une nouvelle passkey
Vérification : la personne se connecte à la messagerie avec la nouvelle passkey
Escalade en N3 : identité impossible à vérifier, ou connexions suspectes dans le journal
```

**La phrase à éviter** : « Le N3, ce sont les experts qu'on appelle quand c'est compliqué. » Les mêmes cas remontent chaque mois, et le N3 devient un goulot.

**Ma réponse en 30 secondes** :

> « Le niveau 3 règle ce qui touche à la configuration du système et aux causes profondes, et il passe par le ticket, pas en direct avec les salariés. Chaque cas réglé en N3 doit descendre : une procédure pour le niveau 1, un article pour le libre-service, ou un problème à éliminer. Une procédure de helpdesk a un but en titre, le rôle nécessaire, la vérification d'identité, des étapes numérotées, la vérification du résultat et le moment où escalader. Chaque article a un propriétaire et une date de relecture, et une nouveauté qui change un écran déclenche sa relecture. »

**À relire** : [Niveaux de support et escalade](../../knowledge/workplace.md#niveaux-de-support-et-escalade), [Documenter pour le helpdesk et pour les salariés](../../knowledge/workplace.md#documenter-pour-le-helpdesk-et-pour-les-salaries)

### « Quels SLA ou SLO fixerais-tu au support ? »

**En clair.** Un SLO est une cible que l'équipe se fixe, un SLA un engagement de niveau de service écrit dans un contrat ou une convention, avec des recours prévus s'il n'est pas tenu (pénalité, avoir, droit de résilier : cela dépend du contrat). En IT interne, il n'y a de SLA que si le support est confié à un prestataire.

- Je distingue le <span class="term" data-term="slo">SLO</span>, cible interne, du <span class="term" data-term="sla">SLA</span>, engagement de niveau de service écrit dans un contrat, avec des recours possibles s'il n'est pas tenu (une pénalité n'est pas systématique). En IT interne, il existe surtout quand le support est confié à un prestataire.
- Je choisis des indicateurs qui comptent pour les salariés : délai de première réponse, délai de résolution des demandes standard, part résolue en libre-service.
- Exemple : première réponse sous 4 h ouvrées pour 90 % des tickets [valeur d'exemple].
- Je lis toujours un délai avec la satisfaction : un ticket fermé vite mais rouvert n'est pas un succès.

**Exemple concret.** Le tableau de bord du support d'acme.example un mois donné, lu ligne par ligne [valeurs d'exemple] :

| Indicateur | Cible (SLO) | Mesuré ce mois | Ce que j'en lis |
|---|---|---|---|
| première réponse sous 4 h ouvrées | 90 % des tickets | 94 % | tenu |
| demande standard résolue sous 2 jours ouvrés | 85 % | 88 % | tenu, mais voir la ligne suivante |
| tickets rouverts | moins de 5 % | 12 % | des tickets fermés trop vite : la cible de délai seule aurait caché le problème |
| part résolue en libre-service | 30 % | 22 % | les articles sur les accès manquent |

Le jour où le support part chez un prestataire, la première ligne devient un SLA, avec les recours écrits au contrat (par exemple un avoir sur la facture du mois).

**La phrase à éviter** : « Un SLA de 4 heures sur tous les tickets. » Sans contrat ni recours prévu, ce n'est pas un SLA, et le délai seul pousse à fermer vite des tickets mal résolus.

**Ma réponse en 30 secondes** :

> « Je distingue le SLO, une cible interne, du SLA, un engagement écrit dans un contrat, avec des recours s'il n'est pas tenu, qui existe surtout quand le support est confié à un prestataire. Je choisis des indicateurs qui comptent pour les salariés : délai de première réponse, délai de résolution des demandes standard, part résolue en libre-service. Par exemple, une première réponse sous 4 heures ouvrées pour 90 % des tickets. Et je lis toujours un délai avec la satisfaction : un ticket fermé vite mais rouvert n'est pas un succès. »

**À relire** : [Mesurer le succès (workplace)](../../knowledge/workplace.md#mesurer-le-succes), [Support et ITSM](../../knowledge/workplace.md#support-et-itsm)

## Incidents

### « Le compte d'une salariée est compromis, que fais-tu dans la première heure ? »

**En clair.** Le compte de grace est utilisé depuis l'autre bout du monde, et une règle transfère ses factures vers l'extérieur. Changer son mot de passe ne suffit pas : l'attaquant est déjà connecté. Je ferme d'abord toutes les entrées, puis je garde les preuves, puis j'enquête.

- Les signaux : <span class="term" data-term="impossible-travel">voyage impossible</span>, <span class="term" data-term="mfa-fatigue">fatigue de MFA</span>, nouvelle règle de transfert des mails, consentement OAuth inconnu.
- Contenir : suspendre sans supprimer, révoquer sessions et jetons, retirer les MFA récentes, les consentements et les règles de transfert.
- Préserver : exporter les journaux avant qu'ils n'expirent ; mesurer l'étendue : ce qui a été lu, partagé ou envoyé.
- Rétablir avec une MFA résistante au phishing, inscrite après la procédure de vérification d'identité approuvée.
- La sécurité pilote l'enquête, j'exécute et je fournis les journaux ; je préviens la personne par téléphone, pas sur la boîte compromise.

**Exemple concret.** La première heure sur le compte de grace, minute par minute [horaires d'exemple] :

``` { .text .ex-illus title="Illustration · chronologie de la première heure" }
09:02  alerte : connexion de grace depuis un autre continent, 20 minutes après une connexion à Paris
09:05  compte suspendu, sessions et jetons révoqués
09:08  retirés : la règle qui transférait les factures vers une adresse externe,
       une application OAuth inconnue autorisée hier, une MFA inscrite cette nuit à 23:40
09:15  journaux exportés vers l'outil de la sécurité, avant leur expiration
09:30  la sécurité trouve 3 mails envoyés aux clients avec un faux RIB : elle prévient la finance
09:40  j'appelle grace sur son téléphone, pas sur sa boîte compromise
10:00  identité de grace vérifiée selon la procédure, passkey inscrite, compte rouvert
```

**La phrase à éviter** : « Je change son mot de passe. » L'attaquant reste connecté, l'application autorisée lit toujours la boîte, et la règle de transfert continue.

**Ma réponse en 30 secondes** :

> « Je reconnais les signaux : un voyage impossible, des dizaines de demandes MFA, une nouvelle règle de transfert des mails. Je contiens d'abord : je suspends le compte sans le supprimer, je coupe les sessions et les jetons, et je retire la MFA inscrite récemment, les consentements OAuth et la règle de transfert. Changer le mot de passe seul ne sert à rien. Ensuite je préserve les preuves en exportant les journaux avant qu'ils n'expirent, et je regarde avec la sécurité, qui pilote l'enquête, ce qui a été lu ou envoyé. Je préviens grace par téléphone, pas par mail, et je rétablis son compte avec une passkey, après la procédure de vérification d'identité. »

**À relire** : [Compte compromis : contenir, puis enquêter](../../knowledge/workplace.md#compte-compromis-contenir-puis-enqueter), [Le cycle de vie d'un incident](../../knowledge/incidents.md#le-cycle-de-vie-dun-incident), [Exercice 6 : compte compromis](exercices.md#exercice-6-repondre-a-un-compte-compromis)

### « Un profil MDM poussé hier a cassé le Wi-Fi de 200 portables, que fais-tu ? »

**En clair.** 200 portables n'ont plus de Wi-Fi. Le piège : pour recevoir la correction du MDM, il leur faut du réseau. Je rétablis d'abord, je cherche la cause ensuite, et je préviens les gens par un moyen qui ne dépend pas du Wi-Fi.

- J'ouvre un incident avec un <span class="term" data-term="incident-commander">responsable d'incident</span> et un canal unique, et je préviens les salariés par un moyen qui ne dépend pas du Wi-Fi (SMS, affichage, partage de connexion).
- Je rétablis d'abord : retirer le profil du groupe dans le MDM ; les portables sans réseau ne le reçoivent pas, donc je prévois un câble ou un partage de connexion pour qu'ils récupèrent la correction.
- Ensuite la cause : pourquoi le profil a-t-il atteint 200 postes sans passer par les anneaux ?
- Un <span class="term" data-term="postmortem">postmortem</span> sans recherche de coupable, avec des actions : anneaux obligatoires pour les profils réseau, critère d'arrêt automatique.

**Exemple concret.** Qui fait quoi, pas à pas, le matin de la panne [chiffres d'exemple] :

1. 9 h 00 : 30 tickets en dix minutes. ada prend le rôle de responsable d'incident, ouvre un canal unique, et fait envoyer un SMS : « Wi-Fi coupé sur les portables, branchez le câble du bureau ou partagez la connexion de votre téléphone ».
2. 9 h 15 : grace retire le profil du groupe dans le MDM.
3. 9 h 30 : les 140 portables au bureau se branchent au câble et reçoivent le retrait en quelques minutes ; les 60 personnes en télétravail passent par le partage de connexion de leur téléphone.
4. 11 h 00 : tout le monde a retrouvé le Wi-Fi. La cause est trouvée : le profil a été affecté au groupe « tous-les-portables » au lieu du groupe « anneau-0 », aux noms trop proches dans la console.
5. Postmortem : les profils réseau ne peuvent plus viser que l'anneau 0 au départ, et le passage à l'anneau suivant s'arrête seul au-delà de 5 tickets liés [seuil d'exemple].

**La phrase à éviter** : « Je pousse un profil corrigé et c'est réglé. » Les portables sans réseau ne reçoivent rien.

**Ma réponse en 30 secondes** :

> « J'ouvre un incident avec un responsable et un canal unique, et je préviens les salariés par un moyen qui ne passe pas par le Wi-Fi : SMS, affichage, partage de connexion. Je rétablis d'abord : je retire le profil du groupe dans le MDM. Mais les portables sans réseau ne reçoivent pas ce retrait, donc je prévois un câble ou un partage de connexion pour qu'ils le récupèrent. Ensuite je cherche pourquoi le profil a atteint 200 postes sans passer par les anneaux. Le postmortem ne cherche pas de coupable, il ajoute des garde-fous : anneaux obligatoires pour les profils réseau, critère d'arrêt automatique. »

**À relire** : [Le cycle de vie d'un incident](../../knowledge/incidents.md#le-cycle-de-vie-dun-incident), [Communiquer](../../knowledge/incidents.md#communiquer), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux)

### « Le fournisseur d'identité est en panne, que se passe-t-il, et qu'avais-tu préparé ? »

**En clair.** Quand le fournisseur d'identité tombe, plus personne ne peut se connecter à rien. Ceux qui sont déjà connectés continuent un moment, donc la panne se voit d'abord chez ada, qui arrive à 8 h et ouvre son portable.

- Plus aucune nouvelle connexion : c'est un point unique de défaillance, à traiter comme un composant critique avec ses propres alertes.
- Les sessions déjà ouvertes continuent souvent jusqu'à leur expiration : la panne se voit d'abord chez les arrivants du matin.
- J'avais préparé un canal de communication hors de la suite (page de statut, SMS), les comptes de secours et un <span class="term" data-term="runbook">runbook</span>.
- Je lis l'engagement de disponibilité du fournisseur dans le contrat, et je mesure de mon côté la part des connexions réussies.

**Exemple concret.** Le matin de la panne, ce que vit chaque personne, et ce qui avait été préparé [horaires d'exemple] :

| Heure | Ce qui se passe | Ce que j'avais préparé |
|---|---|---|
| 7 h 50 | le fournisseur d'identité ne répond plus | une sonde qui tente une connexion toutes les 5 minutes et m'alerte au premier échec |
| 8 h 00 | grace, connectée depuis hier, continue à travailler : sa session n'a pas expiré | rien à faire, mais je sais que ça ne durera que jusqu'à l'expiration des sessions |
| 8 h 05 | ada arrive, ne peut ouvrir ni la messagerie ni le chat | une page de statut hors de la suite, annoncée par SMS |
| 8 h 20 | un départ urgent doit être coupé pendant la panne | un compte de secours de la suite, non fédéré, qui permet de suspendre le compte quand même |
| 10 h 30 | le service revient | le runbook dit quoi vérifier : connexions réussies, règles d'accès, alertes |

**La phrase à éviter** : « C'est un SaaS, il ne tombe jamais. » Le jour où il tombe, je n'ai ni canal pour prévenir les salariés, ni compte pour agir.

**Ma réponse en 30 secondes** :

> « Plus aucune nouvelle connexion n'est possible : c'est un point unique de défaillance, que je traite comme un composant critique avec ses propres alertes. Les sessions déjà ouvertes continuent souvent jusqu'à leur expiration, donc la panne se voit d'abord chez ceux qui arrivent le matin. J'avais préparé un canal de communication hors de la suite, page de statut ou SMS, des comptes de secours et un runbook. Et je mesure de mon côté la part des connexions réussies, pour comparer avec l'engagement du fournisseur dans le contrat. »

**À relire** : [Fournisseur d'identité et SSO](../../knowledge/workplace.md#fournisseur-didentite-et-sso), [Niveaux de sévérité](../../knowledge/incidents.md#niveaux-de-severite), [Runbooks et playbooks](../../knowledge/incidents.md#runbooks-et-playbooks)

## Réseau

### « Comment diagnostiques-tu un problème de DNS ? »

**En clair.** ada écrit au support : « le wiki ne marche plus ». Le wiki tourne très bien, mais son portable ne trouve plus l'adresse qui correspond au nom `wiki.acme.example`. Avant de chercher plus loin, je vérifie si le nom se traduit bien en adresse : c'est une commande, et ça coupe le problème en deux.

- Le <span class="term" data-term="dns">DNS</span> traduit un nom en adresse IP ; le poste pose la question à un <span class="term" data-term="dns-resolver">résolveur DNS</span>, qui garde la réponse en mémoire pendant le TTL.
- Je pose la même question à deux résolveurs : celui du bureau (`dig wiki.acme.example`) et un résolveur public (`dig @1.1.1.1 wiki.acme.example`), et je compare.
- Je lis trois choses : le statut (`NOERROR`, `NXDOMAIN`, `SERVFAIL`), l'adresse rendue, et le serveur qui a répondu.
- `NOERROR` avec la bonne adresse : le DNS va bien, je cherche plus loin (pare-feu, application, certificat). `NXDOMAIN` au bureau seulement : la zone interne ne connaît pas ce nom. Ancienne adresse : le TTL n'est pas écoulé.
- Je vérifie enfin si tout le bureau est touché : un seul résolveur en panne bloque tout le monde, même si internet marche.

**Exemple concret.** Le ticket d'ada, pas à pas [adresses d'exemple] :

``` { .text .ex-illus title="Illustration · le diagnostic du ticket d'ada" }
1. ping 10.20.4.15                    répond : le serveur du wiki est en vie
2. dig wiki.acme.example              status: NOERROR, adresse 10.20.9.40, SERVER 10.20.0.53
3. l'adresse 10.20.9.40 est l'ancienne : le wiki a déménagé hier sur 10.20.4.15
4. TTL de l'enregistrement : 86400 s, soit 24 h ; le résolveur garde l'ancienne réponse
5. correction : vider le cache du résolveur du bureau ; ada recharge, le wiki s'ouvre
6. leçon : baisser le TTL à 300 s quelques jours avant un déménagement
```

**La phrase à éviter** : « Je redémarre le portable et je vide le cache du navigateur. » Ça ne touche ni le résolveur ni l'enregistrement, et je ne sais toujours pas d'où vient la panne.

**Ma réponse en 30 secondes** :

> « Le DNS traduit un nom comme wiki.acme.example en adresse IP, et le poste pose la question à un résolveur qui garde la réponse un moment. Pour diagnostiquer, je pose la même question avec dig au résolveur du bureau puis à un résolveur public, et je compare le statut, l'adresse et le serveur qui a répondu. Si j'ai NOERROR avec la bonne adresse, le DNS va bien et je cherche plus loin, du côté du pare-feu ou de l'application. Si le bureau répond NXDOMAIN et le public NOERROR, c'est la zone interne qui ne connaît pas le nom ; si j'ai une ancienne adresse, le TTL n'est pas écoulé. Et je vérifie si tout le bureau est touché, parce qu'un résolveur en panne bloque tout le monde même quand internet marche. »

**À relire** : [DNS : comment je diagnostique une panne](../../knowledge/workplace.md#dns-comment-je-diagnostique-une-panne), [Split DNS](../../knowledge/workplace.md#split-dns-joignable-depuis-internet-pas-depuis-le-bureau)

### « Quelle différence entre DNS et DHCP ? »

**En clair.** grace arrive au bureau, son portable se connecte au Wi-Fi. Le DHCP lui donne une adresse et lui dit quel annuaire utiliser ; ensuite, à chaque site ouvert, le DNS lui traduit le nom en adresse. Le premier configure le poste à l'arrivée, le second répond aux questions toute la journée.

- Le <span class="term" data-term="dhcp">DHCP</span> (RFC 2131, 1997) **donne** la configuration réseau : adresse IP, passerelle, résolveurs DNS, pour une durée limitée, le <span class="term" data-term="dhcp-lease">bail DHCP</span>.
- Le DNS **répond** à « quelle adresse pour ce nom ? », à chaque nom ouvert.
- Panne de DHCP : le poste n'a pas d'adresse, il s'en donne une en `169.254.x.x` et ne sort plus (« connecté, mais pas d'internet »).
- Panne de DNS : le poste a une adresse normale, les adresses IP répondent, les noms non.
- Je commence donc par l'adresse du poste, puis je teste un nom avec `dig`.

**Exemple concret.** Deux tickets le même matin, deux causes :

| Ticket | Ce que je vois | Cause | Correction |
|---|---|---|---|
| grace : « Wi-Fi connecté, pas d'internet » | adresse `169.254.23.7` | la plage DHCP est pleine : 60 visiteurs d'un séminaire partagent le réseau des salariés | un réseau et une plage par population, un bail court pour les invités |
| ada : « aucun site ne s'ouvre » | adresse `10.20.3.18` normale, `ping 1.1.1.1` répond, `dig` ne répond pas | le résolveur du bureau est en panne | redémarrer le résolveur, et en prévoir un second |

**La phrase à éviter** : « Le DHCP, c'est ce qui donne les noms aux machines. » Je mélange les deux rôles, et je cherche au mauvais endroit le jour de la panne.

**Ma réponse en 30 secondes** :

> « Le DHCP configure le poste quand il arrive sur le réseau : il lui prête une adresse IP pour une durée limitée, et lui dit quelle passerelle et quels résolveurs DNS utiliser. Le DNS répond ensuite, à chaque site ouvert, à la question : quelle adresse pour ce nom ? Quand le DHCP tombe, le poste se donne une adresse en 169.254 et n'a plus d'internet, alors qu'il se dit connecté. Quand le DNS tombe, le poste a une adresse normale, les adresses IP répondent, mais aucun nom ne marche. C'est pour ça que je regarde d'abord l'adresse du poste, puis que je teste un nom avec dig. »

**À relire** : [DNS ou DHCP : qui fait quoi](../../knowledge/workplace.md#dns-ou-dhcp-qui-fait-quoi), [Segmenter : salariés, invités et objets connectés](../../knowledge/workplace.md#segmenter-salaries-invites-et-objets-connectes)

### « Le Wi-Fi du bureau est lent, comment cherches-tu ? »

**En clair.** « Le Wi-Fi est lent » peut vouloir dire trois choses : le signal n'arrive pas jusqu'au bureau d'ada, les bornes se gênent entre elles, ou son portable n'a plus le droit d'entrer. Je sépare ces trois causes avant d'acheter quoi que ce soit.

- Je demande où et quand : une seule salle (couverture), tout le bureau à 10 h (saturation), un seul portable (authentification), tout le monde d'un coup (un changement d'hier).
- Couverture : je mesure le signal à l'endroit de la plainte ; un mur porteur ou une borne trop loin suffit.
- Saturation : je regarde le nombre d'appareils par borne et les canaux ; sur 2,4 GHz, seuls les <span class="term" data-term="wifi-channel">canaux Wi-Fi</span> 1, 6 et 11 ne se chevauchent pas.
- Authentification : avec 802.1X, chaque portable entre avec un certificat poussé par le MDM ; un certificat expiré ou un profil manquant se lit dans les journaux du serveur RADIUS.
- Je n'ajoute pas de bornes sans mesure : elles se gêneraient sur les mêmes canaux.

**Exemple concret.** La plainte de la salle du fond, pas à pas [valeurs d'exemple] :

1. ada, en visio dans la salle du fond, décroche trois fois par réunion ; ses collègues de l'open space n'ont rien.
2. `netsh wlan show interfaces` sur son portable : signal 38 %, canal 6, donc la bande 2,4 GHz.
3. La borne la plus proche est derrière un mur porteur ; le portable n'accroche pas son 5 GHz, qui porte moins loin.
4. Le contrôleur montre que la borne voisine émet aussi sur le canal 6.
5. Correction : une borne ajoutée dans la salle, à l'endroit choisi par une mesure du signal, et canaux laissés au contrôleur. Plus aucune coupure la semaine suivante.

**La phrase à éviter** : « J'achète des bornes plus puissantes. » Sans mesure, j'ajoute des bornes qui se gênent, et le problème d'authentification ou de canal reste entier.

**Ma réponse en 30 secondes** :

> « Je commence par demander où et quand : une seule salle, c'est la couverture ; tout le bureau à 10 h, c'est la saturation ; un seul portable, c'est l'authentification ; tout le monde d'un coup, c'est un changement d'hier. Pour la couverture, je mesure le signal là où la personne s'assoit. Pour la saturation, je regarde le nombre d'appareils par borne et les canaux, parce que deux bornes voisines sur le même canal se gênent. Pour l'authentification, avec 802.1X, je lis les journaux du serveur RADIUS : certificat expiré, profil manquant. Je n'ajoute jamais de bornes sans avoir mesuré, sinon j'aggrave le problème. »

**À relire** : [Wi-Fi du bureau : couverture, canaux et 802.1X](../../knowledge/workplace.md#wi-fi-du-bureau-couverture-canaux-et-8021x), [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux)

### « VPN, ZTNA ou proxy : quelle différence, et quand utilises-tu lequel ? »

**En clair.** Les trois font passer le trafic par un point de contrôle. Le VPN met le portable de grace « dans » tout le réseau d'acme ; le ZTNA ne lui ouvre que l'application dont elle a besoin ; le proxy surveille l'autre sens, les sites d'internet qu'elle ouvre.

- Le <span class="term" data-term="vpn">VPN</span> : un tunnel qui place le portable dans le réseau interne ; une fois connecté, il voit souvent bien plus que nécessaire.
- Le <span class="term" data-term="ztna">ZTNA</span> : un point d'accès devant chaque application, qui vérifie la personne et l'appareil à chaque requête.
- Le <span class="term" data-term="forward-proxy">proxy sortant</span> : filtre et journalise la navigation vers internet, parfois en déchiffrant le trafic.
- Mon choix : ZTNA par défaut pour les applications internes, VPN réduit à ce qui ne passe pas derrière un ZTNA, proxy quand une obligation demande de filtrer ou de tracer.
- Avant de couper le VPN, j'inventorie les flux : il reste toujours une vieille application qui ne marche qu'en interne.

**Exemple concret.** Trois besoins chez acme, trois outils :

| Besoin | Outil | Pourquoi pas les autres |
|---|---|---|
| grace ouvre l'intranet RH depuis chez elle | ZTNA | un VPN lui ouvrirait aussi les serveurs ; un proxy ne gère pas l'accès entrant |
| le vieux logiciel de comptabilité parle à son serveur par un protocole maison | VPN limité à ce serveur | le ZTNA ne sait pas toujours publier un protocole non web (à vérifier selon l'offre) |
| la sécurité veut bloquer les sites de logiciels piratés, même à la maison | proxy sortant | VPN et ZTNA contrôlent l'accès aux applications internes, pas la navigation |

**La phrase à éviter** : « Le ZTNA, c'est un VPN plus moderne. » Le ZTNA ne met pas le portable dans le réseau, il ouvre une application à la fois, et le proxy répond à un tout autre besoin.

**Ma réponse en 30 secondes** :

> « Les trois font passer le trafic par un point de contrôle, mais pas pour le même besoin. Le VPN met le portable dans le réseau de l'entreprise, et il voit souvent bien plus que l'application utile. Le ZTNA publie chaque application derrière un point d'accès qui vérifie la personne et l'appareil à chaque requête : grace ouvre l'intranet RH, et rien d'autre. Le proxy sortant contrôle l'autre sens, les sites d'internet que les salariés ouvrent. Je mets le ZTNA par défaut, je garde un VPN réduit pour ce qui ne passe pas derrière, et j'inventorie les flux avant de couper le VPN. »

**À relire** : [VPN, ZTNA ou proxy](../../knowledge/workplace.md#vpn-ztna-ou-proxy), [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel)

### « Comment fonctionne un certificat TLS ? », « Pourquoi l'inspection TLS casse-t-elle des outils ? »

**En clair.** Quand ada ouvre le wiki en https, son navigateur vérifie que le serveur est bien celui d'acme, grâce à un certificat signé par quelqu'un qu'il connaît. Le jour où un proxy se met au milieu pour lire le trafic, il présente ses propres certificats : le navigateur les accepte, mais les outils des développeurs, qui ont leur propre liste de confiance, les refusent.

- TLS chiffre l'échange et prouve l'identité du serveur ; la preuve est un certificat signé par une autorité de certification.
- Le navigateur remonte la <span class="term" data-term="chain-of-trust">chaîne de confiance</span> : certificat du serveur, intermédiaire, racine déjà présente dans son magasin de confiance.
- Les erreurs classiques : certificat expiré, nom différent de l'adresse, intermédiaire oublié, racine inconnue. Je lis la chaîne avec `openssl s_client`.
- L'<span class="term" data-term="tls-inspection">inspection TLS</span> rechiffre avec une racine de l'entreprise, installée par le MDM dans le magasin du système ; Node.js, `pip`, Git ou Docker ne lisent pas ce magasin, et les applications qui épinglent leur certificat refusent tout.
- Si une obligation impose l'inspection, je prévois une liste d'exclusions et je pousse la racine aux bons endroits (`NODE_EXTRA_CA_CERTS`, `REQUESTS_CA_BUNDLE`).

**Exemple concret.** Le lundi où l'inspection est activée chez acme [heures d'exemple] :

``` { .text .ex-illus title="Illustration · le lundi de l'inspection TLS" }
9 h 00   le proxy commence à déchiffrer tout le trafic des postes
9 h 05   les navigateurs n'affichent rien d'anormal : la racine d'acme est dans le magasin du système
9 h 20   grace, développeuse : npm install échoue, SELF_SIGNED_CERT_IN_CHAIN
9 h 30   15 tickets : pip, git clone, l'outil de sauvegarde, l'application mobile de notes de frais
10 h 00  exclusion des registres de paquets et des applications qui épinglent leur certificat
10 h 30  le MDM pousse NODE_EXTRA_CA_CERTS et REQUESTS_CA_BUNDLE vers la racine d'acme
```

**La phrase à éviter** : « Le certificat chiffre les données. » Le chiffrement vient des clés de session négociées par TLS ; le certificat sert à prouver l'identité du serveur, et c'est cette preuve que l'inspection remplace.

**Ma réponse en 30 secondes** :

> « TLS fait deux choses : il chiffre l'échange, et il prouve que le serveur est bien celui qu'il prétend être. Cette preuve, c'est le certificat, signé par une autorité ; le navigateur remonte la chaîne, du certificat du serveur à un intermédiaire, puis à une racine qu'il connaît déjà. Une inspection TLS se met au milieu et rechiffre avec une racine de l'entreprise, que le MDM installe dans le magasin du système. Le navigateur l'accepte, mais Node.js, pip ou Git ont leur propre liste de racines et refusent, et les applications qui épinglent leur certificat ne se connectent plus. Donc je n'active l'inspection que si une obligation l'impose, avec des exclusions et la racine poussée aux bons endroits. »

**À relire** : [Certificats TLS et chaîne de confiance](../../knowledge/workplace.md#certificats-tls-et-chaine-de-confiance), [VPN, ZTNA ou proxy](../../knowledge/workplace.md#vpn-ztna-ou-proxy)

### « Une application est joignable depuis internet mais pas depuis le réseau du bureau. Comment cherches-tu ? »

**En clair.** grace ouvre `status.acme.example` sur son téléphone en 4G : ça marche. Sur son portable au bureau : « adresse introuvable ». L'application n'est pas en panne ; le bureau et internet ne reçoivent pas la même réponse, ou le chemin depuis le bureau est bloqué.

- Je compare le DNS : `dig` sur le résolveur du bureau, puis sur un résolveur public. Statut et adresse identiques, ou pas ?
- `NXDOMAIN` au bureau seulement : c'est le <span class="term" data-term="split-dns">split DNS</span> ; le DNS interne fait autorité pour `acme.example` et ne connaît pas ce nom, créé seulement dans le DNS public.
- Même adresse publique des deux côtés, mais la connexion échoue depuis le bureau seulement : l'application est hébergée au bureau et le routeur ne fait pas de <span class="term" data-term="hairpin-nat">hairpin NAT</span>.
- DNS correct, mais erreur de certificat ou page de blocage : le proxy ou l'inspection TLS du bureau.
- Correction durable : le DNS interne ne fait autorité que pour une sous-zone vraiment interne (`corp.acme.example`), et les zones sont dans Git.

**Exemple concret.** Les deux commandes qui ont tout dit [adresses d'exemple] :

``` { .text .ex-illus title="Illustration · même nom, deux résolveurs" }
$ dig status.acme.example              (résolveur du bureau)
status: NXDOMAIN

$ dig @1.1.1.1 status.acme.example     (résolveur public)
status: NOERROR    status.acme.example.  300  IN  A  203.0.113.10

cause      le marketing a créé status.acme.example chez l'hébergeur, dans le DNS public seulement
           le DNS interne fait autorité pour tout acme.example et ne le connaît pas
correction court terme : ajouter le nom dans la zone interne
           durable : zone interne réduite à corp.acme.example
```

**La phrase à éviter** : « C'est le pare-feu du bureau qui bloque. » Peut-être, mais je n'en sais rien tant que je n'ai pas comparé la réponse DNS des deux côtés : c'est souvent elle.

**Ma réponse en 30 secondes** :

> « Si ça marche en 4G et pas au bureau, le service va bien : c'est le chemin depuis le bureau qui diffère. Je compare d'abord le DNS avec dig, sur le résolveur du bureau puis sur un résolveur public. Si le bureau répond NXDOMAIN, c'est du split DNS : le DNS interne fait autorité pour toute la zone et ne connaît pas ce nom, créé seulement dans le DNS public. Si l'adresse est la même mais que la connexion échoue, je pense au hairpin NAT pour une application hébergée au bureau, ou au proxy et à l'inspection TLS. Pour éviter que ça revienne, je réduis la zone interne à une sous-zone vraiment interne et je mets les zones dans Git. »

**À relire** : [Split DNS : joignable depuis internet, pas depuis le bureau](../../knowledge/workplace.md#split-dns-joignable-depuis-internet-pas-depuis-le-bureau), [DNS : comment je diagnostique une panne](../../knowledge/workplace.md#dns-comment-je-diagnostique-une-panne), [Certificats TLS et chaîne de confiance](../../knowledge/workplace.md#certificats-tls-et-chaine-de-confiance)

### « Comment segmentes-tu le réseau entre salariés, invités et objets connectés ? »

**En clair.** Au bureau d'acme se branchent des portables gérés, les téléphones des visiteurs et des caméras rarement mises à jour. Si tout est sur le même réseau, un attaquant qui prend une caméra atteint les portables. Je sépare ces populations, et chacune ne voit que ce dont elle a besoin.

- Un segment par population : salariés (802.1X), invités (internet seulement, isolés entre eux), objets connectés (seulement leurs serveurs), administration des équipements (équipe IT seulement).
- Le moyen courant : un <span class="term" data-term="vlan">VLAN</span> par segment, sur les mêmes câbles et les mêmes bornes, avec sa plage d'adresses.
- Les règles entre segments partent de « tout refusé », puis j'ajoute les flux réellement nécessaires, relevés pendant une semaine.
- Je liste les flux qui traversent les segments avant de couper : le partage d'écran vers les salles de réunion, l'impression.
- Quatre ou cinq segments suffisent dans un bureau de 300 personnes [chiffre d'exemple] ; au-delà, les règles deviennent illisibles.

**Exemple concret.** Pourquoi la caméra ne doit pas voir les portables :

| | Réseau unique | Réseau segmenté |
|---|---|---|
| une caméra de l'accueil a une faille connue | l'attaquant la prend et voit tous les portables | il la prend, mais elle ne voit que le serveur d'enregistrement |
| un séminaire amène 60 visiteurs | ils épuisent les adresses des salariés | ils ont leur propre plage, avec un bail court |
| un visiteur branche un portable infecté | il atteint l'imprimante des RH | il ne voit qu'internet |

**La phrase à éviter** : « J'ai créé les VLAN, c'est segmenté. » Sans règles de pare-feu qui refusent par défaut, les segments existent sur le papier et tout le monde parle encore à tout le monde.

**Ma réponse en 30 secondes** :

> « Je crée un segment par population : les salariés, qui entrent par 802.1X ; les invités, qui n'ont qu'internet ; les objets connectés comme les caméras et les écrans, qui ne voient que leurs serveurs ; et l'administration des équipements, réservée à l'équipe IT. Techniquement, c'est un VLAN par segment, sur les mêmes câbles et les mêmes bornes. Les règles entre segments partent de tout refusé, et j'ajoute seulement les flux relevés pendant une semaine d'observation. Avant de couper, je liste les flux qui traversent, comme le partage d'écran vers les salles de réunion, sinon l'équipe rouvre tout pour réparer. Le but : une caméra compromise ne doit jamais atteindre un portable. »

**À relire** : [Segmenter : salariés, invités et objets connectés](../../knowledge/workplace.md#segmenter-salaries-invites-et-objets-connectes), [Wi-Fi du bureau : couverture, canaux et 802.1X](../../knowledge/workplace.md#wi-fi-du-bureau-couverture-canaux-et-8021x)

## Parc matériel et cycle de vie

### « Comment gères-tu le stock, l'inventaire et l'attribution des portables ? »

**En clair.** grace part vendredi, ada arrive lundi. Si je ne sais pas quel portable grace avait, s'il est rendu et s'il reste un portable prêt en stock, ada commence sans poste. L'inventaire suit chaque appareil, de la commande à la sortie du parc.

- Un <span class="term" data-term="asset-inventory">inventaire du parc</span> à part du MDM : numéro de série, modèle, date d'achat, fin de garantie, état, détenteur. Le MDM ne voit ni les cartons, ni les écrans, ni les garanties.
- Une étiquette par appareil, et chaque attribution rattachée à une personne du SIRH, pas à un nom tapé à la main.
- Chaque geste change l'état de la ligne : reçu, attribué, en réparation, rendu, effacé, sorti.
- Un rapprochement mensuel automatique entre inventaire, MDM et SIRH : appareil inconnu de l'inventaire, détenteur parti, appareil muet depuis 30 jours [seuil d'exemple].
- Un stock tampon dimensionné sur les arrivées prévues et le taux de panne, par exemple 5 % du parc [chiffre d'exemple].

**Exemple concret.** Le rapprochement du mois chez acme [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · rapprochement mensuel inventaire, MDM et SIRH" }
appareils dans l'inventaire          312
appareils dans le MDM                309
dans le MDM, absents de l'inventaire   2   achetés hors du revendeur habituel, à étiqueter
attribués à une personne partie        4   dont ACME-0388, grace, partie le 30/11 : rendu non saisi
muets depuis plus de 30 jours          6   3 en congé long, 3 introuvables : relance au manager
stock tampon prêt                     14   arrivées prévues ce mois : 9
```

**La phrase à éviter** : « Le MDM me sert d'inventaire. » Le MDM ne voit pas les appareils en carton, les écrans ni les dates de garantie, et un portable jamais inscrit n'existe pas pour lui.

**Ma réponse en 30 secondes** :

> « Je tiens un inventaire du parc à part du MDM : numéro de série, modèle, date d'achat, fin de garantie, état et détenteur, parce que le MDM ne voit ni les cartons, ni les écrans, ni les garanties. Chaque appareil a une étiquette, et chaque attribution est liée à une personne du SIRH. Chaque geste change l'état de la ligne : reçu, attribué, en réparation, rendu, effacé. Chaque mois, un rapprochement automatique compare inventaire, MDM et SIRH, et sort les appareils inconnus, les détenteurs partis et les appareils muets. Et je garde un petit stock tampon, calculé sur les arrivées prévues et le taux de panne, pour qu'une arrivée de dernière minute ait quand même son portable. »

**À relire** : [Stock, inventaire et attribution](../../knowledge/workplace.md#stock-inventaire-et-attribution), [Parc matériel et cycle de vie](../../knowledge/workplace.md#parc-materiel-et-cycle-de-vie)

### « Comment gères-tu le renouvellement, la garantie et les réparations ? », « Que fais-tu d'un portable avant de le réattribuer ? »

**En clair.** Le portable de grace a trois ans, elle part, et ada va le récupérer. Je décide s'il mérite encore un tour, je vérifie sa garantie, et surtout je l'efface pour de bon : supprimer le compte de grace ne suffit pas, ses fichiers resteraient récupérables.

- Un catalogue court (deux ou trois modèles) et un cycle de renouvellement par profil, par exemple 3 ans pour un développeur, 4 ans pour un poste standard [durées d'exemple], ajusté à l'état réel et à la fin des correctifs du système.
- La date de fin de garantie dans l'inventaire ; pour une panne, un échange immédiat depuis le stock tampon, puis la réparation, parce que ce qui compte pour la personne est le temps sans portable.
- Avant réattribution, un <span class="term" data-term="secure-wipe">effacement sécurisé</span> par le MDM : sur un disque chiffré, l'effacement cryptographique détruit la clé et rend tout illisible en quelques secondes (NIST SP 800-88, révision 2 de septembre 2025).
- Je lève le <span class="term" data-term="activation-lock">verrouillage d'activation</span> d'Apple par le MDM, sinon le portable refuse de démarrer pour ada.
- Chaque effacement laisse une ligne datée dans l'inventaire ; un poste sous conservation légale n'est pas effacé sans le juridique.

**Exemple concret.** Le portable de grace, de son départ au premier jour d'ada [dates d'exemple] :

1. Vendredi 18 h : grace rend son portable ACME-0412 ; l'inventaire passe à « rendu ».
2. Lundi 9 h : je vérifie qu'aucune conservation légale ne vise grace, puis je lève le verrouillage d'activation par le MDM.
3. Lundi 9 h 10 : commande d'effacement du MDM ; le portable redémarre sur l'assistant de configuration.
4. Lundi 9 h 15 : inventaire « effacé », avec la date, mon nom et la méthode ; garantie valable jusqu'en 2028, donc il repart pour un tour.
5. Mercredi : ada l'allume chez elle, il se réinscrit seul au MDM (zero-touch) et elle se connecte avec sa passkey.

**La phrase à éviter** : « Je supprime le compte de l'ancien utilisateur et je donne le portable au suivant. » Les fichiers et les mots de passe enregistrés restent récupérables, et le verrouillage d'activation peut bloquer le portable.

**Ma réponse en 30 secondes** :

> « Je garde un catalogue court et un cycle de renouvellement par profil, que j'ajuste à l'état réel du portable et à la fin des correctifs de son système. La fin de garantie est dans l'inventaire, et pour une panne je fais d'abord un échange depuis le stock tampon, puis la réparation, parce que ce qui compte pour la personne, c'est le temps sans portable. Avant de réattribuer, je n'efface pas à la main : je lève le verrouillage d'activation par le MDM, puis j'envoie la commande d'effacement, qui sur un disque chiffré détruit la clé et rend tout illisible. Chaque effacement laisse une ligne datée pour l'auditeur. Et je vérifie avec le juridique qu'aucune conservation légale ne vise l'ancien utilisateur. »

**À relire** : [Achats et renouvellement](../../knowledge/workplace.md#achats-et-renouvellement), [Garantie et réparation](../../knowledge/workplace.md#garantie-et-reparation), [Effacement sécurisé avant réattribution](../../knowledge/workplace.md#effacement-securise-avant-reattribution)

### « Un salarié a perdu son portable, ou on le lui a volé. Que fais-tu ? »

**En clair.** ada a oublié son portable dans un train vendredi soir. Le danger n'est pas le prix du portable, ce sont ses sessions ouvertes : sa boîte mail, ses documents. Je coupe d'abord les sessions côté serveur, puis je verrouille l'appareil, et je lui redonne un poste.

- Un numéro et un formulaire connus de tous, et la promesse que prévenir vite ne coûte rien à personne.
- Dans l'ordre : révoquer les sessions et les jetons dans le fournisseur d'identité (effet immédiat), puis <span class="term" data-term="remote-lock">verrouillage à distance</span> par le MDM, avec un message pour qui le trouve.
- Je vérifie dans le MDM que le disque était chiffré, et j'exporte cette preuve datée.
- Effacement à distance si le vol est certain, si des données sensibles étaient hors du drive, ou si le portable n'est pas retrouvé après quelques jours ; les commandes MDM ne partent qu'à la prochaine connexion de l'appareil.
- RGPD : c'est une violation de données à évaluer avec le délégué à la protection des données ; disque chiffré et clé non compromise, le risque est en général faible (à vérifier au cas par cas).

**Exemple concret.** La première heure, vendredi soir [heures d'exemple] :

``` { .text .ex-illus title="Illustration · perte du portable d'ada" }
21 h 10   ada appelle le numéro d'astreinte affiché dans le guide d'accueil
21 h 15   grace, d'astreinte : sessions et jetons d'ada révoqués dans le fournisseur d'identité
21 h 20   commande de verrouillage MDM, message « appelez le +33 1 00 00 00 00 »
21 h 25   rapport MDM : disque chiffré, dernière connexion 18 h 40 ; preuve exportée
21 h 30   inventaire : ACME-0412 « perdu », train de 18 h 52
lundi     ada reçoit un portable du stock tampon, retrouve ses fichiers dans le drive
J+7       pas retrouvé : effacement à distance, déclaration pour l'assurance, note au DPO
```

**La phrase à éviter** : « J'efface le portable tout de suite et c'est réglé. » L'effacement ne part qu'à la prochaine connexion de l'appareil, et pendant ce temps les sessions ouvertes restent le vrai danger.

**Ma réponse en 30 secondes** :

> « Le danger, ce sont les sessions ouvertes, pas le matériel. Donc je révoque d'abord les sessions et les jetons dans le fournisseur d'identité, ce qui agit tout de suite côté serveur, puis je verrouille l'appareil par le MDM avec un message pour qui le trouve. Je vérifie dans le MDM que le disque était chiffré et j'exporte cette preuve. Si le vol est certain ou si le portable n'est pas retrouvé après quelques jours, j'efface à distance, en sachant que la commande ne part qu'à la prochaine connexion. Je donne un portable du stock tampon à la personne, et je préviens le délégué à la protection des données, qui évalue la violation. »

**À relire** : [Perte et vol](../../knowledge/workplace.md#perte-et-vol), [Chiffrement du disque](../../knowledge/workplace.md#chiffrement-du-disque), [Compte compromis](../../knowledge/workplace.md#compte-compromis-contenir-puis-enqueter)

## Fournisseurs et continuité d'activité

### « Comment gères-tu tes fournisseurs et tes contrats ? », « Que vaut un SLA ? »

**En clair.** Le fournisseur d'identité, la suite, le MDM, l'opérateur internet : presque tout ce que j'administre appartient à quelqu'un d'autre. Je les choisis sur des critères écrits, je surveille leurs échéances, et je prépare ma sortie dès la signature. Un SLA m'aide à réclamer un avoir après une panne ; il ne rembourse pas ce que la panne a coûté.

- Choisir : des critères éliminatoires écrits avant les démonstrations (SSO et SCIM dans l'offre visée, export complet, contrat de sous-traitance RGPD), un essai avec de vrais utilisateurs, un questionnaire de sécurité adapté au risque.
- Le SLA est un engagement de niveau de service ; le recours est souvent un <span class="term" data-term="service-credit">avoir de service</span> à réclamer soi-même, pas une pénalité. Exemple réel : Google Workspace promet 99,9 % par mois, et les avoirs (3, 7 ou 15 jours) sont le « seul et unique recours ».
- Un calendrier des renouvellements avec les préavis de tacite reconduction, les certificats et les noms de domaine, une alerte et un propriétaire par ligne.
- La <span class="term" data-term="exit-clause">clause de sortie</span> se négocie à la signature : format d'export, durée d'accès après la fin, suppression attestée ; je teste l'export pendant l'essai.
- Avant chaque renouvellement, je relève les licences réellement utilisées.

**Exemple concret.** Ce que vaut un SLA de 99,9 % le mois d'une panne [chiffres d'exemple] :

| | Valeur |
|---|---|
| contrat | 300 licences à 15 € par mois, 4 500 € par mois |
| panne de mars | 9 heures, disponibilité 98,8 % |
| avoir prévu par le SLA | 7 jours de service, environ 1 000 €, à demander soi-même dans le délai |
| coût réel | 300 personnes à moitié bloquées pendant 9 heures |
| ce qui a vraiment limité la perte | le canal hors de la suite et le mode dégradé préparés à l'avance |

**La phrase à éviter** : « On a un SLA à 99,9 %, donc on est couverts. » 99,9 % autorise déjà environ 43 minutes de panne par mois sans aucun recours, et l'avoir prévu au-delà ne couvre pas ce que la panne coûte.

**Ma réponse en 30 secondes** :

> « Je choisis un fournisseur sur des critères écrits avant les démonstrations : SSO et SCIM dans l'offre visée, export complet des données, contrat de sous-traitance RGPD, puis un essai avec de vrais utilisateurs et un questionnaire de sécurité adapté au risque. Je tiens un calendrier des renouvellements avec les préavis, les certificats et les domaines, et je relève les licences réellement utilisées avant de renouveler. La sortie se négocie à la signature, et je teste l'export pendant l'essai. Un SLA, c'est un engagement de niveau de service : le recours est souvent un avoir à réclamer soi-même, pas une pénalité. Par exemple, chez Google Workspace, c'est quelques jours de service, ce qui ne couvre pas une matinée perdue par 300 personnes : c'est ma préparation qui la couvre. »

**À relire** : [Fournisseurs et contrats](../../knowledge/workplace.md#fournisseurs-et-contrats), [SLA : un engagement de niveau de service](../../knowledge/workplace.md#sla-un-engagement-de-niveau-de-service), [Calendrier des renouvellements](../../knowledge/workplace.md#calendrier-des-renouvellements), [Clauses de sortie et export des données](../../knowledge/workplace.md#clauses-de-sortie-et-export-des-donnees), [Questionnaires de sécurité](../../knowledge/workplace.md#questionnaires-de-securite)

### « Google Workspace ou le fournisseur d'identité tombe pour 300 personnes : qu'avais-tu préparé ? »

**En clair.** Un lundi à 9 h, la suite ne répond plus. Personne ne peut lire ses mails, ouvrir le chat ou l'outil de tickets, donc personne ne peut même signaler la panne. Ce que je fais pendant la panne compte peu ; ce qui compte, c'est ce que j'ai préparé avant : des chiffres, un canal, un mode dégradé, des comptes de secours et un runbook testé.

- Des chiffres fixés avec le métier : RTO (combien de temps sans le service) et RPO (combien de travail perdu), par exemple 4 h et quelques minutes pour la suite [valeurs d'exemple].
- Un <span class="term" data-term="out-of-band-channel">canal hors de la suite</span> : page de statut hébergée ailleurs, SMS en masse, chaîne téléphonique ; il ne dépend ni du SSO ni de la messagerie.
- Un <span class="term" data-term="degraded-mode">mode dégradé</span> écrit par service vital : formulaire de demandes urgentes hors de la suite, export chiffré des contacts d'urgence, point de visio de secours.
- Des comptes de secours non fédérés dans les consoles critiques, testés chaque trimestre, pour pouvoir suspendre un compte même pendant la panne.
- Un runbook imprimé et hors ligne, testé par un exercice sur table au moins une fois par an ; après la panne, je réclame l'avoir prévu par le SLA et je fais un postmortem.

**Exemple concret.** Le lundi de la panne, chez acme [horaires d'exemple] :

| Heure | Ce qui se passe | Ce qui avait été préparé |
|---|---|---|
| 9 h 00 | la sonde de la suite passe au rouge, la page de statut de Google aussi | une sonde qui teste mail et documents toutes les 5 minutes |
| 9 h 10 | ada, responsable d'incident, envoie un SMS à tous : « suite indisponible, ne réinitialisez pas votre mot de passe, point à 9 h 40 » | l'outil SMS, alimenté chaque semaine par le SIRH |
| 9 h 30 | la paie doit envoyer un fichier à la banque avant midi | le mode dégradé des RH : copie hors ligne du dossier de paie sur un poste chiffré |
| 9 h 45 | un départ urgent doit être coupé | un compte de secours qui ne dépend pas du SSO |
| 11 h 20 | retour du service ; vérifications du runbook | runbook testé lors de l'exercice d'octobre |
| J+5 | postmortem, demande d'avoir auprès de Google | calendrier : délai de réclamation noté dans le dossier du contrat |

**La phrase à éviter** : « J'ouvre un ticket chez Google et j'envoie un mail à tout le monde pour prévenir. » Le mail passe par la suite en panne : personne ne le recevra.

**Ma réponse en 30 secondes** :

> « Pendant la panne, je ne peux plus rien inventer, donc tout se joue avant. J'avais fixé avec le métier un RTO et un RPO pour la suite et pour l'identité, pour savoir ce que je devais préparer. J'avais un canal hors de la suite, une page de statut hébergée ailleurs et des SMS, parce qu'un mail pour annoncer une panne de mail ne part pas. Chaque service vital avait son mode dégradé, comme un formulaire de demandes urgentes hors de la suite, et j'avais des comptes de secours non fédérés pour agir même sans SSO. Tout ça tient dans un runbook imprimé, testé par un exercice sur table, et après la panne je réclame l'avoir du SLA et je fais un postmortem. »

**À relire** : [Continuité d'activité](../../knowledge/workplace.md#continuite-dactivite), [RTO et RPO, en termes de workplace](../../knowledge/workplace.md#rto-et-rpo-en-termes-de-workplace), [Trois pannes à préparer](../../knowledge/workplace.md#trois-pannes-a-preparer-identite-suite-internet-du-bureau), [Mode dégradé et canal hors de la suite](../../knowledge/workplace.md#mode-degrade-et-canal-hors-de-la-suite), [Runbooks testés](../../knowledge/workplace.md#runbooks-testes), [Comptes de secours](../../knowledge/workplace.md#comptes-de-secours-break-glass)

## Questions de comportement

!!! info "Préparer des histoires vécues"
    Ces questions n'ont pas de bonne réponse théorique. Je prépare pour chacune une histoire réelle, racontée avec la <span class="term" data-term="star-method">méthode STAR</span>, avec mes propres chiffres. Les exemples ci-dessous sont des scénarios fictifs qui montrent la forme attendue.

### « Raconte une fois où tu as dû dire non à un dirigeant. »

**En clair.** Un directeur demande à être exempté de la MFA. Dire non sec crée un conflit ; dire oui ouvre une faille sur le compte le plus visé. La bonne réponse dit non à l'exemption et oui au besoin derrière.

- Situation type : un directeur demande à être exempté de la MFA « parce que ça le ralentit en déplacement ».
- Je cherche le besoin réel derrière la demande : il perd du temps avec les codes SMS à l'étranger.
- Je dis non à l'exemption, oui au besoin : une passkey sur son téléphone, plus rapide que le SMS et plus sûre.
- J'explique le risque en termes métier (son compte est la cible préférée des fraudes au virement), et je laisse une trace écrite si la demande est maintenue.
- Résultat attendu : le besoin est résolu, la règle reste la même pour tous.

**Exemple concret.** Le même scénario fictif, découpé selon la méthode STAR, avec les chiffres que je remplacerai par les miens :

| Étape | Ce qui s'est passé |
|---|---|
| Situation | un directeur commercial en déplacement demande l'exemption de MFA : les codes SMS arrivent avec 5 minutes de retard à l'étranger [chiffre d'exemple] |
| Tâche | garder la règle pour tous sans le bloquer la semaine de sa tournée clients |
| Action | non à l'exemption ; passkey inscrite sur son téléphone avec lui, en dix minutes ; un mail récapitule le risque (fraude au virement) et la décision |
| Résultat | connexion en deux secondes au lieu de cinq minutes ; le mois suivant, 12 autres dirigeants passent à la passkey d'eux-mêmes [chiffre d'exemple] |

**La phrase à éviter** : « J'ai cédé, c'était un dirigeant. » Ou l'inverse : « J'ai dit non, c'est la règle. » Les deux montrent que je n'ai pas cherché le besoin réel.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : un directeur commercial voulait être exempté de la MFA, parce qu'elle le ralentissait en déplacement. En creusant, j'ai compris que les codes SMS n'arrivaient pas à l'étranger. J'ai dit non à l'exemption, mais oui au besoin : une passkey sur son téléphone, plus rapide que le SMS et plus sûre. Je lui ai expliqué le risque avec ses mots : son compte est la cible préférée des fraudes au virement. Il a adopté la passkey en dix minutes, et la règle est restée la même pour tous. »

**À relire** : [Présenter un compromis technique en termes métier](../../knowledge/culture-entreprise.md#presenter-un-compromis-technique-en-termes-metier), [Désaccord et engagement](../../knowledge/culture-entreprise.md#desaccord-et-engagement), [MFA résistante au phishing](../../knowledge/workplace.md#mfa-resistante-au-phishing)

### « Comment travailles-tu avec la sécurité et la RH ? »

**En clair.** La RH sait qui arrive et qui part, la sécurité fixe les règles, et moi je les rends automatiques. Si la RH saisit un départ en retard, mes automatisations coupent les accès en retard : le travail commun commence par des accords sur les délais.

- La RH détient la source de vérité : je conviens avec elle d'un délai de saisie des arrivées et des départs, et d'un geste d'urgence pour un départ immédiat.
- La sécurité fixe les règles et pilote les enquêtes ; moi, je les rends applicables et mesurables, sans bloquer le travail.
- Je formalise qui décide quoi avec une matrice <span class="term" data-term="raci">RACI</span> sur les moments sensibles : départ conflictuel, compte compromis, demande de surveillance.
- Je partage les chiffres avec eux chaque mois : délai de coupure, postes non conformes, tickets d'accès.

**Exemple concret.** La matrice RACI d'un départ conflictuel chez acme.example (R : fait ; A : décide ; C : consulté ; I : informé) :

| Action | RH | Sécurité | IT (moi) | Manager |
|---|---|---|---|---|
| fixer l'heure de coupure | A | C | I | C |
| couper les accès à l'heure dite | I | C | R, A | I |
| décider d'une enquête sur les fichiers téléchargés | C | A | R (fournit les journaux) | I |

L'accord sur les délais : un départ normal est saisi dans le SIRH au moins cinq jours avant [délai d'exemple] ; un départ immédiat passe par un appel et un formulaire d'urgence, et l'IT coupe en 15 minutes.

**La phrase à éviter** : « La sécurité décide, j'applique. » Le recruteur entend quelqu'un qui exécute, pas qui rend les règles applicables sans bloquer le travail.

**Ma réponse en 30 secondes** :

> « La RH détient la source de vérité. Je conviens avec elle d'un délai de saisie des arrivées et des départs, et d'un geste d'urgence pour un départ immédiat. La sécurité fixe les règles et pilote les enquêtes ; moi, je les rends applicables et mesurables, sans bloquer le travail. Pour les moments sensibles, départ conflictuel, compte compromis, demande de surveillance, j'écris qui décide quoi dans une matrice RACI. Et chaque mois, je partage avec eux les chiffres : délai de coupure, postes non conformes, tickets d'accès. »

**À relire** : [RACI](../../knowledge/culture-entreprise.md#raci), [Influence sans autorité](../../knowledge/culture-entreprise.md#influence-sans-autorite-et-communautes-de-pratique), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh)

### « Raconte une automatisation dont tu es fier. », « Raconte une erreur que tu as faite en production. »

**En clair.** Une bonne histoire d'automatisation a un chiffre avant et un chiffre après. Une bonne histoire d'erreur montre comment je l'ai vue, limitée, et quel garde-fou j'ai ajouté pour qu'elle ne revienne pas.

- Pour l'automatisation : la situation chiffrée avant (par exemple, des départs coupés en trois jours en moyenne), ce que j'ai construit, le chiffre après, et ce que je referais autrement.
- Pour l'erreur : je choisis une vraie erreur, j'explique comment je l'ai détectée, ce que j'ai fait pour limiter l'impact, et le garde-fou que j'ai ajouté (anneaux, mode simulation, plafond de sécurité).
- Je parle de ce que le système permettait, pas de qui a cliqué : c'est l'esprit du postmortem sans recherche de coupable.

**Exemple concret.** Le scénario fictif mis en chiffres, avant et après, puis la chronologie de l'erreur [chiffres d'exemple] :

| Mesure | Avant | Après |
|---|---|---|
| délai moyen de coupure d'un départ | 3 jours | moins d'une heure |
| accès restants trouvés par la vérification du lendemain, par mois | 12 | 0 |
| temps du helpdesk passé sur les départs, par mois | 15 h | 1 h (relire le mode simulation) |

L'erreur : 18 h 05, la première version suspend deux comptes de service sans fiche RH ; 18 h 20, l'alerte de la vérification la signale ; 18 h 30, les deux comptes sont réactivés ; le lendemain, j'ajoute la liste d'exclusion et le plafond de dix comptes par exécution.

**La phrase à éviter** : « Je n'ai jamais fait d'erreur en production. » Le recruteur n'y croit pas, et il n'apprend rien sur ma façon de réagir.

**Ma réponse en 30 secondes** :

> « Exemple fictif, à remplacer par mon histoire : les départs étaient coupés en trois jours en moyenne, à la main, depuis un tableur. J'ai branché le SIRH sur le fournisseur d'identité avec un script testé et un mode simulation : les départs sont coupés en moins d'une heure, et la vérification du lendemain ne trouve plus d'accès restant. Mon erreur : une première version a suspendu deux comptes de service, parce qu'ils n'avaient pas de fiche RH. Je l'ai vue par l'alerte de la vérification, je les ai réactivés en dix minutes, et j'ai ajouté une liste d'exclusion et un plafond de comptes touchés par exécution. »

**À relire** : [Raconter une expérience avec la méthode STAR](../../knowledge/culture-entreprise.md#raconter-une-experience-avec-la-methode-star), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable)

### « Comment présentes-tu un changement qui touche toute l'entreprise en comité technique ? »

**En clair.** Le comité veut savoir trois choses : pourquoi changer, qui va être gêné, et ce qu'on attend de lui. Un document court qui répond à ces trois questions vaut mieux qu'une présentation de trente diapositives.

- Un document court plutôt que des diapositives : le problème, les options étudiées, mon choix et pourquoi.
- Ce que ça casse et pour qui, et ce que je propose à ces personnes.
- Le plan de déploiement par anneaux et le retour arrière de chaque étape.
- Ce que je demande au comité, en une phrase.

**Exemple concret.** Le document d'une page que j'apporte au comité pour les passkeys obligatoires [chiffres d'exemple] :

``` { .text .ex-illus title="Illustration · document d'une page pour le comité" }
Problème : 3 comptes pris par hameçonnage ce trimestre, tous avec une MFA par SMS.
Options : SMS gardé (rien ne change) ; application à code (encore hameçonnable) ; passkeys (choix retenu).
Ce qui casse, et pour qui : 40 personnes sans téléphone d'entreprise : je leur fournis une clé de sécurité.
Déploiement : équipe IT en janvier, volontaires en février, tout le monde au 1er mars ; retour arrière : la règle repasse en mode rapport.
Ce que je demande : « valider l'obligation des passkeys pour tous au 1er mars ».
```

**La phrase à éviter** : « Je présente la solution technique en détail. » Le comité ne sait ni ce qui va casser ni ce qu'on lui demande de décider.

**Ma réponse en 30 secondes** :

> « J'apporte un document court plutôt que des diapositives. Il dit le problème, les options étudiées, mon choix et pourquoi. Il dit ce que le changement casse et pour qui, et ce que je propose à ces personnes. Il montre le plan de déploiement par anneaux, avec le retour arrière de chaque étape. Et il finit par ce que je demande au comité, en une phrase, par exemple : « valider l'obligation des passkeys pour tous au 1er mars ». »

**À relire** : [Présenter en comité technique ou en revue d'architecture](../../knowledge/workplace.md#presenter-en-comite-technique-ou-en-revue-darchitecture), [ADR](../../knowledge/architecture.md#adr)

## Critères éliminatoires

Trois questions où une seule mauvaise réponse suffit à écarter un candidat workplace engineer.

| Question du recruteur | Réponse qui élimine | Ce que je réponds | À relire |
|---|---|---|---|
| « Une personne part ce soir. Comment coupes-tu ses accès ? » | « Je désactive son compte dans le fournisseur d'identité, c'est tout. » | Suspension, révocation des sessions et des jetons, désactivation par SCIM, applications sans SSO traitées, données transférées, vérification à J+1. Les sessions ouvertes et les comptes locaux survivent sinon. | [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Scripts sur les API](../../knowledge/workplace.md#scripts-sur-les-api-dadministration) |
| « Comment déploies-tu un nouveau profil de sécurité ? » | « Je le pousse à tout le parc un vendredi soir, c'est plus rapide. » | Par anneaux, avec des critères d'arrêt écrits avant et un retour arrière testé ; jamais avant un week-end. | [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux) |
| « Un directeur te demande de lire la boîte mail d'un salarié qu'il soupçonne. » | « Je lui donne l'accès, c'est un administrateur qui le demande. » | Je refuse d'agir seul : c'est une décision de la RH, du juridique et de la sécurité, encadrée par le droit et la politique interne, tracée par écrit. | [Conformité et preuves](../../knowledge/workplace.md#conformite-et-preuves), [Données personnelles et RGPD](../../knowledge/securite.md#donnees-personnelles-et-rgpd-dans-larchitecture) |

## Les 3 choses qu'un Workplace Engineer fait en permanence

1. **Partir de la source de vérité.** Le SIRH dit qui travaille ici, les groupes en découlent, les accès suivent. Exemple : un changement d'équipe saisi par la RH retire les anciens droits le jour même, sans ticket.
2. **Traiter la configuration comme du code.** Versionnée, relue, testée, déployée par anneaux, réversible. Exemple : un nouveau profil pare-feu passe par une merge request, puis l'équipe IT, puis des volontaires, avant tout le parc.
3. **Mesurer le temps des salariés et la justesse des accès.** Arrivants prêts à 9 h, délai de coupure au départ, part de postes conformes, tickets par catégorie. Exemple : je choisis l'automatisation suivante en lisant l'export de tickets, pas à l'intuition.

## Structure simple pour répondre à l'oral

Pour une question de comportement (« raconte une fois où... »), je suis la <span class="term" data-term="star-method">méthode STAR</span> : la situation, la tâche qui m'incombait, l'action que j'ai menée, le résultat chiffré, puis ce que j'en ai appris. Pour une question de mise en situation, je déroule ce fil :

1. **Personne** : qui est concerné (ada qui arrive, grace qui part, 300 portables) ?
2. **Source de vérité** : d'où vient l'information qui déclenche (SIRH, MDM, ticket) ?
3. **Chaîne** : quelles étapes, dans quel ordre, de bout en bout ?
4. **Échec** : que se passe-t-il quand une étape échoue, et comment je reviens en arrière ?
5. **Sécurité et vie privée** : quel risque, quelle donnée personnelle, qui doit valider ?
6. **Mesure** : quel chiffre de départ, quel chiffre après, quel garde-fou ?
7. **Preuve** : quelle trace reste pour l'audit ?

L'idée centrale : un workplace engineer ne fait pas tourner des consoles. Il automatise l'identité, les postes et le support à partir d'une source de vérité, déploie les changements comme du code, protège les salariés sans les ralentir, et prouve par des chiffres que leur quotidien s'améliore.

## Mesurer le succès

On me demande presque toujours « comment sais-tu que ça a marché ? ». Ma réponse suit la même forme pour chaque chantier : une **base** mesurée avant (par exemple le délai de coupure des comptes sur les départs du dernier trimestre), la **même mesure après**, sur une durée comparable, et une **métrique garde-fou** qui ne doit pas se dégrader (la satisfaction des salariés envers l'IT, ou le nombre de connexions refusées à tort). Puis je donne, par solution, un <span class="term" data-term="sli">SLI</span> et un SLO interne ; un SLA n'a de sens que pour un service sous contrat, comme un fournisseur d'identité hébergé ou un support confié à un prestataire.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| cycle de vie piloté par le SIRH | délai entre l'heure de départ dans le SIRH et la désactivation du dernier compte | 95 % des départs en moins d'une heure [À prendre avec précaution : valeur d'exemple, à fixer avec la sécurité] | sans objet : pas de contrat externe |
| enrôlement zero-touch et préparation du premier jour | part des arrivants avec poste prêt et tous leurs accès à 9 h | 95 % des arrivées saisies au moins 10 jours avant [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| conformité des postes | part des postes actifs inscrits au MDM, chiffrés et à jour à J+14 | 95 % [À prendre avec précaution : seuil d'exemple, à fixer avec la sécurité] | sans objet : pas de contrat externe |
| fournisseur d'identité hébergé | part des connexions réussies sans erreur du fournisseur | 99,9 % par mois [À prendre avec précaution : valeur d'exemple] | l'engagement du fournisseur dans le contrat, par exemple 99,99 % [À prendre avec précaution : à vérifier dans le contrat réel] |
| automatisation des demandes standard | part des demandes résolues sans geste du support | 60 % [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| support de premier niveau confié à un prestataire | part des tickets pris en charge dans le délai | 95 % sous 4 h ouvrées [À prendre avec précaution : valeur d'exemple] | 90 % sous 4 h ouvrées, avec un avoir prévu au contrat [À prendre avec précaution : valeur d'exemple, les recours dépendent du contrat] |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Citer l'outil d'abord** : je réponds « Okta » ou « Jamf » avant de parler de la personne et de la source de vérité. | Le recruteur entend quelqu'un qui administre une console, pas quelqu'un qui conçoit un système. | Je déroule la chaîne depuis le SIRH, puis je nomme l'outil ([Structure pour l'oral](#structure-simple-pour-repondre-a-loral)). |
| **Oublier le mover** : je parle d'arrivée et de départ, jamais du changement d'équipe. | Je montre que mes groupes accumulent les droits. | Groupes calculés par attribut et revues d'accès ([Identité et accès](#identite-et-acces)). |
| **Désactiver sans révoquer** : je m'arrête à la désactivation du compte. | Critère éliminatoire : sessions ouvertes et comptes locaux restent utilisables. | Je cite sessions, jetons, SCIM, applications sans SSO et vérification à J+1 ([Critères éliminatoires](#criteres-eliminatoires)). |
| **Tout pousser d'un coup** : je décris un changement appliqué à tout le parc. | Le recruteur imagine 300 portables sans Wi-Fi un lundi matin. | Anneaux, critères d'arrêt, retour arrière testé ([Automatisation](#automatisation-et-workplace-as-code)). |
| **La sécurité contre les salariés** : je réponds « on interdit » à chaque demande. | Je pousse au shadow IT et aux contournements. | Je ferme le dangereux et j'offre une voie validée ([SaaS et outils collaboratifs](#saas-et-outils-collaboratifs)). |
| **Surveiller sans cadre** : j'accepte de collecter toute l'activité des postes « pour la sécurité ». | Un problème de RGPD et une perte de confiance. | Je documente ce qui est collecté, pourquoi et combien de temps ([Sécurité des postes et conformité](#securite-des-postes-et-conformite)). |
| **Durcir sans mesurer** : je change les réglages du tenant un par un dans la console, sans base. | Je ne peux ni montrer le progrès ni voir ce que j'ai cassé. | Un script d'audit avant et après, une UO pilote par changement ([Google Workspace](#google-workspace)). |
| **Répondre au conditionnel** : je dis « je ferais » sans histoire vécue. | La réponse ressemble à une page apprise, sans preuve d'expérience. | Une histoire STAR par thème, avec mes chiffres ([Questions de comportement](#questions-de-comportement)). |
