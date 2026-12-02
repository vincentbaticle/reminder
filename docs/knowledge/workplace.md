# Workplace engineering et IT d'entreprise

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : workplace engineer (ou corporate engineer), ingénieur IT, administrateur systèmes, ingénieur sécurité, responsable support IT, ingénieur plateforme qui reprend l'IT interne.
    - **Usages** : je prépare un entretien de workplace engineer ; je fais en sorte qu'une nouvelle arrivée, ada, ait son portable chiffré et tous ses accès le matin de son premier jour ; je coupe tous les accès de grace en moins d'une heure le jour de son départ ; je mets la configuration du fournisseur d'identité dans Git pour qu'elle passe en revue ; je réponds à un auditeur ISO 27001 qui demande la preuve que tous les disques sont chiffrés ; je reprends un tenant Google Workspace et je veux savoir quoi durcir en premier.

!!! abstract "Les échelles"
    Les pastilles de couleur sous les titres disent à quelle échelle une notion s'applique :

    - <span class="pill pill-scope pill-scope-code">Code</span> les classes, fonctions et modules d'un programme ;
    - <span class="pill pill-scope pill-scope-app">Application</span> un service ou une application et son découpage interne ;
    - <span class="pill pill-scope pill-scope-system">Système</span> plusieurs services qui communiquent par le réseau ;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> les serveurs, le réseau, les zones et les clusters, physiques ou virtuels ;
    - <span class="pill pill-scope pill-scope-enterprise">Entreprise</span> le système d'information entier et son organisation.

    Détail et mots ambigus : [carte des échelles](architecture.md#carte-des-echelles).

Le <span class="term" data-term="workplace-engineering">workplace engineering</span> (on dit aussi *corporate engineering* ou *IT engineering*) s'occupe de tout ce qu'un salarié utilise pour travailler, hors du produit vendu par l'entreprise : son identité et ses accès, son ordinateur, ses outils en ligne (messagerie, documents, visio), le réseau du bureau et le support quand quelque chose ne marche pas. La différence avec l'IT d'il y a vingt ans : tout cela est géré **comme du code** (configuration versionnée, revue, automatisation, mesures), et les salariés sont traités comme les utilisateurs d'un produit interne. Cette page rassemble les notions qu'un workplace engineer doit connaître et les relie aux pages qui les détaillent déjà : OAuth et OpenID Connect dans [Sécurité](securite.md#oauth-et-openid-connect), le zero trust dans [Zero trust et identité entre services](securite.md#zero-trust-et-identite-entre-services), le déploiement progressif dans [Livraison](livraison.md#deploiement-progressif). L'entreprise `acme.example`, l'équipe `team-core` et les personnes `ada` et `grace` sont fictives. Les chiffres sont des exemples.

:material-swap-horizontal: Les outils cités dans cette page : lesquels se remplacent, lesquels se combinent ? Voir [Complémentaires ou concurrents](outils.md#complementaires-ou-concurrents).
{ .doc-ref }

## Vocabulaire

**<span class="term" data-term="identity-provider">Fournisseur d'identité</span> (IdP)** : le service qui détient les comptes des salariés et vérifie leur connexion pour toutes les applications. Exemple : Okta, Microsoft Entra ID, Google Cloud Identity.

**<span class="term" data-term="sso">SSO</span>** (*Single Sign-On*, authentification unique) : je me connecte une fois au fournisseur d'identité, et toutes les applications me reconnaissent sans me redemander de mot de passe.

**<span class="term" data-term="hris">SIRH</span>** (système d'information des ressources humaines, *HRIS* en anglais) : le logiciel RH qui sait qui est salarié, dans quelle équipe, avec quel manager, à partir de quand et jusqu'à quand. Exemple : Workday, BambooHR, Personio.

**<span class="term" data-term="joiner-mover-leaver">Joiner, mover, leaver</span> (JML)** : les trois moments de la vie d'un compte : l'arrivée, le changement de poste ou d'équipe, le départ.

**<span class="term" data-term="provisioning">Provisioning</span>** : créer, modifier ou retirer automatiquement un compte dans une application. Le **deprovisioning** est le retrait.

**<span class="term" data-term="mdm">MDM</span>** (*Mobile Device Management*, gestion des appareils) : le service qui installe des réglages, des applications et des règles de sécurité à distance sur les ordinateurs et téléphones de l'entreprise. Exemple : Jamf, Microsoft Intune, Kandji.

**<span class="term" data-term="endpoint-device">Poste de travail (endpoint)</span>** : un appareil utilisé par une personne : portable, téléphone, tablette. À ne pas confondre avec l'endpoint d'une API.

**<span class="term" data-term="itsm">ITSM</span>** (*IT Service Management*) : la façon d'organiser le support et les services IT : tickets, catalogue de demandes, gestion des incidents et des changements.

**<span class="term" data-term="shadow-it">Shadow IT</span>** : les outils qu'une équipe utilise sans que l'IT le sache, souvent payés par carte bancaire. Exemple : un outil de sondage en ligne où le marketing a importé la liste des clients.

**<span class="term" data-term="sli">SLI</span>** (*Service Level Indicator*, indicateur de niveau de service) : le chiffre que je mesure réellement. Exemple : la part des nouveaux arrivants qui ont tous leurs accès à 9 h le premier jour.

**<span class="term" data-term="slo">SLO</span>** (*Service Level Objective*, objectif de niveau de service) : la cible interne que l'équipe se fixe sur un SLI. Exemple : 95 % des arrivants prêts à 9 h le premier jour.

**<span class="term" data-term="sla">SLA</span>** (*Service Level Agreement*, accord de niveau de service) : l'engagement de niveau de service écrit dans un contrat ou une convention, avec des recours possibles s'il n'est pas tenu (pénalité, avoir sur la facture, droit de résilier) ; une pénalité n'est pas systématique, tout dépend du contrat. En IT interne, il n'y a souvent pas de contrat ; il en existe un quand le support est confié à un prestataire extérieur.

| Mot | Question qu'il pose | Exemple |
|---|---|---|
| fournisseur d'identité | qui est cette personne, et peut-elle se connecter ? | ada se connecte une fois le matin |
| SIRH | qui travaille ici, dans quelle équipe, jusqu'à quand ? | grace quitte l'entreprise le 30 novembre |
| provisioning | dans quelles applications cette personne doit-elle avoir un compte ? | compte créé dans l'outil de tickets à l'arrivée |
| MDM | cet ordinateur est-il configuré et protégé comme prévu ? | disque chiffré, mises à jour imposées |
| ITSM | qui traite cette demande, en combien de temps ? | « j'ai besoin d'une licence de l'outil de dessin » |

:material-book-open-variant: Doc de référence : [Thomas Limoncelli, Christina Hogan et Strata Chalup, « The Practice of System and Network Administration »](https://the-sysadmin-book.com/) (3e édition, 2016)
{ .doc-ref }

## Le métier : workplace engineering

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Dans une entreprise de 300 personnes, chaque arrivée demande une vingtaine de gestes : créer le compte, l'ajouter aux bons groupes, commander l'ordinateur, le configurer, ouvrir les licences, expliquer le Wi-Fi. Si chaque geste est fait à la main par la personne de garde au support, les erreurs s'accumulent : une arrivante attend trois jours son accès à l'outil de tickets, un ancien salarié garde l'accès au drive partagé six mois après son départ. Le workplace engineering traite ces gestes comme un système à automatiser et à mesurer, pas comme une liste de tâches.

Le métier se distingue de trois voisins :

| Rôle | Ce qu'il fait au quotidien | Exemple de journée |
|---|---|---|
| support (helpdesk) | répond aux demandes et aux pannes des salariés, une par une | réinitialiser la MFA de ada qui a changé de téléphone |
| exploitation IT (IT ops) | fait tourner les services internes existants : imprimantes, Wi-Fi, comptes, licences | renouveler le certificat du Wi-Fi du bureau |
| sécurité | fixe les règles, surveille les menaces, mène les enquêtes | exiger que tous les disques soient chiffrés, enquêter sur une connexion suspecte |
| workplace engineering | construit et automatise le système : identité, gestion des postes, applications, mesures | écrire la règle qui ajoute toute personne de `team-core` au bon groupe, et le test qui le vérifie |

Dans une petite structure, une seule personne porte les quatre casquettes. Le titre change selon les entreprises (corporate engineering, IT engineering, enterprise engineering) ; ce qui compte est la posture : **l'IT comme produit**. Les utilisateurs sont les salariés, la mesure de réussite est leur temps et leur sécurité, et chaque demande répétée est le signe qu'il manque une automatisation ou une page en libre-service.

```mermaid
flowchart LR
    HR["SIRH<br/>qui travaille ici"] --> IDP["Fournisseur d'identité<br/>comptes, groupes, MFA"]
    IDP --> SAAS["Applications SaaS<br/>SSO et provisioning"]
    IDP --> MDM["Gestion des postes<br/>MDM"]
    MDM --> DEV["Portables et téléphones<br/>chiffrés, à jour"]
    DEV -- "état de l'appareil" --> IDP
    SUP["Support et portail<br/>tickets, base de connaissances"] --> IDP
    SUP --> MDM
    LOG[("Journaux d'audit<br/>preuves de conformité")]
    IDP --> LOG
    MDM --> LOG
```

**Quand** ce rôle devient utile : au-delà de quelques dizaines de salariés, ou dès que l'entreprise passe un audit de sécurité (ISO 27001, SOC 2), parce qu'il faut alors prouver que chaque départ coupe les accès. **Pourquoi** : chaque geste manuel coûte du temps et ouvre une faille, et ce coût grandit avec chaque embauche. **Comment** : je commence par la source de vérité (le SIRH), puis l'identité, puis les postes, puis les applications, et je mesure à chaque étape.

!!! noob "As noob"
    Le workplace engineer, c'est le régisseur d'un théâtre : il ne joue pas la pièce, mais sans lui les comédiens n'ont ni clés de loge, ni costume, ni lumière au bon moment. Un bon régisseur prépare tout avant l'arrivée de la troupe et récupère les clés à la fin de la tournée. La phrase à retenir : **les salariés sont mes utilisateurs, et leur temps perdu est mon indicateur.**

**Risques.** Traiter l'IT comme un produit sans moyens réels donne un « portail » de plus que personne n'utilise, pendant que le support continue à tout faire à la main. À l'inverse, automatiser sans comprendre les cas réels (un stagiaire, un prestataire, un salarié qui change de pays) crée des comptes faux à grande vitesse. Je commence par observer une dizaine d'arrivées et de départs réels avant d'automatiser.

:material-book-open-variant: Doc de référence : [Thomas Limoncelli, Christina Hogan et Strata Chalup, « The Practice of System and Network Administration »](https://the-sysadmin-book.com/) (3e édition, 2016)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | une liste écrite des gestes d'arrivée et de départ existe, même suivie à la main |
    | N2 | les comptes, les groupes et la configuration des postes sont créés par des outils, plus par des clics |
    | N3 | une arrivée ou un départ saisi dans le SIRH crée ou coupe les accès sans intervention humaine |
    | N4 | l'équipe suit chaque mois le temps de préparation d'un arrivant, le délai de coupure au départ et le volume de tickets, et choisit ses chantiers d'après ces chiffres |

    **Je mesure** : la part des tickets qui demandent un geste répétitif (lue dans l'outil de tickets, par catégorie) et le délai entre la date de départ dans le SIRH et la coupure effective du compte (lu dans les journaux du fournisseur d'identité).

## Identité : le socle

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Tout part de l'identité : si je ne sais pas avec certitude qui est salarié aujourd'hui, je ne peux ni donner les bons accès, ni les retirer à temps. Cette section couvre le fournisseur d'identité, le SSO, le provisioning, la MFA, le cycle de vie des comptes, les groupes et les comptes de secours. Les protocoles OAuth et OpenID Connect eux-mêmes sont expliqués dans [Sécurité](securite.md#oauth-et-openid-connect).

### Fournisseur d'identité et SSO
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

ada utilise une trentaine d'applications en ligne. Sans <span class="term" data-term="sso">SSO</span>, elle a trente mots de passe, souvent le même, et le jour de son départ il faut fermer trente comptes. Avec un fournisseur d'identité, chaque application lui délègue la connexion : ada se connecte une fois, avec sa MFA, et les applications reçoivent une preuve signée de qui elle est. Fermer son compte dans le fournisseur d'identité bloque toutes les nouvelles connexions d'un coup.

*Okta : concurrent de Microsoft Entra ID, Google Cloud Identity, Keycloak ; complémentaire de Jamf, Intune*<br>
*Microsoft Entra ID : concurrent de Okta, Google Cloud Identity ; complémentaire de Intune*<br>
*Google Cloud Identity : concurrent de Okta, Microsoft Entra ID ; complémentaire de Google Workspace*
{ .tool-rel }

Deux protocoles portent ce SSO :

| Protocole | Ce que l'application reçoit | Où on le croise |
|---|---|---|
| <span class="term" data-term="saml">SAML 2.0</span> (OASIS, mars 2005) | une assertion XML signée, transmise par le navigateur | les applications d'entreprise anciennes ou établies : outils RH, notes de frais, beaucoup de SaaS |
| OpenID Connect (OpenID Foundation, 2014) | un jeton d'identité JWT, au-dessus d'OAuth 2.0 | les applications récentes, les applications mobiles, les outils internes |

Le fonctionnement d'OpenID Connect, des jetons et des flux est dans [OpenID Connect : savoir qui est connecté](securite.md#openid-connect-oidc-savoir-qui-est-connecte). Pour un workplace engineer, la question pratique est plutôt : **quelles applications acceptent le SSO, et à quel prix ?** Beaucoup d'éditeurs réservent le SSO à leur offre la plus chère, ce qui pousse certaines équipes à rester sur des mots de passe locaux.

```mermaid
sequenceDiagram
    participant A as ada (navigateur)
    participant S as Application SaaS
    participant I as Fournisseur d'identité
    A->>S: ouvre l'application
    S-->>A: redirection vers le fournisseur d'identité (requête SAML ou OIDC)
    A->>I: se connecte : mot de passe ou passkey, MFA
    I-->>A: assertion SAML ou jeton d'identité signé
    A->>S: présente l'assertion ou le code
    S->>S: vérifie la signature, ouvre la session
```

!!! noob "As noob"
    Le SSO, c'est le bracelet d'un festival : je montre une seule fois mon billet et ma pièce d'identité à l'entrée, puis chaque scène regarde seulement le bracelet. Si on me retire le bracelet, je ne rentre plus nulle part. Limite de l'image : une scène qui m'a déjà laissé entrer ne me fait pas sortir pour autant, d'où la question des sessions au départ. La phrase à retenir : **une seule connexion vérifiée, que toutes les applications croient.**

**Risques.** Le fournisseur d'identité devient un point unique : s'il tombe, plus personne ne travaille, et s'il est compromis, l'attaquant entre partout. Je protège ses administrateurs par une MFA résistante au phishing, je limite leur nombre, et je garde des [comptes de secours](#comptes-de-secours-break-glass). Une application qui garde des comptes locaux à côté du SSO échappe à la coupure au départ : je les liste et je les ferme.

:material-book-open-variant: Doc de référence : [OASIS, « Assertions and Protocols for the OASIS Security Assertion Markup Language (SAML) V2.0 »](https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf) (mars 2005) ; [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) (2014, errata 2023)
{ .doc-ref }

### Provisioning automatique : SCIM
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le SSO dit **qui** se connecte ; il ne crée pas le compte dans l'application et ne le supprime pas. Sans provisioning, ada se connecte le premier jour à l'outil de tickets et tombe sur « compte inexistant » ; grace, partie depuis un mois, a encore un compte actif avec une licence payée. <span class="term" data-term="scim">SCIM</span> (*System for Cross-domain Identity Management*, RFC 7643 et RFC 7644, publiées en septembre 2015) est une API REST standard que les applications exposent pour que le fournisseur d'identité crée, mette à jour et désactive les comptes et les groupes à leur place.

Le fournisseur d'identité crée le compte de ada dans l'outil de tickets de `acme.example` :

``` { .http .ex-ref title="Référence · création d'un compte (RFC 7644)" }
POST /scim/v2/Users HTTP/1.1
Host: tickets.acme.example
Authorization: Bearer <jeton de l'intégration SCIM>
Content-Type: application/scim+json

{
  "schemas": ["urn:ietf:params:scim:schemas:core:2.0:User"],
  "userName": "ada@acme.example",
  "externalId": "hris-10042",
  "name": { "givenName": "Ada", "familyName": "Lovelace" },
  "emails": [{ "value": "ada@acme.example", "primary": true }],
  "active": true
}
```

``` { .http .ex-ref title="Référence · réponse de l'application" }
HTTP/1.1 201 Created
Content-Type: application/scim+json
Location: https://tickets.acme.example/scim/v2/Users/7f3c9a

{
  "schemas": ["urn:ietf:params:scim:schemas:core:2.0:User"],
  "id": "7f3c9a",
  "externalId": "hris-10042",
  "userName": "ada@acme.example",
  "active": true,
  "meta": {
    "resourceType": "User",
    "created": "2026-11-02T07:00:00Z",
    "lastModified": "2026-11-02T07:00:00Z",
    "location": "https://tickets.acme.example/scim/v2/Users/7f3c9a"
  }
}
```

Au départ de grace, le fournisseur d'identité ne supprime pas le compte : il le désactive, ce qui garde l'historique. La licence est libérée si l'application le fait à la désactivation ; selon l'éditeur et le contrat, un compte désactivé peut rester compté, d'où le contrôle mensuel des licences payées contre les comptes actifs.

``` { .http .ex-ref title="Référence · désactivation au départ" }
PATCH /scim/v2/Users/5b81e0 HTTP/1.1
Host: tickets.acme.example
Authorization: Bearer <jeton de l'intégration SCIM>
Content-Type: application/scim+json

{
  "schemas": ["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
  "Operations": [{ "op": "replace", "path": "active", "value": false }]
}
```

!!! noob "As noob"
    Le SSO, c'est le badge qui ouvre la porte ; SCIM, c'est le service du personnel qui prévient chaque bâtiment « ada arrive lundi, préparez son casier » puis « grace part vendredi, videz le sien ». Sans SCIM, le badge marche mais le casier n'existe pas, ou existe encore après le départ. La phrase à retenir : **le SSO ouvre la porte, SCIM crée et ferme les comptes derrière.**

**Quand** : dès qu'une application payée par licence ou contenant des données sensibles est utilisée par plus de quelques personnes. **Pas** pour une application utilisée par trois personnes et sans connecteur : une revue d'accès trimestrielle suffit. **Risques.** Les implémentations SCIM des éditeurs varient (attributs non gérés, groupes ignorés, suppression au lieu de désactivation) : je teste chaque connecteur avec un compte fictif avant de l'activer pour tous. Une erreur de règle dans le fournisseur d'identité se propage partout en quelques minutes : je commence par un groupe pilote.

:material-book-open-variant: Doc de référence : [RFC 7643, SCIM Core Schema](https://www.rfc-editor.org/rfc/rfc7643) et [RFC 7644, SCIM Protocol](https://www.rfc-editor.org/rfc/rfc7644) (septembre 2015) ; [Okta Developer, « Understanding SCIM »](https://developer.okta.com/docs/concepts/scim/) (consultée en novembre 2026)
{ .doc-ref }

### Déboguer une connexion SAML
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Lundi matin, ada ouvre l'outil de notes de frais et tombe sur « SAML response invalid ». Le fournisseur d'identité affiche « connexion réussie », l'application affiche « refusée » : la panne est dans l'<span class="term" data-term="saml-assertion">assertion SAML</span> que le navigateur transporte de l'un à l'autre. Je la lis dans le journal du fournisseur d'identité, ou avec une extension de navigateur qui affiche les échanges SAML, puis je compare chaque champ à ce que l'application attend.

``` { .xml .ex-ref title="Référence · les champs d'une assertion SAML 2.0 à vérifier (extrait simplifié)" }
<!-- Exemple : qui a émis, pour qui, pour quelle application, et pendant combien de temps -->
<saml:Assertion ID="_a1b2" IssueInstant="2026-11-16T08:59:58Z" Version="2.0">
  <saml:Issuer>https://idp.acme.example</saml:Issuer>
  <ds:Signature>...</ds:Signature>
  <saml:Subject>
    <saml:NameID Format="urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress">ada@acme.example</saml:NameID>
    <saml:SubjectConfirmation Method="urn:oasis:names:tc:SAML:2.0:cm:bearer">
      <saml:SubjectConfirmationData Recipient="https://expenses.acme.example/saml/acs"
                                    NotOnOrAfter="2026-11-16T09:04:58Z"/>
    </saml:SubjectConfirmation>
  </saml:Subject>
  <saml:Conditions NotBefore="2026-11-16T08:59:58Z" NotOnOrAfter="2026-11-16T09:04:58Z">
    <saml:AudienceRestriction>
      <saml:Audience>https://expenses.acme.example/saml/metadata</saml:Audience>
    </saml:AudienceRestriction>
  </saml:Conditions>
</saml:Assertion>
```

| Message ou symptôme | Champ à regarder | Cause fréquente | Correction |
|---|---|---|---|
| « assertion expired » ou « not yet valid » | `NotBefore`, `NotOnOrAfter` | l'horloge du serveur de l'application a quelques minutes d'écart avec celle du fournisseur d'identité (<span class="term" data-term="clock-skew">décalage d'horloge</span>) | synchroniser l'horloge par NTP ; garder une tolérance de quelques minutes, pas plus |
| « invalid audience » | `Audience` | l'identifiant d'entité saisi dans le fournisseur d'identité diffère de celui de l'application, souvent d'une barre oblique finale | recopier l'identifiant depuis les métadonnées de l'application |
| « invalid recipient » ou « destination mismatch » | `Recipient`, `Destination` | l'adresse de retour de l'application (ACS) a changé, par exemple après un changement de domaine | mettre à jour l'adresse ACS dans le fournisseur d'identité |
| « signature invalid » | `Signature` | le certificat de signature du fournisseur d'identité a été renouvelé, l'application garde l'ancien | publier le nouveau certificat dans l'application avant la bascule |
| « user not found » | `NameID` | format ou valeur différents : majuscules, adresse changée après un changement de nom | aligner le format, ou provisionner par SCIM avec un identifiant stable |

Le <span class="term" data-term="x509-certificate">certificat</span> qui signe les assertions expire, souvent après un à trois ans selon le fournisseur (à vérifier dans la console). Pour le renouveler sans coupure : je crée le nouveau certificat, je le publie dans les métadonnées à côté de l'ancien, je mets à jour chaque application (celles qui relisent les métadonnées le font seules), je bascule la signature, puis je retire l'ancien. Je tiens la liste des applications SAML avec l'échéance de leur certificat, et une alerte 30 jours avant.

**Quand** : à chaque erreur de connexion qui touche une seule application alors que les autres marchent. **Pourquoi** : la cause est presque toujours un écart de configuration lisible dans l'assertion, pas une panne du fournisseur d'identité. **Risques.** Monter la tolérance d'horloge à une heure pour « réparer » permet de rejouer plus longtemps une assertion volée : je corrige l'horloge. Désactiver la vérification de signature pour débloquer ada laisse n'importe qui fabriquer une assertion à son nom. Une capture SAML contient une assertion valide jusqu'à son expiration : je ne la colle pas brute dans un ticket lisible par tous.

:material-book-open-variant: Doc de référence : [OASIS, « Assertions and Protocols for the OASIS Security Assertion Markup Language (SAML) V2.0 »](https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf) (mars 2005) ; [Microsoft Learn, « Tutorial: Manage federation certificates »](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/tutorial-manage-certificates-for-federated-single-sign-on) (consultée en novembre 2026)
{ .doc-ref }

### MFA résistante au phishing
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La <span class="term" data-term="mfa">MFA</span> ajoute une deuxième preuve au mot de passe. Toutes les MFA ne se valent pas : un code reçu par SMS ou affiché par une application se recopie sur un faux site, et une notification « approuver » s'obtient en en envoyant vingt à 2 h du matin jusqu'à ce que la personne clique (fatigue de MFA). Une <span class="term" data-term="phishing-resistant-mfa">MFA résistante au phishing</span> lie la preuve au vrai nom de domaine : la clé physique ou la <span class="term" data-term="passkey">passkey</span> signe un défi qui contient l'adresse du site, donc une signature obtenue sur `acme-example-login.com` ne vaut rien pour `acme.example`. C'est le principe de FIDO2 et de WebAuthn (W3C, niveau 1 en 2019, niveau 2 en 2021).

| Méthode | Résiste à un faux site ? | Remarque |
|---|---|---|
| SMS | non | détournable aussi par échange de carte SIM ; à garder seulement en dernier recours |
| code d'application (TOTP) | non | mieux que le SMS, mais se recopie sur un faux site |
| notification avec saisie d'un nombre | en partie | limite la fatigue de MFA, pas un faux site relayé en direct |
| clé de sécurité FIDO2 | oui | robuste, coûte un objet par personne et un stock de rechange |
| passkey sur l'appareil géré | oui | sans objet à distribuer ; vérifier comment elle se synchronise entre appareils |

**Quand** : en priorité pour les administrateurs du fournisseur d'identité, du MDM et de la messagerie, puis pour tous. **Comment** : j'inscris d'abord deux méthodes résistantes par administrateur, puis j'active une règle qui refuse les méthodes faibles pour les applications sensibles, puis pour tous, groupe par groupe.

**Risques.** Une personne qui perd sa seule clé est bloquée : j'impose deux méthodes inscrites et une procédure de récupération vérifiée par le manager ou en visio avec pièce d'identité, jamais par simple appel au support (c'est exactement ce que visent les attaques par <span class="term" data-term="social-engineering">ingénierie sociale</span>, voir [Ingénierie sociale](cybersecurite.md#ingenierie-sociale)).

:material-book-open-variant: Doc de référence : [CISA, « Implementing Phishing-Resistant MFA »](https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf) (octobre 2022) ; [W3C, Web Authentication Level 2](https://www.w3.org/TR/webauthn-2/) (avril 2021) ; [passkeys.dev](https://passkeys.dev/) (consultée en novembre 2026)
{ .doc-ref }

### Idée reçue : changer son mot de passe tous les 90 jours
<span class="pill pill-status pill-status-obsolete" title="Abandonné par le NIST SP 800-63B : changer le mot de passe seulement en cas de compromission, pas à date fixe">Obsolète · 11/2026</span>

Beaucoup de politiques imposent encore un changement de mot de passe tous les 90 jours. Le NIST SP 800-63B (révision 3 en 2017, confirmé par la révision 4 en 2025) demande de ne plus le faire : les gens passent de `Automne2026!` à `Hiver2026!`, ce qui n'arrête aucun attaquant. La règle actuelle : un mot de passe long, vérifié contre une liste de mots de passe déjà fuités, changé seulement s'il a été compromis, et surtout une MFA résistante au phishing.

:material-book-open-variant: Doc de référence : [NIST SP 800-63B-4, Authentication and Authenticator Management](https://csrc.nist.gov/pubs/sp/800/63/b/4/final) (2025)
{ .doc-ref }

### Joiner, mover, leaver : le cycle de vie piloté par le SIRH
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le <span class="term" data-term="hris">SIRH</span> est la <span class="term" data-term="source-of-truth">source de vérité</span> : c'est la RH qui sait qu'une personne arrive, change d'équipe ou part. Si le support crée les comptes à partir d'un message reçu sur la messagerie, il y aura toujours un oubli. Le principe : le SIRH envoie les événements au fournisseur d'identité, qui en déduit les groupes, qui en déduisent les applications et les licences.

```mermaid
sequenceDiagram
    participant H as SIRH
    participant I as Fournisseur d'identité
    participant A as Applications (SCIM)
    participant M as MDM
    H->>I: arrivée de ada, team-core, début le 2 novembre
    I->>I: crée le compte, applique les règles de groupe
    I->>A: crée les comptes et les licences de team-core
    I->>M: ada est l'utilisatrice attendue du portable n° de série C02X
    H->>I: grace part le 30 novembre à 18 h
    I->>I: suspend le compte, révoque les sessions
    I->>A: désactive les comptes
    I->>M: verrouille le portable, prépare sa réinitialisation
```

``` { .text .ex-illus title="Illustration · le cycle de vie de deux comptes" }
joiner (ada, arrivée le lundi 2 novembre)
  J-10  la RH saisit l'arrivée dans le SIRH : équipe team-core, manager grace
  J-10  le fournisseur d'identité crée le compte, désactivé jusqu'à J0
  J-7   le portable est commandé, rattaché à l'enrôlement automatique
  J-1   le compte s'active à 18 h ; groupes et applications de team-core créés
  J0    ada allume le portable, se connecte, tout est prêt à 9 h

mover (ada passe dans team-data le 1er mars)
  J0    le SIRH change l'équipe ; le groupe team-core est retiré, team-data ajouté
  J0    les accès propres à team-core sont retirés le jour même, pas « plus tard »

leaver (grace, départ le 30 novembre à 18 h)
  J0 18:00  compte suspendu, sessions et jetons révoqués
  J0 18:05  comptes des applications désactivés par SCIM (licences libérées là où l'application le fait)
  J0 18:10  portable verrouillé à distance s'il n'est pas rendu
  J+1       transfert des fichiers et de la boîte mail au manager
  J+30      suppression ou archivage selon la durée de conservation
```

Le **mover** est le cas le plus souvent raté : on ajoute les nouveaux accès et on oublie d'enlever les anciens. Après trois changements d'équipe, une personne cumule les droits de trois équipes. C'est l'accumulation de droits, l'inverse du <span class="term" data-term="least-privilege">moindre privilège</span>.

**Risques.** Si le SIRH est en retard (départ saisi une semaine après), toute l'automatisation l'est aussi : je fixe avec la RH un délai de saisie, et je garde un geste manuel d'urgence pour un départ immédiat. Un champ mal rempli dans le SIRH (équipe vide) peut retirer tous les accès d'une personne : j'ajoute une règle de sécurité qui bloque un changement touchant plus de N groupes et demande une validation humaine. Les prestataires et stagiaires sont souvent hors du SIRH : je leur donne une source de vérité à eux, avec une date de fin obligatoire.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « Plan an HR-driven provisioning » (Entra ID)](https://learn.microsoft.com/en-us/entra/identity/app-provisioning/plan-cloud-hr-provision) (consultée en novembre 2026)
{ .doc-ref }

### Groupes, rôles et revues d'accès
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Je ne donne jamais un accès à une personne directement : je le donne à un groupe, et la personne est dans le groupe parce qu'un attribut du SIRH l'y place (équipe, métier, pays). C'est le modèle <span class="term" data-term="rbac">RBAC</span>, détaillé dans [Modéliser les droits](securite.md#modeliser-les-droits-rbac-abac-rebac). Deux sortes de groupes :

| Sorte de groupe | Qui décide d'y être | Exemple |
|---|---|---|
| groupe calculé (par règle) | un attribut du SIRH | `team-core` : toutes les personnes dont l'équipe est team-core |
| groupe sur demande | une demande validée par le propriétaire de l'accès | `finance-export` : accès en écriture à l'outil de comptabilité, validé par le responsable financier |

Les groupes sur demande grossissent et ne maigrissent jamais. La <span class="term" data-term="access-review">revue d'accès</span> corrige cela : à intervalle fixe, le propriétaire de chaque accès sensible reçoit la liste des membres et confirme ou retire chaque ligne. ISO 27001 et SOC 2 demandent d'en garder la preuve.

``` { .text .ex-illus title="Illustration · campagne de revue trimestrielle" }
campagne T4 2026, accès « finance-export », propriétaire : responsable financier
  ada      membre depuis 2026-03, dernière connexion il y a 3 jours     confirmé
  grace    membre depuis 2025-01, dernière connexion il y a 140 jours   retiré
  bot-erp  compte de service, propriétaire team-core                   confirmé, à revoir en T1
résultat : 1 accès retiré, preuve exportée au format CSV pour l'audit
```

**Risques.** Une revue de 400 lignes envoyée à un manager se termine par « tout confirmer ». Je montre la dernière connexion, je pré-coche le retrait des accès inutilisés depuis 90 jours (exemple), et je réserve la revue aux accès sensibles.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « What are access reviews? » (Entra ID Governance)](https://learn.microsoft.com/en-us/entra/id-governance/access-reviews-overview) (consultée en novembre 2026)
{ .doc-ref }

### Comptes de secours (break-glass)
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un jour, une règle d'accès conditionnel mal écrite bloque tout le monde, administrateurs compris, ou le service de MFA est en panne. Un <span class="term" data-term="break-glass-account">compte de secours</span> (*break-glass*, « briser la vitre ») est un compte administrateur exclu de ces règles, gardé sous clé, qui sert uniquement à réparer.

``` { .text .ex-illus title="Illustration · règles d'un compte de secours" }
- deux comptes, pas un : si l'un est bloqué, l'autre reste
- pas rattachés à une personne ni au SIRH ; domaine d'origine du fournisseur, pas la fédération
- exclus des règles d'accès conditionnel, protégés par des clés FIDO2 rangées dans un coffre
- toute connexion déclenche une alerte immédiate à l'équipe sécurité
- testés chaque trimestre : connexion, vérification, alerte reçue, compte-rendu
```

**Risques.** Un compte de secours jamais testé ne marche pas le jour où il sert ; un compte de secours sans alerte est une porte dérobée. Je le teste à date fixe et je vérifie que l'alerte part.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « Manage emergency access admin accounts »](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/security-emergency-access) (consultée en novembre 2026)
{ .doc-ref }

### Compte compromis : contenir, puis enquêter
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un mardi à 2 h du matin, le fournisseur d'identité signale une connexion au compte de grace depuis un pays où elle ne travaille pas, juste après vingt notifications MFA refusées puis une acceptée : c'est la <span class="term" data-term="mfa-fatigue">fatigue de MFA</span>. Son mot de passe a sans doute été volé. Changer le mot de passe ne suffit pas : les sessions déjà ouvertes, les jetons accordés à des applications et une règle de transfert de mails créée par l'attaquant survivent à ce changement. L'ordre est toujours le même : contenir, préserver les preuves, mesurer l'étendue, rétablir, apprendre. Les rôles, la communication et le postmortem suivent [Le cycle de vie d'un incident](incidents.md#le-cycle-de-vie-dun-incident).

| Signal | Ce qu'il suggère |
|---|---|
| <span class="term" data-term="impossible-travel">voyage impossible</span> : deux connexions à 30 minutes d'écart depuis deux continents | mot de passe ou session volés |
| rafale de notifications MFA refusées, puis une acceptée | fatigue de MFA, la personne a cliqué pour faire cesser les alertes |
| nouvelle règle de transfert des mails vers une adresse extérieure | copie discrète de la boîte, souvent avant une fraude au virement |
| <span class="term" data-term="oauth-consent">consentement OAuth</span> accordé à une application inconnue qui lit la boîte mail | un accès qui survit au changement de mot de passe |

``` { .text .ex-illus title="Illustration · la première heure, dans l'ordre" }
contenir
  T+0     suspendre le compte, sans le supprimer : journaux et fichiers restent consultables
  T+5     révoquer les sessions et les jetons de rafraîchissement (fournisseur d'identité et suite)
  T+10    retirer les méthodes de MFA inscrites récemment et les autorisations OAuth de la nuit
  T+15    supprimer les règles de transfert et de redirection de la boîte mail
préserver
  T+20    exporter les journaux d'audit (connexions, mails, partages) avant qu'ils n'expirent
mesurer l'étendue
  T+30    lister ce qui a été lu, partagé ou envoyé depuis la première connexion suspecte
rétablir
  T+60    nouveau mot de passe, MFA résistante au phishing inscrite en visio avec pièce d'identité
```

**Quand** : dès qu'un signal sérieux arrive, sans attendre d'être sûr : suspendre un compte sain coûte une heure de travail, laisser un compte volé ouvert coûte bien plus. **Risques.** Supprimer le compte efface des preuves et casse le partage des fichiers : je suspends. Prévenir grace par mail sur la boîte compromise prévient aussi l'attaquant : je l'appelle, ou je passe par son manager. Agir seul abîme les preuves : l'équipe sécurité pilote l'enquête, je fournis les actions et les journaux, en suivant un [runbook](incidents.md#runbooks-et-playbooks) écrit à l'avance.

:material-book-open-variant: Doc de référence : [NIST SP 800-61 Rev. 3, « Incident Response Recommendations and Considerations for Cybersecurity Risk Management »](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (avril 2025) ; [Microsoft Learn, « Responding to a compromised email account »](https://learn.microsoft.com/en-us/defender-office-365/responding-to-a-compromised-email-account) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un fournisseur d'identité et le SSO existent pour les principales applications, les comptes sont créés à la main |
    | N2 | le SIRH alimente le fournisseur d'identité, les groupes sont calculés par règle, SCIM crée et désactive les comptes des applications principales |
    | N3 | un départ saisi dans le SIRH coupe tous les accès sans intervention, et les méthodes de MFA faibles sont refusées par une règle |
    | N4 | l'équipe suit le délai de coupure, le nombre de comptes orphelins et la part des applications sous SSO, et les revues d'accès retirent des droits chaque trimestre |

    **Je mesure** : le délai entre l'heure de départ dans le SIRH et la dernière désactivation dans les applications (lu dans les journaux du fournisseur d'identité), et le nombre de comptes actifs dans les applications sans personne active correspondante dans le SIRH (rapprochement mensuel).

## Gestion des appareils

<a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Un portable perdu dans un train contient la boîte mail, les documents et des sessions ouvertes. Si je ne sais pas qu'il existe, je ne peux ni l'effacer ni prouver qu'il était chiffré. La gestion des appareils répond à trois questions : quels appareils existent, sont-ils configurés comme prévu, et puis-je agir dessus à distance ?

### MDM et profils de configuration
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="mdm">MDM</span> est un service avec lequel chaque appareil inscrit garde un lien : il lui envoie des réglages, des applications, des commandes (verrouiller, effacer) et reçoit en retour un inventaire (modèle, version du système, chiffrement). Sur macOS et iOS, le protocole MDM est défini par Apple et tous les éditeurs le parlent ; sur Windows, Intune utilise le protocole de gestion intégré au système.

*Jamf : concurrent de Kandji, Microsoft Intune ; complémentaire de Okta*<br>
*Microsoft Intune : concurrent de Jamf, Kandji ; complémentaire de Microsoft Entra ID, Windows Autopilot*<br>
*Kandji : concurrent de Jamf, Microsoft Intune*<br>
*JumpCloud : concurrent de Microsoft Intune, Jamf, Okta ; complémentaire de Google Workspace*
{ .tool-rel }

Certains outils réunissent l'annuaire, le SSO et le MDM dans une seule console : JumpCloud, par exemple, gère des postes macOS, Windows et Linux et sert aussi de fournisseur d'identité. C'est pratique pour un parc mixte qui tourne sur Google Workspace, sans Microsoft 365 ; en contrepartie, la gestion des Mac va souvent moins loin qu'avec un outil spécialisé comme Jamf (à vérifier selon les versions). Pour les Mac, JumpCloud reçoit les appareils comme n'importe quel MDM : c'est Apple Business Manager qui les lui envoie (voir [Enrôlement zero-touch](#enrolement-zero-touch)).

Un <span class="term" data-term="configuration-profile">profil de configuration</span> est un paquet de réglages poussé sur l'appareil : longueur minimale du code, chiffrement obligatoire, réseau Wi-Fi, certificat, extension de sécurité autorisée. L'utilisateur ne peut pas le retirer sur un appareil supervisé.

!!! noob "As noob"
    Le MDM, c'est la télécommande centrale d'un hôtel qui règle à distance le chauffage, la serrure et la télé de chaque chambre, et qui voit lesquelles ont la fenêtre ouverte. Les profils sont les réglages qu'elle envoie. La phrase à retenir : **le MDM sait quels appareils existent, les configure et peut les verrouiller à distance.**

**Risques.** Un profil faux part sur tout le parc en quelques minutes : un mauvais certificat Wi-Fi coupe le réseau à 300 personnes. Je teste chaque profil sur un groupe pilote ([Déploiement par anneaux](#deploiement-par-anneaux)). Un MDM dont le certificat de lien avec Apple expire (renouvellement annuel du certificat de notification) perd le contrôle de tous les Mac : je mets son échéance dans le calendrier de l'équipe et une alerte 30 jours avant.

:material-book-open-variant: Doc de référence : [Apple, « Apple Platform Deployment »](https://support.apple.com/guide/deployment/welcome/web) (consultée en novembre 2026) ; [Microsoft Learn, « What is Microsoft Intune? »](https://learn.microsoft.com/en-us/intune/intune-service/fundamentals/what-is-intune) (consultée en novembre 2026)
{ .doc-ref }

### Enrôlement zero-touch
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Sans automatisation, quelqu'un du support déballe chaque portable, l'installe à la main pendant deux heures et le réemballe. L'<span class="term" data-term="zero-touch-enrollment">enrôlement zero-touch</span> fait l'inverse : l'appareil est livré directement chez ada, encore sous film ; à la première connexion à internet, il découvre tout seul qu'il appartient à `acme.example` et s'inscrit au MDM.

Pour un Mac, trois outils entrent en jeu, et on les confond souvent. Chacun a un seul rôle :

| Outil | Son rôle, en une phrase | Ce qu'il ne fait pas |
|---|---|---|
| **<span class="term" data-term="apple-business-manager">Apple Business Manager</span>** (ABM) | le registre d'Apple qui dit « ce Mac appartient à acme.example, et il doit aller chez tel MDM » | il ne règle rien sur le Mac : ni Wi-Fi, ni application, ni chiffrement |
| **MDM** (Jamf, Kandji, Intune, JumpCloud...) | la télécommande qui configure le Mac, et peut le verrouiller ou l'effacer | il ne sait pas tout seul qu'un Mac neuf, encore dans son carton, appartient à l'entreprise |
| **JumpCloud** | un produit qui contient un MDM, plus l'annuaire des salariés et le SSO | il ne remplace pas ABM : c'est ABM qui lui envoie les Mac |

**Apple Business Manager, concrètement.** C'est un site web gratuit d'Apple, sur lequel l'entreprise a un compte. Dedans, il y a surtout une liste : tous les appareils Apple que l'entreprise a achetés, avec leur numéro de série. Cette liste se remplit toute seule. Quand acme.example commande 50 Mac chez Apple ou chez un revendeur agréé, en donnant son numéro de client, le revendeur ajoute les 50 numéros de série au compte ABM d'acme. L'IT n'a rien à saisir. Ensuite, l'IT fait un seul réglage : vers quel MDM envoyer ces appareils. En général, c'est une règle posée une fois pour toutes : « tous nos Mac vont chez notre MDM ».

!!! noob "As noob"
    ABM, c'est le registre des cartes grises d'une flotte de voitures de société. Il dit « la voiture AB-123-CD appartient à acme.example, et c'est tel garage qui l'entretient ». Il ne change pas une seule ampoule : c'est le garage (le MDM) qui fait l'entretien. Différence avec une vraie voiture : ici, c'est la voiture elle-même qui consulte le registre au premier démarrage, pour savoir à quel garage se présenter. **ABM dit à qui appartient le Mac et où il doit aller ; le MDM le configure.**

**L'arrivée d'ada, étape par étape.**

1. acme.example commande un MacBook pour ada chez un revendeur agréé. Le revendeur rattache son numéro de série, `C02X`, au compte ABM d'acme.
2. Dans ABM, la règle posée une fois pour toutes dit « tous nos Mac vont chez notre MDM », ici JumpCloud. `C02X` est donc attribué à JumpCloud, sans que personne de l'IT ne le touche.
3. Le Mac part, encore sous film, directement chez ada, à Bordeaux.
4. ada l'allume et se connecte à sa box. Le Mac demande à Apple : « à qui j'appartiens ? ». Apple consulte ABM et répond : « à acme.example, inscris-toi chez JumpCloud ». ada voit un écran « Gestion à distance » qui lui annonce que acme.example va configurer ce Mac.
5. Le Mac s'inscrit au MDM de JumpCloud. L'IT a réglé cette inscription pour qu'ada ne puisse pas la retirer. JumpCloud pousse le chiffrement, le Wi-Fi du bureau et les applications de l'équipe.
6. ada ouvre sa session avec son compte de l'annuaire JumpCloud, le même qui lui ouvre ensuite ses applications en SSO.

```mermaid
sequenceDiagram
    participant R as Revendeur
    participant ABM as Apple Business Manager
    participant MDM as MDM (ici JumpCloud)
    participant P as Mac de ada
    R->>ABM: numéro de série C02X rattaché à acme.example
    ABM->>MDM: C02X attribué à ce MDM
    P->>ABM: premier démarrage : à qui j'appartiens ?
    ABM-->>P: inscris-toi auprès de ce MDM
    P->>MDM: inscription supervisée, non retirable
    MDM-->>P: profils, applications, chiffrement
    P->>P: ada se connecte avec son compte de l'annuaire
```

**Avec ou sans ABM.**

| Situation | Sans ABM | Avec ABM |
|---|---|---|
| ada reçoit un Mac neuf | elle doit télécharger et installer elle-même un profil MDM, en suivant un tutoriel | le Mac s'inscrit seul au premier démarrage |
| ada veut se débarrasser des réglages de l'entreprise | elle peut supprimer le profil MDM | elle ne peut pas retirer l'inscription |
| le Mac est volé, effacé, puis rallumé par le voleur | il redémarre comme un Mac neuf, sans aucun lien avec l'entreprise | au redémarrage, il redemande à qui il appartient et se réinscrit au MDM de l'entreprise, qui peut le verrouiller |
| l'IT veut savoir combien de Mac l'entreprise possède | elle recoupe les factures à la main | la liste est dans ABM, par numéro de série |

**Et JumpCloud dans tout ça ?** ABM ne connaît pas JumpCloud en particulier. Il connaît « un serveur MDM », et l'IT y déclare celui qu'elle a choisi : JumpCloud, Jamf, Kandji ou Intune, c'est le même branchement. Si demain acme.example passe de JumpCloud à Jamf, elle change ce réglage dans ABM, et les Mac déjà en service doivent passer sur le nouveau MDM (la procédure dépend de la version de macOS, à vérifier). ABM, lui, reste. JumpCloud a une particularité : il est aussi l'annuaire et le SSO, d'où l'étape 6. Avec Jamf, l'annuaire serait ailleurs, par exemple dans Okta ou Google Workspace.

Windows et Android ont le même mécanisme, sous d'autres noms :

| Plateforme | Le registre qui dit à qui appartient l'appareil | Ce qu'il faut |
|---|---|---|
| Apple (Mac, iPhone, iPad) | Apple Business Manager (2018) avec l'Automated Device Enrollment (ex-DEP, 2014) | des appareils achetés chez Apple ou un revendeur agréé, rattachés au compte de l'entreprise par numéro de série |
| Windows | Windows Autopilot (2017) avec Intune | l'empreinte matérielle des appareils déclarée par le fabricant ou le revendeur |
| Android | zero-touch enrollment (Android Enterprise) | un revendeur partenaire qui déclare les appareils |

Version courte : **ABM dit à qui appartient le Mac et vers quel MDM l'envoyer ; le MDM le configure ; JumpCloud est un MDM qui fait aussi annuaire et SSO.**

**Risques.** Un portable acheté ailleurs (sur un site grand public) n'est pas rattaché : il faut le déclarer à la main, ce qui est plus limité. J'impose le circuit d'achat. Au départ d'un salarié, si l'appareil n'est pas libéré correctement, il reste rattaché et ne peut pas être revendu : la procédure de fin de vie fait partie du cycle.

:material-book-open-variant: Doc de référence : [Apple, « Automated Device Enrollment and device management »](https://support.apple.com/guide/deployment/automated-device-enrollment-management-dep73069dd57/web) (consultée en novembre 2026) ; [Microsoft Learn, « Overview of Windows Autopilot »](https://learn.microsoft.com/en-us/autopilot/overview) (consultée en novembre 2026)
{ .doc-ref }

### Gestion déclarative des appareils Apple
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Dans le MDM classique, le serveur envoie des ordres et interroge sans arrêt les appareils pour savoir s'ils ont changé. Avec la <span class="term" data-term="declarative-device-management">gestion déclarative</span> (*declarative device management*, présentée par Apple en 2021 et étendue au Mac en 2022), le serveur envoie un **état voulu** ; l'appareil l'applique seul, le maintient, et prévient le serveur quand son état change. C'est la même idée qu'en [Kubernetes](kubernetes.md) ou en GitOps : je décris le résultat, pas les étapes.

``` { .json .ex-ref title="Référence · déclaration de réglages du code (structure de la doc Apple, à vérifier)" }
{
  "Type": "com.apple.configuration.passcode.settings",
  "Identifier": "com.acme.example.passcode",
  "ServerToken": "2026-11-01-v3",
  "Payload": {
    "RequirePasscode": true,
    "MinimumLength": 12,
    "MaximumFailedAttempts": 10
  }
}
```

**Quand** : sur un parc Apple récent, pour les réglages et les mises à jour du système (Apple pousse ses mises à jour imposées par cette voie). **Risques.** Les éditeurs de MDM n'exposent pas encore toutes les déclarations au même rythme : je vérifie ce que mon outil supporte avant de planifier une migration.

:material-book-open-variant: Doc de référence : [Apple, « Intro to declarative device management »](https://support.apple.com/guide/deployment/intro-to-declarative-device-management-depb1bab77f8/web) (consultée en novembre 2026) ; [Apple, WWDC22, « Adopt declarative device management »](https://developer.apple.com/videos/play/wwdc2022/10046/) (2022)
{ .doc-ref }

### Linux et appareils personnels (BYOD)
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Les développeurs demandent souvent Linux. Il n'existe pas de protocole MDM unique pour Linux : je combine un outil de configuration (Ansible, ou l'agent Linux d'Intune pour certaines distributions, à vérifier), un agent d'inventaire comme [osquery](#edr-et-osquery) et le chiffrement imposé à l'installation. **Quand** : je l'accepte si je sais prouver les mêmes contrôles (chiffrement, mises à jour, écran verrouillé) ; sinon je propose un Mac ou un environnement de développement distant.

Le <span class="term" data-term="byod">BYOD</span> (*Bring Your Own Device*) est l'usage d'un appareil personnel pour le travail, le plus souvent un téléphone. Je ne prends pas le contrôle complet d'un téléphone personnel : j'utilise un mode d'inscription qui sépare les données de l'entreprise (Apple User Enrollment, profil professionnel Android). Ce qui peut être effacé sans toucher aux données personnelles dépend du système, du mode d'inscription et des capacités du MDM : je le vérifie avant de le promettre aux salariés. Sur un ordinateur personnel, cette séparation n'existe souvent pas ; je donne alors l'accès par le navigateur, avec des droits réduits, ou par un poste virtuel.

**Risques.** Un MDM complet sur un appareil personnel donne à l'entreprise des données privées (applications installées, localisation selon les cas) et pose un problème de RGPD et de confiance. Un BYOD sans aucun contrôle laisse les documents de l'entreprise sur un téléphone non verrouillé. La voie médiane : séparation des données, et accès conditionnel qui refuse les applications sensibles aux appareils non conformes.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « Linux device management in Intune »](https://learn.microsoft.com/en-us/intune/intune-service/fundamentals/deployment-guide-platform-linux) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un inventaire des appareils existe, même dans un tableur, et la plupart sont inscrits au MDM |
    | N2 | tout nouvel appareil passe par l'enrôlement zero-touch ; les profils sont les mêmes pour tout un groupe |
    | N3 | un appareil qui sort de la conformité (MDM retiré, disque non chiffré) perd automatiquement l'accès aux applications sensibles |
    | N4 | l'équipe suit le temps d'installation d'un poste, la part d'appareils conformes et le délai d'application d'un profil, et choisit ses chantiers d'après ces chiffres |

    **Je mesure** : la part des appareils actifs inscrits au MDM et conformes (lue dans le MDM), et le temps entre la première mise sous tension et un poste prêt (lu dans les journaux d'enrôlement).

## Sécurité des postes

<a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a>

Le poste de travail est la porte d'entrée la plus fréquente d'une attaque : une pièce jointe ouverte, une extension de navigateur douteuse, un système pas à jour. Cette section couvre ce que j'impose sur chaque poste et comment je le vérifie.

### Chiffrement du disque
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le <span class="term" data-term="disk-encryption">chiffrement du disque</span> rend le contenu illisible sans le mot de passe de session ou la puce de sécurité : un portable volé ne livre rien. FileVault sur macOS, BitLocker sur Windows, LUKS sur Linux. Le MDM l'active et récupère la **clé de récupération**, gardée dans le MDM, pour débloquer un poste dont l'utilisateur a oublié son mot de passe.

**Risques.** Une clé de récupération non séquestrée transforme un oubli de mot de passe en perte des données locales. Une clé consultable par tout le support devient une faille : je limite qui la lit et je journalise chaque lecture.

:material-book-open-variant: Doc de référence : [Apple, « Intro to FileVault »](https://support.apple.com/guide/deployment/intro-to-filevault-dep82064ec40/web) (consultée en novembre 2026) ; [Microsoft Learn, « BitLocker overview »](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/) (consultée en novembre 2026)
{ .doc-ref }

### Correctifs : cadence et délais
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La <span class="term" data-term="patch-management">gestion des correctifs</span> fixe en combien de temps une mise à jour du système, du navigateur ou d'une application arrive sur tous les postes. Un correctif de sécurité qui attend que l'utilisateur clique sur « plus tard » pendant trois semaines laisse une faille connue ouverte. Le NIST SP 800-40 (révision 4, avril 2022) recommande de traiter les correctifs comme une maintenance préventive planifiée, avec des délais différents selon le risque.

| Type de correctif | Délai d'exemple | Comment |
|---|---|---|
| faille activement exploitée (dans le catalogue KEV de la CISA) | 48 h | déploiement accéléré, redémarrage imposé avec préavis |
| mise à jour de sécurité ordinaire | 14 jours | anneaux, puis échéance avec redémarrage imposé |
| version majeure du système | 60 à 90 jours | pilote, vérification des applications métier, puis anneaux |

[À prendre avec précaution : délais d'exemple, à fixer avec l'équipe sécurité selon le risque]

**Risques.** Imposer un redémarrage en pleine visio client fâche tout le monde et pousse à contourner : je préviens, je laisse une fenêtre et un nombre limité de reports. Ne jamais imposer laisse 10 % du parc des mois en retard : je mesure la part des postes à jour à J+14.

:material-book-open-variant: Doc de référence : [NIST SP 800-40 Rev. 4, « Guide to Enterprise Patch Management Planning »](https://csrc.nist.gov/pubs/sp/800/40/r4/final) (avril 2022) ; [CISA, Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) (consultée en novembre 2026)
{ .doc-ref }

### EDR et osquery
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un <span class="term" data-term="edr">EDR</span> (*Endpoint Detection and Response*) est un agent installé sur chaque poste qui observe les processus, les fichiers et les connexions, détecte un comportement d'attaque (un document Word qui lance PowerShell, par exemple) et permet d'isoler le poste du réseau. Il succède à l'antivirus classique, qui ne reconnaissait que des signatures connues. Les alertes partent en général vers le <span class="term" data-term="siem">SIEM</span> de l'équipe sécurité ([SIEM](securite.md#siem-centraliser-et-correler-les-journaux-de-securite)).

<span class="term" data-term="osquery">osquery</span> (publié en open source par Facebook en octobre 2014, confié à la Linux Foundation en 2019) répond à une autre question : **dans quel état est mon parc ?** Il expose le système d'exploitation comme une base SQL : processus, applications installées, utilisateurs, chiffrement. Un outil comme Fleet envoie la même requête à des milliers de postes.

*osquery : complémentaire de Fleet, des EDR, des MDM*<br>
*Fleet : complémentaire de osquery ; concurrent en partie de Jamf, Intune pour l'inventaire*
{ .tool-rel }

``` { .sql .ex-ref title="Référence · osquery, postes dont le disque n'est pas chiffré" }
-- Exemple : volumes non chiffrés (macOS et Linux)
SELECT name, type, encrypted
FROM disk_encryption
WHERE encrypted = 0;
```

``` { .sql .ex-ref title="Référence · osquery, version du système et du navigateur" }
-- Exemple : version du système
SELECT name, version, build FROM os_version;

-- Exemple : version de Google Chrome installée (macOS)
SELECT name, bundle_short_version
FROM apps
WHERE bundle_identifier = 'com.google.Chrome';
```

**Quand** : osquery pour l'inventaire et la conformité (« combien de postes ont encore la version vulnérable ? »), l'EDR pour détecter et répondre à une attaque. Les deux se complètent. **Risques.** Un agent de plus sur chaque poste consomme de la batterie et du processeur, et un EDR mal réglé bloque les outils des développeurs (compilateurs, conteneurs) : je teste avec un groupe de développeurs avant de généraliser. Ces outils voient beaucoup de choses sur l'activité des salariés : je fixe par écrit ce qui est collecté et qui le lit (voir [RGPD](#conformite-et-preuves)).

:material-book-open-variant: Doc de référence : [osquery, documentation](https://osquery.readthedocs.io/en/stable/) (consultée en novembre 2026) ; [Facebook Engineering, « Introducing osquery »](https://engineering.fb.com/2014/10/29/security/introducing-osquery/) (octobre 2014)
{ .doc-ref }

### Référentiels CIS et droits administrateur
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Je ne réinvente pas la liste des réglages de sécurité : les <span class="term" data-term="cis-benchmark">CIS Benchmarks</span> (Center for Internet Security) donnent, pour macOS, Windows, Linux et les navigateurs, des centaines de réglages recommandés, en deux niveaux (niveau 1 raisonnable pour tous, niveau 2 plus strict). Je pars du niveau 1, j'écarte par écrit ce qui casse un usage réel, et je vérifie la conformité avec le MDM ou osquery.

Les <span class="term" data-term="local-admin-rights">droits administrateur locaux</span> permettent d'installer n'importe quoi et de désactiver les protections. Les retirer à tous casse le travail des développeurs ; les laisser à tous annule une bonne partie des contrôles. Les options :

| Situation | Choix |
|---|---|
| un salarié du commercial installe des applications une fois par trimestre, comme un nouvel outil de visio | pas de droits admin, un catalogue d'applications en libre-service dans le MDM |
| un développeur installe des outils en ligne de commande plusieurs fois par semaine | droits admin temporaires à la demande, journalisés (par exemple 30 minutes) |
| une équipe a besoin de réglages système profonds, comme des pilotes ou des machines virtuelles | droits admin permanents, avec EDR et justification écrite revue chaque année |

**Risques.** Un référentiel appliqué en entier sans test bloque des usages légitimes (partage d'écran, Bluetooth pour un casque) et pousse au contournement. Des droits admin temporaires sans journal ne sont qu'une formalité.

:material-book-open-variant: Doc de référence : [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks) (consultée en novembre 2026)
{ .doc-ref }

### Confiance de l'appareil et accès conditionnel
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le modèle ancien disait : « dans le bureau ou sur le VPN, je te fais confiance ». En 2014, Google publie BeyondCorp (Rory Ward et Betsy Beyer, « BeyondCorp: A New Approach to Enterprise Security », ;login:, décembre 2014) : l'accès à une application dépend de **qui** je suis et de **l'état de l'appareil** que j'utilise, pas du réseau où je me trouve. C'est l'application aux salariés du [zero trust](securite.md#zero-trust-et-identite-entre-services).

La <span class="term" data-term="device-trust">confiance de l'appareil</span> est la preuve qu'un appareil est géré et conforme (inscrit au MDM, chiffré, à jour, EDR actif). L'<span class="term" data-term="conditional-access">accès conditionnel</span> est la règle évaluée à chaque connexion par le fournisseur d'identité, qui combine la personne, l'appareil, l'application et le risque.

Le classique à éviter : la confiance par le réseau. Un portable infecté branché au bureau a les mêmes droits qu'un poste sain.

``` { .yaml .ex-bad title="À éviter" }
# À éviter : la confiance vient du réseau
policy: finance-app
allow:
  - source_network: 10.20.0.0/16   # le réseau du bureau ou du VPN
```

La version recommandée évalue la personne et l'appareil à chaque connexion, où qu'elle soit.

``` { .yaml .ex-good title="Recommandé" }
# Bien : la confiance vient de la personne et de l'appareil
policy: finance-app
allow:
  - groups: [finance]
    mfa: phishing_resistant
    device:
      managed: true
      disk_encrypted: true
      os_patch_age_days_max: 30
otherwise: deny
```

```mermaid
flowchart LR
    U["ada ouvre l'appli finance"] --> I{"Fournisseur d'identité"}
    I -- "groupe finance ?" --> G{"oui"}
    G -- "MFA résistante ?" --> M{"oui"}
    M -- "appareil géré, chiffré, à jour ?" --> D{"état transmis par le MDM"}
    D -- "conforme" --> OK["accès accordé"]
    D -- "non conforme" --> KO["accès refusé, lien vers la procédure de mise en conformité"]
```

!!! noob "As noob"
    Avant, il suffisait d'être entré dans l'immeuble pour ouvrir toutes les portes. Avec l'accès conditionnel, chaque porte vérifie mon badge **et** regarde si je porte l'équipement de sécurité demandé pour cette pièce, même si je suis déjà à l'intérieur. La phrase à retenir : **l'accès dépend de qui je suis et de l'état de mon appareil, pas du réseau.**

**Risques.** Une règle trop stricte appliquée d'un coup bloque toute l'entreprise un lundi matin : je l'active d'abord en mode « rapport seulement », je lis qui aurait été bloqué, puis je l'applique par groupes, en gardant les [comptes de secours](#comptes-de-secours-break-glass) hors de la règle. Un message de refus sans explication génère des centaines de tickets : il dit quoi faire.

:material-book-open-variant: Doc de référence : [Rory Ward et Betsy Beyer, « BeyondCorp: A New Approach to Enterprise Security »](https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/) (;login:, décembre 2014) ; [Microsoft Learn, « What is Conditional Access? »](https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | le chiffrement est activé et un antivirus ou EDR est installé sur la plupart des postes |
    | N2 | chiffrement, EDR et cadence de correctifs sont imposés par le MDM ; un référentiel CIS de niveau 1 est appliqué avec ses exceptions écrites |
    | N3 | un poste non conforme perd seul l'accès aux applications sensibles par l'accès conditionnel |
    | N4 | l'équipe suit la part de postes à jour à J+14, la part de postes conformes et le délai de correction des failles exploitées, et ajuste les règles d'après ces chiffres |

    **Je mesure** : la part des postes avec le dernier correctif de sécurité 14 jours après sa sortie (lue dans le MDM ou osquery), et le nombre de connexions refusées pour appareil non conforme (lu dans les journaux du fournisseur d'identité).

## Workplace as code et automatisation

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Si la configuration du fournisseur d'identité et du MDM ne vit que dans des consoles web, personne ne sait qui a changé quoi, et une erreur de clic ne se relit pas. Le **workplace as code** applique l'<span class="term" data-term="infrastructure-as-code">infrastructure as code</span> à l'IT interne : groupes, règles, applications et profils sont décrits dans des fichiers versionnés, relus en merge request et appliqués par un outil.

### La configuration dans Git
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Les fournisseurs d'identité et plusieurs MDM ont un fournisseur Terraform (Okta, Microsoft Entra ID avec le fournisseur `azuread`) ou un format déclaratif propre (Fleet pour osquery). Le fournisseur Terraform `hashicorp/googleworkspace` est archivé (vérifié en novembre 2026) : pour Google Workspace, je vérifie l'état des fournisseurs communautaires ou je passe par l'API Admin SDK.

*Terraform : concurrent de OpenTofu, Pulumi ; concurrent en partie de Crossplane ; complémentaire de Terragrunt, Packer, Ansible*
{ .tool-rel }

Le classique : des membres ajoutés un par un, à la main, et jamais retirés.

``` { .hcl .ex-bad title="À éviter" }
# À éviter : des personnes listées à la main dans le groupe
resource "okta_group" "team_core" {
  name = "team-core"
}

resource "okta_group_memberships" "team_core" {
  group_id = okta_group.team_core.id
  users    = ["00u1ada", "00u2grace", "00u3leo"]
}
```

Quand ada change d'équipe, personne ne pense à modifier cette liste : elle garde l'accès. La version recommandée calcule l'appartenance à partir d'un attribut venu du SIRH.

``` { .hcl .ex-good title="Recommandé" }
# Bien : le groupe se remplit à partir de l'équipe connue du SIRH
resource "okta_group" "team_core" {
  name        = "team-core"
  description = "Membres de team-core, calculé depuis le SIRH"
}

# Bien : une règle, pas une liste de personnes
resource "okta_group_rule" "team_core_from_hris" {
  name              = "team-core-from-hris"
  status            = "ACTIVE"
  group_assignments = [okta_group.team_core.id]
  expression_type   = "urn:okta:expression:1.0"
  expression_value  = "user.department==\"team-core\""
}
```

Chaque changement passe par une merge request : la CI lance `terraform plan`, un collègue relit le plan (« 1 groupe ajouté, 0 détruit »), la fusion applique. Je garde aussi une vérification de <span class="term" data-term="configuration-drift">dérive</span> planifiée : un `plan` chaque nuit qui signale les changements faits à la main dans la console. Avant la production, j'applique le changement dans une organisation de test du fournisseur d'identité, peuplée de comptes fictifs (Okta et Entra ID en proposent, conditions selon la licence, à vérifier) : une règle de groupe fausse s'y voit sans toucher personne.

**Risques.** Un `terraform destroy` ou une ressource renommée peut supprimer un groupe et retirer d'un coup l'accès de toute une équipe : j'ajoute `prevent_destroy` sur les ressources critiques et je lis le plan en revue. Le jeton d'API de Terraform est un super-administrateur : je le range dans un [gestionnaire de secrets](securite.md#gestionnaires-de-secrets-pour-les-machines-et-pour-les-humains), avec des droits limités aux objets gérés.

:material-book-open-variant: Doc de référence : [Terraform Registry, fournisseur Okta](https://registry.terraform.io/providers/okta/okta/latest/docs) (consultée en novembre 2026) ; [Okta Expression Language](https://developer.okta.com/docs/reference/okta-expression-language/) (consultée en novembre 2026)
{ .doc-ref }

### Scripts sur les API d'administration
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Tout ne se décrit pas en état voulu : un départ est une suite d'actions dans un ordre précis. J'écris alors un script contre les <span class="term" data-term="admin-api">API d'administration</span> : l'API du fournisseur d'identité, Microsoft Graph pour Microsoft 365, l'Admin SDK pour Google Workspace. Exemple de départ, avec un client fictif `workplace` qui enveloppe ces API.

Le classique : désactiver le compte et s'arrêter là.

``` { .python .ex-bad title="À éviter" }
# À éviter : désactiver le compte et considérer que c'est fini
def offboard(email: str) -> None:
    workplace.idp.deactivate_user(email)
```

Les sessions déjà ouvertes dans les applications restent valides jusqu'à leur expiration, parfois des jours ; les applications sans SSO gardent leur compte local ; les fichiers de grace deviennent orphelins. La version recommandée suit un ordre et garde une trace.

``` { .python .ex-good title="Recommandé" }
# Bien : un départ complet, dans l'ordre, journalisé
def offboard(email: str, manager: str) -> None:
    user = workplace.idp.get_user(email)
    workplace.idp.suspend_user(user.id)
    workplace.idp.revoke_sessions(user.id, include_oauth_tokens=True)
    workplace.mdm.lock_devices(owner=email)
    workplace.mail.transfer_mailbox(email, to=manager)
    workplace.drive.transfer_files(email, to=manager)
    for app in workplace.inventory.apps_without_sso(email):
        workplace.tickets.open(f"Fermer le compte local de {email} dans {app}")
    workplace.audit.record("offboarding", user=email, by="offboarding-bot")
```

**Risques.** Un script lancé sur la mauvaise adresse supprime le compte de la mauvaise personne : il prend son entrée du SIRH, pas d'un copier-coller, et suspend avant de supprimer. Un script qui s'arrête à mi-chemin laisse un état partiel : chaque étape est rejouable sans effet de bord (idempotente) et l'échec ouvre un ticket. Avant la première exécution réelle, je le lance en <span class="term" data-term="dry-run">mode simulation</span> (*dry-run*) : il affiche chaque action qu'il ferait, sans rien modifier, et un collègue relit cette liste.

:material-book-open-variant: Doc de référence : [Microsoft Graph, vue d'ensemble](https://learn.microsoft.com/en-us/graph/overview) (consultée en novembre 2026) ; [Google, Admin SDK Directory API](https://developers.google.com/workspace/admin/directory/reference/rest) (consultée en novembre 2026) ; [Okta, API User Sessions](https://developer.okta.com/docs/api/openapi/okta-management/management/tag/UserSessions/) (consultée en novembre 2026)
{ .doc-ref }

### Workflows no-code et low-code
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

*n8n : concurrent de Zapier, Make, Okta Workflows ; complémentaire de Terraform*
{ .tool-rel }

Beaucoup d'automatisations de l'IT interne relient des outils qui ont tous une API : un formulaire du portail, une validation dans le chat, l'ajout à un groupe, la fermeture du ticket. Un outil de <span class="term" data-term="workflow-automation">workflow</span> no-code ou low-code (n8n, Zapier, Make, Okta Workflows) les enchaîne en blocs visuels, avec un peu de code quand il le faut. Le détail de n8n est dans [n8n : l'automatisation sans (presque) coder](outils.md#n8n-lautomatisation-sans-presque-coder).

```mermaid
flowchart LR
    F["Portail<br/>ada demande Figma"] --> L["Chercher le propriétaire<br/>de l'accès"]
    L --> A{"Validation dans le chat<br/>par grace"}
    A -- "approuvé" --> G["Ajouter ada au groupe<br/>figma-users"]
    A -- "refusé" --> R["Réponse à ada<br/>avec la raison"]
    G --> T["Fermer le ticket<br/>et journaliser"]
    R --> T
```

| Je veux... | J'utilise |
|---|---|
| enchaîner quelques API en réponse à un événement (un formulaire, un ticket), avec une validation humaine | un workflow no-code ou low-code |
| décrire un état voulu (les groupes, les règles d'accès) relu en merge request | Terraform ([La configuration dans Git](#la-configuration-dans-git)) |
| une suite d'actions sensibles dans un ordre précis, testée et rejouable, comme un départ | un script versionné ([Scripts sur les API d'administration](#scripts-sur-les-api-dadministration)) |

**Quand** : pour les demandes fréquentes et simples que le tri des tickets a fait ressortir ([Files de tickets](#files-de-tickets-portail-en-libre-service-et-base-de-connaissances)). **Pourquoi** : le helpdesk peut lire et parfois modifier le workflow sans être développeur, et le gain arrive en jours. **Comment** : un compte de service par workflow avec les seuls droits nécessaires, chaque exécution journalisée, le workflow exporté en JSON dans Git quand l'outil le permet.

**Risques.** Un workflow branché avec un compte super-administrateur devient la porte d'entrée la plus puissante de l'entreprise, sans revue : je lui donne un rôle limité (gérer les membres de quelques groupes). Des dizaines de workflows créés à la main par plusieurs personnes deviennent un shadow IT interne : chacun a un propriétaire, une description et une revue annuelle.

:material-book-open-variant: Doc de référence : [n8n, documentation](https://docs.n8n.io/) (consultée en novembre 2026)
{ .doc-ref }

### PowerShell, Microsoft Graph et GAM
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

*GAM : complémentaire de Google Workspace, Admin SDK*
{ .tool-rel }

Sur un parc Windows ou Microsoft 365, l'outil de script naturel est <span class="term" data-term="powershell">PowerShell</span>, avec le module Microsoft Graph PowerShell qui enveloppe l'API Graph. Côté Google Workspace, l'outil en ligne de commande open source GAM fait la même chose sur l'Admin SDK (par exemple `gam update user grace@acme.example suspended on`, syntaxe à vérifier selon la version).

À éviter : désactiver le compte et s'arrêter là, sans simulation ni trace, comme dans l'exemple Python de [Scripts sur les API d'administration](#scripts-sur-les-api-dadministration). Les sessions déjà ouvertes restent valides.

``` { .powershell .ex-bad title="À éviter" }
# À éviter : désactiver sans révoquer les sessions, sans simulation, sans journal
Update-MgUser -UserId "grace@acme.example" -AccountEnabled:$false
```

``` { .powershell .ex-good title="Recommandé · Disable-Leaver.ps1" }
# Bien : -WhatIf affiche chaque action sans rien modifier, et chaque étape est journalisée
function Disable-Leaver {
    [CmdletBinding(SupportsShouldProcess)]
    param([Parameter(Mandatory)][string]$UserPrincipalName)

    Connect-MgGraph -Scopes "User.ReadWrite.All" -NoWelcome
    $user = Get-MgUser -UserId $UserPrincipalName -ErrorAction Stop

    if ($PSCmdlet.ShouldProcess($user.UserPrincipalName, "Désactiver et révoquer les sessions")) {
        Update-MgUser -UserId $user.Id -AccountEnabled:$false
        Revoke-MgUserSignInSession -UserId $user.Id | Out-Null
        Write-Information "offboarding $($user.UserPrincipalName) par $env:USERNAME" -InformationAction Continue
    }
}

# Exemple : d'abord la simulation, relue par un collègue, puis l'exécution réelle
Disable-Leaver -UserPrincipalName "grace@acme.example" -WhatIf
```

**Risques.** Un script qui demande des droits larges (`Directory.ReadWrite.All`) « pour être tranquille » peut tout casser au moindre bug : je demande la portée la plus étroite qui suffit. Un script lancé depuis le poste d'un administrateur avec ses propres droits ne laisse pas de trace claire de qui a fait quoi : en production, il tourne avec une identité de service et un journal.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « Microsoft Graph PowerShell overview »](https://learn.microsoft.com/en-us/powershell/microsoftgraph/overview) (consultée en novembre 2026) ; [GAM, dépôt GitHub](https://github.com/GAM-team/GAM) (consultée en novembre 2026)
{ .doc-ref }

### Déploiement par anneaux
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un changement de configuration sur 300 postes ou 300 comptes a le même risque qu'une mise en production : si c'est faux, tout le monde est touché. Je l'applique par <span class="term" data-term="rollout-ring">anneaux</span> : l'équipe IT d'abord, puis des volontaires, puis le reste, avec un temps d'observation entre chaque. C'est le [déploiement progressif](livraison.md#deploiement-progressif) appliqué aux postes ; Microsoft utilise le même mot pour les mises à jour Windows.

``` { .yaml .ex-illus title="Illustration · plan d'anneaux pour un nouveau profil de sécurité" }
change: profil « pare-feu activé, blocage des connexions entrantes »
rings:
  - name: ring-0-it          # l'équipe IT, 8 postes
    wait: 2 jours
    stop_if: plus de 1 ticket lié
  - name: ring-1-volunteers  # volontaires de chaque service, 30 postes
    wait: 3 jours
    stop_if: plus de 2 tickets liés ou un outil métier cassé
  - name: ring-2-broad       # 50 % du parc
    wait: 2 jours
    stop_if: hausse des tickets de plus de 20 % sur la catégorie réseau
  - name: ring-3-all         # le reste
rollback: retirer le profil du groupe concerné dans le MDM
```

```mermaid
flowchart LR
    R0["Anneau 0<br/>équipe IT"] -- "2 jours sans incident" --> R1["Anneau 1<br/>volontaires"]
    R1 -- "3 jours sans incident" --> R2["Anneau 2<br/>50 % du parc"]
    R2 -- "2 jours sans incident" --> R3["Anneau 3<br/>tout le parc"]
    R1 -- "seuil dépassé" --> RB["Retour arrière"]
    R2 -- "seuil dépassé" --> RB
```

**Risques.** Un anneau pilote qui ne contient que l'IT ne représente pas les usages réels (la compta, le design, les commerciaux en déplacement) : j'y mets un volontaire par service. Un pilote sans critère d'arrêt écrit avant ne s'arrête jamais.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « Windows Autopatch overview »](https://learn.microsoft.com/en-us/windows/deployment/windows-autopatch/overview/windows-autopatch-overview) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les changements de configuration sont notés quelque part, même après coup |
    | N2 | groupes, règles et profils vivent dans Git et passent par une merge request avec un plan relu |
    | N3 | une dérive faite à la main est détectée la nuit même, et chaque changement passe seul d'un anneau au suivant si aucun seuil n'est dépassé |
    | N4 | l'équipe suit la part de la configuration gérée en code, le taux de changements annulés et les tickets générés par changement |

    **Je mesure** : la part des groupes et applications du fournisseur d'identité gérés par Terraform (comparaison entre l'état Terraform et l'API), et le nombre de dérives détectées par semaine (lu dans le job de vérification nocturne).

## Outils collaboratifs et SaaS

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

La messagerie, les documents partagés, la visio et le chat sont les outils les plus utilisés de l'entreprise, et ceux où fuient le plus de données. À côté, chaque équipe achète ses propres <span class="term" data-term="saas">SaaS</span>.

### Administrer Google Workspace ou Microsoft 365
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

*Google Workspace : concurrent de Microsoft 365 ; complémentaire de Google Cloud Identity*<br>
*Microsoft 365 : concurrent de Google Workspace ; complémentaire de Microsoft Entra ID, Intune*
{ .tool-rel }

Les deux suites couvrent les mêmes besoins ; les réglages qui comptent pour un workplace engineer sont les mêmes :

| Réglage | Pourquoi | Exemple de choix |
|---|---|---|
| partage externe des documents | un lien « tout le monde avec le lien » sur un fichier de salaires est une fuite | partage externe interdit par défaut, autorisé pour certains groupes avec avertissement |
| applications tierces connectées (OAuth) | une extension « gratuite » peut demander la lecture de toute la boîte mail | liste d'applications autorisées, les autres bloquées |
| transfert automatique des mails vers l'extérieur | technique classique d'exfiltration après une compromission | interdit, alerte en cas de tentative |
| durée de conservation | obligation légale ou contentieux en cours | règles de conservation par type de contenu |
| unités organisationnelles ou groupes de réglages | les stagiaires n'ont pas les mêmes droits que les administrateurs | une unité par population, réglages hérités |

Le détail pour Google Workspace (UO, Gmail, Drive, Vault, Meet, applications tierces, durcissement) est dans [Google Workspace en profondeur](#google-workspace-en-profondeur).

**Risques.** Un réglage par défaut trop ouvert (partage public, applications tierces libres) est rarement remarqué avant l'incident. Un réglage trop fermé pousse les équipes vers des outils personnels : je ferme ce qui est dangereux, et j'offre une voie validée pour le besoin réel (un espace partagé avec un partenaire, par exemple).

:material-book-open-variant: Doc de référence : [Google, Admin SDK Directory API](https://developers.google.com/workspace/admin/directory/reference/rest) (consultée en novembre 2026) ; [Microsoft Learn, « Remove a former employee »](https://learn.microsoft.com/en-us/microsoft-365/admin/add-users/remove-former-employee) (consultée en novembre 2026)
{ .doc-ref }

### Administrer Slack
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

*Slack : concurrent de Microsoft Teams, Google Chat ; complémentaire de Okta, Google Workspace*
{ .tool-rel }

Dans beaucoup d'entreprises, le chat est devenu l'outil principal, à côté de la suite bureautique. Les réglages qui comptent ressemblent à ceux de la messagerie et des documents :

| Réglage | Pourquoi | Exemple de choix |
|---|---|---|
| connexion par SSO (SAML) | un départ coupe Slack en même temps que le reste | SSO obligatoire, plus de mot de passe Slack |
| provisioning SCIM | les comptes et les groupes suivent le fournisseur d'identité | les groupes `team-core` du fournisseur d'identité deviennent des groupes Slack |
| durée de conservation des messages | obligation légale, ou au contraire limiter ce qui est gardé | 2 ans pour les canaux publics, durée à valider avec le juridique |
| canaux partagés avec d'autres entreprises (<span class="term" data-term="slack-connect">Slack Connect</span>) | un canal partagé avec un partenaire expose les messages et les fichiers | autorisé, avec validation d'un administrateur pour chaque nouvelle organisation |
| applications installées | une application de chat peut lire tous les canaux où elle est ajoutée | installation soumise à validation, liste revue chaque trimestre |

SSO et SCIM dépendent de l'offre souscrite (à vérifier dans les conditions de Slack). Les invités (*guests*) ont des comptes distincts, limités à quelques canaux : c'est la voie à proposer aux prestataires plutôt qu'un compte de salarié.

**Risques.** Les messages privés contiennent des données RH et des secrets collés « pour aller vite » : je fixe une durée de conservation, et j'active la détection de secrets si l'offre le permet. Un canal Slack Connect oublié après la fin d'une mission laisse un partenaire lire les échanges : je revois chaque trimestre la liste des organisations connectées.

:material-book-open-variant: Doc de référence : [Slack, « Set up SAML single sign-on for Slack »](https://slack.com/help/articles/203772216) (consultée en novembre 2026) ; [Slack, « Manage members with SCIM provisioning »](https://slack.com/help/articles/212572638) (consultée en novembre 2026) ; [Slack, « Customize data retention in Slack »](https://slack.com/help/articles/203457187) (consultée en novembre 2026)
{ .doc-ref }

### Prolifération SaaS et shadow IT
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le marketing paie un outil de sondage sur une carte bancaire, y importe la liste des clients, et le compte reste ouvert après le départ de la personne qui l'a créé : c'est le <span class="term" data-term="shadow-it">shadow IT</span>. Multiplié par toutes les équipes, on parle de prolifération SaaS : des dizaines d'outils qui font la même chose, sans SSO, sans propriétaire, payés en double.

Comment je les trouve, sans interdire :

1. les dépenses : notes de frais et relevés de cartes, catégorie « logiciel » ;
2. les connexions « Se connecter avec Google / Microsoft » vues par le fournisseur d'identité ou la suite ;
3. les autorisations OAuth accordées par les salariés à des applications tierces ;
4. un outil de gestion des SaaS (SaaS management) qui croise ces sources, si le volume le justifie.

Puis, pour chaque outil trouvé : un propriétaire, une décision (garder et brancher au SSO, remplacer par l'outil déjà payé, fermer) et une revue annuelle avant renouvellement. Le **coût des licences** se suit en comparant licences payées et comptes actifs dans les 30 derniers jours.

**Risques.** Interdire sans proposer d'alternative déplace le shadow IT vers des comptes personnels, encore moins visibles. Une procédure d'achat de six semaines en crée aussi : je propose une voie rapide pour les petits outils sans données sensibles.

:material-book-open-variant: Doc de référence : [Thomas Limoncelli, Christina Hogan et Strata Chalup, « The Practice of System and Network Administration »](https://the-sysadmin-book.com/) (3e édition, 2016)
{ .doc-ref }

### Départ : conserver et transférer les données
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le jour où grace part, ses documents, sa boîte mail et ses agendas contiennent du travail dont l'équipe a besoin. Supprimer le compte tout de suite perd ces données ; le garder ouvert garde une porte d'entrée. La voie habituelle :

| Étape | Quand | Exemple |
|---|---|---|
| suspendre le compte, révoquer les sessions | à l'heure du départ | grace ne peut plus se connecter au fournisseur d'identité ; les sessions déjà ouvertes dans chaque application tombent selon leur propre durée, sauf si j'appelle aussi la révocation de l'application (à vérifier par application) |
| transférer la propriété des fichiers | dans la semaine | les documents de grace passent à son manager |
| rediriger ou partager la boîte mail | quelques semaines | réponse automatique et accès délégué au manager |
| archiver ou supprimer | après la durée de conservation fixée | 30 à 90 jours selon la politique, sauf conservation légale |

Une **conservation légale** (*legal hold*) suspend toute suppression quand un contentieux est en cours : la procédure de départ doit la vérifier avant de supprimer.

**Risques.** Une licence gardée « au cas où » pour un compte suspendu coûte chaque mois : je bascule vers une licence d'archivage quand la suite le permet. Transférer toute la boîte mail au manager donne accès à des échanges privés ou RH : je limite le transfert à ce que la politique prévoit.

:material-book-open-variant: Doc de référence : [Google Workspace, « Transfer Drive files to a new owner as an admin »](https://support.google.com/a/answer/1247799?hl=en) (consultée en novembre 2026) ; [Microsoft Learn, « Remove a former employee »](https://learn.microsoft.com/en-us/microsoft-365/admin/add-users/remove-former-employee) (consultée en novembre 2026)
{ .doc-ref }

### Prévention des fuites de données (DLP)
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La <span class="term" data-term="dlp">DLP</span> (*Data Loss Prevention*) repère les contenus sensibles (numéros de carte, IBAN, numéros de sécurité sociale) dans les mails, les documents et les messages, et applique une règle : avertir, bloquer le partage externe, alerter la sécurité. **Quand** : quand des données réglementées circulent dans les outils de bureau. **Comment** : je commence en mode « audit seulement » pour mesurer les faux positifs, puis j'avertis, puis je bloque les cas les plus sûrs.

**Risques.** Une règle trop large bloque des documents légitimes et génère des tickets ; elle finit désactivée. Une DLP lit le contenu des échanges : elle entre dans l'information des salariés exigée par le RGPD.

:material-book-open-variant: Doc de référence : [Google Workspace, « Get started with DLP »](https://support.google.com/a/answer/9646351?hl=en) (consultée en novembre 2026) ; [Microsoft Learn, « Learn about data loss prevention »](https://learn.microsoft.com/en-us/purview/dlp-learn-about-dlp) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | une liste des SaaS utilisés existe, avec un propriétaire pour les principaux |
    | N2 | les SaaS principaux sont sous SSO et SCIM ; le partage externe et les applications tierces suivent une règle écrite |
    | N3 | un nouveau SaaS découvert par les dépenses ou les connexions OAuth crée seul une tâche de revue ; les licences inactives sont libérées automatiquement |
    | N4 | l'équipe suit la part des SaaS sous SSO, le coût des licences inutilisées et le nombre d'outils en doublon, et décide les renouvellements d'après ces chiffres |

    **Je mesure** : la part des SaaS connus branchés au SSO (inventaire comparé aux applications du fournisseur d'identité), et le nombre de licences payées sans connexion depuis 30 jours (lu dans les consoles d'administration).

## Google Workspace en profondeur

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Quand l'entreprise tourne sur Google Workspace, la console d'administration est l'outil où je passe le plus de temps : chaque réglage s'applique à des centaines de personnes, souvent en quelques minutes. Cette section suit l'ordre dans lequel je reprends un tenant (on appelle *tenant* l'espace d'une entreprise chez Google) : son organisation, la messagerie, les documents, la conservation, l'agenda et la visio, les applications tierces, puis la liste de durcissement et le suivi des nouveautés. L'entreprise `acme.example` reste fictive.

### Console d'administration, unités organisationnelles et groupes
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Dans la console d'administration (admin.google.com), chaque compte appartient à **une seule** <span class="term" data-term="organizational-unit">unité organisationnelle</span> (UO). Les UO forment un arbre ; un réglage posé sur une UO s'applique à toutes ses UO filles, sauf si une fille le remplace. Les **groupes** servent à autre chose : partager des documents et des agendas, envoyer des mails à une liste, et, pour certains services, appliquer un réglage à une population transverse (on parle alors de *groupe de configuration*, qui l'emporte sur l'UO).

``` { .text .ex-illus title="Illustration · un arbre d'UO pour acme.example" }
acme.example                  partage externe : avertissement ; Drive pour ordinateur : autorisé
├── Salariés
│   ├── Finance               partage externe : interdit (remplace le réglage du parent)
│   └── Tech                  hérite
├── Prestataires              pas de Drive pour ordinateur, pas de partage externe
├── Comptes de service        pas de connexion interactive
└── Anciens salariés          comptes suspendus, licence d'archivage, conservés pour Vault
```

**Quand** je crée une UO : quand une population a besoin de **réglages** différents (prestataires, finance, comptes de service), pas pour refléter l'organigramme. Une équipe qui veut seulement partager des documents ou recevoir les mêmes mails a besoin d'un groupe. **Pourquoi** : un arbre calqué sur l'organigramme se réorganise à chaque changement d'équipe, et chaque déplacement change les réglages de la personne sans que personne ne l'ait voulu. **Comment** : peu d'UO, nommées par réglage ; des groupes alimentés depuis le fournisseur d'identité ou le SIRH ; des rôles d'administration délégués (support, gestion des appareils) plutôt que des super-administrateurs.

Les **rôles d'administration** suivent la même logique de moindre privilège : le support réinitialise des mots de passe avec un rôle « assistance », pas en super-administrateur. Je garde peu de super-administrateurs (au moins deux, pour ne pas dépendre d'une personne), protégés par une clé de sécurité, et je ne m'en sers pas pour le travail courant.

!!! noob "As noob"
    Les UO, ce sont les étages d'un immeuble : chaque personne a un bureau à un seul étage, et le règlement d'un étage s'applique à tous ses bureaux. Les groupes, ce sont les badges de projet : on peut en porter plusieurs, quel que soit l'étage. La phrase à retenir : **l'UO décide des réglages, le groupe décide du partage, et une personne n'a qu'une UO mais plusieurs groupes.**

**Risques.** Un changement de réglage met parfois jusqu'à 24 heures à se propager à tous les services : je ne conclus pas qu'il « ne marche pas » au bout de cinq minutes, et je ne l'annonce pas comme immédiat. Déplacer une personne d'UO change d'un coup tous ses réglages : je vérifie ce que l'UO cible impose avant de déplacer un lot.

:material-book-open-variant: Doc de référence : [Google Workspace, « How the organizational structure works »](https://support.google.com/a/answer/4352075?hl=en) (consultée en novembre 2026) ; [Google Workspace, « How changes propagate to Google services »](https://support.google.com/a/answer/7514107?hl=en) (consultée en novembre 2026)
{ .doc-ref }

### Gmail : authentifier le domaine et bloquer l'hameçonnage
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

N'importe qui peut envoyer un mail en écrivant `From: paie@acme.example`. Trois enregistrements DNS permettent aux messageries du monde entier de savoir si un mail vient vraiment de mon domaine :

| Mécanisme | Ce qu'il dit | Norme |
|---|---|---|
| <span class="term" data-term="spf">SPF</span> | quels serveurs ont le droit d'envoyer pour `acme.example` | RFC 7208, publiée en 2014 |
| <span class="term" data-term="dkim">DKIM</span> | chaque mail porte une signature que le destinataire vérifie avec une clé publiée dans le DNS | RFC 6376, publiée en 2011 |
| <span class="term" data-term="dmarc">DMARC</span> | que faire d'un mail qui échoue (rien, mettre en indésirables, rejeter), et à qui envoyer les rapports | RFC 7489, publiée en 2015 (une révision est en cours à l'IETF, à vérifier) |

Depuis février 2024, Gmail et Yahoo exigent SPF, DKIM et DMARC des expéditeurs qui envoient beaucoup de mails à leurs utilisateurs (seuil de 5 000 mails par jour vers Gmail, à vérifier dans les consignes de Google).

À éviter : publier DMARC directement en rejet. Les outils qui envoient au nom du domaine sans être déclarés (l'outil d'emailing du marketing, la plateforme de paie qui envoie les bulletins) voient leurs mails rejetés du jour au lendemain, et personne ne sait pourquoi.

``` { .text .ex-bad title="À éviter · zone DNS de acme.example" }
; À éviter : rejet immédiat, sans rapports, avant d'avoir inventorié les expéditeurs
_dmarc.acme.example.  TXT  "v=DMARC1; p=reject"
```

``` { .text .ex-good title="Recommandé · zone DNS de acme.example" }
; Bien : SPF liste Google et les outils qui envoient au nom du domaine
acme.example.                      TXT  "v=spf1 include:_spf.google.com include:mailer.example-esp.com ~all"
; Bien : DKIM généré dans la console, clé de 2048 bits
google._domainkey.acme.example.    TXT  "v=DKIM1; k=rsa; p=MIIBIjANBgkq..."
; Bien : DMARC en observation d'abord, avec des rapports agrégés
_dmarc.acme.example.               TXT  "v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.example"
```

Puis je lis les rapports pendant quelques semaines, j'ajoute à SPF et DKIM chaque expéditeur légitime découvert, et je durcis par étapes : `p=quarantine` avec `pct=25`, puis 100 %, puis `p=reject`.

Dans Gmail lui-même, j'active les protections avancées contre l'hameçonnage et les logiciels malveillants : avertissement sur les mails qui usurpent un nom de salarié ou un domaine proche, analyse des pièces jointes inhabituelles, et j'interdis le transfert automatique vers l'extérieur.

**Risques.** Un SPF trop long dépasse la limite de 10 recherches DNS et échoue pour tout le monde : je regroupe les expéditeurs et je préfère DKIM pour les outils tiers. Un DMARC en `p=none` oublié pendant des années ne protège de rien : je fixe dès le départ la date du passage en rejet.

:material-book-open-variant: Doc de référence : [Google Workspace, « Set up DMARC »](https://support.google.com/a/answer/2466580?hl=en) (consultée en novembre 2026) ; [Google, « Email sender guidelines »](https://support.google.com/a/answer/81126?hl=en) (consultée en novembre 2026) ; [RFC 7489, DMARC](https://datatracker.ietf.org/doc/html/rfc7489) (2015)
{ .doc-ref }

### Drive : drives partagés et partage externe
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Dans « Mon Drive », un fichier appartient à la personne qui l'a créé : quand elle part, il faut le transférer. Dans un **drive partagé**, les fichiers appartiennent à l'organisation : le départ de grace ne change rien pour l'équipe. Je pousse donc les équipes vers des drives partagés pour tout ce qui doit survivre à une personne, et je garde « Mon Drive » pour les brouillons.

Le partage externe se règle par UO ou par groupe : interdit, autorisé vers une liste de domaines de confiance (le cabinet comptable, l'agence partenaire), ou autorisé avec avertissement. Les liens « toute personne disposant du lien » sont ceux qui fuient : je les interdis par défaut là où sont les données sensibles. L'outil d'enquête de sécurité (selon l'édition) liste les fichiers partagés à l'extérieur, par qui et avec qui.

**Risques.** Un partage externe totalement fermé pousse les équipes vers des comptes personnels ou des outils non gérés : j'ouvre une voie validée (domaines de confiance, drive partagé dédié au partenaire). Les drives partagés ont des limites (nombre de fichiers, membres) et des rôles différents de « Mon Drive » : je les vérifie avant une migration massive (à vérifier dans la documentation selon l'édition).

:material-book-open-variant: Doc de référence : [Google Workspace, « Investigate file sharing »](https://support.google.com/a/answer/7584076?hl=en) (consultée en novembre 2026)
{ .doc-ref }

### Vault : conservation et conservation légale
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

*Google Vault : concurrent de Microsoft Purview eDiscovery*
{ .tool-rel }

Google Vault (inclus dans certaines éditions, à vérifier selon le contrat) garde, retrouve et exporte les données de Gmail, Drive, Chat, Meet et Agenda pour des raisons légales. Deux outils :

| Outil | Ce qu'il fait | Exemple |
|---|---|---|
| règle de conservation | garde (ou supprime) les données d'un service pendant une durée, pour toute l'organisation, une UO ou un critère | les mails sont gardés 5 ans, puis supprimés |
| <span class="term" data-term="legal-hold">conservation légale</span> | garde sans limite de durée les données de personnes précises, et passe avant toute règle de conservation | un contentieux vise trois personnes : leurs mails et fichiers ne peuvent plus être purgés |

Une **recherche** Vault retrouve les messages ou fichiers qui correspondent à des critères, et un **export** les remet aux avocats. Chaque action dans Vault est elle-même journalisée.

**Risques.** Supprimer le compte d'une personne partie supprime aussi ses données de Vault, y compris celles sous conservation légale (comportement à vérifier dans la documentation de Google) : je garde le compte suspendu avec une licence d'archivage tant qu'une règle ou un contentieux l'exige. Une règle de conservation qui **supprime** après une durée est irréversible : je la fais valider par le juridique avant de l'activer.

:material-book-open-variant: Doc de référence : [Google Vault, « How retention works »](https://support.google.com/vault/answer/2990828?hl=en) (consultée en novembre 2026)
{ .doc-ref }

### Agenda et Meet
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Deux outils qu'on oublie de régler, alors qu'ils exposent beaucoup d'informations :

| Réglage | Pourquoi | Exemple de choix |
|---|---|---|
| partage de l'agenda à l'extérieur | le titre d'une réunion (« rachat de la société X ») est déjà une information sensible | seulement « disponible / occupé » à l'extérieur |
| qui peut rejoindre une visio sans être invité | un lien de visio qui circule laisse entrer n'importe qui | les externes attendent d'être admis par l'organisateur |
| enregistrement et transcription | ils sont stockés dans le Drive de l'organisateur et contiennent des données personnelles | autorisés pour certains groupes, durée de conservation fixée dans Vault |
| salles de réunion | les ressources (salles, écrans) sont réservables comme des agendas | une salle par ressource, avec capacité et équipement |

**Risques.** Un enregistrement de réunion RH ou client reste dans le Drive de l'organisateur et suit son compte au départ : je fixe une durée de conservation et je préviens les participants, comme l'exige le RGPD.

:material-book-open-variant: Doc de référence : [Google Workspace, « Security checklist for medium and large businesses »](https://support.google.com/a/answer/7587183?hl=en) (consultée en novembre 2026)
{ .doc-ref }

### Applications tierces, accès contextuel et centre d'alertes
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un salarié peut connecter à son compte une application tierce (une extension d'agenda, un outil de signature) via OAuth ; elle peut demander à lire toute sa boîte mail. Dans les **contrôles d'accès aux API**, je classe les applications : **approuvées** (accès accordé), **limitées** (seulement les données non sensibles), **bloquées**, et je décide ce qui arrive aux applications que personne n'a encore classées. Les applications de la **Marketplace** installées pour toute l'organisation passent par la même revue.

L'<span class="term" data-term="context-aware-access">accès contextuel</span> (selon l'édition) applique le zero trust à Google Workspace : l'accès à Drive ou Gmail dépend de l'appareil (géré, chiffré, à jour), de l'adresse IP ou du pays, comme l'accès conditionnel d'un fournisseur d'identité ([Confiance de l'appareil et accès conditionnel](#confiance-de-lappareil-et-acces-conditionnel)).

Le **centre d'alertes** signale ce qui doit être regardé : connexion suspecte, règle de transfert créée, téléphone compromis, campagne d'hameçonnage reçue. Je branche ses alertes sur l'outil de l'équipe sécurité plutôt que de compter sur quelqu'un qui ouvre la console.

**Risques.** Bloquer d'un coup toutes les applications non classées casse des outils dont les équipes dépendent (signature électronique, outils de réunion) : je commence par lister les applications connectées et leur nombre d'utilisateurs, je classe les plus utilisées, puis je bloque le reste avec une voie de demande.

:material-book-open-variant: Doc de référence : [Google Workspace, « Control which apps access Google Workspace data »](https://support.google.com/a/answer/7281227?hl=en) (consultée en novembre 2026) ; [Google Workspace, « Protect your business with Context-Aware Access »](https://support.google.com/a/answer/9275380?hl=en) (consultée en novembre 2026) ; [Google Workspace, « View alert details »](https://support.google.com/a/answer/9104586?hl=en) (consultée en novembre 2026)
{ .doc-ref }

### Durcir un tenant : la liste de contrôle
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le <span class="term" data-term="tenant-hardening">durcissement</span> d'un tenant, c'est passer en revue ses réglages par défaut pour fermer ce qui est dangereux, en commençant par ce qui protège le plus pour le moins de gêne. Google publie une liste de contrôle de sécurité, et le CIS publie un référentiel Google Workspace (CIS Google Workspace Foundations Benchmark, version à vérifier) qui détaille chaque réglage.

| Priorité | Réglage | Pourquoi |
|---|---|---|
| 1 | deux super-administrateurs au moins, protégés par clé de sécurité, sans usage quotidien | ce sont les clés de toute l'entreprise |
| 1 | validation en deux étapes imposée à tous, méthode résistante au phishing pour les administrateurs | le vol de mot de passe ne suffit plus |
| 1 | SPF, DKIM, DMARC, puis DMARC en rejet | personne ne peut écrire au nom de l'entreprise |
| 2 | transfert automatique vers l'extérieur interdit | technique classique d'exfiltration après une compromission |
| 2 | applications tierces classées, les autres bloquées | une extension « gratuite » ne lit plus les boîtes mail |
| 2 | partage externe par défaut en avertissement, interdit pour les UO sensibles | les liens publics ne fuient plus |
| 3 | règles de conservation Vault validées par le juridique | les obligations légales sont tenues |
| 3 | alertes branchées sur l'outil de la sécurité | une compromission se voit le jour même |
| 3 | accès contextuel pour les données sensibles | un appareil non géré n'ouvre pas la paie |

Pour savoir où j'en suis, je mesure plutôt que de cliquer dans la console. À éviter : lister les utilisateurs sans pagination. L'API renvoie au plus 500 comptes par page ; un script qui ne lit que la première page conclut qu'« il reste 12 comptes sans validation en deux étapes » alors qu'il en reste 80.

``` { .python .ex-bad title="À éviter" }
# À éviter : une seule page de résultats, les comptes suivants sont ignorés sans erreur
users = service.users().list(customer="my_customer", query="isEnrolledIn2Sv=false").execute()
print(len(users.get("users", [])))
```

``` { .python .ex-good title="Recommandé · audit_2sv.py" }
"""List accounts without 2-step verification and super admins, from the Admin SDK Directory API."""

from collections.abc import Iterator

from googleapiclient.discovery import Resource

PAGE_SIZE = 500


# Bien : toutes les pages sont lues, pas seulement la première
def iter_users(service: Resource, query: str) -> Iterator[dict]:
    """Yield every user matching the Directory API query."""
    page_token = None
    while True:
        response = service.users().list(
            customer="my_customer", query=query, maxResults=PAGE_SIZE, pageToken=page_token
        ).execute()
        yield from response.get("users", [])
        page_token = response.get("nextPageToken")
        if not page_token:
            return


# Exemple : les deux chiffres que je suis chaque mois
def report(service: Resource) -> None:
    """Print the accounts that still lack 2SV and the number of super admins."""
    without_2sv = [u["primaryEmail"] for u in iter_users(service, "isEnrolledIn2Sv=false isSuspended=false")]
    super_admins = [u["primaryEmail"] for u in iter_users(service, "isAdmin=true")]
    print(f"comptes actifs sans validation en deux étapes : {len(without_2sv)}")
    print(f"super-administrateurs : {len(super_admins)}")
```

(Champs de requête `isEnrolledIn2Sv`, `isSuspended` et `isAdmin` de l'API Directory, à vérifier dans sa documentation ; le compte de service a besoin d'une délégation au niveau du domaine en lecture seule.)

**Risques.** Appliquer toute la liste en une fois casse des usages réels (un partenaire qui ne reçoit plus de documents, une application métier bloquée) et ouvre une vague de tickets : je déploie par UO pilote, comme un profil MDM ([Déploiement par anneaux](#deploiement-par-anneaux)). Une liste appliquée une fois puis oubliée dérive : je refais l'audit chaque trimestre avec le même script.

:material-book-open-variant: Doc de référence : [Google Workspace, « Security checklist for medium and large businesses »](https://support.google.com/a/answer/7587183?hl=en) (consultée en novembre 2026) ; [CIS, Google Workspace Benchmark](https://www.cisecurity.org/benchmark/google_workspace) (consultée en novembre 2026)
{ .doc-ref }

### Suivre les nouveautés : canaux de publication
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Google ajoute et change des fonctions chaque semaine. Deux **canaux de publication** décident quand les salariés les voient : **Rapid Release**, dès la sortie, et **Scheduled Release**, regroupées et décalées d'au moins une semaine (délai à vérifier). Le réglage se fait par UO.

**Quand** : je mets l'équipe IT et un groupe pilote volontaire en Rapid Release, et le reste en Scheduled Release. **Pourquoi** : l'équipe IT voit une nouveauté avant que les questions arrivent au support, et a le temps d'écrire l'article ou de désactiver la fonction. **Comment** : je lis chaque semaine le blog Google Workspace Updates, je classe chaque nouveauté (sans effet, à annoncer, à désactiver, à étudier), et je publie un court résumé aux salariés quand une nouveauté change leurs habitudes.

**Risques.** Tout le monde en Rapid Release transforme toute l'entreprise en testeur ; tout le monde en Scheduled Release prive l'IT de son avance.

:material-book-open-variant: Doc de référence : [Google Workspace, « Choose when users get new features »](https://support.google.com/a/answer/172177?hl=en) (consultée en novembre 2026) ; [Google Workspace Updates](https://workspaceupdates.googleblog.com/) (blog, mis à jour en continu)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les UO reflètent des besoins de réglages, il y a au moins deux super-administrateurs, et SPF et DKIM sont publiés |
    | N2 | la liste de durcissement est appliquée et revue chaque trimestre par un script d'audit ; DMARC est en rejet ; les applications tierces sont classées |
    | N3 | les alertes de sécurité arrivent seules dans l'outil de la sécurité ; un compte sans validation en deux étapes est bloqué à sa première connexion ; l'accès contextuel refuse un appareil non géré |
    | N4 | l'équipe suit le score de la liste de contrôle, les fichiers partagés publiquement et les applications tierces non classées, et choisit ses chantiers d'après eux |

    **Je mesure** : le nombre de comptes actifs sans validation en deux étapes et de super-administrateurs (script d'audit sur l'API Directory) ; le nombre de fichiers partagés avec « toute personne disposant du lien » dans les UO sensibles (outil d'enquête de sécurité).

## Support et ITSM

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Le support reçoit tout en vrac : « mon Wi-Fi ne marche pas », « j'ai besoin de Figma », « la visio coupe depuis la mise à jour », « je pars en congé maternité ». Sans tri, tout est urgent, et les mêmes questions reviennent chaque semaine.

### ITIL 4 : incident, demande, problème, changement
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

<span class="term" data-term="itil">ITIL</span> est le référentiel de gestion des services IT le plus répandu ; sa version 4 est publiée en février 2019 (Axelos, aujourd'hui PeopleCert). Je n'ai pas besoin de tout ITIL ; j'ai besoin de quatre mots qui ne se traitent pas pareil :

| Type | Définition | Exemple | Ce qui compte |
|---|---|---|---|
| incident | quelque chose qui marchait ne marche plus | la visio coupe pour ada | rétablir vite, même par contournement |
| <span class="term" data-term="service-request">demande de service</span> | un besoin normal et prévu | une licence Figma, un écran supplémentaire | un circuit standard, idéalement en libre-service |
| problème | la cause inconnue de plusieurs incidents | la visio coupe chez 40 personnes depuis la mise à jour du pilote audio | trouver et supprimer la cause |
| changement | une modification planifiée de l'environnement | déployer le nouveau profil Wi-Fi | évaluer le risque, prévenir, pouvoir revenir en arrière |

```mermaid
flowchart LR
    T["Nouveau ticket"] --> Q{"Qu'est-ce que c'est ?"}
    Q -- "ça marchait, ça ne marche plus" --> INC["Incident<br/>rétablir"]
    Q -- "besoin prévu" --> REQ["Demande<br/>catalogue, libre-service"]
    INC -- "se répète" --> PB["Problème<br/>cause racine"]
    PB -- "correction" --> CH["Changement<br/>anneaux, retour arrière"]
    CH -- "provoque" --> INC
```

!!! noob "As noob"
    Au garage : « ma voiture ne démarre plus » est un incident, « je veux mes pneus neige » est une demande, « toutes les voitures de ce modèle tombent en panne de batterie » est un problème, et « on change la batterie de toute la série » est un changement. Chacun a sa file et son délai. La phrase à retenir : **un incident se répare, un problème s'explique, une demande se standardise, un changement se prépare.**

Pour une panne majeure (la messagerie tombe pour toute l'entreprise), la gestion d'incident suit les mêmes règles que pour un service en production : rôles, communication, postmortem ([Le cycle de vie d'un incident](incidents.md#le-cycle-de-vie-dun-incident), [Niveaux de sévérité](incidents.md#niveaux-de-severite)).

**Risques.** Appliquer ITIL comme un processus lourd (comité d'approbation pour chaque changement de profil) ralentit tout sans réduire le risque : ITIL 4 lui-même insiste sur l'adaptation au contexte. Ranger un problème comme une série d'incidents sans lien fait refaire le même contournement 40 fois.

:material-book-open-variant: Doc de référence : [PeopleCert, ITIL 4](https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1) (ITIL 4 Foundation publié en février 2019, consultée en novembre 2026)
{ .doc-ref }

### Files de tickets, portail en libre-service et base de connaissances
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un ticket bien trié arrive dans la bonne file avec ce qu'il faut pour le traiter. Le **portail en libre-service** propose un catalogue de demandes sous forme de formulaires (« demander un accès », « signaler une perte d'appareil ») qui déclenchent des automatisations, et une <span class="term" data-term="knowledge-base">base de connaissances</span> de réponses courtes, écrites à partir des tickets les plus fréquents.

``` { .text .ex-illus title="Illustration · un mois de tickets trié par catégorie" }
catégorie                        tickets  part  geste répétitif ?  action
accès à une application             142   31 %  oui                 groupe calculé ou formulaire avec validation automatique
réinitialisation de MFA              58   13 %  oui                 deux méthodes inscrites à l'arrivée, procédure vérifiée
matériel (écran, câble, casque)      51   11 %  oui                 catalogue avec livraison
Wi-Fi et réseau                      37    8 %  non                 diagnostic, parfois un problème
visio et audio                       33    7 %  non                 article de la base de connaissances
autres                              139   30 %  à voir              revue mensuelle
```

Chiffres d'exemple. Un tiers des tickets demande un accès : c'est un signal que les groupes calculés ne couvrent pas les besoins réels.

**Risques.** Une base de connaissances que personne ne met à jour donne de mauvaises réponses et perd la confiance : chaque article a un propriétaire et une date de relecture. Un portail qui oblige à choisir parmi 80 catégories est contourné par un message direct : je garde une entrée « je ne sais pas » triée par un humain.

:material-book-open-variant: Doc de référence : [Consortium for Service Innovation, « KCS v6 Practices Guide »](https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide) (2016, à vérifier)
{ .doc-ref }

### Shift left et ChatOps
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le <span class="term" data-term="shift-left-support">shift left du support</span> consiste à résoudre chaque demande le plus tôt possible dans la chaîne : d'abord par la personne elle-même (libre-service, article), sinon au premier niveau, et seulement ensuite par un expert. À ne pas confondre avec le *shift left* des tests, qui avance les vérifications dans le cycle de développement. Le <span class="term" data-term="chatops">ChatOps</span> (terme popularisé chez GitHub vers 2013, à vérifier) amène ces actions dans l'outil de discussion : un salarié tape une commande ou parle à un bot, et l'automatisation s'exécute avec un journal visible.

``` { .text .ex-illus title="Illustration · une demande traitée dans le chat" }
ada      : /access request figma
bot      : Figma est accordé automatiquement à team-design. Tu es dans team-core,
           j'ai envoyé la demande à grace (propriétaire de l'accès).
grace    : [Approuver]
bot      : accès accordé à ada, licence attribuée, ticket IT-4821 fermé.
```

**Risques.** Un bot qui accorde des accès sans validation ni journal est une porte dérobée confortable : chaque action est approuvée par le bon propriétaire et tracée dans l'outil de tickets. Le shift left mal compris rejette tout sur les salariés (« lis la doc ») : il ne marche que si le libre-service est vraiment plus rapide que le ticket.

:material-book-open-variant: Doc de référence : [Consortium for Service Innovation, « KCS v6 Practices Guide »](https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide) (2016, à vérifier)
{ .doc-ref }

### Niveaux de support et escalade
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Une demande ne devrait arriver chez l'expert que si personne avant lui ne pouvait la régler. On découpe le support en niveaux :

| Niveau | Qui | Ce qu'il règle | Exemple |
|---|---|---|---|
| N0 | la personne elle-même | ce qu'un article ou un formulaire suffit à régler | ada réinscrit sa clé de sécurité en suivant l'article |
| N1 | le helpdesk | les demandes standard et les incidents connus, avec une procédure écrite | réinitialiser une MFA après vérification d'identité |
| N2 | les techniciens confirmés | les incidents sans procédure, le diagnostic sur un poste ou une application | un Mac qui refuse un profil, une application SaaS qui rejette le SSO pour une seule personne |
| N3 | le workplace engineer | ce qui touche à la configuration du système, les causes racines, les cas jamais vus | un réglage du tenant qui bloque des mails partenaires, une règle d'accès conditionnel qui refuse tout un service |
| N4 | l'éditeur | un défaut du produit lui-même | un bug de la console, ouvert chez Google ou chez l'éditeur du MDM |

Le travail d'un N3 n'est pas de tout résoudre lui-même, mais de faire **descendre** les sujets : chaque cas qu'il règle produit une procédure pour le N1 ou un article pour le N0, et chaque cas qui revient devient un problème à éliminer ([ITIL 4](#itil-4-incident-demande-probleme-changement)).

Une escalade utile arrive avec ce qu'il faut : qui est touché, depuis quand, ce qui a déjà été essayé, les journaux ou captures. Sans cela, le N3 refait tout le diagnostic.

**Risques.** Un N3 qui répond directement aux salariés court-circuite le helpdesk et devient le goulot de l'équipe : je passe par le ticket et je rends la main au N1 avec la procédure. Un N1 sans procédures écrites escalade tout, et le découpage ne sert à rien.

:material-book-open-variant: Doc de référence : [Consortium for Service Innovation, « KCS v6 Practices Guide »](https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide) (2016, à vérifier)
{ .doc-ref }

### Documenter pour le helpdesk et pour les salariés
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

J'écris pour deux publics qui n'ont pas les mêmes besoins : le helpdesk, qui doit exécuter une procédure sans erreur, et les salariés, qui veulent régler leur problème en deux minutes. Le cadre Diátaxis de Daniele Procida (2017, à vérifier) distingue quatre sortes de documents ; j'en utilise surtout deux ([Documentation](devx.md#documentation)) :

| Sorte | Pour qui | Exemple |
|---|---|---|
| guide pratique (*how-to*) | le salarié, ou le helpdesk, qui a un but précis | « Partager un dossier avec un partenaire externe » |
| référence | le helpdesk qui vérifie un détail | la liste des UO, de leurs réglages et de leur propriétaire |
| explication | celui qui veut comprendre une règle | « Pourquoi le transfert automatique vers l'extérieur est interdit » |
| tutoriel | l'arrivant qui découvre un outil | « Votre premier jour avec Google Workspace » |

À éviter : une procédure de helpdesk écrite comme un récit, sans prérequis ni vérification. Le technicien saute une étape, et le cas revient en N3.

``` { .markdown .ex-bad title="À éviter" }
Pour réinitialiser la MFA, il faut aller dans la console et trouver l'utilisateur,
puis il y a un bouton pour ça, normalement ça marche.
```

Bien : un titre qui dit le but, qui a le droit de le faire, les étapes numérotées, la vérification, et quand escalader.

``` { .markdown .ex-good title="Recommandé · procédure N1" }
# Réinitialiser la validation en deux étapes d'un salarié

Rôle requis : assistance (pas super-administrateur).
Avant : vérifier l'identité par un appel vidéo avec le manager, jamais par mail ni chat.

1. Console d'administration, Annuaire, Utilisateurs, ouvrir le compte.
2. Sécurité, Validation en deux étapes, « Obtenir des codes de secours ».
3. Donner un seul code pendant l'appel ; la personne inscrit une nouvelle clé.

Vérifier : le journal d'audit montre l'inscription d'une nouvelle méthode dans l'heure.
Escalader en N3 si : le compte est administrateur, ou une connexion suspecte figure dans les alertes.
Propriétaire : team-core. Relu le 2026-11-15.
```

**Risques.** Une base de connaissances qui n'est relue par personne donne de vieilles captures d'écran et de mauvais boutons : chaque article a un propriétaire et une date de relecture, et une nouveauté Google qui change un écran déclenche la relecture des articles concernés. Une procédure qui contient un secret (un mot de passe partagé, un jeton) le diffuse à tous les lecteurs : je n'en mets jamais.

:material-book-open-variant: Doc de référence : [Daniele Procida, Diátaxis](https://diataxis.fr/) (consultée en novembre 2026)
{ .doc-ref }

### Présenter en comité technique ou en revue d'architecture
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un changement qui touche tout le monde (passer DMARC en rejet, imposer l'accès contextuel, changer de MDM) passe souvent devant un comité technique ou une revue d'architecture, avec la sécurité, l'infrastructure et parfois le juridique. J'y arrive avec un document court plutôt qu'avec des diapositives : le problème, les options étudiées, mon choix et pourquoi, ce que ça casse et pour qui, le plan de déploiement et de retour arrière, et ce que je demande au comité. C'est la forme d'un <span class="term" data-term="adr">ADR</span> ([ADR](architecture.md#adr)).

**Risques.** Arriver avec une seule option donne l'impression d'une décision déjà prise et braque le comité. Ne pas dire qui sera gêné fait découvrir le problème le jour du déploiement : je nomme les populations touchées et ce que je leur propose.

:material-book-open-variant: Doc de référence : [Michael Nygard, « Documenting Architecture Decisions »](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) (2011)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | toutes les demandes passent par un outil de tickets, même trié à la main |
    | N2 | incidents, demandes, problèmes et changements sont distingués ; les demandes fréquentes ont un formulaire et un article |
    | N3 | les demandes standard (accès, matériel, réinitialisation) sont exécutées par une automatisation après validation, sans geste du support |
    | N4 | l'équipe suit le volume par catégorie, la part résolue en libre-service et la satisfaction, et automatise d'abord ce qui revient le plus |

    **Je mesure** : la part des demandes résolues sans intervention humaine du support (lue dans l'outil de tickets) et le délai médian de résolution par catégorie.

## Arrivée et départ comme un produit

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le premier jour d'ada donne le ton de toute son intégration. Si elle passe la matinée à attendre un mot de passe et l'après-midi à installer des outils, elle en conclut que l'entreprise est désorganisée. Je traite l'arrivée et le départ comme un produit, avec une promesse mesurable : la <span class="term" data-term="day-one-readiness">préparation du premier jour</span>. À 9 h le premier jour, ada a son portable chiffré et configuré, son compte, sa MFA à inscrire en deux minutes, les applications de son équipe et un message d'accueil qui dit où trouver de l'aide.

| Moment | Ce que vit ada | Ce que je mesure |
|---|---|---|
| J-10 | reçoit un mail sur son adresse personnelle : date, matériel prévu, contact | arrivée saisie dans le SIRH au moins 10 jours avant (oui ou non) |
| J-3 | le portable est livré chez elle, encore emballé | livraison confirmée |
| J0, 9 h | allume le portable, inscrit sa passkey, tout est prêt | prête à 9 h (oui ou non), temps jusqu'au poste prêt |
| J0 à J5 | demande deux accès en plus via le portail | nombre de tickets dans la première semaine |
| J30 | répond à trois questions sur son arrivée | blocages cités |

Pour une développeuse, la suite (lancer son premier projet, premier changement en production) est décrite dans [Onboarding](devx.md#onboarding) de la page Developer Experience. Le **départ** suit la même logique : une heure de départ connue, une coupure à l'heure, le matériel récupéré, les données transférées, et une vérification à J+1 qu'il ne reste aucun accès.

**Risques.** Une arrivée saisie la veille dans le SIRH rend la promesse impossible, quel que soit le niveau d'automatisation : la promesse inclut un délai de saisie convenu avec la RH. Un départ conflictuel (licenciement) demande une coupure immédiate, coordonnée avec la RH et le manager à l'heure près, pas le soir.

:material-book-open-variant: Doc de référence : [Microsoft Learn, « Plan an HR-driven provisioning » (Entra ID)](https://learn.microsoft.com/en-us/entra/identity/app-provisioning/plan-cloud-hr-provision) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | une liste de contrôle d'arrivée et de départ existe et est suivie, même à la main |
    | N2 | le portable est livré préparé par l'enrôlement zero-touch et les comptes sont créés depuis le SIRH |
    | N3 | une arrivée ou un départ se déroule de bout en bout sans geste du support, sauf la remise du matériel |
    | N4 | l'équipe suit la part d'arrivants prêts à 9 h, les tickets de la première semaine et le délai de coupure au départ, et corrige les causes |

    **Je mesure** : la part des arrivants qui ont tous leurs accès à 9 h le premier jour (relevé du support ou court sondage le jour même) et le nombre de tickets ouverts par un arrivant dans sa première semaine.

## Réseau du bureau

<a class="pill pill-scope pill-scope-infra" href="../architecture/#carte-des-echelles">Échelle · Infrastructure</a>

Le réseau du bureau compte moins qu'avant, puisque l'accès aux applications dépend désormais de l'identité et de l'appareil. Mais quand ada arrive le matin et que « rien ne marche », la cause est encore très souvent réseau : un nom qui ne se traduit plus en adresse, un Wi-Fi saturé, un certificat refusé. Cette section donne les notions que j'utilise pour diagnostiquer ces cas, puis pour décider comment le réseau est découpé et comment les salariés atteignent les applications internes.

| Sujet | La question qu'il pose | Exemple |
|---|---|---|
| DNS | quelle adresse correspond à ce nom ? | `wiki.acme.example` ne répond plus |
| DHCP | quelle adresse mon portable reçoit-il en arrivant ? | le portable de grace a une adresse en `169.254.x.x` |
| Wi-Fi et <span class="term" data-term="ieee-8021x">802.1X</span> | mon appareil capte-t-il bien, et a-t-il le droit d'entrer ? | la salle du fond décroche pendant les visios |
| VPN, ZTNA, proxy | par où passe mon trafic, et qui le contrôle ? | l'intranet RH depuis la maison |
| certificats TLS | ce site est-il bien celui qu'il prétend être ? | l'outil des développeurs refuse un certificat |
| split DNS | pourquoi la même adresse marche dehors et pas au bureau ? | la page de statut joignable en 4G, pas sur le Wi-Fi |
| segmentation | qui peut parler à qui sur le réseau ? | l'écran de la salle de réunion ne voit pas les portables |

### DNS : comment je diagnostique une panne
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; protocole stable depuis 1987">Valable · 12/2026</span>

Le <span class="term" data-term="dns">DNS</span> (*Domain Name System*, décrit dans les RFC 1034 et 1035, publiées en novembre 1987) est l'annuaire qui traduit un nom, comme `wiki.acme.example`, en adresse IP, comme `10.20.4.15`. Mon portable ne connaît pas cet annuaire en entier : il pose la question à un <span class="term" data-term="dns-resolver">résolveur DNS</span>, un serveur qui va chercher la réponse pour lui et la garde un moment en mémoire. Ce moment est le <span class="term" data-term="ttl">TTL</span> de l'<span class="term" data-term="dns-record">enregistrement DNS</span>.

!!! noob "As noob"
    Le DNS, c'est le service de renseignements téléphoniques : je donne un nom, on me rend un numéro. Si le service se trompe ou ne répond plus, mon téléphone marche très bien, mais je ne peux appeler personne par son nom. **Quand « internet ne marche plus » mais qu'une adresse IP répond, c'est presque toujours le DNS.**

```mermaid
sequenceDiagram
    participant P as Portable d'ada
    participant R as Résolveur DNS du bureau
    participant A as Serveur qui fait autorité pour acme.example
    P->>R: quelle adresse pour wiki.acme.example ?
    alt réponse déjà en mémoire (TTL pas écoulé)
        R-->>P: 10.20.4.15
    else réponse inconnue
        R->>A: quelle adresse pour wiki.acme.example ?
        A-->>R: 10.20.4.15, valable 300 s
        R-->>P: 10.20.4.15
    end
```

**Quand** je pense au DNS : un site ne s'ouvre pas, mais un autre oui ; le message dit « adresse introuvable » ; le problème touche un seul nom, ou un seul lieu (le bureau, pas la maison). **Pourquoi** je le vérifie en premier : c'est rapide (une commande) et ça coupe le problème en deux, nom ou réseau. **Comment** : je pose la même question à deux résolveurs différents, celui du bureau et un résolveur public, et je compare.

``` { .text .ex-ref title="Référence · dig, réponse normale (extrait)" }
$ dig wiki.acme.example

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 41872
;; QUESTION SECTION:
;wiki.acme.example.          IN      A

;; ANSWER SECTION:
wiki.acme.example.   300     IN      A       10.20.4.15

;; Query time: 3 msec
;; SERVER: 10.20.0.53#53(10.20.0.53) (UDP)
```

Je lis trois lignes : `status` (NOERROR veut dire que le nom existe), la section ANSWER (l'adresse, et 300 secondes de TTL) et `SERVER` (quel résolveur m'a répondu : ici celui du bureau). Le même nom, demandé au bureau puis à un résolveur public :

``` { .text .ex-ref title="Référence · dig, le nom n'existe pas pour ce résolveur (extrait)" }
$ dig @1.1.1.1 wiki.acme.example

;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 5120
;; AUTHORITY SECTION:
acme.example.        900     IN      SOA     ns1.acme.example. hostmaster.acme.example. 2026120101 7200 3600 1209600 900

;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)
```

`NXDOMAIN` : le nom n'existe pas pour ce résolveur. Ici c'est normal, le wiki est interne. Sur un poste Windows sans `dig`, `nslookup` donne la même information :

``` { .text .ex-ref title="Référence · nslookup sous Windows (extrait)" }
C:\> nslookup wiki.acme.example
Server:  dns1.acme.example
Address:  10.20.0.53

Name:    wiki.acme.example
Address:  10.20.4.15
```

| Ce que je vois | Ce que ça veut dire | Ce que je fais |
|---|---|---|
| `NOERROR` avec la bonne adresse, mais le site ne répond pas | le DNS va bien, le problème est plus loin (pare-feu, application, certificat) | je teste l'adresse IP directement, puis le port |
| `NXDOMAIN` au bureau, `NOERROR` en 4G | le DNS du bureau ne connaît pas ce nom | voir [Split DNS](#split-dns-joignable-depuis-internet-pas-depuis-le-bureau) |
| `SERVFAIL` ou délai dépassé | le résolveur ne sait pas répondre ou ne répond plus | je teste un autre résolveur, je regarde si tout le bureau est touché |
| ancienne adresse après un changement | la réponse est encore en mémoire, le TTL n'est pas écoulé | j'attends le TTL, ou je vide le cache du résolveur et du poste |

**Risques.** Changer une adresse avec un TTL d'un jour laisse la moitié des postes sur l'ancienne pendant 24 h : avant une migration, je baisse le TTL quelques jours avant, par exemple à 300 secondes [chiffre d'exemple]. Un seul résolveur au bureau est un <span class="term" data-term="spof">point unique de défaillance</span> : s'il tombe, plus rien ne s'ouvre, même si internet marche ; j'en prévois deux.

:material-book-open-variant: Doc de référence : [RFC 1034, Domain Names: Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034) (novembre 1987) ; [BIND 9, pages de manuel (dont dig)](https://bind9.readthedocs.io/en/latest/manpages.html) (consultée en décembre 2026) ; [Microsoft Learn, nslookup](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/nslookup) (consultée en décembre 2026)
{ .doc-ref }

### DNS ou DHCP : qui fait quoi
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

On les confond parce qu'ils travaillent ensemble au moment où le portable arrive sur le réseau. Le <span class="term" data-term="dhcp">DHCP</span> (*Dynamic Host Configuration Protocol*, RFC 2131, publiée en mars 1997) **donne** au portable sa configuration réseau : son adresse IP, la passerelle par laquelle sortir, et l'adresse des résolveurs DNS à utiliser. Le DNS **répond** ensuite aux questions « quelle adresse pour ce nom ? ». Le DHCP prête l'adresse pour une durée limitée, le <span class="term" data-term="dhcp-lease">bail DHCP</span>.

| | DHCP | DNS |
|---|---|---|
| question | « je viens d'arriver, quelle est ma configuration ? » | « quelle adresse pour ce nom ? » |
| quand | à la connexion au réseau, puis au renouvellement du bail | à chaque nom ouvert (sauf réponse en mémoire) |
| ce qui casse | plus d'adresse : le poste prend une adresse `169.254.x.x` et ne sort plus | plus de nom : les adresses IP marchent, les noms non |
| exemple | le serveur DHCP n'a plus d'adresse libre, les 20 derniers arrivés n'ont pas de réseau | le résolveur est en panne, tous les sites semblent hors ligne |

``` { .text .ex-illus title="Illustration · le matin où les adresses manquent" }
8 h 40   le Wi-Fi invité et le Wi-Fi salarié partagent la même plage de 254 adresses
9 h 10   un séminaire amène 60 visiteurs : téléphones, portables, montres
9 h 25   la plage est pleine ; le portable de grace arrive et ne reçoit rien
         il se donne lui-même 169.254.23.7 : connecté au Wi-Fi, mais sans internet
9 h 30   ticket « Wi-Fi connecté mais pas d'internet »
cause    une plage trop petite, et invités et salariés sur le même réseau
solution un réseau et une plage par population, un bail plus court sur le Wi-Fi invité
```

**Quand** je pense au DHCP : le poste est « connecté » mais n'a pas d'internet, ou a une adresse en `169.254`. **Quand** je pense au DNS : le poste a une adresse normale, mais les noms ne marchent pas. **Pourquoi** cette distinction compte : elle dit qui appeler et quoi regarder, la plage d'adresses ou le résolveur. **Comment** je vérifie : l'adresse du poste d'abord (`ipconfig` sous Windows, réglages réseau sous macOS), puis une requête `dig`.

**Risques.** Une plage d'adresses partagée par les invités et les salariés se vide les jours d'affluence : je sépare les populations ([Segmenter](#segmenter-salaries-invites-et-objets-connectes)). Un bail très long sur un Wi-Fi invité garde des adresses pour des visiteurs partis depuis des jours ; un bail très court sur le réseau salarié multiplie les renouvellements. Un DHCP mal réglé qui distribue un mauvais résolveur casse le DNS de tout le bureau en une matinée.

:material-book-open-variant: Doc de référence : [RFC 2131, Dynamic Host Configuration Protocol](https://www.rfc-editor.org/rfc/rfc2131) (mars 1997) ; [Microsoft Learn, DHCP](https://learn.microsoft.com/en-us/windows-server/networking/technologies/dhcp/dhcp-top) (consultée en décembre 2026)
{ .doc-ref }

### Wi-Fi du bureau : couverture, canaux et 802.1X
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; les normes Wi-Fi évoluent, réglages à vérifier selon le matériel">Valable · 12/2026</span>

« Le Wi-Fi est lent » cache trois problèmes différents, que je sépare toujours. La **couverture** : le signal arrive-t-il assez fort là où les gens s'assoient ? Les **canaux** : les <span class="term" data-term="access-point">bornes Wi-Fi</span> voisines se gênent-elles en émettant sur le même <span class="term" data-term="wifi-channel">canal Wi-Fi</span> ? L'**authentification** : l'appareil a-t-il le droit d'entrer, et par quelle méthode ?

| Symptôme | Cause probable | Ce que je vérifie |
|---|---|---|
| ça décroche seulement dans la salle du fond | couverture : un mur porteur, une borne trop loin | la force du signal mesurée à cet endroit |
| ça rame partout à 10 h, pas à 8 h | saturation : trop d'appareils par borne, canaux qui se chevauchent | le nombre de clients par borne, les canaux utilisés |
| un seul portable n'entre plus | authentification : certificat expiré, profil manquant | les journaux du serveur d'authentification |
| tout le monde perd le Wi-Fi d'un coup | un changement : profil MDM, certificat du serveur, mise à jour des bornes | ce qui a changé hier |

Sur la bande 2,4 GHz, seuls trois canaux ne se chevauchent pas (1, 6 et 11) : deux bornes voisines sur les canaux 1 et 2 se gênent. La bande 5 GHz offre beaucoup plus de canaux mais porte moins loin ; la bande 6 GHz (Wi-Fi 6E et suivants) encore plus de canaux, avec une portée encore plus courte. En entreprise, je laisse le contrôleur des bornes choisir les canaux automatiquement et je vérifie le résultat.

``` { .text .ex-ref title="Référence · netsh wlan show interfaces sous Windows (extrait, valeurs inventées)" }
C:\> netsh wlan show interfaces

    Name                   : Wi-Fi
    State                  : connected
    SSID                   : acme-corp
    Radio type             : 802.11ax
    Authentication         : WPA2-Enterprise
    Channel                : 6
    Receive rate (Mbps)    : 72
    Signal                 : 38%
```

Ici, trois indices : un signal faible (38 %), la bande 2,4 GHz (canal 6) alors que la borne propose aussi le 5 GHz, et un débit bas. Je regarde d'abord la couverture à cet endroit.

L'authentification 802.1X (norme IEEE 802.1X, révision 2020) remplace le mot de passe Wi-Fi partagé : chaque appareil géré présente un certificat poussé par le MDM, et un serveur <span class="term" data-term="radius">RADIUS</span> (RFC 2865, juin 2000) dit oui ou non. Quand grace part, son portable rendu perd son certificat ; il n'y a pas de mot de passe à changer pour tout le bureau.

**Quand** j'investis dans le Wi-Fi : plus de visios que de postes filaires, des plaintes concentrées sur des salles ou des heures. **Pourquoi** 802.1X : un mot de passe partagé ne se retire à personne en particulier. **Comment** : une mesure de couverture (une carte du signal relevée pièce par pièce) avant d'acheter des bornes, les canaux en automatique, 802.1X avec certificats pour les appareils gérés, un réseau invité séparé pour le reste.

**Risques.** Ajouter des bornes sans mesurer aggrave souvent le problème : elles se gênent entre elles sur les mêmes canaux. Le certificat du serveur RADIUS expire un jour, et ce jour-là plus aucun appareil n'entre : son échéance va dans le [calendrier des renouvellements](#calendrier-des-renouvellements). Un profil Wi-Fi faux poussé à tout le parc coupe le réseau de tout le monde, et la correction ne leur parvient plus faute de réseau : je teste sur un anneau pilote ([Déploiement par anneaux](#deploiement-par-anneaux)).

:material-book-open-variant: Doc de référence : [Apple, « Recommended settings for Wi-Fi routers and access points »](https://support.apple.com/en-us/102766) (consultée en décembre 2026) ; [Microsoft Learn, « Network access » (802.1X et EAP)](https://learn.microsoft.com/en-us/windows-server/networking/technologies/extensible-authentication-protocol/network-access) (consultée en novembre 2026) ; [RFC 2865, RADIUS](https://www.rfc-editor.org/rfc/rfc2865) (juin 2000)
{ .doc-ref }

### VPN, ZTNA ou proxy
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; offres du marché à vérifier">Valable · 12/2026</span>

Les trois font passer le trafic par un point de contrôle, mais ne répondent pas au même besoin. Le <span class="term" data-term="vpn">VPN</span> classique met l'ordinateur « dans » le réseau de l'entreprise : une fois connecté, il voit souvent bien plus que l'application dont il a besoin. Le <span class="term" data-term="ztna">ZTNA</span> (*Zero Trust Network Access*) publie chaque application séparément derrière un point d'accès qui vérifie la personne et l'appareil à chaque requête, dans l'esprit de [BeyondCorp](#confiance-de-lappareil-et-acces-conditionnel). Le <span class="term" data-term="forward-proxy">proxy sortant</span> contrôle l'autre sens : les sites d'internet que les salariés ouvrent (filtrage, journalisation, parfois inspection du contenu). Ne pas le confondre avec le [reverse proxy](outils.md#reverse-proxies-nginx-caddy-traefik-envoy), placé devant une application pour recevoir les visiteurs.

| Je veux... | Le bon outil | Exemple |
|---|---|---|
| que grace, en télétravail, ouvre l'intranet RH et seulement lui, depuis son portable géré | ZTNA | un portier devant l'intranet RH, qui vérifie sa passkey et l'état de son Mac |
| qu'un vieux logiciel de comptabilité qui parle à un serveur par un protocole maison marche hors du bureau | VPN, limité à ce serveur | un tunnel qui n'ouvre que l'adresse et le port de ce serveur |
| bloquer les sites de logiciels piratés et garder une trace des téléchargements | proxy sortant | une règle de filtrage par catégorie de sites, sur tous les postes, même à la maison |

*Cloudflare WARP : concurrent de Zscaler Client Connector, Tailscale ; complémentaire de Okta, CrowdStrike Falcon*
{ .tool-rel }

Exemples d'offres : Cloudflare Access avec le client WARP installé sur les postes, Zscaler Private Access, Tailscale (liste à vérifier). Plusieurs éditeurs vendent ZTNA et proxy sortant dans une même offre, souvent appelée SASE ; le nom compte moins que le besoin couvert.

```mermaid
flowchart LR
    subgraph VPN["VPN classique"]
        A1["Portable"] --> V["Passerelle VPN"] --> NET["Tout le réseau interne"]
        NET --> X1["Appli RH"]
        NET --> X2["Wiki"]
        NET --> X3["Serveurs"]
    end
    subgraph ZT["ZTNA"]
        A2["Portable"] --> P["Point d'accès<br/>identité et appareil"]
        P -- "autorisé" --> Y1["Wiki seulement"]
    end
    subgraph PX["Proxy sortant"]
        A3["Portable"] --> F["Proxy<br/>filtrage et journal"]
        F --> W["Sites d'internet"]
    end
```

**Quand** : ZTNA par défaut pour les applications internes ; VPN réduit à ce qui ne peut pas passer derrière un ZTNA ; proxy sortant quand une obligation (sécurité, conformité) demande de filtrer ou de tracer la navigation. **Pourquoi** : le VPN donne trop de droits d'un coup, le ZTNA réduit chaque accès au strict besoin, le proxy protège contre ce qui vient d'internet. **Comment** : j'inventorie les flux (qui atteint quoi, par quel port), je passe les applications au ZTNA une par une, et je coupe le VPN quand la dernière application l'a quitté.

**Risques.** Une migration VPN vers ZTNA oublie toujours une application ancienne qui ne marche qu'en réseau interne : j'inventorie les flux avant de couper le VPN. Un proxy sortant qui déchiffre le trafic casse des applications (voir [Certificats TLS](#certificats-tls-et-chaine-de-confiance)) et voit des données personnelles : je limite ce qu'il déchiffre et je l'annonce aux salariés. Un client ZTNA ou proxy en panne sur les postes coupe tout le monde : il fait partie des pannes à préparer ([Continuité d'activité](#continuite-dactivite)).

:material-book-open-variant: Doc de référence : [NIST SP 800-207, Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final) (août 2020) ; [NIST SP 800-215, « Guide to a Secure Enterprise Network Landscape »](https://csrc.nist.gov/pubs/sp/800/215/final) (novembre 2022)
{ .doc-ref }

### Certificats TLS et chaîne de confiance
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; durée de vie maximale des certificats publics en baisse, à vérifier">Valable · 12/2026</span>

Quand ada ouvre `https://wiki.acme.example`, son navigateur veut deux garanties : personne ne lit l'échange, et le serveur est bien le wiki d'acme, pas un imposteur. <span class="term" data-term="tls">TLS</span> (version 1.3, RFC 8446, août 2018) apporte les deux. La deuxième garantie repose sur un <span class="term" data-term="x509-certificate">certificat</span> : une carte d'identité du serveur, signée par une <span class="term" data-term="certificate-authority">autorité de certification</span>. Le navigateur ne connaît pas cette autorité directement : il remonte la <span class="term" data-term="chain-of-trust">chaîne de confiance</span>, du certificat du serveur à un certificat intermédiaire, puis à un certificat racine qu'il a déjà dans son magasin de confiance (fourni par le système ou par le navigateur lui-même).

!!! noob "As noob"
    C'est la recommandation par relations : je ne connais pas le serveur, mais il me montre une lettre signée par quelqu'un, qui lui-même a une lettre signée par une personne que je connais et en qui j'ai confiance. Si un maillon manque, ou si la personne du bout n'est pas dans mon carnet, je refuse. **Un certificat est accepté seulement si la chaîne remonte jusqu'à une racine que mon appareil connaît déjà.**

``` { .text .ex-ref title="Référence · openssl s_client, la chaîne présentée par le serveur (extrait, noms inventés)" }
$ openssl s_client -connect wiki.acme.example:443 -servername wiki.acme.example

Certificate chain
 0 s:CN = wiki.acme.example
   i:C = US, O = Example Trust, CN = Example Intermediate R2
 1 s:C = US, O = Example Trust, CN = Example Intermediate R2
   i:C = US, O = Example Trust, CN = Example Root X1
---
Verify return code: 0 (ok)
```

La ligne `s:` est le titulaire, la ligne `i:` celui qui a signé. Je vérifie que chaque `i:` correspond au `s:` du maillon suivant, et que `Verify return code` vaut 0. Les erreurs classiques : certificat expiré, nom différent de l'adresse demandée, intermédiaire oublié par le serveur, racine inconnue du poste.

**L'inspection TLS, cause fréquente de pannes.** Un proxy sortant qui veut lire le trafic chiffré pratique l'<span class="term" data-term="tls-inspection">inspection TLS</span> : il se place au milieu, déchiffre, puis rechiffre avec un certificat qu'il fabrique à la volée, signé par une racine de l'entreprise. Le MDM installe cette racine dans le magasin du système, donc le navigateur ne voit rien. Mais beaucoup d'outils de développeurs ne lisent pas le magasin du système : Node.js, Python avec `requests` ou `pip`, Git, Docker ont leur propre liste de racines. Résultat le lundi où l'inspection est activée :

``` { .text .ex-illus title="Illustration · ce que voit une développeuse le jour où l'inspection TLS est activée" }
$ npm install
npm ERR! code SELF_SIGNED_CERT_IN_CHAIN
npm ERR! request to https://registry.npmjs.org/... failed: self-signed certificate in certificate chain

$ pip install requests
... SSL: CERTIFICATE_VERIFY_FAILED ... unable to get local issuer certificate
```

Les applications qui vérifient elles-mêmes le certificat attendu (l'épinglage de certificat, fréquent dans les applications mobiles et certains clients de visio ou de sauvegarde) refusent tout simplement de se connecter. L'alerte de la CISA « HTTPS Interception Weakens TLS Security » (mars 2017) rappelle aussi que des produits d'inspection affaiblissent la sécurité qu'ils prétendent renforcer, par exemple en vérifiant mal le certificat du vrai serveur.

**Quand** j'active l'inspection TLS : seulement si une obligation précise le demande, et avec une liste d'exclusions (santé, banque, outils qui épinglent, registres de paquets des développeurs). **Pourquoi** la chaîne de confiance compte au quotidien : la moitié des « ça marche dans le navigateur mais pas dans mon outil » viennent d'une racine absente du magasin de cet outil. **Comment** : je lis la chaîne avec `openssl s_client`, je compare le magasin du système et celui de l'outil, et je pousse la racine de l'entreprise aux bons endroits (variables `NODE_EXTRA_CA_CERTS` pour Node.js, `REQUESTS_CA_BUNDLE` pour Python `requests`) par le MDM.

**Risques.** Un certificat qui expire coupe un service d'un coup, à heure fixe : je surveille les échéances et j'automatise le renouvellement quand je peux (protocole ACME). La durée de vie maximale des certificats publics diminue par étapes dans les années à venir (décision du CA/Browser Forum, à vérifier) : un renouvellement manuel une fois par an ne suffira plus. Installer la racine d'inspection sans prévenir les salariés pose un problème de confiance et de RGPD : je l'annonce et je documente ce qui est déchiffré.

:material-book-open-variant: Doc de référence : [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (août 2018) ; [RFC 5280, certificats X.509 sur internet](https://www.rfc-editor.org/rfc/rfc5280) (mai 2008) ; [CISA, « HTTPS Interception Weakens TLS Security »](https://www.cisa.gov/news-events/alerts/2017/03/16/https-interception-weakens-tls-security) (mars 2017)
{ .doc-ref }

### Split DNS : joignable depuis internet, pas depuis le bureau
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Le cas classique : grace ouvre `status.acme.example` sur son téléphone en 4G, ça marche ; sur son portable au bureau, « adresse introuvable ». Le service n'est pas en panne : le bureau et internet ne reçoivent pas la même réponse DNS. C'est le <span class="term" data-term="split-dns">split DNS</span> (on dit aussi *split-horizon*, défini dans la RFC 9499, publiée en mars 2024) : le DNS interne d'acme répond pour `acme.example` avec les adresses internes, et le DNS public avec les adresses publiques. Si un nom n'existe que dans la version publique, le DNS interne répond qu'il n'existe pas.

```mermaid
flowchart LR
    T["Téléphone de grace<br/>en 4G"] --> PUB["DNS public<br/>acme.example"]
    PUB -- "status.acme.example = 203.0.113.10" --> OK["la page s'ouvre"]
    L["Portable de grace<br/>au bureau"] --> INT["DNS interne<br/>acme.example (copie interne)"]
    INT -- "status.acme.example inconnu : NXDOMAIN" --> KO["adresse introuvable"]
```

!!! noob "As noob"
    C'est l'annuaire interne de l'entreprise et les Pages Jaunes : à l'accueil, on me donne le numéro de poste interne ; dehors, le standard public. Si un nouveau service n'a été ajouté qu'aux Pages Jaunes, l'accueil répond « inconnu ». **Quand une adresse marche dehors et pas au bureau, je compare d'abord les deux annuaires.**

Les causes, de la plus fréquente à la plus rare :

| Cause | Comment je la reconnais | Correction |
|---|---|---|
| le nom n'existe que dans le DNS public, et le DNS interne fait autorité pour toute la zone `acme.example` | `NXDOMAIN` au bureau, `NOERROR` avec `dig @1.1.1.1` | ajouter le nom dans la zone interne, ou ne garder en interne que les sous-zones vraiment internes (`corp.acme.example`) |
| le DNS interne donne une ancienne adresse privée | `NOERROR` mais adresse différente entre les deux résolveurs | corriger l'enregistrement interne |
| l'application est hébergée au bureau, et le routeur ne renvoie pas vers l'intérieur une adresse publique demandée depuis l'intérieur (<span class="term" data-term="hairpin-nat">hairpin NAT</span> absent) | le nom donne la bonne adresse publique, mais la connexion n'aboutit pas, seulement depuis le bureau | une réponse interne qui donne l'adresse privée, ou activer le hairpin sur le routeur |
| le proxy ou le pare-feu du bureau bloque la catégorie du site, ou l'inspection TLS casse la connexion | DNS correct, erreur de certificat ou page de blocage | exception dans le proxy |

La version à éviter, puis la version recommandée, pour la zone interne :

``` { .text .ex-bad title="À éviter" }
; À éviter : le DNS interne fait autorité pour toute la zone publique
; chaque nouveau nom public doit être recopié ici à la main, sinon NXDOMAIN au bureau
acme.example.           SOA   dns1.acme.example. ...
wiki.acme.example.      A     10.20.4.15
; status.acme.example manque : il existe seulement dans le DNS public
```

Ce qui se passe : le jour où le marketing publie `status.acme.example` chez un hébergeur, tout internet le voit, sauf le bureau.

``` { .text .ex-good title="Recommandé" }
; Bien : le DNS interne fait autorité seulement pour une sous-zone vraiment interne
; tous les autres noms d'acme.example sont résolus par le DNS public
corp.acme.example.        SOA   dns1.corp.acme.example. ...
wiki.corp.acme.example.   A     10.20.4.15
```

**Quand** le split DNS est utile : une même adresse doit mener à l'adresse interne au bureau et à l'adresse publique ailleurs. **Pourquoi** il piège : deux annuaires à tenir à jour, et rien ne signale l'oubli dans l'un d'eux. **Comment** je diagnostique : `dig` sur le résolveur du bureau puis sur un résolveur public, je compare statut et adresse, puis je teste la connexion à l'adresse obtenue.

**Risques.** Deux annuaires tenus à la main divergent tôt ou tard : je réduis la partie interne au strict nécessaire et je mets les deux zones dans Git, avec revue ([La configuration dans Git](#la-configuration-dans-git)). Avec un ZTNA ou un VPN, le poste peut utiliser le DNS interne même à la maison, et le même problème apparaît alors en télétravail.

:material-book-open-variant: Doc de référence : [RFC 9499, DNS Terminology (définition de « split DNS »)](https://www.rfc-editor.org/rfc/rfc9499) (mars 2024) ; [RFC 4787, NAT Behavioral Requirements (hairpinning)](https://www.rfc-editor.org/rfc/rfc4787) (janvier 2007)
{ .doc-ref }

### Segmenter : salariés, invités et objets connectés
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Au bureau d'acme se branchent les portables des salariés, les téléphones des visiteurs, et des <span class="term" data-term="iot-device">objets connectés</span> : imprimantes, écrans des salles de réunion, lecteurs de badges, caméras. Ces objets sont rarement mis à jour. Si une caméra vulnérable est sur le même réseau que les portables, un attaquant qui la prend peut atteindre tous les postes. La <span class="term" data-term="network-segmentation">segmentation réseau</span> sépare ces populations, et un <span class="term" data-term="vlan">VLAN</span> (réseau local virtuel, norme IEEE 802.1Q) est le moyen courant : plusieurs réseaux séparés qui partagent les mêmes câbles et les mêmes bornes, chacun avec sa plage d'adresses et ses règles.

| Segment | Qui s'y connecte | Ce qu'il peut atteindre |
|---|---|---|
| salariés | portables gérés, par 802.1X | internet et les applications internes autorisées |
| invités | visiteurs, appareils personnels, avec une page d'accueil | internet seulement, isolés les uns des autres |
| objets connectés | imprimantes, écrans, badges, caméras | seulement les serveurs dont ils ont besoin (impression, gestion des badges) |
| administration | interfaces de gestion des bornes et des commutateurs | joignable seulement depuis les postes de l'équipe IT |

Les règles entre segments sont écrites dans le pare-feu. La version à éviter, puis la version recommandée :

``` { .yaml .ex-bad title="À éviter" }
# À éviter : les segments existent, mais tout le monde parle à tout le monde
rules:
  - from: any
    to: any
    action: allow
```

Ce qui se passe : une caméra compromise atteint les portables, et le portable d'un visiteur voit l'imprimante des RH.

``` { .yaml .ex-good title="Recommandé" }
# Bien : chaque segment ne voit que ce dont il a besoin, le reste est refusé
rules:
  - from: employees
    to: printers
    ports: [631]          # impression IPP
    action: allow
  - from: iot
    to: badge-server
    ports: [443]
    action: allow
  - from: guests
    to: internet
    action: allow
  - from: any
    to: any
    action: deny
```

**Quand** : dès qu'un objet connecté ou un visiteur entre au bureau, donc presque toujours. **Pourquoi** : limiter ce qu'un appareil compromis atteint, et éviter qu'un visiteur épuise les adresses des salariés. **Comment** : je liste les populations, je crée un segment par population, j'écris les règles en partant de « tout refusé », puis j'ajoute les flux réellement nécessaires, relevés pendant une semaine d'observation.

**Risques.** Un écran de salle de réunion qui doit recevoir le partage d'écran des portables a besoin d'un flux de diffusion entre segments : sans ce flux, plus personne ne projette, et l'équipe ouvre tout pour « réparer ». Je liste ces flux avant de couper. Trop de segments rendent les règles illisibles : quatre ou cinq suffisent dans un bureau de 300 personnes [chiffre d'exemple].

:material-book-open-variant: Doc de référence : [NIST SP 800-215, « Guide to a Secure Enterprise Network Landscape »](https://csrc.nist.gov/pubs/sp/800/215/final) (novembre 2022) ; norme IEEE 802.1Q (révision 2022, site de l'IEEE qui bloque les vérifications automatiques, à vérifier dans un navigateur)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | le Wi-Fi invité est séparé du réseau interne, et quelqu'un sait lire une réponse `dig` |
    | N2 | les appareils gérés se connectent par 802.1X avec un certificat poussé par le MDM ; salariés, invités et objets connectés sont dans des segments séparés ; les zones DNS sont dans Git |
    | N3 | les applications internes sont publiées par ZTNA, un appareil non conforme est refusé sans geste humain, et les certificats se renouvellent seuls |
    | N4 | l'équipe suit le nombre d'applications encore accessibles seulement par VPN, les tickets réseau par cause (DNS, Wi-Fi, certificat) et les échéances de certificats, et traite d'abord la cause la plus fréquente |

    **Je mesure** : le nombre de tickets réseau par cause et par mois (outil de tickets, catégorie « réseau » détaillée) et le nombre de jours avant l'expiration du prochain certificat critique (surveillance des certificats, alerte à 30 jours).

## Parc matériel et cycle de vie

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Chez acme.example, 300 salariés ont chacun un portable, souvent un écran et un casque, parfois un téléphone. Chaque appareil a une vie : acheté, stocké, attribué, réparé, réattribué, puis effacé et sorti du parc. Si je perds la trace d'un seul de ces moments, je paie un portable qui dort dans un tiroir, je réattribue un portable encore lié à l'ancien utilisateur, ou je ne sais pas prouver qu'un portable volé était chiffré. Cette section suit cette vie dans l'ordre. L'inscription automatique au MDM est décrite dans [Enrôlement zero-touch](#enrolement-zero-touch).

```mermaid
stateDiagram-v2
    state "Attribué" as Attribue
    state "Réparation" as Reparation
    state "Effacé" as Efface
    [*] --> Commande
    Commande --> Stock: reçu, étiqueté, inventorié
    Stock --> Attribue: remis à ada
    Attribue --> Reparation: panne
    Reparation --> Attribue: réparé
    Attribue --> Retour: départ ou renouvellement
    Retour --> Efface: effacement sécurisé
    Efface --> Stock: réattribuable
    Efface --> Sortie: trop ancien ou en panne
    Attribue --> Perdu: perte ou vol
    Perdu --> Sortie: verrouillé, effacé, déclaré
    Sortie --> [*]
```

### Stock, inventaire et attribution
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

L'<span class="term" data-term="asset-inventory">inventaire du parc</span> est la liste de tous les appareils de l'entreprise, avec pour chacun : numéro de série, modèle, date d'achat, fin de garantie, état (en stock, attribué, en réparation, sorti) et, s'il est attribué, à qui. Le MDM connaît l'état technique des appareils inscrits, mais pas ceux qui dorment dans un carton, ni les écrans, ni la date de fin de garantie : l'inventaire du parc est donc un outil à part, relié au MDM et au SIRH. Une <span class="term" data-term="asset-tag">étiquette d'inventaire</span> collée sur chaque appareil fait le lien entre l'objet et sa ligne.

*Snipe-IT : complémentaire de Jamf, Microsoft Intune, Kandji*
{ .tool-rel }

Exemples d'outils : Snipe-IT (open source), ou le module de gestion de parc de l'outil de tickets (à vérifier selon l'outil). La règle que je fixe : **une ligne d'inventaire change d'état à chaque geste**, et chaque attribution est rattachée à une personne du SIRH, pas à un nom tapé à la main.

``` { .text .ex-illus title="Illustration · une ligne d'inventaire et son historique" }
étiquette   ACME-0412
série       C02XK1ABCDEF          modèle   portable 14 pouces, 2025
achat       2025-03-04            garantie jusqu'au 2028-03-03
état        attribué              à        ada (SIRH 10234, team-core)
historique
  2025-03-10  reçu, étiqueté, inscrit au MDM
  2025-03-14  attribué à grace
  2026-11-30  rendu par grace (départ), effacé, remis en stock
  2026-12-01  attribué à ada
```

Le **stock tampon** est le petit nombre de portables prêts à partir : un arrivant de dernière minute, un portable tombé en panne la veille d'un déplacement. Je le dimensionne sur les arrivées prévues et le taux de panne, par exemple 5 % du parc [chiffre d'exemple].

**Quand** : dès quelques dizaines d'appareils, ou au premier audit (ISO 27001 demande un inventaire des actifs). **Pourquoi** : sans inventaire, je ne sais ni ce que j'ai, ni ce qui manque après un départ, ni ce qui arrive en fin de garantie. **Comment** : un outil d'inventaire, une étiquette par appareil, un rapprochement mensuel automatique entre inventaire, MDM et SIRH.

**Risques.** Un inventaire tenu dans un tableur sans rapprochement dérive en quelques mois : des portables « attribués » à des personnes parties. Le rapprochement mensuel signale trois cas : appareil dans le MDM mais pas dans l'inventaire, appareil attribué à une personne absente du SIRH, appareil qui ne s'est pas connecté depuis 30 jours [seuil d'exemple]. Un stock tampon trop gros immobilise de l'argent et vieillit sur l'étagère.

:material-book-open-variant: Doc de référence : [Snipe-IT, documentation](https://snipe-it.readme.io/docs) (consultée en décembre 2026) ; [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) (2022, contrôle 5.9 « inventaire des informations et autres actifs associés », numéro à vérifier ; site qui bloque les vérifications automatiques)
{ .doc-ref }

### Achats et renouvellement
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Les <span class="term" data-term="procurement">achats</span> de matériel suivent un catalogue court : deux ou trois modèles de portable (standard, puissant pour les développeurs, léger pour les commerciaux), un écran, un casque. Un catalogue court veut dire moins de pièces détachées, moins de cas de support et des images de configuration testées. Le <span class="term" data-term="device-refresh-cycle">cycle de renouvellement</span> fixe à quel âge un appareil est remplacé, par exemple 3 ans pour un portable de développeur et 4 ans pour un portable standard [durées d'exemple].

| Situation | Choix | Pourquoi |
|---|---|---|
| un portable de développeur a 3 ans et compile deux fois plus lentement que les neufs | renouvellement à l'échéance | le temps perdu coûte plus que le portable |
| un portable standard a 3 ans, marche bien et reste couvert par la garantie | prolonger d'un an | le renouvellement n'apporte rien à la personne |
| un modèle n'est plus mis à jour par son système d'exploitation | renouvellement avant la fin des correctifs | un poste sans correctifs de sécurité n'est plus conforme |
| l'entreprise veut lisser la dépense | location longue durée plutôt qu'achat | coût mensuel fixe, reprise des appareils en fin de contrat |

Je raisonne en <span class="term" data-term="total-cost-ownership">coût total de possession</span> : prix d'achat, plus garantie, plus temps du support, plus valeur de revente ou de reprise. Je commande assez tôt : les délais de livraison varient de quelques jours à plusieurs semaines selon les modèles et la période [à vérifier auprès du revendeur].

**Quand** je revois le catalogue et le cycle : une fois par an, et quand un modèle sort du support du système. **Pourquoi** : un parc homogène coûte moins cher à faire vivre qu'un parc où chaque achat a été fait au cas par cas. **Comment** : un catalogue publié dans le portail de demandes, une commande passée chez un revendeur qui inscrit les numéros de série dans Apple Business Manager ou Windows Autopilot, et une liste des renouvellements du trimestre tirée de l'inventaire.

**Risques.** Acheter « le moins cher » donne des modèles différents à chaque commande et multiplie les cas de support. Un renouvellement fixe sans regarder l'état réel jette des portables encore bons ; un renouvellement repoussé sans fin garde des postes lents et parfois hors correctifs. Un achat passé hors du revendeur habituel n'arrive pas dans Apple Business Manager ou Autopilot, et le portable ne s'inscrit pas seul au MDM.

:material-book-open-variant: Doc de référence : [Apple, « Apple Platform Deployment »](https://support.apple.com/guide/deployment/welcome/web) (consultée en décembre 2026) ; [Microsoft Learn, Windows Autopilot](https://learn.microsoft.com/en-us/autopilot/overview) (consultée en novembre 2026)
{ .doc-ref }

### Garantie et réparation
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

La <span class="term" data-term="hardware-warranty">garantie</span> du constructeur couvre les pannes pendant une durée fixe, et une extension peut ajouter la casse accidentelle ou l'intervention sur place. Ce qui compte pour ada, ce n'est pas la garantie, c'est le temps sans portable. Je vise donc d'abord un **échange immédiat** depuis le stock tampon, puis la réparation du portable en panne, qui revient en stock.

``` { .text .ex-illus title="Illustration · l'écran du portable d'ada se fend un mardi" }
10 h 00   ada ouvre un ticket « écran fendu » ; sa ligne d'inventaire dit : garantie avec casse jusqu'en 2028
10 h 30   le support lui remet un portable du stock tampon, déjà inscrit au MDM
10 h 45   ada se connecte, ses fichiers sont sur le drive : elle reprend le travail
11 h 00   le portable abîmé passe à l'état « en réparation », sa session est fermée
J+1       enlèvement par le constructeur ; si le disque doit être changé, il est effacé avant
J+6       retour réparé, remis en stock
```

**Quand** je prends une extension de garantie : quand le prix d'une réparation hors garantie (un écran, une carte mère) approche celui de l'extension sur la durée de vie prévue. **Pourquoi** : la garantie coûte moins cher qu'une réparation, et l'échange depuis le stock coûte moins cher qu'une journée perdue. **Comment** : la date de fin de garantie dans l'inventaire, une alerte avant son échéance, un stock tampon, et des données qui vivent dans le drive, pas sur le disque, pour que changer de portable ne fasse rien perdre.

**Risques.** Envoyer un portable en réparation avec ses données expose ces données au réparateur : le disque est chiffré, la session fermée, et si le disque est remplacé, l'ancien est effacé ou gardé ([Effacement sécurisé](#effacement-securise-avant-reattribution)). Un portable réparé revient parfois sans être reconnu par le MDM après un changement de carte mère : je vérifie son inscription avant de le remettre en stock.

:material-book-open-variant: Doc de référence : [Apple, « Apple Platform Deployment »](https://support.apple.com/guide/deployment/welcome/web) (consultée en décembre 2026)
{ .doc-ref }

### Effacement sécurisé avant réattribution
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; NIST SP 800-88 révisé en septembre 2025">Valable · 12/2026</span>

Quand grace part, son portable va bientôt à ada. Entre les deux, il doit être vidé de tout ce qui appartient à grace : fichiers, sessions, comptes enregistrés. Supprimer les fichiers ne suffit pas, ils restent lisibles avec un outil de récupération. L'<span class="term" data-term="secure-wipe">effacement sécurisé</span> rend les données irrécupérables. Le NIST SP 800-88 (révision 2, septembre 2025) distingue trois niveaux : effacer (*clear*), purger (*purge*, résiste à un laboratoire) et détruire (*destroy*, le support physique).

Sur un portable récent dont le disque est chiffré, l'effacement le plus rapide et le plus sûr est l'**effacement cryptographique** : détruire la clé de chiffrement rend tout le disque illisible en quelques secondes. C'est ce que font « Effacer contenu et réglages » sur un Mac récent et la commande d'effacement du MDM (à vérifier selon le modèle et la version du système).

Avant de réattribuer, je vérifie aussi le <span class="term" data-term="activation-lock">verrouillage d'activation</span> d'Apple : un appareil encore lié au compte Apple personnel de grace refuse de démarrer pour ada. Un appareil supervisé par le MDM permet de lever ce verrou avec un code de contournement gardé par le MDM.

``` { .text .ex-bad title="À éviter" }
À éviter : réattribuer après un simple nettoyage
1. supprimer le compte de grace dans les réglages du portable
2. vider la corbeille
3. remettre le portable à ada
```

Ce qui se passe : les fichiers de grace restent récupérables, ses mots de passe enregistrés dans le navigateur aussi, et le verrouillage d'activation peut bloquer le portable au premier redémarrage.

``` { .text .ex-good title="Recommandé" }
Bien : effacer par le MDM, vérifier, tracer
1. lever le verrouillage d'activation par le MDM (code de contournement)
2. envoyer la commande d'effacement du MDM (effacement cryptographique)
3. vérifier que le portable redémarre sur l'assistant de configuration
4. inventaire : état « effacé », date, auteur, méthode
5. le portable se réinscrit seul au MDM pour ada (zero-touch)
```

Sur iPhone et iPad, Apple propose « Return to Service » : le MDM efface l'appareil et le réinscrit sans geste manuel (iOS 17 et suivants, à vérifier). Sur Windows, Windows Autopilot Reset remet le poste à zéro en gardant son inscription. Pour un appareil qui sort définitivement du parc, j'exige du prestataire de recyclage un certificat d'effacement ou de destruction par numéro de série.

**Quand** : à chaque changement de main, à chaque sortie du parc, et avant d'envoyer un disque en réparation. **Pourquoi** : les données de grace ne doivent pas suivre son portable, et un auditeur demande la preuve de l'effacement. **Comment** : la commande d'effacement du MDM, une vérification, une ligne dans l'inventaire.

**Risques.** Un effacement sans trace ne prouve rien à l'auditeur : chaque effacement laisse une ligne datée. Effacer trop tôt le portable d'un salarié visé par un contentieux détruit des données qu'il fallait garder : je vérifie avec le juridique avant d'effacer un poste soumis à une conservation légale ([Vault](#vault-conservation-et-conservation-legale)). Un verrouillage d'activation oublié transforme un portable en presse-papier jusqu'à ce que l'ancien utilisateur, parti, réponde.

:material-book-open-variant: Doc de référence : [NIST SP 800-88 Rev. 2, « Guidelines for Media Sanitization »](https://csrc.nist.gov/pubs/sp/800/88/r2/final) (septembre 2025) ; [Apple, « Erase Apple devices »](https://support.apple.com/guide/deployment/erase-devices-dep0a819891e/web) (consultée en décembre 2026) ; [Apple, « Activation Lock on Apple devices »](https://support.apple.com/guide/deployment/activation-lock-depf4ab94ef1/web) (consultée en décembre 2026) ; [Apple, « Use Return to Service for Apple devices »](https://support.apple.com/guide/deployment/use-return-to-service-for-apple-devices-dep17cb455a0/web) (consultée en décembre 2026) ; [Microsoft Learn, Windows Autopilot Reset](https://learn.microsoft.com/en-us/autopilot/windows-autopilot-reset) (consultée en décembre 2026)
{ .doc-ref }

### Perte et vol
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Un vendredi soir, ada oublie son portable dans un train. Ce qui compte n'est pas le prix du portable, c'est ce qu'il permet d'atteindre : sa boîte mail, ses documents, des sessions ouvertes. Je suis une procédure écrite à l'avance, dans l'ordre :

``` { .text .ex-illus title="Illustration · le portable d'ada est perdu, la première heure" }
T+0     ada prévient par le portail ou par téléphone (numéro affiché dans le guide d'accueil)
T+5     fournisseur d'identité : révoquer les sessions et les jetons d'ada
T+10    MDM : verrouiller le portable à distance, avec un message « appelez le +33 1 00 00 00 00 »
T+15    inventaire : état « perdu », date, lieu, circonstances
T+20    vérifier dans le MDM que le disque était chiffré (preuve datée pour la suite)
T+30    remettre à ada un portable du stock tampon ; elle se reconnecte et retrouve ses fichiers dans le drive
J+7     pas retrouvé : effacement à distance, déclaration de vol ou de perte pour l'assurance
```

Le <span class="term" data-term="remote-lock">verrouillage à distance</span> passe avant l'effacement : s'il est retrouvé, le portable verrouillé redevient utilisable ; effacé, il faut tout réinstaller. Si le vol est certain ou si le portable contenait des données sensibles hors du drive, j'efface tout de suite. Les deux commandes ne partent que lorsque l'appareil se connecte à internet : la révocation des sessions, elle, agit immédiatement côté serveur.

Côté RGPD, la perte d'un appareil contenant des données personnelles est une violation de données à évaluer. Si le disque était chiffré et la clé non compromise, le risque pour les personnes est en général faible et l'information des personnes concernées n'est pas exigée (article 34 du RGPD) ; la notification à l'autorité (article 33) dépend de l'évaluation du risque. À vérifier avec le délégué à la protection des données, qui tient le registre des violations.

**Quand** : à chaque perte ou vol, sans attendre de savoir si le portable sera retrouvé. **Pourquoi** : les sessions ouvertes sont le vrai danger, pas le matériel. **Comment** : un numéro et un formulaire connus de tous, une procédure qui révoque, verrouille, trace et remplace, et la preuve du chiffrement exportée.

**Risques.** Une procédure qui dépend d'une seule personne joignable échoue le vendredi soir : n'importe qui de l'astreinte peut la dérouler, et elle tient sur une page. Un salarié qui craint d'être blâmé tarde à prévenir : je dis clairement que prévenir vite ne coûte rien. Un portable non chiffré perdu transforme un incident matériel en violation de données : l'accès conditionnel refuse déjà les postes non chiffrés ([Chiffrement du disque](#chiffrement-du-disque)).

:material-book-open-variant: Doc de référence : [Apple, « Lock and locate Apple devices »](https://support.apple.com/guide/deployment/lock-and-locate-devices-depb980a0be4/web) (consultée en décembre 2026) ; [Règlement (UE) 2016/679 (RGPD), articles 33 et 34](https://eur-lex.europa.eu/eli/reg/2016/679/oj) (avril 2016, site qui filtre les vérifications automatiques, à vérifier dans un navigateur)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un inventaire existe, même dans un tableur, avec le numéro de série et le détenteur de chaque portable |
    | N2 | chaque appareil a une étiquette, l'inventaire est rapproché chaque mois du MDM et du SIRH, l'effacement passe par le MDM et laisse une trace |
    | N3 | un départ ou une perte déclenche seul les tâches (récupération, verrouillage, effacement), et un portable rendu se réinscrit seul pour le suivant |
    | N4 | l'équipe suit le délai de remplacement d'un portable en panne, le taux de pannes par modèle et le coût total par poste, et choisit le catalogue et le cycle d'après ces chiffres |

    **Je mesure** : le délai médian entre le signalement d'une panne et la remise d'un portable de remplacement (outil de tickets) et le nombre d'écarts au rapprochement mensuel inventaire, MDM et SIRH.

## Fournisseurs et contrats

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Presque tout ce que j'administre appartient à quelqu'un d'autre : le fournisseur d'identité, la suite collaborative, le MDM, l'outil de tickets, le revendeur de portables, l'opérateur internet du bureau. La qualité de mon service dépend donc de mes fournisseurs et de ce que disent leurs contrats. La <span class="term" data-term="vendor-management">gestion des fournisseurs</span> couvre le choix, le suivi, le renouvellement et la sortie. Je ne négocie pas seul les prix ni les clauses juridiques (les achats et le juridique s'en chargent), mais je fournis les exigences techniques et je lis ce qui me concerne.

### Choisir un fournisseur
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Avant les démonstrations, j'écris ce dont j'ai besoin, sinon je choisis l'outil le mieux présenté. Je classe mes critères en deux groupes : les **éliminatoires** (sans eux, pas de discussion) et les **comparatifs** (notés).

| Critère | Éliminatoire ou comparatif | Exemple pour un outil de tickets |
|---|---|---|
| SSO et SCIM inclus dans l'offre visée | éliminatoire | SCIM réservé à l'offre la plus chère : coût réel à recalculer |
| données hébergées dans l'UE, ou garanties de transfert | éliminatoire si une obligation l'exige | contrat de sous-traitance RGPD et sous-traitants listés |
| export complet des données, dans un format ouvert | éliminatoire | tickets, pièces jointes et historique en JSON ou CSV |
| API d'administration | comparatif | créer une catégorie par Terraform plutôt qu'à la main |
| prix sur 3 ans, avec la hausse prévue | comparatif | prix de la première année réduit, puis tarif public |
| qualité du support de l'éditeur | comparatif | délai de réponse mesuré pendant l'essai |

**Quand** : à chaque nouvel outil, et à chaque renouvellement important (c'est le moment où je peux changer). **Pourquoi** : un outil se choisit en un mois et se garde des années ; le coût de sortie, le <span class="term" data-term="vendor-lock-in">verrouillage fournisseur</span>, se décide au moment du choix. **Comment** : les critères écrits avant les démonstrations, un essai de deux à quatre semaines avec de vrais utilisateurs, le questionnaire de sécurité, puis un court document de décision (le format d'un ADR, voir [Présenter en comité technique](#presenter-en-comite-technique-ou-en-revue-darchitecture)).

**Risques.** Un essai fait seulement par l'IT rate les besoins des vrais utilisateurs ; un essai sans critères écrits se termine par « on garde celui qu'on a testé ». Un fournisseur unique pour l'identité, la messagerie et les postes simplifie tout, et rend toute l'entreprise dépendante de sa santé : je le choisis en connaissance de cause et je prépare sa panne ([Continuité d'activité](#continuite-dactivite)).

:material-book-open-variant: Doc de référence : [NIST SP 800-161 Rev. 1, « Cybersecurity Supply Chain Risk Management Practices for Systems and Organizations »](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) (mai 2022, mise à jour de novembre 2024)
{ .doc-ref }

### SLA : un engagement de niveau de service
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; SLA de Google Workspace modifié le 31 août 2026">Valable · 12/2026</span>

Un <span class="term" data-term="sla">SLA</span> est un engagement de niveau de service écrit dans le contrat : un chiffre (disponibilité, délai de réponse du support), une façon de le mesurer, et ce que le client obtient si le chiffre n'est pas tenu. Ce que le client obtient n'est pas toujours une pénalité en argent. Le plus souvent, c'est un <span class="term" data-term="service-credit">avoir de service</span> : des jours gratuits ou une remise sur une facture future, à réclamer soi-même dans un délai fixé. Certains contrats ajoutent un droit de résiliation après plusieurs manquements ; d'autres ne prévoient rien du tout.

Exemple réel : le SLA de Google Workspace (version modifiée le 31 août 2026) promet au moins 99,9 % de disponibilité mensuelle. En dessous, le client a droit à 3 jours de service ajoutés (entre 99 % et 99,9 %), 7 jours (entre 95 % et 99 %) ou 15 jours (sous 95 %), à condition de les demander. Le texte précise que ces avoirs sont le « seul et unique recours » du client en cas de manquement.

``` { .text .ex-illus title="Illustration · ce que vaut un manquement, en chiffres d'exemple" }
contrat         300 licences à 15 € par mois, soit 4 500 € par mois
mois de mars    une panne de 9 heures : disponibilité 98,8 %
avoir prévu     7 jours de service, soit environ 1 000 € de valeur
coût réel       300 personnes à moitié bloquées 9 heures : bien plus que l'avoir
conclusion      le SLA ne rembourse pas ma perte ; c'est ma préparation qui la réduit
```

[À prendre avec précaution : prix et durée de panne d'exemple ; les montants réels dépendent du contrat]

**Quand** je lis un SLA : avant de signer, pour savoir ce qui est mesuré (une panne partielle compte-t-elle ?), et après une panne, pour réclamer l'avoir dans le délai. **Pourquoi** : le SLA dit ce que le fournisseur s'engage à viser, pas ce que l'entreprise perd ; il oriente ma préparation, il ne la remplace pas. **Comment** : je relève le chiffre, la définition de la panne, les exclusions (maintenance annoncée, cas de force majeure), le recours et le délai pour le demander, et je mesure moi-même la disponibilité de mon côté, par une sonde.

**Risques.** Croire qu'un SLA de 99,9 % protège l'entreprise : sur un mois de 30 jours, il autorise déjà environ 43 minutes de panne sans aucun recours. Oublier de réclamer l'avoir dans le délai, c'est y renoncer. Confondre le SLA du fournisseur et mon propre SLO interne : mon SLO peut être plus exigeant pour le service rendu aux salariés, mais je ne peux pas promettre plus que ce que permettent mes fournisseurs sans mode dégradé.

:material-book-open-variant: Doc de référence : [Google Workspace Service Level Agreement](https://workspace.google.com/terms/sla.html) (modifié le 31 août 2026)
{ .doc-ref }

### Calendrier des renouvellements
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Beaucoup de contrats SaaS se renouvellent seuls, c'est la <span class="term" data-term="auto-renewal">tacite reconduction</span> : si je ne dis rien avant une date, souvent 30 à 90 jours avant l'échéance [à vérifier dans chaque contrat], le contrat repart pour un an au même prix ou plus. Rater cette date, c'est perdre la seule fenêtre où je peux négocier, réduire le nombre de licences ou changer d'outil. Le même calendrier porte les autres échéances qui coupent un service quand on les oublie : certificats, noms de domaine, certificat de lien entre le MDM et Apple.

``` { .text .ex-illus title="Illustration · extrait du calendrier des renouvellements d'acme" }
échéance     objet                                    préavis    alerte      propriétaire
2027-01-31   outil de tickets, 40 licences agents     60 jours   2026-11-15  grace
2027-02-14   certificat du serveur RADIUS (Wi-Fi)     sans objet 2027-01-15  ada
2027-03-01   certificat de notification Apple du MDM  sans objet 2027-02-01  ada
2027-04-30   suite collaborative, 300 licences        90 jours   2026-12-15  grace
2027-06-12   nom de domaine acme.example              sans objet 2027-05-12  team-core
```

**Quand** : dès le premier contrat, pas après la première reconduction ratée. **Pourquoi** : chaque échéance oubliée coûte de l'argent (licences payées pour rien) ou coupe un service (certificat expiré). **Comment** : une liste unique (dans l'outil de gestion des SaaS, ou un fichier dans Git), une alerte avant chaque préavis, un propriétaire par ligne, et avant chaque renouvellement un relevé de l'usage réel (licences actives depuis 30 jours) pour ajuster le nombre.

**Risques.** Un calendrier tenu par une seule personne disparaît avec son départ : il est partagé, et les alertes vont à une liste d'équipe, pas à une boîte personnelle. Renouveler sans relever l'usage réel paie des licences de personnes parties.

:material-book-open-variant: Doc de référence : [NIST SP 800-161 Rev. 1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) (mai 2022, mise à jour de novembre 2024)
{ .doc-ref }

### Clauses de sortie et export des données
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; Data Act applicable depuis septembre 2025, détails à vérifier">Valable · 12/2026</span>

Le jour où je veux quitter un outil, je ne négocie plus rien : le fournisseur n'a plus intérêt à m'aider. La <span class="term" data-term="exit-clause">clause de sortie</span> se négocie donc à la signature : dans quel délai et quel format je récupère mes données, pendant combien de temps le service reste accessible après la fin du contrat, et quand le fournisseur supprime les données, avec une attestation. Le <span class="term" data-term="data-processing-agreement">contrat de sous-traitance RGPD</span> (article 28 du RGPD) fixe déjà une partie de ces points pour les données personnelles.

| Question à poser avant de signer | Réponse que je veux | Exemple de mauvaise surprise |
|---|---|---|
| quel export, dans quel format ? | toutes les données et leur historique, dans un format ouvert, sans frais | export limité aux tickets ouverts, sans pièces jointes |
| combien de temps après la fin du contrat ? | au moins 30 à 90 jours de lecture seule [durée d'exemple] | compte fermé le jour de l'échéance |
| suppression et preuve ? | suppression à date fixe, attestation écrite | aucune date, aucune preuve pour l'auditeur |
| aide à la migration ? | API d'export documentée, assistance prévue | export manuel page par page |

Dans l'UE, le règlement sur les données (*Data Act*, règlement (UE) 2023/2854, applicable depuis le 12 septembre 2025) impose aux fournisseurs de services de traitement de données, dont beaucoup de SaaS, de faciliter le changement de fournisseur et de réduire puis supprimer les frais de changement (portée exacte et calendrier à vérifier avec le juridique).

**Quand** : à la signature, et je teste l'export pendant l'essai, pas le jour du départ. **Pourquoi** : sans données récupérables, quitter un outil devient impossible, et le fournisseur le sait au moment de renouveler. **Comment** : la liste des questions ci-dessus dans le dossier d'achat, un export réel fait pendant l'essai et ouvert dans un autre outil, puis un export de contrôle une fois par an.

**Risques.** Un export « possible » mais jamais testé arrive incomplet le jour J. Un export complet dans un format propriétaire ne sert à rien sans l'outil qui le lit. Une sortie sans attestation de suppression laisse des données personnelles chez un ancien fournisseur, ce que l'auditeur relève.

:material-book-open-variant: Doc de référence : [Règlement (UE) 2023/2854 (Data Act)](https://eur-lex.europa.eu/eli/reg/2023/2854/oj) (décembre 2023, site qui filtre les vérifications automatiques, à vérifier dans un navigateur) ; [Règlement (UE) 2016/679 (RGPD), article 28](https://eur-lex.europa.eu/eli/reg/2016/679/oj) (avril 2016)
{ .doc-ref }

### Questionnaires de sécurité
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; CAIQ en version 4.1">Valable · 12/2026</span>

Avant de confier des données à un fournisseur, l'équipe sécurité veut savoir comment il les protège. Le <span class="term" data-term="security-questionnaire">questionnaire de sécurité</span> pose ces questions : chiffrement, MFA de ses administrateurs, gestion des incidents, sous-traitants, lieu d'hébergement. Des modèles standard existent, comme le CAIQ de la Cloud Security Alliance (version 4.1). Je ne pose pas 300 questions à un outil de sondage qui ne voit que des prénoms : j'adapte la profondeur au risque.

| Ce que le fournisseur verra | Profondeur | Exemple |
|---|---|---|
| aucune donnée personnelle sensible, pas de lien avec l'identité | courte : 10 questions, page sécurité publique | un outil de dessin de schémas |
| des données de salariés, connecté au SSO | standard : rapport SOC 2 Type II ou certificat ISO 27001, plus questions ciblées | un outil de tickets |
| des données sensibles ou un accès administrateur à mes systèmes | complète : questionnaire détaillé, entretien, clauses d'audit | un MDM, un fournisseur d'identité |

**Quand** : avant la signature, puis à chaque renouvellement pour les fournisseurs critiques. **Pourquoi** : une fuite chez un fournisseur est une fuite de mes données, et l'auditeur me demande comment je les ai choisis. **Comment** : je demande d'abord les preuves qui existent déjà (rapport SOC 2 Type II récent, certificat ISO 27001 et son périmètre), puis je pose seulement les questions qu'elles ne couvrent pas, et je classe chaque fournisseur par niveau de risque.

**Risques.** Un questionnaire rempli « oui » partout par un commercial ne prouve rien : je préfère un rapport d'audit tiers et je vérifie que son périmètre couvre bien le produit acheté. Un questionnaire trop long pour tous les outils bloque les équipes, qui achètent alors en <span class="term" data-term="shadow-it">shadow IT</span> : je garde une voie rapide pour les outils à faible risque ([Prolifération SaaS](#proliferation-saas-et-shadow-it)).

:material-book-open-variant: Doc de référence : [Cloud Security Alliance, « STAR Level 1: Security Questionnaire (CAIQ v4.1) »](https://cloudsecurityalliance.org/artifacts/star-level-1-security-questionnaire-caiq-v4) (consultée en décembre 2026) ; [NIST SP 800-161 Rev. 1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) (mai 2022, mise à jour de novembre 2024)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la liste des fournisseurs et de leurs échéances existe, même dans un tableur |
    | N2 | chaque fournisseur a un propriétaire, un niveau de risque, un questionnaire ou un rapport d'audit, et les préavis déclenchent une alerte |
    | N3 | l'usage réel des licences est relevé automatiquement avant chaque renouvellement, et l'export des données critiques est testé chaque année |
    | N4 | l'équipe suit les licences payées mais inutilisées, les avoirs réclamés après une panne et le coût par salarié, et renégocie ou remplace d'après ces chiffres |

    **Je mesure** : la part des licences sans connexion depuis 30 jours (consoles d'administration ou outil de gestion des SaaS) et le nombre de renouvellements passés sans revue avant le préavis (calendrier des renouvellements).

## Continuité d'activité

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Un lundi à 9 h, le fournisseur d'identité ne répond plus. Personne ne peut ouvrir la messagerie, le chat, ni l'outil de tickets, donc personne ne peut même signaler la panne. La <span class="term" data-term="business-continuity">continuité d'activité</span> prépare ces moments : quels services sont vitaux, combien de temps l'entreprise peut s'en passer, comment travailler en attendant, et comment prévenir tout le monde quand les outils habituels sont justement ceux qui sont tombés. Le cadre complet (plan, analyse d'impact, tests) est décrit par la norme ISO 22301 (édition 2019) et le NIST SP 800-34 (révision 1, mai 2010) ; la gestion de l'incident lui-même suit [Le cycle de vie d'un incident](incidents.md#le-cycle-de-vie-dun-incident).

### RTO et RPO, en termes de workplace
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Deux chiffres résument ce que l'entreprise accepte de perdre. Le <span class="term" data-term="rto">RTO</span> (*Recovery Time Objective*) : combien de temps elle peut se passer d'un service. Le <span class="term" data-term="rpo">RPO</span> (*Recovery Point Objective*) : combien de travail récent elle accepte de perdre, compté en durée avant la panne. Ces chiffres ne sont pas techniques : c'est le métier qui les fixe, avec moi, à partir de ce qu'une panne lui coûte.

| Service | RTO d'exemple | RPO d'exemple | Ce que ça veut dire pour ada |
|---|---|---|---|
| connexion (fournisseur d'identité) | 1 h | sans objet | au-delà d'une heure sans connexion, la paie et le support s'arrêtent |
| messagerie et documents (suite) | 4 h | quelques minutes | ses documents sont enregistrés en continu dans le drive |
| portable d'une personne | 4 h ouvrées | dernière synchronisation du drive | un portable du stock tampon, et elle perd au plus ce qui n'était pas synchronisé |
| internet du bureau | 15 min | sans objet | bascule sur un second accès, ou partage de connexion |
| outil de tickets | 1 jour | 1 h | les demandes passent par un formulaire de secours |

[À prendre avec précaution : valeurs d'exemple, à fixer avec le métier après une analyse d'impact]

!!! noob "As noob"
    Le RTO, c'est combien de temps la boulangerie peut rester fermée avant de perdre ses clients ; le RPO, combien de fournées elle accepte de jeter si le four lâche en pleine cuisson. Le premier se règle avec un four de secours, le second avec des fournées plus petites. **Le RTO dit combien de temps sans le service, le RPO combien de travail perdu.**

**Quand** : une fois par an pour les services vitaux, et à chaque nouvel outil critique. **Pourquoi** : sans chiffre, chaque panne devient un débat ; avec un chiffre, je sais ce que je dois préparer et ce qui n'en vaut pas la peine. **Comment** : je liste les services, je demande au métier ce que coûte une heure, puis une journée sans chacun, je fixe RTO et RPO, puis je vérifie que ma préparation les tient (un test, pas une supposition).

**Risques.** Un RTO fixé sans demander au métier est soit trop ambitieux (et coûteux), soit trop lâche (et la panne arrête la paie). Un RTO de 4 h pour la suite alors que le fournisseur ne promet que 99,9 % par mois et que je n'ai aucun mode dégradé n'est qu'un souhait. Pour les données d'un SaaS, le RPO dépend aussi des erreurs humaines : une suppression massive par erreur n'est pas couverte par la disponibilité du fournisseur, d'où la question de la sauvegarde des données de la suite (à étudier selon l'outil).

:material-book-open-variant: Doc de référence : [NIST SP 800-34 Rev. 1, « Contingency Planning Guide for Federal Information Systems »](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) (mai 2010, mis à jour en novembre 2010) ; [ISO 22301:2019](https://www.iso.org/standard/75106.html) (2019, site qui bloque les vérifications automatiques, à vérifier dans un navigateur)
{ .doc-ref }

### Trois pannes à préparer : identité, suite, internet du bureau
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026 ; comportement des sessions à vérifier selon les fournisseurs">Valable · 12/2026</span>

Trois pannes touchent tout le monde d'un coup. Chacune a ses effets, et je prépare chacune différemment.

| Panne | Ce que vivent les 300 salariés | Ce que j'ai préparé |
|---|---|---|
| fournisseur d'identité | grace, connectée depuis hier, continue tant que ses sessions n'expirent pas ; ada, qui arrive, ne peut ouvrir aucune application sous SSO | une sonde de connexion, des [comptes de secours](#comptes-de-secours-break-glass) non fédérés dans les consoles critiques, un canal hors de la suite, un runbook |
| Google Workspace (ou Microsoft 365) | plus de mail, d'agenda, de visio, de documents en ligne ; le chat s'il est dans la suite | la [page de statut](https://www.google.com/appsstatus/dashboard/) du fournisseur, un canal hors de la suite, l'accès hors ligne aux documents activé à l'avance, une salle de visio de secours sur un autre outil |
| internet du bureau | plus rien au bureau, alors que tout marche depuis la maison | un second accès internet d'un autre opérateur, ou un routeur 4G ou 5G de secours, avec bascule automatique ; consigne « travaillez de chez vous ou en partage de connexion » |

``` { .text .ex-illus title="Illustration · comptes de secours, ce qui marche pendant une panne du fournisseur d'identité" }
console Google Workspace   super-administrateur de secours, connexion directe chez Google
                           (le SSO tiers ne s'applique pas aux super-administrateurs : à vérifier selon le profil SSO)
console du MDM             compte local de secours, hors SSO, clé physique dans le coffre
console du fournisseur     compte de secours exclu des règles d'accès conditionnel
d'identité
journal                    chaque connexion d'un compte de secours déclenche une alerte
```

**Quand** je prépare : avant la première panne, en commençant par la plus probable et la plus coûteuse (en général la suite et l'identité, puisque tout en dépend). **Pourquoi** : pendant la panne, il est trop tard pour créer un canal, un compte ou un second accès internet. **Comment** : pour chaque panne, je décris ce que vivent les salariés, je prépare le contournement, et je l'écris dans un runbook testé.

**Risques.** Des comptes de secours jamais testés ont un mot de passe oublié ou une clé perdue le jour de la panne : je les teste chaque trimestre. Un second accès internet branché sur le même câble ou la même armoire que le premier tombe avec lui : je vérifie que les deux arrivées sont physiquement séparées (à vérifier avec l'opérateur). L'accès hors ligne aux documents synchronise des données sur les postes : ces postes doivent être chiffrés.

:material-book-open-variant: Doc de référence : [Google Workspace Status Dashboard](https://www.google.com/appsstatus/dashboard/) (consultée en décembre 2026) ; [NIST SP 800-34 Rev. 1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) (mai 2010)
{ .doc-ref }

### Mode dégradé et canal hors de la suite
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Le <span class="term" data-term="degraded-mode">mode dégradé</span> est la façon de travailler, réduite mais utile, pendant qu'un service vital est en panne : la paie sort quand même, le support reçoit quand même les demandes urgentes. Et pour annoncer ce mode, il faut un <span class="term" data-term="out-of-band-channel">canal hors de la suite</span> : un moyen de joindre les salariés qui ne dépend ni du fournisseur d'identité, ni de la messagerie, ni du chat.

| Canal hors de la suite | Ce qu'il permet | Ce qu'il demande à l'avance |
|---|---|---|
| <span class="term" data-term="status-page">page de statut</span> hébergée ailleurs | un endroit unique, mis à jour toutes les 30 minutes | une adresse connue, affichée dans le guide d'accueil et au bureau |
| SMS en masse | atteindre tout le monde en une minute, même sans ordinateur | les numéros de téléphone professionnels, exportés régulièrement du SIRH |
| chaîne téléphonique | chaque manager appelle son équipe | une liste à jour, imprimée ou hors ligne |
| affichage au bureau | les présents, si internet du bureau est coupé | un panneau et une personne désignée |

Exemples de mode dégradé, à écrire avec chaque équipe concernée :

- les RH gardent un export chiffré, hors ligne, de la liste des salariés et des contacts d'urgence, mis à jour chaque semaine ;
- le support publie un numéro de téléphone et un formulaire hébergé hors de la suite pour les demandes urgentes ;
- la direction connaît un point de rendez-vous en visio sur un outil qui ne dépend pas du fournisseur d'identité principal.

**Quand** : préparé avant, déclenché par le responsable d'incident dès que la panne dépasse un seuil, par exemple 30 minutes [seuil d'exemple]. **Pourquoi** : sans canal, la panne se double d'une seconde panne, celle de l'information : chacun cherche de son côté, et le support est noyé d'appels. **Comment** : un canal choisi, testé deux fois par an par un vrai message, et un mode dégradé écrit par service vital.

**Risques.** Un canal de secours qui passe par le SSO tombe avec lui : je vérifie qu'il ne dépend d'aucun service qu'il est censé remplacer. Des exports de données personnelles « pour la continuité » sont des données personnelles comme les autres : chiffrés, limités au nécessaire, conservés peu de temps. Un canal jamais utilisé est oublié : je l'utilise aussi pour les annonces de maintenance, pour que les salariés le connaissent.

:material-book-open-variant: Doc de référence : [NIST SP 800-34 Rev. 1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) (mai 2010) ; [Communiquer pendant un incident](incidents.md#communiquer)
{ .doc-ref }

### Runbooks testés
<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en décembre 2026">Valable · 12/2026</span>

Un <span class="term" data-term="runbook">runbook</span> est la procédure pas à pas qu'une personne d'astreinte suit pendant la panne, sans avoir besoin de l'auteur. Un runbook jamais déroulé est faux : un bouton a changé de place, un compte de secours a expiré, le numéro du fournisseur n'est plus le bon. Je les teste par un <span class="term" data-term="tabletop-exercise">exercice sur table</span> : l'équipe s'assoit, quelqu'un annonce « 9 h, le fournisseur d'identité ne répond plus », et chacun dit ce qu'il fait, dans l'ordre, avec le runbook sous les yeux.

``` { .text .ex-illus title="Illustration · runbook « fournisseur d'identité en panne », version courte" }
propriétaire   team-core        dernier test   2026-10-14 (exercice sur table)
1. confirmer   la sonde est rouge, la page de statut du fournisseur l'est aussi
2. annoncer    SMS à tous + page de statut interne : « connexion impossible, ne réinitialisez pas
               votre mot de passe, prochaine information à 9 h 30 »
3. agir        départs urgents : compte de secours de la console de la suite pour suspendre
4. attendre    ne pas changer la configuration SSO pendant la panne
5. rétablir    vérifier connexions réussies, règles d'accès conditionnel, alertes
6. apprendre   postmortem sous 5 jours ouvrés
copie          imprimée dans le classeur d'astreinte, et hors ligne sur deux téléphones
```

**Quand** : un exercice sur table par panne majeure et par an, et après chaque changement important (nouveau fournisseur, nouvelle équipe d'astreinte). **Pourquoi** : c'est le seul moyen de trouver le compte de secours expiré avant la vraie panne, pas pendant. **Comment** : un scénario, une heure, l'équipe et un observateur qui note les blocages, puis les corrections dans le runbook.

**Risques.** Un runbook rangé dans le drive de la suite est inaccessible quand la suite est en panne : une copie hors ligne existe. Un exercice qui se passe toujours bien est trop facile : j'ajoute une surprise (le responsable habituel est en congé, le SMS ne part pas). Les leçons notées et jamais appliquées reviennent à l'exercice suivant : chaque blocage devient une tâche avec un propriétaire.

:material-book-open-variant: Doc de référence : [NIST SP 800-84, « Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities »](https://csrc.nist.gov/pubs/sp/800/84/final) (septembre 2006) ; [Runbooks et playbooks](incidents.md#runbooks-et-playbooks)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la liste des services vitaux existe, et un canal hors de la suite est choisi, même sans test |
    | N2 | RTO et RPO sont fixés avec le métier pour chaque service vital, des runbooks sont écrits, les comptes de secours sont testés chaque trimestre |
    | N3 | une sonde détecte la panne et alerte seule, le second accès internet bascule sans geste humain, et un message préparé part en quelques clics |
    | N4 | l'équipe suit le délai entre le début d'une panne et le premier message aux salariés, et la part des runbooks testés dans l'année, et corrige après chaque exercice |

    **Je mesure** : le délai entre la première alerte de la sonde et le premier message envoyé par le canal hors de la suite (journaux de la sonde et de l'outil SMS) et la part des runbooks critiques testés dans les 12 derniers mois (registre des exercices).

## Conformité et preuves

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un client demande un rapport SOC 2 avant de signer ; un auditeur ISO 27001 demande « montrez-moi que les accès sont retirés au départ ». La réponse ne peut pas être « on fait attention » : il faut une **preuve**, datée, tirée des systèmes. Le workplace engineer fournit la plus grande partie de ces preuves, parce que les contrôles portent sur les comptes, les appareils et les journaux.

| Référentiel | Ce que c'est | Exemples de contrôles qui touchent le workplace |
|---|---|---|
| <span class="term" data-term="iso-27001">ISO/IEC 27001</span> (édition 2022) | norme internationale de système de management de la sécurité de l'information, avec certification par un organisme tiers | gestion des accès, appareils des utilisateurs, retrait des droits au départ, journalisation |
| <span class="term" data-term="soc2">SOC 2</span> (AICPA, critères de 2017 révisés en 2022) | rapport d'un auditeur sur les contrôles d'une entreprise de services, très demandé par les clients américains ; Type I à une date, Type II sur une période | revues d'accès, MFA, chiffrement, gestion des changements |
| <span class="term" data-term="gdpr">RGPD</span> (règlement 2016/679, appliqué depuis mai 2018) | protection des données personnelles, y compris celles des salariés | durée de conservation, information des salariés sur la surveillance, minimisation de ce que collectent EDR et MDM |

Le <span class="term" data-term="audit-log">journal d'audit</span> est la matière première : qui s'est connecté, qui a changé quel groupe, quel appareil a été effacé, avec l'heure et l'auteur. Je l'exporte hors de l'outil qui le produit (vers le SIEM ou un stockage en écriture seule), parce que la conservation par défaut des consoles est souvent courte.

``` { .json .ex-illus title="Illustration · une ligne de journal d'audit normalisée" }
{
  "time": "2026-11-30T18:00:04Z",
  "actor": "offboarding-bot",
  "action": "user.suspend",
  "target": "grace@acme.example",
  "source": "idp",
  "reason": "hris:leaver:2026-11-30T18:00"
}
```

Côté RGPD, les données des salariés sont des données personnelles comme les autres : ce que collectent l'EDR, le MDM et la DLP doit être nécessaire, annoncé aux salariés et conservé une durée limitée. Le groupe de travail Article 29 (avis 2/2017 sur le traitement des données au travail, juin 2017) et la CNIL (référentiel sur la gestion du personnel, novembre 2019) donnent les règles pratiques. La conception est détaillée dans [Données personnelles et RGPD dans l'architecture](securite.md#donnees-personnelles-et-rgpd-dans-larchitecture).

**Risques.** Préparer les preuves la semaine de l'audit, à la main, coûte cher et rate des trous : je produis les preuves en continu (export mensuel des revues d'accès, rapport de conformité du MDM). Collecter « au cas où » toute l'activité des postes pour la sécurité dépasse ce que le RGPD permet et abîme la confiance : je documente ce qui est collecté et pourquoi.

:material-book-open-variant: Doc de référence : [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) (2022, site qui bloque les vérifications automatiques, lien à vérifier dans un navigateur) ; [AICPA, SOC 2](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2) (consultée en novembre 2026) ; [Article 29 WP, avis 2/2017 sur le traitement des données au travail](https://ec.europa.eu/newsroom/article29/items/610169) (juin 2017) ; [CNIL, référentiel relatif à la gestion du personnel](https://www.cnil.fr/sites/cnil/files/atoms/files/referentiel_grh_novembre_2019_0.pdf) (novembre 2019)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les preuves sont rassemblées à la main avant chaque audit |
    | N2 | les journaux d'audit du fournisseur d'identité, du MDM et de la suite sont exportés et conservés hors des outils |
    | N3 | les preuves (revues d'accès, conformité des postes, départs) sont produites automatiquement chaque mois, et un écart crée une alerte |
    | N4 | l'équipe suit le nombre d'écarts relevés par audit et le temps passé à préparer un audit, et vise une préparation en quelques heures |

    **Je mesure** : le nombre d'écarts relevés au dernier audit (rapport d'audit) et la part des contrôles dont la preuve est produite automatiquement (registre des contrôles).

## Choisir ses outils

<a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

!!! info "Section rédigée en novembre 2026"
    Les produits de l'IT d'entreprise changent vite de nom, de périmètre et de prix (Kandji est par exemple devenu Iru, à vérifier). Les noms cités sont des exemples, pas des recommandations ; leurs fonctions sont à vérifier au moment de la lecture.

| Besoin | Outils courants | Ce qui oriente le choix | Fiabilité de la source |
|---|---|---|---|
| fournisseur d'identité des salariés | Okta, Microsoft Entra ID, Google Cloud Identity, JumpCloud | la suite bureautique déjà en place, le nombre d'applications à brancher, le besoin d'un annuaire pour Windows | documentation des éditeurs |
| parc mixte macOS, Windows et Linux dans une seule console | JumpCloud, Intune (Linux plus limité, à vérifier) | la suite bureautique en place, la part de Linux, le besoin d'un annuaire et d'un SSO dans le même outil | documentation des éditeurs |
| gestion des Mac | Jamf, Kandji (Iru), Intune, Mosyle, JumpCloud | la part de Mac dans le parc, la gestion déclarative supportée | documentation des éditeurs |
| gestion des PC Windows | Intune avec Autopilot | souvent imposé par Microsoft 365 et Entra ID | documentation de l'éditeur |
| inventaire et conformité multi-plateforme | osquery avec Fleet | parc mixte avec Linux, besoin de requêtes SQL et de configuration en Git | documentation du projet open source |
| détection sur les postes (EDR) | Microsoft Defender for Endpoint, CrowdStrike Falcon, SentinelOne | l'équipe sécurité qui lit les alertes, l'intégration au SIEM | documentation des éditeurs, comparatifs souvent payés par eux |
| ITSM et portail | Jira Service Management, ServiceNow, Freshservice | la taille de l'entreprise, l'outil de tickets des équipes techniques | documentation des éditeurs |
| configuration en code | Terraform ou OpenTofu avec les fournisseurs Okta et Entra ID, Fleet en YAML | ce que l'outil d'identité expose en API | registres de fournisseurs, à vérifier par version |

*Jira Service Management : concurrent de ServiceNow, Freshservice ; complémentaire de Jira*<br>
*CrowdStrike Falcon : concurrent de Microsoft Defender for Endpoint, SentinelOne ; complémentaire de osquery*
{ .tool-rel }

| Je veux... | J'utilise... |
|---|---|
| que les accès de grace soient coupés partout à l'heure de son départ, sans que quelqu'un y pense | le SIRH comme source de vérité, le fournisseur d'identité et SCIM |
| que le portable de ada arrive chez elle emballé et se configure seul au premier démarrage | l'enrôlement zero-touch (Apple Business Manager ou Autopilot) avec le MDM |
| savoir en une minute combien de postes ont encore une version vulnérable du navigateur | osquery et Fleet, ou l'inventaire du MDM |
| empêcher qu'un portable non chiffré ouvre l'application de paie, même depuis le bureau | l'accès conditionnel avec la conformité de l'appareil |
| que tout changement de groupe ou de règle soit relu avant d'être appliqué | la configuration en Terraform, revue en merge request |
| essayer un nouveau profil de sécurité sans risquer de bloquer tout le monde | le déploiement par anneaux, pilote d'abord |
| que les salariés obtiennent seuls une licence courante sans attendre le support | un portail en libre-service ou une commande dans le chat, avec validation du propriétaire |
| savoir combien de comptes Google Workspace n'ont toujours pas de validation en deux étapes, sans cliquer dans la console | un script d'audit sur l'API Directory, ou GAM |
| empêcher qu'un faux mail de la direction financière parte au nom de l'entreprise | SPF, DKIM et DMARC, durci par étapes jusqu'au rejet |
| garder les mails de trois personnes visées par un contentieux, même si leurs comptes changent | une conservation légale dans Vault |
| accorder une licence après validation du manager, sans geste du support | un workflow no-code (n8n) avec un compte de service limité |
| prouver à un auditeur que les accès sont retirés au départ | les journaux d'audit exportés et les revues d'accès datées |

:material-book-open-variant: Doc de référence : [Fleet, configuration en YAML](https://fleetdm.com/docs/configuration/yaml-files) (consultée en novembre 2026)
{ .doc-ref }

## Mesurer le succès

Je sais que mon travail sert quand les salariés perdent moins de temps et que les accès sont justes, pas quand un outil de plus est installé. Avant un chantier, je relève une mesure de départ sur un mois ou un trimestre : par exemple la part des arrivants prêts à 9 h, le délai de coupure au départ ou le nombre de tickets « accès ». Je reprends la même mesure, calculée de la même façon, sur la même durée après. La métrique garde-fou ne doit pas se dégrader : la satisfaction des salariés envers l'IT, ou le nombre de connexions refusées à tort, disent si la sécurité gêne plus qu'elle ne protège.

| Solution ou situation | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| cycle de vie piloté par le SIRH | délai entre l'heure de départ dans le SIRH et la désactivation du dernier compte | 95 % des départs en moins d'une heure, 100 % en moins de 24 h | sans objet : pas de contrat externe |
| préparation du premier jour | part des arrivants avec poste prêt et tous leurs accès à 9 h le premier jour | 95 % des arrivées saisies au moins 10 jours avant | sans objet : pas de contrat externe |
| fournisseur d'identité et SSO | part des connexions réussies sans erreur du fournisseur | 99,9 % par mois | 99,99 % par mois, l'engagement que certains fournisseurs hébergés prennent envers l'entreprise (à vérifier dans le contrat) |
| MDM et conformité | part des postes actifs inscrits et conformes | 98 % | sans objet : pas de contrat externe |
| correctifs | part des postes à jour 14 jours après un correctif de sécurité | 95 % | sans objet : pas de contrat externe |
| support | délai de première réponse, et délai de résolution des demandes standard | première réponse sous 4 h ouvrées pour 90 % des tickets | si le support de premier niveau est confié à un prestataire : par exemple 90 % des tickets pris en charge en moins de 4 h ouvrées, avec pénalité |
| libre-service | part des demandes standard résolues sans geste du support | 60 % | sans objet : pas de contrat externe |
| revues d'accès | part des accès sensibles revus dans le trimestre | 100 % | sans objet : pas de contrat externe |
| durcissement du tenant Google Workspace | comptes actifs sans validation en deux étapes, fichiers partagés publiquement dans les UO sensibles | zéro compte sans validation, zéro lien public dans les UO sensibles | sans objet : pas de contrat externe |
| DMARC | part des mails envoyés au nom du domaine qui passent DMARC, lue dans les rapports agrégés | 99 % avant le passage en rejet | sans objet : pas de contrat externe |
| support de niveau 3 | part des cas N3 qui produisent une procédure N1 ou un article N0 | au moins 80 % | sans objet : pas de contrat externe |

[À prendre avec précaution : ordres de grandeur d'exemple, à fixer avec la sécurité, la RH et le métier]

!!! noob "As noob"
    Le SLO, c'est l'heure que la cantine se fixe pour que le repas soit prêt, 11 h 45 ; le SLA, c'est l'engagement écrit avec le prestataire de restauration, « prêt à midi ou remise sur la facture ». La cantine vise toujours plus tôt que la promesse, pour garder de la marge. La phrase à retenir : **le SLO est ma cible interne, le SLA est l'engagement plus lâche écrit dans un contrat, avec les recours que ce contrat prévoit.**

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Comptes créés à la demande** : je crée les comptes à partir d'un message de manager plutôt que du SIRH. | Les arrivées sont en retard et les départs oubliés : des comptes actifs restent des mois après le départ. | Je fais du SIRH la source de vérité et j'automatise le cycle de vie ([Joiner, mover, leaver](#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh)). |
| **Mover oublié** : j'ajoute les accès de la nouvelle équipe sans retirer ceux de l'ancienne. | Après trois changements, la personne cumule les droits de trois équipes. | Des groupes calculés par attribut et des revues d'accès ([Groupes, rôles et revues d'accès](#groupes-roles-et-revues-dacces)). |
| **Désactiver sans révoquer** : je désactive le compte dans le fournisseur d'identité et je m'arrête là. | Les sessions ouvertes et les comptes locaux restent utilisables après le départ. | Je révoque les sessions, je désactive par SCIM et je liste les applications sans SSO ([Scripts sur les API](#scripts-sur-les-api-dadministration)). |
| **MFA par SMS pour les administrateurs** : je protège les comptes les plus puissants avec la MFA la plus faible. | Un faux site ou un échange de carte SIM donne les clés de toute l'entreprise. | MFA résistante au phishing, deux méthodes par administrateur ([MFA](#mfa-resistante-au-phishing)). |
| **Profil poussé à tout le parc** : j'applique un nouveau profil à tous les postes d'un coup. | Un certificat Wi-Fi faux coupe le réseau à 300 personnes le même matin. | Le déploiement par anneaux avec critères d'arrêt ([Anneaux](#deploiement-par-anneaux)). |
| **Confiance par le réseau** : je fais confiance à tout ce qui vient du bureau ou du VPN. | Un portable infecté au bureau a les droits d'un poste sain. | L'accès conditionnel sur la personne et l'appareil ([Accès conditionnel](#confiance-de-lappareil-et-acces-conditionnel)). |
| **UO calquées sur l'organigramme** : je crée une UO par équipe dans Google Workspace. | Chaque réorganisation déplace des comptes et change leurs réglages sans que personne ne l'ait voulu. | Des UO par besoin de réglages, des groupes pour le partage ([Console d'administration](#console-dadministration-unites-organisationnelles-et-groupes)). |
| **DMARC en rejet du premier coup** : je publie `p=reject` sans lire les rapports. | Les mails de paie et de marketing envoyés par des outils tiers sont rejetés. | Observation, inventaire des expéditeurs, puis durcissement par étapes ([Gmail](#gmail-authentifier-le-domaine-et-bloquer-lhameconnage)). |
| **Supprimer le compte d'un ancien salarié** : je supprime le compte pour libérer la licence. | Ses données disparaissent, y compris celles qu'un contentieux impose de garder. | Compte suspendu avec licence d'archivage, règles Vault validées ([Vault](#vault-conservation-et-conservation-legale)). |
| **Aucun compte de secours** : tous les administrateurs sont soumis aux mêmes règles d'accès conditionnel. | Une règle fausse ou une panne de MFA enferme tout le monde dehors. | Deux comptes de secours exclus, testés chaque trimestre et alertés ([Comptes de secours](#comptes-de-secours-break-glass)). |
| **Surveillance sans cadre** : je collecte toute l'activité des postes « pour la sécurité ». | Un problème de RGPD et une perte de confiance des salariés. | Je documente ce qui est collecté, pourquoi et combien de temps ([Conformité et preuves](#conformite-et-preuves)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Un site interne ne répond plus depuis le bureau, mais marche depuis chez moi. Comment cherches-tu ? » Pour répondre : je sépare nom, réseau et application, je compare la réponse DNS des deux côtés, et je pense au split DNS et à l'inspection TLS du proxy ([DNS : comment je diagnostique une panne](#dns-comment-je-diagnostique-une-panne), [Split DNS](#split-dns-joignable-depuis-internet-pas-depuis-le-bureau)).
- « Un portable est volé dans un train, que fais-tu ? », « Comment réattribues-tu un portable ? » Pour répondre : verrouillage par le MDM, sessions révoquées, preuve du chiffrement pour l'assurance et le RGPD, puis effacement vérifié et inventaire à jour avant toute réattribution ([Perte et vol](#perte-et-vol), [Effacement sécurisé avant réattribution](#effacement-securise-avant-reattribution)).
- « Google Workspace est en panne pour toute l'entreprise, qu'avais-tu préparé ? » Pour répondre : un canal hors de la suite, un mode dégradé écrit, des comptes de secours et un runbook testé, et je lis le SLA du fournisseur pour savoir quel recours il prévoit ([Continuité d'activité](#continuite-dactivite), [SLA : un engagement de niveau de service](#sla-un-engagement-de-niveau-de-service)).
- « Une personne quitte l'entreprise ce soir à 18 h. Décris tout ce qui se passe. » Pour répondre : le SIRH déclenche, le fournisseur d'identité suspend et révoque les sessions, SCIM désactive les comptes, le MDM verrouille, les données sont transférées, les applications sans SSO sont traitées, tout est journalisé ; je cite le cas du départ conflictuel ([Joiner, mover, leaver](#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Départ : conserver et transférer](#depart-conserver-et-transferer-les-donnees)).
- « Quelle différence entre SSO et SCIM ? Entre SAML et OIDC ? » Pour répondre : le SSO dit qui se connecte, SCIM crée et ferme les comptes ; SAML est une assertion XML de 2005, OIDC un jeton JWT au-dessus d'OAuth 2.0 ([Fournisseur d'identité et SSO](#fournisseur-didentite-et-sso), [SCIM](#provisioning-automatique-scim)).
- « Comment ferais-tu pour que 50 nouveaux arrivants soient prêts le même lundi ? » Pour répondre : enrôlement zero-touch, comptes créés depuis le SIRH dix jours avant, groupes calculés, promesse mesurée à 9 h ([Enrôlement zero-touch](#enrolement-zero-touch), [Arrivée et départ comme un produit](#arrivee-et-depart-comme-un-produit)).
- « Comment déploies-tu une nouvelle configuration de sécurité sur tout le parc sans tout casser ? » Pour répondre : configuration en Git, revue du plan, anneaux avec critères d'arrêt écrits avant, mode « rapport seulement » pour l'accès conditionnel ([Workplace as code](#workplace-as-code-et-automatisation), [Anneaux](#deploiement-par-anneaux)).
- « Qu'est-ce que le zero trust pour les salariés ? Faut-il garder le VPN ? » Pour répondre : BeyondCorp, accès selon la personne et l'appareil, accès conditionnel, ZTNA application par application, inventaire des flux avant de couper le VPN ([Confiance de l'appareil](#confiance-de-lappareil-et-acces-conditionnel), [Réseau du bureau](#reseau-du-bureau)).
- « Quelle MFA choisirais-tu, et pour qui en premier ? » Pour répondre : résistante au phishing (FIDO2, passkeys), administrateurs d'abord, deux méthodes inscrites, procédure de récupération qui résiste à l'ingénierie sociale ([MFA résistante au phishing](#mfa-resistante-au-phishing)).
- « Comment sais-tu que tous les disques sont chiffrés ? » Pour répondre : le MDM impose et séquestre la clé, osquery ou le rapport du MDM le vérifie, l'accès conditionnel refuse un poste non chiffré, la preuve est exportée pour l'audit ([Chiffrement du disque](#chiffrement-du-disque), [EDR et osquery](#edr-et-osquery)).
- « Le support reçoit 400 tickets par mois, comment les fais-tu baisser ? » Pour répondre : je trie par catégorie, je distingue incident, demande et problème, j'automatise les demandes les plus fréquentes, j'écris les articles, je mesure la part en libre-service ([Support et ITSM](#support-et-itsm)).
- « Les équipes achètent des SaaS sans passer par l'IT, que fais-tu ? » Pour répondre : je les découvre par les dépenses et les connexions OAuth, je donne un propriétaire, je branche au SSO ou je remplace, et j'offre une voie d'achat rapide ([Prolifération SaaS et shadow IT](#proliferation-saas-et-shadow-it)).
- « Les développeurs veulent être administrateurs de leur poste, que réponds-tu ? » Pour répondre : droits temporaires journalisés, EDR, catalogue en libre-service, exceptions écrites, et un pilote avec des développeurs avant de serrer ([Référentiels CIS et droits administrateur](#referentiels-cis-et-droits-administrateur)).
- « Une application refuse la connexion SSO depuis ce matin, les autres marchent. Comment cherches-tu ? » Pour répondre : je lis l'assertion SAML et je compare horloge, audience, adresse de retour, signature et identifiant ; je cite le renouvellement du certificat ([Déboguer une connexion SAML](#deboguer-une-connexion-saml)).
- « Le compte d'une salariée est compromis, que fais-tu dans la première heure ? » Pour répondre : suspendre, révoquer sessions et jetons, retirer MFA récentes, consentements OAuth et règles de transfert, exporter les journaux, mesurer l'étendue, puis rétablir avec la sécurité ([Compte compromis](#compte-compromis-contenir-puis-enqueter)).
- « Comment organises-tu les unités organisationnelles d'un tenant Google Workspace ? UO ou groupe ? » Pour répondre : une UO par besoin de réglages, des groupes pour le partage et les populations transverses, peu de super-administrateurs ([Console d'administration](#console-dadministration-unites-organisationnelles-et-groupes)).
- « Que fais-tu en premier pour durcir un tenant Google Workspace ? », « Qu'est-ce que SPF, DKIM et DMARC ? » Pour répondre : super-administrateurs, validation en deux étapes, SPF, DKIM et DMARC par étapes, transfert automatique interdit, applications tierces classées, partage externe, Vault, alertes ; je mesure par un script d'audit ([Durcir un tenant](#durcir-un-tenant-la-liste-de-controle), [Gmail](#gmail-authentifier-le-domaine-et-bloquer-lhameconnage)).
- « Comment gères-tu la conservation des données et une demande de conservation légale ? » Pour répondre : règles de conservation validées par le juridique, conservation légale qui passe avant, comptes des anciens salariés gardés suspendus ([Vault](#vault-conservation-et-conservation-legale)).
- « Comment suis-tu les nouveautés de Google Workspace ? » Pour répondre : canaux Rapid et Scheduled Release par UO, lecture du blog Workspace Updates, tri de chaque nouveauté, article ou désactivation avant que les questions arrivent ([Suivre les nouveautés](#suivre-les-nouveautes-canaux-de-publication)).
- « Qu'attends-tu d'un support de niveau 3 ? », « Comment fais-tu vivre la documentation du helpdesk ? » Pour répondre : le N3 règle ce qui touche à la configuration et fait descendre chaque cas en procédure N1 ou article N0, avec propriétaire et date de relecture ([Niveaux de support](#niveaux-de-support-et-escalade), [Documenter](#documenter-pour-le-helpdesk-et-pour-les-salaries)).
- « Script ou outil no-code pour automatiser ? » Pour répondre : no-code pour enchaîner des API autour d'une validation humaine, Terraform pour un état voulu, script versionné avec simulation pour les actions sensibles ([Workflows no-code](#workflows-no-code-et-low-code), [PowerShell, Microsoft Graph et GAM](#powershell-microsoft-graph-et-gam)).
- « Comment prépares-tu un audit ISO 27001 ou SOC 2 ? » Pour répondre : preuves produites en continu, journaux d'audit exportés, revues d'accès datées, rapports de conformité des postes ([Conformité et preuves](#conformite-et-preuves)).

Ce qui fait une bonne réponse : partir de la personne (ada qui arrive, grace qui part), dérouler la chaîne de bout en bout, dire comment je la mesure et ce qui se passe quand une étape échoue.

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [Workplace Engineer](../entretiens/workplace-engineer/questions.md).

## Sources

- [OASIS, Security Assertion Markup Language (SAML) V2.0 (mars 2005)](https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf)
- [Rory Ward et Betsy Beyer, « BeyondCorp: A New Approach to Enterprise Security », ;login: (décembre 2014)](https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/)
- [RFC 7489, Domain-based Message Authentication, Reporting, and Conformance (DMARC) (mars 2015)](https://datatracker.ietf.org/doc/html/rfc7489)
- [Google Workspace, Security checklist for medium and large businesses (consultée en novembre 2026)](https://support.google.com/a/answer/7587183?hl=en)
- [CIS, Google Workspace Benchmark (consultée en novembre 2026)](https://www.cisecurity.org/benchmark/google_workspace)
- [Google Workspace Updates, blog (mis à jour en continu)](https://workspaceupdates.googleblog.com/)
- [Daniele Procida, Diátaxis (consultée en novembre 2026)](https://diataxis.fr/)
- [OpenID Connect Core 1.0 (2014, errata 2023)](https://openid.net/specs/openid-connect-core-1_0.html)
- [Facebook Engineering, « Introducing osquery » (octobre 2014)](https://engineering.fb.com/2014/10/29/security/introducing-osquery/)
- [RFC 7643, SCIM Core Schema (septembre 2015)](https://www.rfc-editor.org/rfc/rfc7643)
- [RFC 7644, SCIM Protocol (septembre 2015)](https://www.rfc-editor.org/rfc/rfc7644)
- [Thomas Limoncelli, Christina Hogan et Strata Chalup, « The Practice of System and Network Administration » (3e édition, 2016)](https://the-sysadmin-book.com/)
- [Consortium for Service Innovation, « KCS v6 Practices Guide » (2016, à vérifier)](https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide)
- [Article 29 WP, avis 2/2017 sur le traitement des données au travail (juin 2017)](https://ec.europa.eu/newsroom/article29/items/610169)
- ITIL 4 Foundation, Axelos (février 2019)
- [CNIL, référentiel relatif à la gestion du personnel (novembre 2019)](https://www.cnil.fr/sites/cnil/files/atoms/files/referentiel_grh_novembre_2019_0.pdf)
- [NIST SP 800-207, Zero Trust Architecture (août 2020)](https://csrc.nist.gov/pubs/sp/800/207/final)
- [W3C, Web Authentication Level 2 (avril 2021)](https://www.w3.org/TR/webauthn-2/)
- [NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning (avril 2022)](https://csrc.nist.gov/pubs/sp/800/40/r4/final)
- [Apple, WWDC22, « Adopt declarative device management » (2022)](https://developer.apple.com/videos/play/wwdc2022/10046/)
- [CISA, « Implementing Phishing-Resistant MFA » (octobre 2022)](https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf)
- [ISO/IEC 27001:2022 (octobre 2022)](https://www.iso.org/standard/27001)
- [NIST SP 800-63B-4, Authentication and Authenticator Management (2025)](https://csrc.nist.gov/pubs/sp/800/63/b/4/final)
- [Apple, Apple Platform Deployment (consultée en novembre 2026)](https://support.apple.com/guide/deployment/welcome/web)
- [Microsoft Learn, Windows Autopilot (consultée en novembre 2026)](https://learn.microsoft.com/en-us/autopilot/overview)
- [Microsoft Learn, Conditional Access (consultée en novembre 2026)](https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview)
- [osquery, documentation (consultée en novembre 2026)](https://osquery.readthedocs.io/en/stable/)
- [CIS Benchmarks (consultée en novembre 2026)](https://www.cisecurity.org/cis-benchmarks)
- [Terraform Registry, fournisseur Okta (consultée en novembre 2026)](https://registry.terraform.io/providers/okta/okta/latest/docs)
- [AICPA, SOC 2 (consultée en novembre 2026)](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2)
