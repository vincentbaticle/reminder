# Entretien Workplace Engineer : les exercices

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : workplace engineer (ou corporate engineer), administrateur systèmes, ingénieur IT qui automatise le support, ingénieur sécurité tourné vers l'identité et les postes.
    - **Usages** : je m'entraîne à un exercice en direct où l'on me demande d'écrire l'automatisation des arrivées et des départs ; je veux un corrigé de référence pour une requête osquery ou un module Terraform du fournisseur d'identité ; je prépare une étude de cas orale, comme un compte compromis à 2 h du matin ; je vérifie avec la grille finale que ma réponse n'oublie ni le retour arrière ni la preuve pour l'audit.

Cette page rassemble des exercices pratiques avec corrigés détaillés. Elle complète [Entretien Workplace Engineer : les questions](questions.md). Il n'existe pas de réponse unique : je dispose ici de **réponses de référence concrètes** (scripts, requêtes, configurations, plans et chronologies) et d'une formulation orale.

Chaque exercice commence par une partie **En clair** : la situation racontée simplement, les mots à connaître avant de lire l'énoncé, une image de la vie courante, et ce que le recruteur cherche vraiment. Si je découvre le sujet, je lis cette partie d'abord.

Le poste vise à rendre justes et rapides l'identité, les postes et le support de tous les salariés. Les exercices mêlent donc du code (Python, SQL pour osquery, Terraform), du débogage, et des études de cas où la difficulté est l'ordre des étapes, le retour arrière et la coordination avec la sécurité et la RH. L'entreprise `acme.example`, l'équipe `team-core` et les personnes `ada` et `grace` sont fictives ; tous les chiffres sont des exemples.

## Comment utiliser ces exercices

En entretien en direct, le recruteur regarde surtout **comment** je cherche, pas seulement ce que je trouve. Pour chaque exercice :

1. Je lis l'énoncé sans regarder le corrigé.
2. **Je pose deux ou trois questions avant de répondre** : « quelle est la source de vérité ? », « combien de personnes et d'appareils ? », « qu'est-ce qui est déjà automatisé ? ». Chaque exercice liste les questions que je pose d'abord.
3. **Je pense à l'échec avant le cas nominal** : que se passe-t-il si l'appel échoue à mi-chemin, si l'événement arrive deux fois, si l'adresse est fausse ?
4. **Je pense à voix haute** : j'explique ce que je vérifie et pourquoi, même pendant que j'écris du code.
5. Je donne une solution simple, puis son retour arrière, ses risques pour la sécurité et la vie privée, et la façon de la mesurer.
6. **Je termine par un exemple vécu** : « dans mon poste actuel, j'ai ramené la coupure des accès de trois jours à une heure... ». Les corrigés sont théoriques, c'est mon expérience chiffrée qui fait la différence.

Chaque exercice indique son **niveau** (débutant : expliquer une notion ; intermédiaire : diagnostiquer et proposer une solution ; avancé : concevoir, gérer les risques et les cas limites). Si je bloque, j'ouvre les **indices progressifs** un par un, comme les informations qu'un recruteur donne au fil de l'entretien, avant de lire le corrigé. Après ma réponse orale, je **me note sur 20** avec la grille de l'exercice (compréhension, raisonnement technique, sécurité, communication), et je garde mes notes pour suivre ma progression.

Les exemples sont volontairement petits pour tenir dans un entretien. Le Python vise la version 3.12 ; les noms d'API, de tables osquery et de ressources Terraform sont à vérifier dans la documentation de la version utilisée.

## Exercice 1. Automatiser arrivées et départs depuis le SIRH

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** Quand quelqu'un arrive dans l'entreprise ou la quitte, la RH le saisit dans son logiciel. Aujourd'hui, quelqu'un de l'IT doit ensuite créer ou fermer le compte à la main, et il lui arrive d'oublier. J'écris le petit programme qui le fait tout seul, dès que la RH a saisi l'information.

**Les mots à connaître.**

- **SIRH** : le logiciel de la RH, où sont saisies les embauches et les départs.
- **Fournisseur d'identité** : le service qui gère le compte de chaque salarié et sa connexion à toutes les applications (Okta, Entra ID, Google).
- **Webhook** : un message que le SIRH envoie tout seul à mon programme quand quelque chose se passe, comme une notification : « grace part le 30 novembre ».
- **SCIM** : la façon standard de dire au fournisseur d'identité, par programme, « crée ce compte » ou « désactive ce compte ».
- **Signature** : un code calculé avec une clé secrète que seuls le SIRH et moi connaissons. Il prouve que le message vient bien du SIRH, et pas d'un inconnu.
- **Idempotent** : si je reçois deux fois le même message, le résultat est le même qu'une seule fois. Je ne crée pas deux comptes.

!!! noob "As noob"
    C'est l'accueil d'un immeuble qui gère les badges. La RH appelle : « ada commence lundi », « grace part vendredi soir ». L'accueil vérifie que l'appel vient bien de la RH, prépare le badge d'ada la veille, désactive celui de grace à l'heure de son départ (sans le détruire, au cas où il faudrait revenir en arrière), et ne fait pas deux badges si la RH rappelle. **Le bon compte, au bon moment, une seule fois, et seulement sur un ordre vérifié.**

**Ce que le recruteur regarde.** Pas seulement que le compte soit créé : surtout ce qui se passe quand le message est faux, quand il arrive deux fois, ou quand il annonce un départ dans trois semaines.

### Énoncé

Le <span class="term" data-term="hris">SIRH</span> de `acme.example` envoie un <span class="term" data-term="webhook">webhook</span> à chaque arrivée et à chaque départ. J'écris le traitement qui crée ou désactive le compte dans le fournisseur d'identité, par son API <span class="term" data-term="scim">SCIM</span>. Exemple d'événement reçu :

``` { .json .ex-illus title="Illustration · corps du webhook envoyé par le SIRH" }
{
  "event_id": "evt-2026-11-04-0017",
  "type": "leaver",
  "employee_id": "hris-10051",
  "email": "grace@acme.example",
  "team": "team-core",
  "effective_at": "2026-11-30T18:00:00+00:00"
}
```

Une arrivée a la même forme, avec `"type": "joiner"` et, dans `effective_at`, le premier jour à 9 h. Le SIRH signe le corps avec une clé partagée (en-tête `X-Hris-Signature: sha256=...`) et renvoie l'événement tant qu'il ne reçoit pas une réponse 2xx.

**Ce qu'on me demande**, en 45 minutes, en Python :

1. La fonction qui reçoit le corps brut et l'en-tête de signature, puis crée, active ou désactive le compte par SCIM.
2. Les tests de la logique de décision, sans réseau.
3. Ce que je réponds au SIRH (code HTTP) dans chaque cas, et ce que j'ajouterais avec plus de temps.

Le serveur web autour de la fonction est déjà là : je n'écris que le traitement.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Le SIRH peut-il envoyer deux fois le même événement, ou dans le désordre ? » (Oui, il renvoie tant qu'il n'a pas reçu de 2xx, et un renvoi peut arriver après l'événement suivant.)
- « Un départ arrive-t-il à l'avance avec une date future, ou à l'heure du départ ? » (Le plus souvent deux à trois semaines à l'avance, avec la date future dans `effective_at`. Pour une arrivée, le compte doit être prêt la veille au soir, pas avant.)
- « Supprime-t-on le compte au départ ? » (Non : la sécurité veut le garder désactivé 90 jours pour l'historique et le transfert des fichiers.)
- « Que fait-on des groupes : le script les gère-t-il, ou des règles du fournisseur d'identité les calculent-elles depuis l'équipe ? » (Des règles existent déjà dans le fournisseur d'identité, depuis l'attribut `department`.)
- « L'adresse mail peut-elle changer ? » (Oui, après un mariage ou une faute de frappe corrigée ; seul `employee_id` est stable.)
- « Les prestataires passent-ils par le SIRH ? » (Non, ils sont hors périmètre de l'exercice.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Avant d'appeler SCIM, je me demande comment je sais que le message vient vraiment du SIRH, et ce qui se passe si le même `event_id` arrive deux fois.
    2. Je sépare la décision (créer, activer, désactiver, différer, ignorer) des appels réseau : une fonction pure qui reçoit l'événement, l'heure actuelle et le compte trouvé se teste sans réseau.
    3. Je regarde `effective_at` : un départ dans trois semaines ne se traite pas maintenant, une arrivée crée un compte désactivé, et je cherche le compte par `externalId` (l'`employee_id`), jamais par l'adresse mail, que je ne supprime jamais.

### Corrigé attendu

#### La version naïve

``` { .python .ex-bad title="À éviter" }
# À éviter : aucune signature vérifiée, aucun rejeu possible, suppression immédiate
@app.post("/hris/events")
def hris_event(event: dict) -> dict:
    if event["type"] == "joiner":
        requests.post(f"{IDP}/scim/v2/Users", json={"userName": event["email"]})
    elif event["type"] == "leaver":
        found = requests.get(
            f"{IDP}/scim/v2/Users",
            params={"filter": f'userName eq "{event["email"]}"'},
        ).json()
        requests.delete(f"{IDP}/scim/v2/Users/{found['Resources'][0]['id']}")
    return {"ok": True}
```

Ce qui se passe concrètement avec cette version :

- **Pas de vérification de l'expéditeur** : n'importe qui sur internet peut envoyer un faux départ et supprimer le compte du directeur financier.
- **Pas de mémoire** : quand le SIRH renvoie le même événement, le programme crée une erreur ou un deuxième compte.
- **Pas de date** : le départ de grace, prévu le 30 novembre, coupe ses accès dès que la RH le saisit, le 4.
- **Suppression** : l'historique de grace est effacé, et les fichiers qu'elle partageait ne sont plus accessibles à personne.
- **Toujours « ok »** : si l'appel au fournisseur d'identité échoue, le programme répond quand même que tout va bien. Le SIRH ne renvoie donc jamais l'événement, et personne ne s'en rend compte.

#### La version recommandée

``` { .python .ex-good title="Recommandé · jml.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/jml.py"
```

La couche web, quelques lignes autour de `handle_event`, traduit le résultat en code HTTP :

| Résultat | Réponse au SIRH | Pourquoi |
|---|---|---|
| `rejected` | 401 | un faux appel ne doit rien déclencher, et je reçois une alerte |
| `duplicate`, `applied` | 200 | le SIRH arrête de renvoyer |
| `deferred` | 202 | l'événement est pour plus tard (un départ dans trois semaines, ou une arrivée dont le compte est créé désactivé en avance). Je le garde de côté, et un petit programme lancé toutes les 15 minutes regarde si l'heure est venue : il désactive le compte à l'heure du départ, et active celui de l'arrivée la veille au soir |
| `busy` | 503 avec `Retry-After` | un autre worker traite déjà le même événement à cet instant ; le SIRH renvoie un peu plus tard et reçoit alors `duplicate` |
| exception (SCIM en erreur, délai dépassé) | 500 | l'événement est libéré dans le registre, et le SIRH renvoie plus tard ; comme le traitement est <span class="term" data-term="idempotency">idempotent</span>, le rejeu ne crée rien en double |

Le client SCIM réel, avec un délai maximal et une erreur explicite :

``` { .python .ex-good title="Recommandé · scim_client.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/scim_client.py"
```

#### Ce que chaque choix apporte

| Choix | Ce qu'il évite |
|---|---|
| <span class="term" data-term="webhook-signature">signature du webhook</span> vérifiée en temps constant | un faux départ envoyé par n'importe qui |
| `employee_id` validé par une expression régulière | une valeur piégée glissée dans le filtre SCIM |
| recherche par `externalId`, l'identifiant du SIRH | la confusion après un changement d'adresse mail (mariage, faute de frappe corrigée) |
| événements enregistrés dans une table, avec une clé unique sur `event_id` | un doublon quand le SIRH renvoie, après un redémarrage, ou quand deux workers reçoivent le même événement |
| actions recalculées depuis l'état réel du compte à chaque rejeu | une action refaite en double après un échec à mi-chemin |
| départ futur différé | des accès coupés trois semaines trop tôt |
| arrivée anticipée créée inactive puis différée | un compte actif trois semaines avant l'arrivée, ou un compte jamais activé parce que personne ne rejoue l'événement |
| désactivation, jamais suppression | la perte de l'historique et des fichiers partagés |
| <span class="term" data-term="dry-run">mode simulation</span> | une première exécution réelle sans relecture |
| équipe envoyée dans `department`, groupes calculés par règle | un script qui doit connaître chaque groupe (voir l'[exercice 9](#exercice-9-gerer-les-groupes-du-fournisseur-didentite-en-terraform)) |

Le registre des événements est une vraie table, pas un ensemble en mémoire. Un ensemble en mémoire oublie tout au redémarrage, et deux workers lancés en parallèle ne le partagent pas : le même départ serait traité deux fois. La table a une clé unique sur `event_id`, donc un seul worker peut réserver un événement :

``` { .python .ex-good title="Recommandé · event_store.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/event_store.py"
```

Ce que donne ce registre dans trois situations :

| Situation | Ce qui se passe |
|---|---|
| le service redémarre, puis le SIRH renvoie un événement déjà appliqué | la ligne `done` est toujours dans la table : `duplicate`, rien n'est refait |
| deux workers reçoivent le même événement à la même seconde | le premier insère la ligne, le second se heurte à la clé unique : `busy`, il ne touche à rien |
| le compte est créé, puis la réponse SCIM se perd (délai dépassé) | l'événement est libéré ; au rejeu, `find_by_external_id` retrouve le compte déjà créé par l'identifiant du SIRH, donc le plan ne contient plus de création : pas de doublon |

Le dernier cas montre pourquoi le registre ne suffit pas seul : chaque action doit aussi être idempotente, ce que garantit la recherche par `externalId` avant toute création. Une réservation abandonnée par un worker qui a planté est reprise après 10 minutes [délai d'exemple].

#### Tests

``` { .python .ex-good title="Recommandé · test_jml.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/test_jml.py"
```

Les cas plus rares (départ à l'heure, arrivée anticipée, adresse changée, redémarrage, deux workers, échec à mi-chemin) :

``` { .python .ex-good title="Recommandé · test_jml_cases.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/test_jml_cases.py"
```

#### Ce qu'un Workplace Engineer ajoute

- Une **réconciliation nocturne** : je compare la liste des personnes actives du SIRH à celle du fournisseur d'identité, pour rattraper un webhook perdu. Elle s'arrête et demande une validation humaine si elle veut désactiver plus de 20 comptes d'un coup [seuil d'exemple] : un export SIRH vide ne doit pas couper toute l'entreprise.
- Un **geste d'urgence** pour un départ immédiat (licenciement), qui appelle la même fonction avec une date effective à maintenant.
- Les **mesures** : délai entre l'heure de départ et la désactivation, nombre d'événements en erreur par semaine, comptes actifs sans personne active dans le SIRH.

#### Réponse orale possible

> « Le SIRH est la source de vérité, donc je pars de son webhook. Je vérifie d'abord la signature, sinon n'importe qui peut couper un compte. Je cherche le compte par l'identifiant du SIRH, pas par l'adresse mail. La décision est une fonction pure, testée sans réseau : créer, activer la veille, désactiver à l'heure du départ, jamais supprimer. Le traitement est idempotent, parce que le SIRH renvoie les événements, et il a un mode simulation. Une réconciliation chaque nuit rattrape les événements perdus, avec un plafond qui bloque un départ massif suspect. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser les renvois du SIRH, les dates futures, la règle « désactiver, jamais supprimer » et l'identifiant stable avant d'écrire une ligne | /5 |
| Raisonnement technique | décision dans une fonction pure testée sans réseau, recherche par `externalId`, registre persistant avec clé unique sur `event_id`, rejeu sans doublon après un échec, code HTTP juste pour chaque résultat (401, 200, 202, 503, 500) | /5 |
| Sécurité et gestion des risques | signature vérifiée en temps constant, `employee_id` validé avant le filtre SCIM, mode simulation, plafond qui bloque une désactivation massive | /5 |
| Communication et priorisation | je pense à voix haute, je traite l'échec avant le cas nominal, et je cite la réconciliation nocturne et les mesures comme suite | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/01-jml-webhook"></div>

**À relire** : [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Provisioning automatique : SCIM](../../knowledge/workplace.md#provisioning-automatique-scim), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration), [Webhook](../../knowledge/api-rest-async.md#webhook), [Idempotence](../../knowledge/architecture.md#idempotence)

## Exercice 2. Déboguer une connexion SAML qui échoue

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** Lundi matin, plus personne n'arrive à se connecter à une application de l'entreprise, alors que toutes les autres marchent. Je dois trouver la cause avec méthode, puis réparer. Le recruteur me donne ensuite deux autres versions de la panne.

**Les mots à connaître.**

- **SSO** : une seule connexion pour toutes les applications de l'entreprise.
- **SAML** : la façon dont le fournisseur d'identité dit à une application « cette personne est bien ada, je le garantis ».
- **Assertion SAML** : ce message de garantie. C'est un petit document XML qui passe par le navigateur, avec le nom de la personne, l'application visée et une période de validité.
- **Certificat de signature** : le tampon officiel du fournisseur d'identité. L'application en garde une copie pour vérifier que le message n'est pas un faux.
- **NameID** : le champ de l'assertion qui dit qui est la personne, souvent son adresse mail.
- **Décalage d'horloge** : un serveur dont l'heure est fausse de quelques minutes.

!!! noob "As noob"
    L'assertion SAML est un laissez-passer tamponné, et l'application est le vigile. Le vigile vérifie trois choses : le tampon, la date de validité, et le nom sur sa liste. Si le fournisseur d'identité a changé de tampon sans prévenir le vigile, tout le monde est refoulé. Si la montre du vigile retarde, il croit le laissez-passer pas encore valable. Si le nom a changé, une seule personne est refoulée. **Je lis le laissez-passer et je cherche lequel des contrôles échoue.**

**Ce que le recruteur regarde.** Ma démarche : est-ce que je réduis le problème (qui est touché, depuis quand) avant de chercher, est-ce que je lis les faits au lieu de deviner.

### Énoncé

Depuis lundi 9 h, plus personne ne se connecte à l'outil de notes de frais `expenses.acme.example` : la page affiche « SAML response invalid ». Toutes les autres applications du SSO marchent. Je dispose de la console du fournisseur d'identité, des journaux de l'application et du navigateur d'ada. Quand je dis où je regarde, le recruteur me donne ce que j'y lis.

Ensuite, le recruteur ajoute deux variantes, à traiter chacune comme un nouvel incident :

- **Variante A** : une connexion sur deux échoue, avec le même message.
- **Variante B** : tout le monde se connecte, sauf ada.

**Ce qu'on me demande**, en 30 minutes :

1. Ma démarche, à voix haute, de la première question à la vérification de la correction.
2. Un petit script Python qui décode la valeur `SAMLResponse` capturée et affiche les champs à comparer.
3. La cause et la correction du cas de départ et de chaque variante, puis ce que je mets en place pour que cela ne se reproduise pas.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Tout le monde est touché, ou seulement certaines personnes ? Depuis quand exactement ? » (Tout le monde, dès la première connexion de lundi 9 h ; vendredi soir, tout marchait.)
- « Qu'est-ce qui a changé ce week-end : certificat, domaine, version de l'application, serveurs ? » (Rien d'annoncé : ni domaine, ni version de l'application. Pour le fournisseur d'identité, la console est à ma disposition.)
- « L'application a-t-elle plusieurs serveurs derrière un répartiteur de charge ? » (Oui, deux serveurs, qui reçoivent les connexions à tour de rôle.)
- « Quel identifiant le fournisseur d'identité envoie-t-il dans `NameID` ? » (L'adresse mail de la personne, telle qu'elle est écrite dans l'annuaire.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Une seule application, tout le monde, depuis une heure précise : je cherche un écart de configuration entre le fournisseur d'identité et cette application, et je me demande ce qui a pu changer pendant le week-end.
    2. Je capture la valeur `SAMLResponse` dans le navigateur, je la décode avec un parseur sûr, et je compare champ par champ : émetteur, audience, adresse de retour, dates, `NameID`, empreinte du certificat.
    3. Le journal de l'application nomme le contrôle qui échoue. Pour la variante A, je regarde l'horloge du serveur fautif ; pour la variante B, la forme exacte de `NameID` comparée à l'identifiant connu de l'application.

### Corrigé attendu

#### La démarche

1. **Périmètre** : une seule application, tout le monde, depuis une heure précise. C'est un écart de configuration entre le fournisseur d'identité et cette application, pas une panne générale.
2. **Lire l'<span class="term" data-term="saml-assertion">assertion SAML</span>** : dans le journal du fournisseur d'identité, ou en capturant la réponse dans le navigateur d'ada (outils de développement, onglet réseau, requête POST vers l'adresse ACS de l'application, champ `SAMLResponse`).
3. **Comparer champ par champ** avec ce que l'application attend : émetteur, audience, adresse de retour, dates, identifiant, certificat de signature.
4. **Lire le journal de l'application** : il nomme souvent le champ refusé.
5. **Corriger la cause**, pas le symptôme, puis vérifier avec une connexion réelle.

#### Lire la réponse sans la faire confiance

La valeur `SAMLResponse` est du XML encodé en base64. Je la décode pour la lire ; je ne vérifie pas la signature avec ce script, c'est le rôle de l'application.

``` { .python .ex-bad title="À éviter" }
# À éviter : le parseur XML standard sur une donnée venue de l'extérieur
from xml.etree import ElementTree

root = ElementTree.fromstring(base64.b64decode(saml_response))
```

La valeur vient du navigateur, donc n'importe qui peut la fabriquer. Or le module `xml.etree` de Python n'est pas protégé contre les fichiers XML piégés : un fichier de quelques lignes peut contenir un mot défini comme dix fois un autre mot, lui-même défini comme dix fois un autre, et ainsi de suite. À la lecture, il grossit jusqu'à remplir la mémoire et faire planter le script. La documentation Python recommande `defusedxml`, qui refuse ces fichiers.

``` { .python .ex-good title="Recommandé · saml_inspect.py" }
--8<-- "workplace-engineer/02-saml-inspect/fr/saml_inspect.py"
```

!!! warning "Décoder n'est pas vérifier"
    Ce script lit l'assertion, il ne prouve pas qu'elle est authentique. N'importe qui peut fabriquer une `SAMLResponse` qui se décode proprement, avec la bonne audience et les bonnes dates. Seule la vérification cryptographique de la signature XML, avec le certificat du fournisseur d'identité, prouve qu'elle vient de lui : c'est le travail de l'application ou d'une bibliothèque SAML maintenue (xmlsec, par exemple, à vérifier selon la pile). J'utilise ce script pour comparer des champs pendant un diagnostic, jamais pour décider d'un accès.

#### Le cas de l'énoncé : un certificat renouvelé d'un seul côté

Le journal de l'application dit `Signature validation failed`. L'empreinte affichée par le script ne correspond pas à celle enregistrée dans l'application. Dans la console du fournisseur d'identité, un nouveau <span class="term" data-term="x509-certificate">certificat</span> de signature est devenu actif dimanche à minuit : quelqu'un l'a activé avant de le publier dans l'application.

``` { .bash .ex-ref title="Référence · lire le certificat publié par le fournisseur d'identité" }
# Exemple : sujet, date d'expiration et empreinte SHA-256 du certificat
openssl x509 -in idp-signing.pem -noout -subject -enddate -fingerprint -sha256
```

La correction : publier le nouveau certificat dans l'application (ou lui faire relire les métadonnées), vérifier une connexion, puis inscrire l'échéance du suivant dans le calendrier de l'équipe. La rotation propre se fait en deux temps : le nouveau certificat est publié à côté de l'ancien, et la bascule n'a lieu qu'une fois toutes les applications prêtes.

#### Variante A : une connexion sur deux échoue

Le journal dit `Assertion is not yet valid` (« le message n'est pas encore valable »), sur un seul des deux serveurs de l'application. Le champ `NotBefore` de l'assertion dit « valable à partir de 09:04:58 ». Mais le serveur fautif pense qu'il est 09:02:11 : son horloge retarde de près de trois minutes, c'est un <span class="term" data-term="clock-skew">décalage d'horloge</span>. Pour lui, le message vient du futur, donc il le refuse. Comme le répartiteur de charge envoie les connexions à tour de rôle, une connexion sur deux tombe sur ce serveur et échoue.

``` { .bash .ex-ref title="Référence · vérifier la synchronisation de l'horloge (Linux avec chrony)" }
# Exemple : écart avec la source de temps et état de la synchronisation
chronyc tracking
timedatectl status
```

La correction : réparer la synchronisation NTP du serveur. Je ne monte pas la tolérance de l'application à une heure : une assertion volée resterait rejouable plus longtemps.

#### Variante B : seule ada échoue

Le journal dit `User not found`. `NameID` vaut `Ada.Lovelace@acme.example` alors que l'application connaît `ada@acme.example` : l'adresse a changé après un changement de nom, et l'application compare l'identifiant tel quel. La correction : envoyer un identifiant stable (l'identifiant interne du fournisseur d'identité, ou l'adresse en minuscules), et laisser SCIM mettre à jour l'adresse dans l'application.

| Symptôme | Où regarder en premier | Cause probable |
|---|---|---|
| tout le monde, une application, depuis une heure précise | signature et certificat | certificat renouvelé d'un seul côté |
| une connexion sur deux, ou certains serveurs seulement | `NotBefore`, `NotOnOrAfter`, horloge des serveurs | décalage d'horloge |
| tout le monde, après un changement de domaine | `Audience`, `Recipient`, `Destination` | identifiant d'entité ou adresse ACS pas à jour |
| une seule personne | `NameID`, statut du compte dans l'application | identifiant changé, compte désactivé ou absent |

#### Ce qu'un Workplace Engineer ajoute

- Une **liste des applications SAML** avec l'échéance de leur certificat et une alerte 30 jours avant ; idéalement, les applications relisent les métadonnées seules.
- Un **article de la base de connaissances** pour le support : comment capturer une réponse SAML sans la coller dans un ticket public, puisqu'elle reste utilisable jusqu'à son expiration.
- Une **sonde** qui se connecte chaque heure aux applications critiques avec un compte de test, pour détecter la panne avant les salariés.

#### Réponse orale possible

> « Une seule application et tout le monde : c'est un écart de configuration, pas le fournisseur d'identité. Je capture la réponse SAML, je la décode avec un parseur sûr, et je compare émetteur, audience, adresse de retour, dates, identifiant et certificat. Ici, l'empreinte du certificat ne correspond pas : il a été renouvelé dimanche d'un seul côté. Je publie le nouveau certificat, je vérifie, et je mets les échéances dans un calendrier avec alerte. Si une connexion sur deux échouait, je regarderais l'horloge des serveurs ; si une seule personne échouait, son identifiant. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je réduis le périmètre (une application, tout le monde, depuis lundi 9 h) avant de chercher, et je demande ce qui a changé et combien de serveurs tournent | /5 |
| Raisonnement technique | je lis l'assertion champ par champ, je relie chaque symptôme à sa cause (certificat, horloge, identifiant) et je vérifie la correction par une vraie connexion | /5 |
| Sécurité et gestion des risques | parseur XML sûr (`defusedxml`), pas de vérification de signature désactivée, pas de tolérance d'horloge élargie, réponse SAML jamais collée dans un ticket public | /5 |
| Communication et priorisation | je pense à voix haute, je rétablis le service d'abord, puis je propose la liste des échéances de certificats et la sonde horaire | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/02-saml-inspect"></div>

**À relire** : [Déboguer une connexion SAML](../../knowledge/workplace.md#deboguer-une-connexion-saml), [Fournisseur d'identité et SSO](../../knowledge/workplace.md#fournisseur-didentite-et-sso), [Trouver la cause : déboguer méthodiquement](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement)

## Exercice 3. Trouver les postes non conformes avec osquery

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** Un auditeur veut la preuve que tous les ordinateurs de l'entreprise sont protégés : disque chiffré, système à jour. La sécurité veut aussi savoir combien ont une vieille version de Chrome. Au lieu de vérifier 420 ordinateurs un par un, je les interroge tous d'un coup avec des requêtes SQL.

**Les mots à connaître.**

- **osquery** : un petit programme installé sur chaque ordinateur, qui permet de l'interroger comme une base de données : `SELECT version FROM os_version`.
- **Fleet** : la console qui envoie la même requête à tous les ordinateurs et rassemble les réponses.
- **Chiffrement du disque** : si l'ordinateur est volé, son contenu reste illisible sans le mot de passe (FileVault sur Mac).
- **Règle de conformité** (*policy* dans Fleet) : une requête qui répond, pour chaque poste, « conforme » ou « non conforme ».
- **Poste muet** : un ordinateur qui n'a pas répondu depuis plusieurs jours, parce qu'il est éteint, perdu, ou sorti de la gestion.

!!! noob "As noob"
    C'est un questionnaire envoyé en même temps à 420 personnes : « le disque est-il chiffré ? quelle version de Chrome est installée ? ». Deux pièges : une question mal écrite donne de fausses réponses, et oublier ceux qui n'ont pas répondu donne un rapport trop beau. **Une bonne preuve compte les oui, les non et les silences.**

**Ce que le recruteur regarde.** Les pièges : comparer des versions comme du texte, écrire la règle à l'envers, et oublier les postes qui ne répondent plus.

### Énoncé

Un auditeur demande la preuve que tous les Mac de `acme.example` ont leur disque chiffré et une version de macOS à jour. Le même jour, la sécurité demande combien de postes ont encore une version vulnérable de Google Chrome, inférieure à 131 [version d'exemple]. Le parc compte 420 Mac, avec <span class="term" data-term="osquery">osquery</span> déployé par Fleet. La configuration de Fleet est déjà gérée dans Git.

**Ce qu'on me demande**, en 30 minutes, en SQL pour osquery :

1. Les requêtes qui vérifient le chiffrement du disque, la version de macOS et la version de Chrome.
2. Les règles de conformité de Fleet qui reprennent ces contrôles, dans le fichier YAML du dépôt.
3. Le tableau que je rends à l'auditeur, et ce que je fais des postes non conformes.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Le parc est-il entièrement sous osquery, et comment le sais-je ? » (Normalement oui, mais personne ne l'a vérifié ; l'inventaire du MDM et la liste des achats sont disponibles pour comparer.)
- « Quelle version de macOS est la cible, et à partir de quand un poste est-il en retard ? » (macOS 15.6, la dernière mise à jour validée par l'équipe : un poste en dessous est en retard. Un poste qui n'a pas répondu depuis 7 jours est compté à part.)
- « Qui lit les résultats, et que fait-on d'un poste non conforme : alerte, ticket, accès conditionnel ? » (L'auditeur veut un rapport daté, la sécurité veut les postes concernés. Le fournisseur d'identité sait déjà bloquer l'accès d'un poste qui échoue à une règle critique de Fleet.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Avant d'écrire une requête, je me demande comment je sais que les 420 Mac répondent bien à osquery, et ce que je fais de ceux qui ne répondent plus.
    2. osquery stocke les versions comme du texte : je me demande dans quel ordre deux textes comme `'99.0'` et `'131.0'` sont rangés, et comment comparer un nombre à la place.
    3. Dans Fleet, une règle passe quand la requête renvoie au moins une ligne. Je me demande ce que devient un poste sans Chrome avec une règle « Chrome est à jour », et je ne regarde que le volume racine pour le chiffrement.

### Corrigé attendu

#### Le chiffrement du disque

Le <span class="term" data-term="disk-encryption">chiffrement du disque</span> se lit dans la table `disk_encryption`. Je ne regarde que le volume monté à la racine, sinon un disque externe ou un volume système remonte comme un faux positif.

``` { .sql .ex-ref title="Référence · osquery, le volume racine est-il chiffré ? (macOS et Linux)" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/disk_encryption.sql"
```

#### Les versions : le piège de la comparaison de textes

``` { .sql .ex-bad title="À éviter · chrome_bad.sql" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/chrome_bad.sql"
```

osquery stocke la version comme un texte. Or deux textes se comparent caractère par caractère, comme dans un dictionnaire : `'99.0'` est rangé après `'131.0'`, parce que son premier caractère, `9`, vient après `1`. Donc `'99.0' < '131.0'` est faux, et un poste avec Chrome 99, le plus en retard de tous, n'apparaît pas dans le résultat. C'est exactement le poste que je cherche. La correction : je prends le premier nombre de la version (`99`) et je le compare comme un nombre.

``` { .sql .ex-good title="Recommandé · chrome_good.sql" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/chrome_good.sql"
```

`split` fait partie des fonctions SQL ajoutées par osquery (à vérifier pour la version déployée). Pour macOS lui-même, la table `os_version` donne déjà les numéros séparés :

``` { .sql .ex-ref title="Référence · osquery, version de macOS" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/os_version.sql"
```

#### Les règles de conformité dans Fleet

Dans Fleet, une règle (*policy*) suit une convention simple : **si la requête renvoie au moins une ligne, le poste est conforme ; si elle ne renvoie rien, il ne l'est pas**. J'écris donc chaque requête pour qu'elle renvoie une ligne quand tout va bien. La configuration vit dans Git, comme le reste.

``` { .yaml .ex-good title="Recommandé · policies.yml (structure GitOps de Fleet, à vérifier)" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/policies.yml"
```

Pourquoi la règle Chrome demande « aucune version vulnérable » et pas « Chrome est à jour » ? Prenons un poste où Chrome n'est pas installé. Il ne risque rien, donc il est conforme. Mais une requête « Chrome est-il en version 131 ou plus ? » ne trouve aucun Chrome, ne renvoie aucune ligne, et Fleet marque le poste non conforme à tort.

#### Ce que je réponds à l'auditeur

| Contrôle | Postes conformes | Postes non conformes | Postes sans réponse depuis 7 jours |
|---|---|---|---|
| disque chiffré | 414 | 2 | 4 |
| macOS 15.6 ou plus | 391 | 25 | 4 |
| Chrome 131 ou plus | 409 | 7 | 4 |

Chiffres d'exemple. Les quatre postes muets comptent autant que les non conformes : un poste qui ne répond plus est peut-être perdu, éteint dans un tiroir ou sorti de la gestion. Je les rapproche de l'inventaire du MDM et des achats, et j'exporte le rapport daté pour l'audit.

#### Ce qu'un Workplace Engineer ajoute

- Je branche les règles critiques sur l'**accès conditionnel** : un poste non chiffré perd l'accès aux applications sensibles, avec un message qui dit quoi faire.
- J'envoie aux personnes concernées la **correction en libre-service**, avant de solliciter leur manager.
- Je mesure chaque semaine la part de postes conformes, et je publie la tendance plutôt qu'une liste de noms.

#### Réponse orale possible

> « Je vérifie d'abord que le parc est entièrement couvert, en comparant osquery au MDM et aux achats. Pour le chiffrement, je ne regarde que le volume racine. Pour les versions, j'évite la comparaison de textes, qui fait disparaître les postes les plus en retard ; je compare la version majeure comme un nombre. Dans Fleet, une règle passe quand la requête renvoie une ligne, donc j'écris « aucune version vulnérable » plutôt que « Chrome à jour ». Je donne à l'auditeur conformes, non conformes et muets, avec la date, et je branche les règles critiques sur l'accès conditionnel. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser la version cible, qui lit le rapport, et je compare la couverture osquery avec le MDM et les achats | /5 |
| Raisonnement technique | requêtes justes : volume racine pour le chiffrement, version majeure comparée comme un nombre, règles Fleet écrites dans le bon sens | /5 |
| Sécurité et gestion des risques | je compte les postes muets à part, je branche les règles critiques sur l'accès conditionnel, et je n'oublie aucun poste non couvert | /5 |
| Communication et priorisation | un rapport daté à trois colonnes pour l'auditeur, une correction en libre-service d'abord, une tendance plutôt qu'une liste de noms | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/03-osquery-compliance"></div>

**À relire** : [EDR et osquery](../../knowledge/workplace.md#edr-et-osquery), [Chiffrement du disque](../../knowledge/workplace.md#chiffrement-du-disque), [Conformité et preuves](../../knowledge/workplace.md#conformite-et-preuves), [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel)

## Exercice 4. Concevoir l'arrivée zero-touch d'une recrue à distance

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** ada, nouvelle salariée, habite à 600 km et ne passera pas au bureau avant un mois. J'organise son arrivée pour qu'à 9 h le premier jour, son ordinateur soit prêt et ses accès ouverts, sans que personne de l'IT ne touche l'ordinateur. Le point le plus délicat : lui donner son tout premier accès sans qu'un pirate puisse le récupérer.

**Les mots à connaître.**

- **Zero-touch** : l'ordinateur part du revendeur directement chez la personne, encore emballé, et se configure tout seul au premier allumage.
- **MDM** : l'outil qui gère les ordinateurs de l'entreprise à distance (réglages, applications, chiffrement).
- **Apple Business Manager** : le registre d'Apple qui dit « l'ordinateur numéro de série X appartient à acme.example, il doit être confié à son MDM ».
- **MFA** : la deuxième preuve demandée à la connexion, en plus du mot de passe.
- **Passkey** : une connexion sans mot de passe, liée à l'appareil et déverrouillée par l'empreinte ou le visage. Un faux site ne peut pas la voler.
- **Code d'accès temporaire** : un code qui ne sert qu'une fois et expire au bout d'une heure, juste le temps d'inscrire la passkey.

!!! noob "As noob"
    C'est remettre les clés d'un appartement à quelqu'un qu'on ne voit pas. Tout est prêt à l'avance, mais je n'envoie pas les clés dans une enveloppe que n'importe qui peut ouvrir. Je vérifie l'identité de la personne selon une procédure écrite à l'avance, puis je lui donne un code qui ne marche qu'une fois, pour qu'elle crée sa propre clé. **Tout est prêt la veille, sauf le premier secret, donné au dernier moment à la bonne personne.**

**Ce que le recruteur regarde.** Que je déroule toute la chaîne dans l'ordre, que je traite le premier secret sérieusement, et que je prévois ce qui peut rater (colis en retard, RH en retard).

### Énoncé

ada rejoint `team-core` le lundi 7 décembre 2026. Elle habite à 600 km du bureau et ne viendra pas avant un mois. Je conçois tout ce qui se passe entre sa signature et la fin de sa première semaine, pour qu'elle soit prête à 9 h le premier jour, sans que personne du support ne touche son portable. Son portable est un Mac, comme tout le parc, géré par le MDM de l'entreprise.

**Ce qu'on me demande**, en 30 minutes, à l'oral avec un tableau blanc :

1. La chronologie, de la saisie dans le SIRH au bilan à un mois.
2. Le parcours technique entre le SIRH, le fournisseur d'identité, le revendeur, le MDM et le portable.
3. Comment ada se connecte la première fois sans qu'aucun secret circule par mail.
4. Les cas qui cassent la promesse, et comment je mesure qu'elle est tenue.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Combien de jours avant l'arrivée la RH saisit-elle l'embauche dans le SIRH ? » (Quinze jours avant en général, mais parfois trois jours seulement.)
- « Les portables sont-ils achetés par un circuit qui les rattache automatiquement à l'entreprise ? » (Oui : un revendeur rattache les numéros de série à `acme.example` dans Apple Business Manager, relié au MDM. Quelques portables sont encore achetés sur des sites grand public.)
- « Comment la personne prouve-t-elle son identité la première fois, sans mot de passe envoyé par mail ? » (Aujourd'hui, le support envoie un mot de passe initial sur l'adresse personnelle. Le fournisseur d'identité sait émettre un code d'accès temporaire à usage unique, et accepte les passkeys.)
- « Qui est son manager, et comment ses accès sont-ils décidés ? » (grace ; ada sera développeuse. Des règles du fournisseur d'identité donnent les groupes et les applications de l'équipe depuis l'attribut `department`.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Je pars de la source de vérité : à quel moment le SIRH connaît l'arrivée d'ada, et qu'est-ce qui doit être prêt la veille au soir ?
    2. Je déroule la chaîne SIRH, fournisseur d'identité, revendeur, Apple Business Manager, MDM, portable, et je place chaque étape sur une chronologie J-15 à J+30.
    3. Le point faible est le tout premier secret : je me demande comment ada prouve qui elle est sans mot de passe envoyé par mail, puis ce qui casse la promesse (saisie tardive, colis bloqué, portable acheté hors circuit).

### Corrigé attendu

#### La chronologie

``` { .text .ex-illus title="Illustration · arrivée d'ada, lundi 7 décembre" }
J-15  la RH saisit l'arrivée dans le SIRH : team-core, manager grace, poste développeuse
J-15  le fournisseur d'identité crée le compte, désactivé ; équipe envoyée dans department
J-14  la commande du portable part chez le revendeur, numéro de série rattaché à acme.example
J-10  mail sur l'adresse personnelle d'ada : date, matériel prévu, contact, rien de secret
J-4   portable livré chez ada, encore emballé, livraison suivie
J-1   18 h : compte activé, groupes et applications de team-core créés par les règles
J0    8 h 45 : ada joint le support par le canal prévu, vérification d'identité selon la procédure
J0    8 h 55 : ada reçoit un code d'accès temporaire à usage unique, valable 1 heure
J0    9 h : ada allume le portable, il s'inscrit au MDM, ada inscrit sa passkey
J0    9 h 30 : chiffrement actif, applications installées, poste prêt
J+1   le manager confirme les accès ; ada demande deux accès en plus via le portail
J+30  trois questions sur son arrivée
```

#### Le parcours technique

```mermaid
sequenceDiagram
    participant H as SIRH
    participant I as Fournisseur d'identité
    participant R as Revendeur
    participant A as Apple Business Manager
    participant M as MDM
    participant P as Portable d'ada
    H->>I: arrivée d'ada, team-core, le 7 décembre
    I->>I: compte créé, désactivé jusqu'à J-1
    R->>A: numéro de série rattaché à acme.example
    A->>M: appareil attribué au MDM
    I->>I: J-1 18 h, compte activé, groupes calculés
    P->>A: premier démarrage, à qui j'appartiens ?
    A-->>P: inscris-toi auprès du MDM
    P->>M: inscription supervisée
    M-->>P: profils, chiffrement, applications de team-core
    P->>I: ada se connecte avec son code temporaire
    I-->>P: inscription de la passkey, code invalidé
```

#### Le premier secret : comment ada se connecte la première fois

C'est le point faible de toute arrivée à distance. La version courante envoie un mot de passe là où un attaquant peut le lire.

``` { .text .ex-bad title="À éviter" }
J-3  le support envoie le mot de passe initial sur l'adresse mail personnelle d'ada
J0   ada se connecte avec, puis inscrit sa MFA
```

Ce qui se passe : le mot de passe dort trois jours dans une boîte personnelle, peut-être déjà compromise, et quiconque le lit peut inscrire sa propre MFA avant ada. C'est aussi exactement le scénario qu'imite un attaquant qui appelle le support en se faisant passer pour une nouvelle recrue.

``` { .text .ex-good title="Recommandé" }
J-10  la RH a vérifié l'identité d'ada à la signature du contrat, et enregistré son numéro de téléphone
J0    ada joint le support par le canal prévu par la procédure (par exemple le numéro enregistré par la RH)
J0    l'agent suit les vérifications écrites dans la procédure, puis un rôle autorisé génère le code
J0    code d'accès temporaire, à usage unique, valable une heure, journalisé avec le nom de l'agent
J0    ada inscrit une passkey sur le portable géré ; le code ne sert plus
```

La vérification d'identité ne s'improvise pas au support. C'est une procédure écrite et approuvée par la sécurité et la RH, qui dit : quelles preuves comptent, sur quel canal le code est remis, qui a le droit de le générer, combien de temps il vit, et ce qui est journalisé. Une visio avec pièce d'identité peut en faire partie, mais seule, elle se contourne (faux document, vidéo truquée) : je la combine avec une information que seule la RH connaît, ou avec un canal enregistré à l'avance. Les fournisseurs d'identité proposent ce type de code (le *Temporary Access Pass* d'Entra ID, par exemple, à vérifier selon l'outil).

#### Les cas qui cassent la promesse

| Situation | Conséquence | Ce que je prévois |
|---|---|---|
| la RH saisit l'arrivée trois jours avant | le portable n'arrive pas à temps | un délai de saisie convenu (10 jours ouvrés) et un indicateur de respect publié |
| le portable est bloqué chez le transporteur | ada n'a rien le premier jour | un stock de portables de prêt déjà rattachés, envoyés en express |
| le portable a été acheté sur un site grand public | il n'est pas rattaché, l'inscription automatique ne se fait pas | circuit d'achat imposé ; à défaut, inscription manuelle avec le support |
| ada ne peut pas passer la vérification prévue par la procédure (téléphone enregistré perdu, par exemple) | pas de premier secret sûr | validation par le manager qui la connaît, ou envoi d'une clé de sécurité par courrier suivi |

#### Ce qu'un Workplace Engineer ajoute

- La promesse mesurée : la <span class="term" data-term="day-one-readiness">préparation du premier jour</span>, part des arrivants prêts à 9 h, et le nombre de tickets ouverts dans la première semaine.
- Un **message d'accueil** sur le portable qui dit où trouver de l'aide, et un article court par question fréquente de la première semaine.
- Pour une développeuse, la suite (mettre un projet en route, premier changement en production) relève de l'onboarding des équipes de développement.

#### Réponse orale possible

> « Je pars du SIRH, quinze jours avant. Le compte est créé désactivé, le portable est acheté par un circuit qui le rattache à l'entreprise par numéro de série, et livré emballé chez ada. La veille, le compte s'active et les règles de groupe donnent les accès de team-core. Le matin, le point délicat est le premier secret : pas de mot de passe par mail, mais une vérification d'identité selon la procédure approuvée et un code temporaire d'une heure, puis une passkey sur le poste géré. Je prévois les échecs : saisie tardive, colis bloqué, portable hors circuit. Et je mesure la part d'arrivants prêts à 9 h. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser le délai de saisie RH, le circuit d'achat, la méthode du premier accès et la façon dont les droits sont décidés | /5 |
| Raisonnement technique | chaîne complète dans l'ordre, compte créé désactivé puis activé la veille, inscription automatique par numéro de série, groupes calculés depuis `department` | /5 |
| Sécurité et gestion des risques | aucun secret par mail, vérification d'identité selon une procédure approuvée (pas improvisée), code temporaire à usage unique, passkey sur le poste géré, solution pour une recrue qui ne peut pas passer la vérification | /5 |
| Communication et priorisation | je traite les cas qui cassent la promesse avec une parade chacun, et je mesure la part d'arrivants prêts à 9 h | /5 |
| **Total** | | **/20** |

**À relire** : [Enrôlement zero-touch](../../knowledge/workplace.md#enrolement-zero-touch), [Arrivée et départ comme un produit](../../knowledge/workplace.md#arrivee-et-depart-comme-un-produit), [MFA résistante au phishing](../../knowledge/workplace.md#mfa-resistante-au-phishing), [Ingénierie sociale](../../knowledge/cybersecurite.md#ingenierie-sociale), [Onboarding (DevX)](../../knowledge/devx.md#onboarding)

## Exercice 5. Planifier une montée de version majeure de macOS

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** Apple sort une nouvelle grande version de macOS. La sécurité veut que les 420 Mac l'aient avant la fin de l'année, mais les équipes ont peur que leurs outils cessent de marcher. Je propose un plan qui met tout le monde à jour, petit à petit, sans tout casser d'un coup.

**Les mots à connaître.**

- **Version majeure** : un gros changement du système, comme le passage de macOS 15 à macOS 26, par opposition à un petit correctif.
- **Différer** : bloquer la mise à jour quelques semaines dans le MDM, pour que personne ne l'installe avant les vérifications.
- **Anneaux** : des groupes de plus en plus grands qui reçoivent la mise à jour l'un après l'autre : l'IT, puis des volontaires, puis la moitié du parc, puis tout le monde.
- **Critère d'arrêt** : une règle écrite à l'avance, par exemple « plus de 4 tickets liés à la mise à jour, j'arrête ».
- **Gestion déclarative** : le MDM envoie au Mac la version cible et une date limite ; le Mac prévient la personne, puis s'installe tout seul à la date dite.

!!! noob "As noob"
    C'est goûter un plat avant de le servir à 400 invités : le cuisinier goûte, puis quelques amis, puis une table, puis toute la salle. Si le plat est raté, seule une petite partie l'a mangé. Limite de l'image : ici, on ne peut pas reprendre l'assiette, car une version de macOS installée ne se désinstalle pas. **Mon retour arrière, c'est de m'arrêter avant le groupe suivant.**

**Ce que le recruteur regarde.** Que j'écrive les critères d'arrêt avant de commencer, et que je sache dire quel est mon retour arrière alors qu'on ne peut pas revenir à l'ancienne version.

### Énoncé

Apple publie une nouvelle version majeure de macOS mi-septembre. `acme.example` a 420 Mac gérés par un MDM. La sécurité veut le parc entier sur la nouvelle version avant la fin de l'année ; les équipes ont peur de casser leurs outils.

**Ce qu'on me demande**, en 30 minutes, à l'oral avec un document :

1. Le plan daté, de la sortie de la version à l'échéance imposée.
2. Les anneaux : qui, combien de postes, combien de temps, et les critères d'arrêt écrits avant.
3. Comment j'impose la date aux retardataires, et ce qui me sert de retour arrière.
4. Les critères de succès que je suis.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quels outils sont critiques et dépendent du système : EDR, client ZTNA ou VPN, outil de visio, pilotes d'imprimante, outils des développeurs ? » (Un EDR, un client ZTNA, l'outil de visio, le pilote de l'imprimante du bureau, et Docker et les compilateurs chez les développeurs.)
- « Le MDM peut-il retarder la mise à jour et imposer une date, et par quel mécanisme ? » (Oui : tous les Mac sont supervisés, et le MDM prend en charge la gestion déclarative d'Apple.)
- « Y a-t-il des périodes à éviter (clôture comptable, salon commercial) ? » (La finance clôture ses comptes les premiers jours de chaque mois : rien ne doit lui être imposé pendant la clôture.)
- « Qui peut essayer la nouvelle version en premier ? » (L'équipe IT, avec ses 10 Mac, et des volontaires : chaque service peut en fournir quelques-uns, 40 en tout.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Le jour de la sortie, je me demande comment empêcher les salariés de lancer la mise à jour seuls avant que j'aie vérifié les outils critiques.
    2. Je découpe le parc en groupes de plus en plus grands, et j'écris pour chacun, avant de commencer, la règle qui me fait arrêter.
    3. Une version majeure de macOS ne se désinstalle pas : je me demande ce qui me sert de retour arrière, puis comment imposer la date aux retardataires sans les surprendre.

### Corrigé attendu

#### Étape 1 : geler, puis vérifier la compatibilité

Le jour de la sortie, je retarde la mise à jour majeure dans le MDM (Apple permet de différer les mises à jour jusqu'à 90 jours sur les appareils supervisés, à vérifier pour la version courante), pour que personne ne la lance seul avant les vérifications. Puis une matrice de compatibilité des outils critiques :

| Outil | Compatible annoncé par l'éditeur | Testé par l'équipe | Décision |
|---|---|---|---|
| EDR | oui, version 7.18 [exemple] | oui, anneau 0 | prérequis : EDR en 7.18 avant la mise à jour |
| client ZTNA | oui | oui | aucun changement |
| outil de visio | oui | partage d'écran à réautoriser | article de la base de connaissances prêt |
| pilote de l'imprimante du bureau | non annoncé | échec | impression par le pilote générique, ticket ouvert chez l'éditeur |
| outils des développeurs (Docker, compilateurs) | oui | oui sur 5 postes de volontaires | aucun changement |

#### Étape 2 : les anneaux

```mermaid
gantt
    title Montée de version de macOS, plan d'exemple
    dateFormat YYYY-MM-DD
    section Préparation
    Gel et matrice de compatibilité :a0, 2026-09-15, 14d
    section Anneaux
    Anneau 0, équipe IT, 10 postes :a1, after a0, 7d
    Anneau 1, volontaires de chaque service, 40 postes :a2, after a1, 14d
    Anneau 2, la moitié du parc :a3, after a2, 14d
    Anneau 3, le reste du parc :a4, after a3, 21d
    section Contrôle
    Échéance imposée pour les retardataires :milestone, after a4, 0d
```

``` { .yaml .ex-illus title="Illustration · plan de déploiement par anneaux" }
change: macOS, nouvelle version majeure
prerequisites:
  - EDR en version 7.18 ou plus sur le poste
  - au moins 25 Go libres
rings:
  - name: ring-0-it            # 10 postes de l'équipe IT
    wait: 7 jours
    stop_if: un outil critique cassé
  - name: ring-1-volunteers    # 40 postes, au moins un par service
    wait: 14 jours
    stop_if: plus de 4 tickets liés, ou un outil métier cassé sans contournement
  - name: ring-2-half          # 50 % du parc, hors finance pendant la clôture
    wait: 14 jours
    stop_if: tickets « mise à jour » en hausse de plus de 30 %
  - name: ring-3-all           # le reste
enforcement: date limite 30 jours après l'ouverture de l'anneau, redémarrage imposé avec 24 h de préavis
rollback: pas de retour arrière de version, donc arrêt de l'anneau et contournement documenté
```

Différence importante avec un profil de configuration : une version majeure de macOS ne se désinstalle pas. Le « retour arrière » consiste à **arrêter les anneaux suivants** et à fournir un contournement aux postes déjà migrés. C'est pour cela que les anneaux 0 et 1 sont plus longs.

#### Étape 3 : imposer la date sans brutaliser

Avec la <span class="term" data-term="declarative-device-management">gestion déclarative</span>, le MDM envoie la version cible et une date limite ; le Mac prévient la personne, puis installe à l'heure dite.

``` { .json .ex-ref title="Référence · déclaration de mise à jour imposée (structure de la doc Apple, à vérifier)" }
{
  "Type": "com.apple.configuration.softwareupdate.enforcement.specific",
  "Identifier": "com.acme.example.macos-major",
  "Payload": {
    "TargetOSVersion": "26.1",
    "TargetLocalDateTime": "2026-11-20T19:00:00"
  }
}
```

Numéro de version d'exemple. La date tombe un soir de semaine, jamais avant un week-end, et après le message qui annonce l'échéance.

#### Étape 4 : les critères de succès

| Indicateur | Où je le lis | Cible d'exemple |
|---|---|---|
| part du parc sur la nouvelle version | MDM ou osquery (`os_version`) | 95 % au 15 décembre |
| tickets liés à la mise à jour par anneau | outil de tickets, étiquette dédiée | moins de 10 % des postes migrés |
| postes en échec d'installation | rapport du MDM | moins de 2 % |
| garde-fou : connexions refusées par l'accès conditionnel | journaux du fournisseur d'identité | pas de hausse |

[À prendre avec précaution : cibles d'exemple, à fixer avec la sécurité et selon la taille du parc]

#### Ce qu'un Workplace Engineer ajoute

- Une **communication en trois temps** : annonce avec le calendrier, rappel la semaine de l'anneau, message la veille de l'échéance, chacun avec le lien vers l'article qui répond aux questions fréquentes.
- Les **volontaires de l'anneau 1** reçoivent un canal direct ; leurs retours alimentent la base de connaissances avant l'anneau 2.
- Un **bilan** à la fin, avec les chiffres, pour raccourcir le gel la fois suivante.

#### Réponse orale possible

> « Le jour de la sortie, je diffère la mise à jour dans le MDM pour que personne ne la lance seul. Je construis une matrice de compatibilité des outils critiques, l'EDR en premier. Puis quatre anneaux, avec des critères d'arrêt écrits avant, plus longs au début parce qu'une version majeure ne se désinstalle pas : mon retour arrière, c'est arrêter les anneaux et documenter un contournement. J'impose ensuite une date par la gestion déclarative, un soir de semaine, après trois messages. Je suis la part du parc migré et les tickets par anneau, avec les refus d'accès comme garde-fou. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser les outils critiques, les capacités du MDM, les périodes à éviter (clôture de la finance) et les volontaires disponibles | /5 |
| Raisonnement technique | gel le jour de la sortie, matrice de compatibilité, anneaux datés, date imposée par la gestion déclarative | /5 |
| Sécurité et gestion des risques | critères d'arrêt écrits avant, retour arrière expliqué (arrêt des anneaux et contournement), prérequis EDR, échéance qui respecte la clôture | /5 |
| Communication et priorisation | communication en trois temps, retours des volontaires dans la base de connaissances, indicateurs avec garde-fou | /5 |
| **Total** | | **/20** |

**À relire** : [Correctifs : cadence et délais](../../knowledge/workplace.md#correctifs-cadence-et-delais), [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux), [Gestion déclarative des appareils Apple](../../knowledge/workplace.md#gestion-declarative-des-appareils-apple), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif)

## Exercice 6. Répondre à un compte compromis

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** En pleine nuit, une alerte dit que le compte de grace, comptable, est utilisé depuis l'autre bout du monde. Une règle vient d'être créée dans sa boîte mail pour envoyer ses factures à une adresse extérieure : quelqu'un prépare une fraude. Je suis d'astreinte. Je dois d'abord bloquer l'attaquant, puis garder les preuves, puis comprendre ce qu'il a fait.

**Les mots à connaître.**

- **Compte compromis** : un compte dont quelqu'un d'autre a pris le contrôle.
- **Voyage impossible** : deux connexions trop éloignées pour le temps écoulé, comme Lyon puis un autre continent 40 minutes plus tard.
- **Fatigue de MFA** : l'attaquant, qui a déjà le mot de passe, envoie des dizaines de demandes de validation sur le téléphone de la victime, jusqu'à ce qu'elle appuie sur « accepter » par lassitude ou par erreur.
- **Session** : le fait d'être déjà connecté. Changer le mot de passe ne déconnecte pas quelqu'un qui est déjà connecté.
- **Consentement OAuth** : une autorisation donnée à une application pour lire la boîte mail, sans avoir besoin du mot de passe.
- **Contenir** : couper l'accès de l'attaquant tout de suite, avant même d'enquêter.

!!! noob "As noob"
    Un cambrioleur a fait un double de mes clés. Changer la serrure de la porte d'entrée (le mot de passe) ne suffit pas s'il est déjà dans la maison (une session ouverte), s'il a laissé une fenêtre ouverte (une application autorisée), ou s'il a demandé à la poste de lui renvoyer mon courrier (la règle de transfert). **Je ferme toutes les entrées d'abord, je regarde ce qui a été volé ensuite.**

**Ce que le recruteur regarde.** L'ordre : contenir, puis garder les preuves, puis enquêter. Et le piège classique : croire qu'un changement de mot de passe suffit.

### Énoncé

Mardi, 2 h 10. L'alerte du fournisseur d'identité signale une connexion au compte de grace, responsable comptable, depuis un autre continent, 40 minutes après sa dernière connexion depuis Lyon. Le journal montre vingt notifications MFA refusées entre 1 h 55 et 2 h 02, puis une acceptée. À 2 h 18, une règle de la boîte mail de grace transfère vers une adresse extérieure tous les messages qui contiennent « facture ». Je suis d'astreinte. Quand je consulte un journal, le recruteur me dit ce qu'il montre.

**Ce qu'on me demande**, en 45 minutes :

1. La chronologie de la première heure, à voix haute : ce que je fais, et pourquoi dans cet ordre.
2. Un script Python de confinement, lancé sur le compte de grace. Un client d'administration `workplace` existe déjà : il enveloppe les API du fournisseur d'identité, de la messagerie, des journaux d'audit et de l'outil de tickets.
3. Ce que je ne fais pas, et la suite après la première heure.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Existe-t-il un runbook, et qui est d'astreinte à la sécurité ? » (Un runbook existe, mais personne ne l'a jamais exercé. La sécurité a une astreinte joignable par téléphone, qui pilote l'enquête.)
- « Ai-je les droits pour suspendre le compte et révoquer les sessions, ou dois-je réveiller quelqu'un ? » (Oui, mon rôle d'administrateur me permet de suspendre, de révoquer les sessions, et de retirer facteurs MFA, consentements OAuth et règles de messagerie.)
- « Combien de temps les journaux de connexion et de messagerie sont-ils conservés ? » (30 jours pour les connexions, 90 jours pour la messagerie.)
- « Quelle MFA grace utilise-t-elle, et comment la joindre ? » (Une notification à accepter sur son téléphone, comme toute la finance. Son numéro de téléphone est dans l'annuaire.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Les trois signaux vont dans le même sens : je me demande ce que coûte une erreur dans chaque sens (suspendre un compte sain, ou attendre sur un compte volé).
    2. Changer le mot de passe ne déconnecte personne. Je liste toutes les portes que l'attaquant garde : sessions, jetons, méthode MFA ajoutée, consentements OAuth, règle de transfert.
    3. Je retiens l'ordre contenir, préserver, enquêter, et je me demande par quel canal prévenir grace sans que l'attaquant le lise.

### Corrigé attendu

#### Lire les signaux

Trois signaux vont dans le même sens :

- un <span class="term" data-term="impossible-travel">voyage impossible</span> : Lyon, puis un autre continent 40 minutes plus tard ;
- une <span class="term" data-term="mfa-fatigue">fatigue de MFA</span> : vingt demandes refusées, puis une acceptée, parce que grace voulait que son téléphone arrête de sonner, ou par erreur ;
- une règle de transfert des factures : l'attaquant prépare une fraude, par exemple un faux changement de coordonnées bancaires d'un fournisseur.

Je n'attends pas d'être sûr pour agir. Si je me trompe et que je suspends un compte sain, grace perd une heure de travail. Si j'attends et que le compte est vraiment volé, l'entreprise peut perdre un virement.

#### La première heure

``` { .text .ex-illus title="Illustration · chronologie de la réponse" }
02:12  j'ouvre l'incident, je préviens l'astreinte sécurité, je note chaque action avec l'heure
02:15  compte suspendu (pas supprimé)
02:16  sessions et jetons de rafraîchissement révoqués, fournisseur d'identité et messagerie
02:18  méthode MFA inscrite cette nuit retirée ; consentements OAuth de la nuit retirés
02:20  règle de transfert supprimée, capture d'écran et export de la règle gardés
02:25  export des journaux : connexions depuis 7 jours, messages envoyés, partages, règles
02:40  étendue : 3 messages lus, aucun envoyé, 1 document partagé consulté
03:00  point avec la sécurité : pas d'autre compte touché par la même adresse IP
08:30  grace appelée sur son téléphone, identité vérifiée selon la procédure, nouvelle passkey inscrite
09:00  compte réactivé ; la comptabilité prévenue de vérifier tout changement de coordonnées bancaires
```

#### Le script de confinement

``` { .python .ex-bad title="À éviter" }
# À éviter : changer le mot de passe et considérer que c'est réglé
def respond(email: str) -> None:
    workplace.idp.reset_password(email)
```

Les sessions ouvertes restent valides, l'application autorisée par OAuth lit toujours la boîte, la règle de transfert continue d'envoyer les factures. L'attaquant n'a même pas besoin du nouveau mot de passe.

``` { .python .ex-good title="Recommandé · contain.py" }
--8<-- "workplace-engineer/06-contain-account/fr/contain.py"
```

`workplace` est un client fictif, passé en paramètre, qui enveloppe les API d'administration, comme dans la page Knowledge ; les tests lui substituent un faux qui note chaque appel. Les appels réels existent chez les fournisseurs, par exemple :

``` { .http .ex-ref title="Référence · révoquer les sessions (Microsoft Graph et Okta, à vérifier)" }
POST https://graph.microsoft.com/v1.0/users/grace@acme.example/revokeSignInSessions

DELETE https://acme.okta.com/api/v1/users/00u5grace/sessions?oauthTokens=true
```

#### Ce que je ne fais pas

| Réflexe | Pourquoi je l'évite |
|---|---|
| supprimer le compte | j'efface des preuves et je casse le partage de ses fichiers |
| écrire à grace sur sa boîte mail | l'attaquant lit le message et sait qu'il est repéré |
| tout faire seul sans prévenir la sécurité | je peux abîmer les preuves ou rater d'autres comptes touchés |
| réactiver avec la même méthode MFA par notification | la même attaque recommence la nuit suivante |

#### La suite, après la première heure

- Avec la sécurité : chercher d'autres comptes visés depuis la même adresse IP ou par le même message de phishing.
- Avec la comptabilité : vérifier qu'aucune coordonnée bancaire de fournisseur n'a été modifiée sur la base d'un mail reçu cette semaine.
- Un postmortem sans recherche de coupable : grace n'est pas la cause, la MFA par notification l'est. Action : MFA résistante au phishing pour la finance d'abord, alerte automatique sur toute nouvelle règle de transfert externe.

#### Ce qu'un Workplace Engineer ajoute

- Le script ci-dessus, **testé chaque trimestre** sur un compte fictif, comme les comptes de secours : un runbook jamais exercé ne marche pas à 2 h du matin.
- Le **transfert externe automatique interdit** par défaut dans la suite, ce qui retire cette étape de la plupart des incidents.
- Une mesure : le délai entre l'alerte et la révocation des sessions, suivi incident après incident.

#### Réponse orale possible

> « Les signaux concordent, donc j'agis sans attendre d'être sûr. Je contiens d'abord : suspendre sans supprimer, révoquer les sessions et les jetons, retirer la MFA inscrite cette nuit, les consentements OAuth et la règle de transfert. Changer le mot de passe seul ne sert à rien. Ensuite je préserve : export des journaux avant qu'ils n'expirent. Puis l'étendue avec la sécurité, qui pilote l'enquête. Je préviens grace par téléphone, pas par mail. Je rétablis avec une passkey, inscrite après la procédure de vérification d'identité, et le postmortem vise la MFA par notification, pas grace. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je lis les trois signaux, je décide d'agir sans attendre la certitude, et je fais préciser runbook, droits, durée des journaux et MFA de grace | /5 |
| Raisonnement technique | confinement complet dans l'ordre : suspendre, révoquer sessions et jetons, retirer MFA et consentements de la nuit, supprimer la règle, exporter les journaux | /5 |
| Sécurité et gestion des risques | pas de suppression du compte, preuves gardées avant expiration, sécurité prévenue, retour avec une passkey et pas la même MFA par notification | /5 |
| Communication et priorisation | chaque action notée avec l'heure, grace prévenue par téléphone, comptabilité alertée sur les coordonnées bancaires, postmortem qui vise la MFA et pas grace | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/06-contain-account"></div>

**À relire** : [Compte compromis : contenir, puis enquêter](../../knowledge/workplace.md#compte-compromis-contenir-puis-enqueter), [Le cycle de vie d'un incident](../../knowledge/incidents.md#le-cycle-de-vie-dun-incident), [Les rôles pendant l'incident](../../knowledge/incidents.md#les-roles-pendant-lincident), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [MFA résistante au phishing](../../knowledge/workplace.md#mfa-resistante-au-phishing)

## Exercice 7. Choisir quoi automatiser à partir d'un export de tickets

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** L'équipe IT dit qu'elle est débordée. J'ai la liste de toutes les demandes d'aide du trimestre. J'écris un petit script qui montre où part le temps, puis je choisis les trois choses à automatiser en premier, et je dis combien d'heures cela fera gagner.

**Les mots à connaître.**

- **Ticket** : une demande d'aide enregistrée, comme « je n'ai pas accès à l'outil de BI ».
- **Export CSV** : un fichier texte où chaque ligne est un ticket, avec des colonnes séparées par des virgules.
- **Médiane** : la valeur du milieu quand on range les durées dans l'ordre. Elle est plus fiable que la moyenne quand quelques tickets ont pris des heures.
- **Ticket rouvert** : un ticket fermé, puis rouvert parce que le problème n'était pas vraiment réglé.
- **Geste répétitif** : une tâche toujours faite de la même façon, donc qu'un programme peut faire à ma place.

!!! noob "As noob"
    C'est ranger un garage : je ne commence pas par les objets les plus nombreux (les vis), mais par ceux qui prennent le plus de place (le vélo, les cartons). Ici, la place, c'est le temps passé par l'équipe. **Je classe par heures passées, pas par nombre de tickets.**

**Ce que le recruteur regarde.** Que je ne choisisse pas la catégorie la plus fréquente par réflexe, et que je chiffre le gain avec des hypothèses écrites.

### Énoncé

L'équipe IT de `acme.example` (4 personnes, 380 salariés) se dit débordée. J'ai l'export CSV des tickets du dernier trimestre : identifiant, date, catégorie, minutes de traitement, ticket rouvert ou non.

``` { .text .ex-illus title="Illustration · premières lignes de l'export" }
ticket_id,created_at,category,handling_minutes,reopened
T-10231,2026-07-01,accès à une application,20,false
T-10232,2026-07-01,arrivée d'un salarié,125,true
T-10233,2026-07-02,réinitialisation de MFA,,false
```

**Ce qu'on me demande**, en 45 minutes, en Python :

1. Un script qui lit l'export et classe les catégories. Une fois le script écrit, le recruteur me montre le tableau qu'il produit sur l'export complet.
2. Les trois automatisations que je fais en premier, avec la lecture du tableau qui les justifie.
3. Le gain estimé en heures par trimestre, comparé au coût de chaque automatisation.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Les catégories sont-elles fiables, ou choisies au hasard par les salariés ? » (Choisies par l'agent à la clôture du ticket : plutôt fiables, mais certaines se recouvrent, et quelques lignes n'en ont pas.)
- « Le temps de traitement est-il saisi, ou calculé entre ouverture et fermeture ? » (Saisi par l'agent à la clôture, dans `handling_minutes` ; il manque sur quelques lignes.)
- « Qu'est-ce qui est déjà automatisé, et qu'est-ce qui coûte cher à l'entreprise en dehors du support, comme une personne bloquée une journée ? » (Rien n'est automatisé : accès, arrivées et matériel se font à la main. Une personne qui attend un accès reste souvent bloquée une demi-journée.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Le nombre de tickets ne dit pas où part le temps : je me demande quelle colonne du fichier donne le coût réel de chaque catégorie.
    2. Je calcule, par catégorie, les heures totales, la médiane et le taux de réouverture, et je prévois les lignes sans minutes ou sans catégorie.
    3. Un fort taux de réouverture veut dire que la réponse donnée ne règle pas le problème : je me demande si c'est un geste à automatiser ou une cause à trouver, puis je chiffre le gain avec des hypothèses écrites.

### Corrigé attendu

#### Classer par temps passé, pas par nombre

``` { .python .ex-bad title="À éviter" }
# À éviter : classer par nombre de tickets seulement
from collections import Counter

counts = Counter(row["category"] for row in rows)
print(counts.most_common(3))
```

Le nombre seul met en tête les réinitialisations de mot de passe, qui prennent trois minutes, et cache la catégorie « accès à une application » qui en prend vingt et bloque la personne une demi-journée.

``` { .python .ex-good title="Recommandé · tickets_report.py" }
--8<-- "workplace-engineer/07-ticket-report/fr/tickets_report.py"
```

#### Le résultat et sa lecture

| Catégorie | Tickets sur 3 mois | Heures de support | Médiane (min) | Rouverts | Geste répétitif ? |
|---|---|---|---|---|---|
| accès à une application | 410 | 137 | 20 | 6 % | oui |
| matériel (écran, casque, câble) | 160 | 80 | 30 | 3 % | oui |
| arrivée d'un salarié | 36 | 72 | 120 | 25 % | oui |
| réinitialisation de MFA | 170 | 23 | 8 | 2 % | oui |
| Wi-Fi et réseau | 105 | 53 | 25 | 18 % | non |
| autres | 320 | 107 | 15 | 9 % | à voir |

Chiffres d'exemple. Trois lectures :

1. **Accès à une application** pèse le plus : 410 tickets à 20 minutes. Le geste est répétitif, donc automatisable : groupes calculés depuis le SIRH pour les accès évidents, formulaire avec validation du propriétaire pour les autres.
2. **Arrivée d'un salarié** n'a que 36 tickets, mais deux heures chacun et un quart de réouvertures : chaque arrivée mal préparée coûte aussi la première journée de la personne. C'est le meilleur rapport, même avec peu de volume.
3. **Wi-Fi et réseau** n'est pas un geste répétitif : 18 % des tickets sont rouverts, donc la réponse donnée ne règle pas vraiment le souci. Cela fait penser à une même cause cachée derrière tous ces tickets, comme une borne Wi-Fi défaillante. Ce que la méthode ITIL appelle un « problème » : je cherche cette cause et je la répare une fois, au lieu d'automatiser une réponse qui ne marche pas.

Le <span class="term" data-term="pareto-principle">principe de Pareto</span> se vérifie souvent : les deux ou trois premières catégories font la moitié du temps.

#### Chiffrer le gain

| Automatisation | Heures par trimestre aujourd'hui | Part évitée estimée | Heures gagnées par trimestre | Coût estimé |
|---|---|---|---|---|
| groupes calculés et formulaire d'accès | 137 | 70 % | 96 | 3 semaines |
| arrivée pilotée par le SIRH | 72 | 80 % | 58, plus la première journée des arrivants | 5 semaines |
| catalogue de matériel avec livraison | 80 | 50 % | 40 | 2 semaines |

[À prendre avec précaution : parts évitées estimées, à mesurer après coup ; le gain pour les salariés bloqués n'est pas compté]

Avec un trimestre de 13 semaines, les trois automatisations rendent environ 194 heures par trimestre, soit un peu plus d'un mois de travail d'une personne, pour 10 semaines de travail une seule fois. Le <span class="term" data-term="roi">retour sur investissement</span> se compte en moins d'un an, et le temps rendu sert à la catégorie « autres », qui mérite une revue.

#### Ce qu'un Workplace Engineer ajoute

- Je **corrige les catégories** avant de décider : je relis 50 tickets au hasard, et je fusionne les catégories qui se recouvrent.
- Je mesure après : la même requête sur le trimestre suivant, la <span class="term" data-term="ticket-deflection">déviation des tickets</span> par catégorie, et la satisfaction en garde-fou.
- Je regarde aussi ce que le tableau ne montre pas : les demandes faites par message direct, hors de l'outil de tickets.

#### Réponse orale possible

> « Je ne classe pas par nombre de tickets, mais par temps passé, et je regarde le taux de réouverture. Les accès aux applications pèsent le plus : ils deviennent des groupes calculés et un formulaire avec validation. Les arrivées sont peu nombreuses mais chères, et elles coûtent aussi la première journée de la personne. Le Wi-Fi n'est pas à automatiser : les réouvertures disent qu'il y a une cause à trouver. Je chiffre le gain en heures avec des hypothèses écrites, je compare au coût, et je refais la même mesure le trimestre suivant. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser la fiabilité des catégories, l'origine des minutes et ce qui coûte en dehors du support (une personne bloquée) | /5 |
| Raisonnement technique | classement par heures passées, médiane plutôt que moyenne, lignes incomplètes gérées, lecture juste des réouvertures | /5 |
| Sécurité et gestion des risques | hypothèses de gain écrites et signalées comme estimations, catégories vérifiées sur un échantillon avant de décider, satisfaction en garde-fou | /5 |
| Communication et priorisation | trois automatisations justifiées par le tableau, gain comparé au coût, et la même mesure refaite le trimestre suivant | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/07-ticket-report"></div>

**À relire** : [Files de tickets, portail en libre-service et base de connaissances](../../knowledge/workplace.md#files-de-tickets-portail-en-libre-service-et-base-de-connaissances), [ITIL 4 : incident, demande, problème, changement](../../knowledge/workplace.md#itil-4-incident-demande-probleme-changement), [Retour sur investissement](../../knowledge/culture-entreprise.md#retour-sur-investissement)

## Exercice 8. Concevoir le départ côté SaaS, avec transfert des données

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** grace quitte l'entreprise. Elle utilise une vingtaine d'applications, et certaines ne sont pas reliées au système central de comptes. Je prévois comment fermer tous ses accès à l'heure de son départ, sans perdre les fichiers et les outils dont l'équipe a encore besoin.

**Les mots à connaître.**

- **SaaS** : une application louée en ligne et utilisée dans le navigateur, comme un outil de sondage ou de BI.
- **SSO et SCIM** : avec le SSO, l'application passe par la connexion unique de l'entreprise, donc couper le compte central coupe l'accès. Avec SCIM en plus, le compte dans l'application est aussi désactivé automatiquement. Sans SSO, la personne a un mot de passe à part, que la coupure centrale ne touche pas.
- **Seule administratrice** : la seule personne qui a le droit de gérer l'outil (ajouter des gens, payer, exporter les données).
- **Conservation légale** : une obligation, souvent liée à un litige, de ne rien supprimer.
- **Shadow IT** : un outil acheté par une équipe sans passer par l'IT, souvent découvert dans les dépenses.

!!! noob "As noob"
    C'est le départ d'une collègue qui a les clés de plusieurs placards. Avant de lui reprendre son trousseau, je récupère les clés des placards dont elle est la seule à avoir un exemplaire. Sinon, le placard reste fermé pour tout le monde. **Je transfère d'abord, je désactive ensuite.**

**Ce que le recruteur regarde.** Que je pense aux applications hors SSO, et au cas où la personne qui part est la seule à pouvoir administrer un outil.

### Énoncé

grace quitte `acme.example` le 30 novembre ; son manager est ada. Elle utilise une vingtaine d'applications : la suite bureautique, l'outil de tickets, l'outil de BI, et un outil de sondage acheté par carte, sans SSO, dont elle est la seule administratrice. Je conçois le processus de départ pour toutes les applications, pas seulement pour elle, en gardant les données utiles à l'équipe.

**Ce qu'on me demande**, en 30 minutes :

1. Un classement des applications par cas, avec ce qui se passe au départ pour chacun.
2. Une fonction Python qui produit le plan de départ ordonné à partir de l'inventaire, et le plan obtenu pour grace.
3. Ce que deviennent ses fichiers, sa boîte mail et ses licences, et comment je vérifie qu'il ne reste aucun compte actif.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Existe-t-il un inventaire des applications, avec pour chacune le SSO, SCIM et le propriétaire ? » (Oui, un tableur tenu par l'IT. La suite bureautique et l'outil de tickets ont le SSO et SCIM, l'outil de BI le SSO seul. L'outil de sondage y a été ajouté quand on l'a découvert dans les dépenses.)
- « Quelle est la politique de conservation, et une conservation légale est-elle en cours ? » (Un compte est gardé 60 jours après le départ, puis archivé et supprimé. Aucune conservation légale ne vise grace, mais le processus doit le vérifier à chaque départ.)
- « Qui reçoit les fichiers et la boîte mail : le manager, ou une personne désignée par la RH ? » (Le manager, ici ada. La politique limite l'accès à la boîte à quelques semaines, parce qu'elle peut contenir des échanges privés ou RH.)
- « À quelle heure les accès doivent-ils tomber ? » (Le 30 novembre à 18 h, à la fin de sa dernière journée.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Je range d'abord les applications selon ce que la coupure du compte central fait vraiment dans chacune : avec SSO et SCIM, avec SSO seul, sans SSO.
    2. Je me demande ce qui se passe si grace est la seule personne à pouvoir administrer un outil, et je l'ordonne avant toute désactivation.
    3. Je pense aux données (fichiers, boîte mail, licences), à la conservation légale à vérifier, puis à la façon de prouver à J+1 qu'il ne reste aucun compte actif.

### Corrigé attendu

#### Ranger les applications par cas

| Cas | Exemple | Ce qui se passe au départ |
|---|---|---|
| SSO et SCIM | suite bureautique, outil de tickets | le fournisseur d'identité désactive le compte et libère la licence |
| SSO sans SCIM | outil de BI | plus de connexion possible, mais le compte et la licence restent : tâche de désactivation |
| sans SSO | outil de sondage | grace peut encore se connecter avec son mot de passe : tâche de fermeture, avant l'heure du départ si possible |
| la personne est seule propriétaire ou administratrice | outil de sondage, tableaux de BI | désactiver d'abord ferait perdre l'administration : **transférer avant de désactiver** |

#### Planifier dans le bon ordre

``` { .python .ex-bad title="À éviter" }
# À éviter : tout désactiver en même temps, sans regarder qui possède quoi
def offboard(email: str) -> None:
    for app in inventory.apps_of(email):
        app.deactivate(email)
```

Si grace est la seule administratrice de l'outil de sondage, la désactiver d'abord laisse un outil payé que plus personne ne peut administrer, avec la liste des clients dedans ; l'éditeur demandera des semaines de preuves pour rendre l'accès.

``` { .python .ex-good title="Recommandé · offboarding_plan.py" }
--8<-- "workplace-engineer/08-offboarding-plan/fr/offboarding_plan.py"
```

Exemple de plan produit pour grace :

``` { .text .ex-illus title="Illustration · plan de départ de grace" }
--8<-- "workplace-engineer/08-offboarding-plan/fr/output.txt"
```

#### Les données

- **Fichiers** : la propriété passe au manager dans la semaine ; la suite le fait en masse (transfert de propriété dans Google Workspace, accès au OneDrive dans Microsoft 365).
- **Boîte mail** : réponse automatique et accès délégué quelques semaines, limité à ce que prévoit la politique, parce qu'elle peut contenir des échanges privés ou RH.
- **Ce n'est pas qu'un geste technique** : donner à ada l'accès à la boîte et aux fichiers de grace, c'est donner accès à des données personnelles. Ce que le manager peut voir, pendant combien de temps, et sur quelle base, est écrit dans la politique validée par la RH, le juridique et le délégué à la protection des données, et annoncé aux salariés. Je n'élargis jamais l'accès au cas par cas sur simple demande : une demande hors politique (lire tous les anciens mails de grace) part à la RH et au juridique, avec une trace écrite.
- **Conservation** : la <span class="term" data-term="legal-hold">conservation légale</span> suspend toute suppression ; le plan la vérifie avant J+60.
- **Licences** : une licence d'archivage quand la suite en propose, plutôt qu'une licence complète pour un compte suspendu.

#### Ce qu'un Workplace Engineer ajoute

- Le cas « seule propriétaire » se traite **avant** les départs : une alerte mensuelle liste les applications qui n'ont qu'un administrateur, et je demande un second administrateur.
- L'outil de sondage, découvert par les dépenses, est du <span class="term" data-term="shadow-it">shadow IT</span> : il reçoit un propriétaire d'équipe, et je propose de le brancher au SSO ou de le remplacer.
- La vérification à J+1 devient un indicateur : départs avec au moins un compte actif restant, à zéro.

#### Réponse orale possible

> « Je range les applications en quatre cas : SSO et SCIM, SSO seul, sans SSO, et seule propriétaire. Le piège est le dernier : je transfère l'administration avant de désactiver, sinon l'outil devient orphelin avec les données clients dedans. À l'heure du départ, je suspends et je révoque, SCIM désactive ce qu'il peut, des tâches couvrent le reste. Les fichiers passent au manager, la boîte est partagée quelques semaines dans la limite de la politique, et je vérifie la conservation légale avant de supprimer. Une vérification à J+1 confirme qu'il ne reste rien. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser l'inventaire, la politique de conservation, la conservation légale, le destinataire des données et l'heure de départ | /5 |
| Raisonnement technique | quatre cas bien distingués, plan ordonné qui transfère l'administration avant de désactiver, tâches pour les applications sans SCIM ou sans SSO | /5 |
| Sécurité et gestion des risques | accès tous fermés à l'heure dite, accès à la boîte limité par la politique, conservation légale vérifiée avant toute suppression | /5 |
| Communication et priorisation | manager informé du transfert des fichiers, vérification à J+1, alerte mensuelle sur les applications à un seul administrateur | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/08-offboarding-plan"></div>

**À relire** : [Départ : conserver et transférer les données](../../knowledge/workplace.md#depart-conserver-et-transferer-les-donnees), [Prolifération SaaS et shadow IT](../../knowledge/workplace.md#proliferation-saas-et-shadow-it), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration)

## Exercice 9. Gérer les groupes du fournisseur d'identité en Terraform

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** Les groupes d'accès (quelle équipe a accès à quelle application) sont créés à la main dans la console d'Okta. Personne ne sait qui a décidé quoi, et un groupe a déjà été supprimé par erreur. Je propose de décrire ces groupes dans des fichiers de code, relus par un collègue avant chaque changement, comme le code d'une application.

**Les mots à connaître.**

- **Groupe** : un ensemble de personnes, ici une équipe. Donner une application à un groupe la donne à tous ses membres.
- **Terraform** : un outil qui lit un fichier décrivant ce qui doit exister (« le groupe team-core, avec l'application bi ») et fait les changements pour que la réalité corresponde.
- **Plan** : la liste de ce que Terraform va créer, modifier ou détruire, affichée avant d'agir.
- **Merge request et CI** : la proposition de changement, relue par un collègue, et les vérifications automatiques lancées dessus.
- **Import** : dire à Terraform « ce groupe existe déjà, il faut le reprendre tel quel » au lieu de le recréer.
- **Dérive** : un changement fait à la main dans la console, que le code ne connaît pas.

!!! noob "As noob"
    C'est le plan de table d'un mariage, écrit sur papier, au lieu de déplacer les chaises au hasard. Chacun voit qui est assis où, et toute modification passe par le plan. Avant de changer, je vois la liste exacte de ce qui va bouger, et une règle refuse qu'on retire une table entière. **Les accès sont écrits et relus, et une suppression ne passe jamais en silence.**

**Ce que le recruteur regarde.** Que je ne liste pas les personnes à la main, que je bloque les suppressions accidentelles, et que je reprenne l'existant sans couper les accès.

### Énoncé

Les groupes et les affectations d'applications d'Okta sont créés à la main dans la console : personne ne sait pourquoi `team-core` a accès à l'outil de BI, et un administrateur a supprimé un groupe par erreur le mois dernier. Je propose de passer les groupes des équipes et leurs applications en Terraform, avec une revue qui empêche une suppression accidentelle. Pour commencer, deux équipes : `team-core` utilise l'outil de notes de frais (`expenses`) et l'outil de BI (`bi`) ; `team-data` utilise les mêmes, plus l'entrepôt de données (`warehouse`).

**Ce qu'on me demande**, en 45 minutes :

1. Le code Terraform : un groupe par équipe, son appartenance, et ses applications.
2. Le pipeline de CI qui produit le plan dans chaque merge request et applique après relecture.
3. Le contrôle qui bloque une suppression accidentelle.
4. Comment je reprends les groupes existants, et comment je détecte un changement fait à la main dans la console.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quel attribut du SIRH arrive dans le fournisseur d'identité pour l'équipe ? » (`department`, rempli par le SIRH comme dans l'[exercice 1](#exercice-1-automatiser-arrivees-et-departs-depuis-le-sirh).)
- « Qui doit relire un changement d'accès : l'équipe IT seule, ou aussi le propriétaire de l'application ? » (L'équipe IT relit chaque changement ; le propriétaire de l'application doit aussi relire quand son application change.)
- « Que fait-on des groupes déjà créés à la main : on les importe, ou on les recrée ? » (C'est à moi de choisir, mais ils portent les accès actuels : aucune coupure n'est acceptable pendant la reprise.)
- « Où vit le code, et avec quelle CI ? » (Dans un projet GitLab, avec GitLab CI ; Terraform 1.9 et le fournisseur Okta.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Je ne liste jamais les personnes à la main : je me demande quel attribut venu du SIRH peut remplir chaque groupe tout seul.
    2. Je décris les équipes dans une seule table et je génère un groupe, sa règle et ses affectations par équipe, puis je fais produire un plan dans chaque merge request.
    3. Je me demande ce qui empêche une suppression accidentelle, y compris un renommage que Terraform prend pour « détruire puis recréer », et comment reprendre les groupes existants sans couper les accès.

### Corrigé attendu

#### Le code

``` { .hcl .ex-bad title="À éviter" }
# À éviter : un bloc copié par équipe, des personnes listées à la main
resource "okta_group" "team_core" {
  name = "team-core"
}

resource "okta_group_memberships" "team_core" {
  group_id = okta_group.team_core.id
  users    = ["00u1ada", "00u2grace"]
}
```

Ce qui se passe : la liste ne suit pas les départs ni les changements d'équipe, et chaque nouvelle équipe ajoute un bloc copié, donc une erreur de copie de plus.

``` { .hcl .ex-good title="Recommandé · teams.tf" }
--8<-- "workplace-engineer/09-terraform-groups/fr/teams.tf"
```

Pour rester court, je n'affiche pas ici les blocs qui retrouvent chaque application par son nom (`data "okta_app_saml"`) : ils sont dans le fichier `apps.tf` de l'exercice exécutable. La commande `terraform validate` vérifie que les noms utilisés existent bien dans le module Okta 4.20.0, sans avoir besoin d'un vrai compte Okta. Elle ne prouve pas que le résultat fait ce que je veux : ce point reste à vérifier dans la documentation.

#### La revue dans la CI

Chaque merge request lance un <span class="term" data-term="terraform-plan">plan</span>. Un collègue relit le résumé, et un contrôle automatique bloque toute suppression d'un groupe ou d'une règle.

``` { .yaml .ex-good title="Recommandé · .gitlab-ci.yml" }
--8<-- "workplace-engineer/09-terraform-groups/fr/.gitlab-ci.yml"
```

Deux détails techniques du fichier, pour qui veut le reproduire. Le contrôle tourne dans une étape à part, avec une image Python, parce que l'image `hashicorp/terraform` ne contient pas Python. Et cette image lance `terraform` dès son démarrage : la ligne `entrypoint: [""]` désactive ce comportement, pour que GitLab puisse exécuter les commandes du script une par une. Les numéros de version des images sont des exemples.

``` { .python .ex-good title="Recommandé · check_plan.py" }
--8<-- "workplace-engineer/09-terraform-groups/fr/check_plan.py"
```

Un piège moins visible : si je renomme une équipe dans le fichier (par exemple `team-core` en `team-platform`), Terraform ne comprend pas que c'est la même. Il prévoit de détruire l'ancien groupe puis d'en créer un nouveau. Entre les deux, toute l'équipe perd ses accès. Le contrôle bloque donc aussi ce cas. Pour renommer sans rien détruire, j'ajoute un bloc `moved`, qui dit à Terraform « c'est le même groupe, sous un nouveau nom ».

#### Reprendre l'existant et surveiller la dérive

- Les groupes créés à la main sont **importés** (blocs `import`, Terraform 1.5 et plus), pas recréés : une recréation change leur identifiant et casse les affectations.
- Un `terraform plan` chaque nuit signale la <span class="term" data-term="configuration-drift">dérive</span> : un groupe modifié dans la console apparaît comme un changement à appliquer.
- Les droits de la console sont réduits pour les objets gérés par Terraform ; le jeton de Terraform vit dans un gestionnaire de secrets.

#### Ce qu'un Workplace Engineer ajoute

- Un fichier `CODEOWNERS` qui ajoute le propriétaire de l'application comme relecteur obligatoire quand son application change.
- Un **essai dans une organisation de test** du fournisseur d'identité, avec des comptes fictifs, pour les changements de règles.
- Un indicateur : la part des groupes et des affectations gérés en code, et le nombre de dérives détectées par semaine.

#### Réponse orale possible

> « Je décris les équipes dans une seule table, et Terraform crée un groupe par équipe, une règle qui le remplit depuis l'attribut du SIRH, et les affectations d'applications au groupe. Jamais de liste de personnes. Chaque MR produit un plan, relu par un collègue, et un script bloque toute suppression de groupe, ce qui attrape aussi les renommages maladroits. Les groupes existants sont importés, pas recréés. Un plan chaque nuit détecte les changements faits à la main dans la console. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser l'attribut du SIRH, les relecteurs obligatoires, le sort des groupes existants et l'outil de CI | /5 |
| Raisonnement technique | une table des équipes, des groupes remplis par règle, des affectations par groupe, un plan à chaque MR, des blocs `import` et `moved` | /5 |
| Sécurité et gestion des risques | contrôle qui bloque toute suppression ou recréation, jeton dans un gestionnaire de secrets, droits de la console réduits, détection de la dérive chaque nuit | /5 |
| Communication et priorisation | reprise sans coupure présentée en étapes, propriétaire de l'application comme relecteur obligatoire, indicateurs de couverture et de dérive | /5 |
| **Total** | | **/20** |

<div class="exec-run" data-exercise="workplace-engineer/09-terraform-groups"></div>

**À relire** : [La configuration dans Git](../../knowledge/workplace.md#la-configuration-dans-git), [Groupes, rôles et revues d'accès](../../knowledge/workplace.md#groupes-roles-et-revues-dacces), [Gestionnaires de secrets](../../knowledge/securite.md#gestionnaires-de-secrets-pour-les-machines-et-pour-les-humains), [Modéliser les droits : RBAC](../../knowledge/securite.md#modeliser-les-droits-rbac-abac-rebac)

## Exercice 10. Durcir un tenant Google Workspace hérité

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** J'arrive dans une entreprise de 400 personnes dont les mails, les fichiers et les agendas sont chez Google Workspace. Le compte de l'entreprise a été configuré vite il y a six ans, avec beaucoup de réglages trop ouverts. Je propose un plan de trois mois pour le sécuriser, sans bloquer le travail des équipes.

**Les mots à connaître.**

- **Tenant** : l'espace de l'entreprise chez Google, avec tous ses comptes et ses réglages.
- **Super-administrateur** : un compte qui peut tout faire. Plus il y en a, plus il suffit d'en voler un seul.
- **Validation en deux étapes** : le nom de la MFA chez Google.
- **UO** (unité organisationnelle) : un dossier de comptes qui reçoivent les mêmes réglages.
- **SPF, DKIM et DMARC** : trois réglages du domaine qui empêchent un inconnu d'envoyer un mail en se faisant passer pour `@acme.example`. SPF liste les serveurs autorisés à envoyer, DKIM signe chaque mail, et DMARC dit quoi faire d'un mail qui échoue (rien, le mettre en indésirables, ou le rejeter) et envoie des rapports.
- **Vault** : l'outil de Google qui garde les mails le temps exigé par la loi.

!!! noob "As noob"
    C'est reprendre une maison où ont vécu beaucoup de colocataires. Je fais d'abord le tour pour compter les doubles de clés en circulation, puis je change les serrures les plus importantes, et je ne réorganise les pièces qu'à la fin. Je préviens les habitants avant chaque changement. **Je mesure d'abord, je ferme d'abord ce qui est le plus risqué et le moins gênant, et je ne coupe rien sans prévenir.**

**Ce que le recruteur regarde.** L'ordre des étapes et sa justification, et le fait que je ne casse pas l'envoi des mails légitimes (la paie, par exemple) en durcissant DMARC.

### Énoncé

J'arrive chez `acme.example`, 400 salariés, tout sur Google Workspace. Le tenant a été monté vite il y a six ans : 9 super-administrateurs, validation en deux étapes « recommandée » mais pas imposée, une UO par équipe (31 UO), partage externe ouvert à tous, aucune règle sur les applications tierces, SPF publié mais ni DKIM ni DMARC, pas de règle Vault. Le responsable me demande un plan sur trois mois, sans bloquer le travail des équipes. Quand je dis ce que je mesure, le recruteur me donne les chiffres.

**Ce qu'on me demande**, en 30 minutes, à l'oral avec un document :

1. Ce que je mesure avant de changer quoi que ce soit.
2. Le plan sur trois mois, semaine par semaine, avec la raison de l'ordre.
3. Comment je passe DMARC en rejet sans bloquer un expéditeur légitime.
4. Comment je mesure le résultat, et quand je ralentis.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quels outils envoient des mails au nom du domaine ? » (L'outil d'emailing du marketing, la plateforme de paie, le support client ; personne n'a la liste complète.)
- « Avec quels partenaires partage-t-on des documents ? » (Un cabinet comptable et deux agences.)
- « Le juridique a-t-il fixé des durées de conservation, et y a-t-il un contentieux en cours ? » (5 ans pour les mails, et aucun contentieux en cours.)
- « Quelle édition de Google Workspace ? » (Une édition qui inclut Vault.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Je ne change rien avant d'avoir mesuré : je liste les chiffres que je relève la première semaine pour avoir une base.
    2. J'ordonne les actions par risque réduit sur gêne causée : je me demande ce qui ferme beaucoup de risque en gênant peu de monde, et ce qui demande d'abord d'ouvrir une voie validée.
    3. DMARC passe en rejet par étapes : je me demande ce que les rapports en `p=none` m'apprennent sur les expéditeurs légitimes, comme la plateforme de paie, et quel critère écrit me fait passer à l'étape suivante.

### Corrigé attendu

#### 1. Mesurer avant de changer

Je ne commence pas par cliquer : j'écris le script d'audit de [Durcir un tenant](../../knowledge/workplace.md#durcir-un-tenant-la-liste-de-controle) et je relève la base.

``` { .text .ex-illus title="Illustration · base relevée la première semaine" }
super-administrateurs                               9
comptes actifs sans validation en deux étapes      143 / 400
applications tierces connectées                     212, dont 38 avec accès à Gmail
fichiers partagés « toute personne avec le lien »  6 400, dont 310 dans Finance et RH
règles de transfert automatique vers l'extérieur     17
expéditeurs vus dans les rapports DMARC              à mesurer (DMARC absent)
```

#### 2. Le plan sur trois mois

| Semaine | Action | Pourquoi dans cet ordre |
|---|---|---|
| 1 | super-administrateurs ramenés de 9 à 3, rôles délégués (assistance, appareils) pour les autres, clés de sécurité pour les 3 | c'est le risque le plus grand pour le plus petit nombre de personnes gênées |
| 1 | DKIM activé, DMARC publié en `p=none` avec rapports | ne casse rien, et lance la collecte des expéditeurs |
| 2 à 4 | validation en deux étapes imposée par vagues d'UO, avec une période d'inscription de deux semaines et un article | 143 personnes à accompagner, le support doit absorber |
| 2 | transfert automatique vers l'extérieur interdit ; les 17 règles existantes revues une par une avec leur propriétaire | technique classique d'exfiltration ; certaines règles peuvent être légitimes |
| 3 à 6 | applications tierces : les plus utilisées classées « approuvées », puis les autres bloquées avec une voie de demande | bloquer d'un coup casserait des outils dont les équipes dépendent |
| 4 à 8 | partage externe en avertissement par défaut, interdit pour Finance et RH, domaines de confiance pour les trois partenaires ; les 310 liens publics sensibles revus avec leurs propriétaires | ouvrir une voie validée avant de fermer |
| 6 à 10 | DMARC : chaque expéditeur légitime ajouté à SPF ou signé DKIM, puis `p=quarantine` à 25 %, 100 %, puis `p=reject` | les rapports disent qui casserait |
| 8 | règle Vault de 5 ans sur les mails, validée par écrit par le juridique ; comptes des anciens salariés suspendus avec licence d'archivage | une règle qui supprime est irréversible |
| 10 à 12 | UO réorganisées par besoin de réglages (Salariés, Finance et RH, Prestataires, Comptes de service, Anciens salariés), les équipes deviennent des groupes | le plus risqué pour les réglages hérités : à faire quand tout le reste est stable |

Chaque changement passe d'abord sur une UO pilote (l'équipe IT et des volontaires), comme un profil MDM ([Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux)), et est annoncé avant, avec un article.

#### 3. DMARC sans casser l'envoi

À éviter : publier `p=reject` la première semaine. Les bulletins de paie, envoyés par la plateforme de paie au nom de `paie@acme.example`, seraient rejetés le jour de la paie.

``` { .text .ex-bad title="À éviter" }
; À éviter : rejet immédiat sans avoir lu un seul rapport
_dmarc.acme.example.  TXT  "v=DMARC1; p=reject"
```

``` { .text .ex-good title="Recommandé · étapes successives de l'enregistrement" }
; Bien : semaines 1 à 6, observation et rapports agrégés
_dmarc.acme.example.  TXT  "v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.example"
; Bien : semaine 7, une part des mails en échec mise en indésirables
_dmarc.acme.example.  TXT  "v=DMARC1; p=quarantine; pct=25; rua=mailto:dmarc-reports@acme.example"
; Bien : semaine 10, quand 99 % des mails légitimes passent DMARC depuis deux semaines
_dmarc.acme.example.  TXT  "v=DMARC1; p=reject; rua=mailto:dmarc-reports@acme.example"
```

Le critère de passage à l'étape suivante est écrit avant : au moins 99 % des mails légitimes passent DMARC dans les rapports, sur deux semaines [À prendre avec précaution : seuil d'exemple].

#### 4. Mesurer après

Je refais l'audit chaque mois avec le même script, et je présente les mêmes lignes que la base. Garde-fou : le nombre de tickets liés aux changements, et les plaintes de partenaires ; s'ils explosent, je ralentis la vague suivante.

#### Ce qu'un Workplace Engineer ajoute

- Un document court pour le comité technique au début, avec le plan, ce qui gênera qui, et le retour arrière de chaque étape ([Présenter en comité technique](../../knowledge/workplace.md#presenter-en-comite-technique-ou-en-revue-darchitecture)).
- Une procédure N1 pour chaque changement (« un partenaire ne reçoit plus nos documents », « je ne peux pas me connecter sans validation en deux étapes ») avant le lancement, pas après.
- Les canaux de publication : l'équipe IT en Rapid Release, pour voir les nouveautés avant les salariés.

#### Réponse orale possible

> « Je commence par mesurer avec un script sur l'API Directory : super-administrateurs, comptes sans validation en deux étapes, applications tierces, liens publics. Puis j'ordonne par risque réduit sur gêne causée : les super-administrateurs et DKIM la première semaine, DMARC en observation pour découvrir les expéditeurs, la validation en deux étapes par vagues, le transfert automatique interdit. Ensuite les applications tierces et le partage externe, en ouvrant une voie validée avant de fermer. DMARC passe en rejet par étapes, sur un critère écrit. Vault avec la validation du juridique, et je garde la réorganisation des UO pour la fin, parce que c'est elle qui change le plus de réglages d'un coup. Tout passe par une UO pilote, et je remesure chaque mois. »

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser les expéditeurs du domaine, les partenaires, les durées de conservation et l'édition, et je mesure avant de changer | /5 |
| Raisonnement technique | plan semaine par semaine justifié, DMARC par étapes avec critère chiffré, UO réorganisées en dernier, partage externe et applications tierces avec voie validée | /5 |
| Sécurité et gestion des risques | super-administrateurs réduits et protégés d'abord, transfert externe interdit, règle Vault validée par le juridique, UO pilote pour chaque changement | /5 |
| Communication et priorisation | annonce avant chaque changement, procédure N1 prête avant le lancement, document court pour le comité technique, remesure chaque mois avec garde-fou | /5 |
| **Total** | | **/20** |

**À relire** : [Google Workspace en profondeur](../../knowledge/workplace.md#google-workspace-en-profondeur), [Gmail : authentifier le domaine](../../knowledge/workplace.md#gmail-authentifier-le-domaine-et-bloquer-lhameconnage), [Vault](../../knowledge/workplace.md#vault-conservation-et-conservation-legale), [Applications tierces, accès contextuel et centre d'alertes](../../knowledge/workplace.md#applications-tierces-acces-contextuel-et-centre-dalertes)

## Exercice 11. Diagnostiquer un problème de DNS, de Wi-Fi ou de VPN

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** Lundi matin, au bureau de Lyon, plusieurs salariés écrivent au support : « internet ne marche plus ». En réalité, certains sites s'ouvrent et d'autres non. Je dois trouver à quel étage du réseau se trouve la panne, avec quelques commandes simples, au lieu de redémarrer la borne Wi-Fi au hasard. Le recruteur me donne ensuite deux autres versions de la panne.

**Les mots à connaître.**

- **Adresse IP** : le numéro de l'ordinateur sur le réseau, comme `10.20.4.57`. Sans adresse IP valide, l'ordinateur ne peut parler à personne.
- **DHCP** : le service du réseau qui donne automatiquement à chaque appareil qui se connecte une adresse IP, l'adresse de la passerelle et celle du serveur DNS. Un Mac qui n'a rien reçu se donne tout seul une adresse en `169.254.x.x`, qui ne mène nulle part.
- **Passerelle** : la porte de sortie du réseau local vers les autres réseaux et vers internet, en général le routeur ou le pare-feu du bureau, ou la box à la maison.
- **DNS** : l'annuaire qui traduit un nom (`wiki.corp.acme.example`) en adresse IP. Le **résolveur** est le serveur DNS que mon ordinateur interroge.
- **Couche 3** : dans le découpage en couches des réseaux, l'étage des adresses IP et des routes. Les « réflexes L3 », ce sont les vérifications de cet étage : ai-je une adresse, une passerelle, une route vers la destination ?
- **VPN en tunnel partagé** (*split tunnel*) : le VPN relie mon ordinateur au réseau de l'entreprise ; en tunnel partagé, seul le trafic vers les réseaux de l'entreprise passe dans le tunnel, le reste sort directement par la box.
- **ping et traceroute** : `ping` demande « es-tu là ? » à une adresse ; `traceroute` affiche chaque routeur traversé jusqu'à elle.

!!! noob "As noob"
    C'est un colis qui n'arrive pas. Avant d'accuser le transporteur, je vérifie dans l'ordre : ai-je bien une adresse (sinon personne ne peut me livrer), ma rue est-elle desservie (la passerelle), l'annuaire donne-t-il la bonne adresse au livreur (le DNS), et le livreur prend-il la bonne route (les routes, le VPN). **Je vérifie étage par étage, du bas vers le haut, et je m'arrête au premier étage qui échoue.**

**Ce que le recruteur regarde.** Que je réduise le problème avant d'agir (qui, où, depuis quand, quels sites), que je teste par adresse IP puis par nom pour séparer le réseau du DNS, et que je lise les sorties des commandes au lieu de deviner.

### Énoncé

Lundi 9 h 20, au bureau de Lyon de `acme.example` (80 personnes sur place). Pendant le week-end, un prestataire a remplacé les bornes Wi-Fi et créé un nouveau réseau `acme-staff`. Depuis ce matin, grace écrit : « internet ne marche plus ». Le support confirme : le webmail et les sites publics s'ouvrent, mais le wiki interne `wiki.corp.acme.example` et l'outil de notes de frais interne affichent « Impossible de trouver le serveur ». Les salariés en télétravail, connectés au VPN, n'ont aucun problème. Je peux lancer des commandes sur le Mac de grace ; quand je lance une commande, le recruteur me montre la sortie.

Ensuite, le recruteur ajoute deux variantes, à traiter chacune comme un nouvel incident :

- **Variante A** : ada, en télétravail, est connectée au VPN. Le nom du wiki se résout bien, mais la page ne charge jamais. Ses collègues en télétravail n'ont aucun souci.
- **Variante B** : au bureau, à partir de 10 h, chaque personne qui arrive voit le Wi-Fi « connecté », mais rien ne marche, ni le webmail ni le wiki. Les personnes arrivées plus tôt travaillent normalement.

**Ce qu'on me demande**, en 30 minutes, à l'oral avec un terminal :

1. Ma démarche, étage par étage, avec les commandes que je lance et ce que j'attends de chacune.
2. La cause et la correction du cas de départ et de chaque variante.
3. Ce que je mets en place pour que le support trouve seul la prochaine fois.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Qui est touché : tout le bureau, un étage, un seul réseau Wi-Fi, ou aussi les personnes en télétravail ? » (Tout le bureau, sur `acme-staff` ; le télétravail sous VPN marche.)
- « Qu'est-ce qui a changé récemment ? » (Les bornes Wi-Fi et le nouveau réseau `acme-staff`, ce week-end, par le prestataire. Rien d'autre d'annoncé.)
- « Quels sites échouent exactement : tous, ou seulement les noms internes ? » (Seulement les noms en `corp.acme.example`.)
- « Qui fait tourner le DNS interne et le DHCP du bureau ? » (Le DNS interne tourne sur deux serveurs, `192.168.1.10` et `192.168.1.11`, dans le réseau des serveurs `192.168.1.0/24`, qui date de la création de l'entreprise. Le DHCP du Wi-Fi est dans le pare-feu du bureau, configuré par le prestataire.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Les sites publics s'ouvrent : le Mac a donc une adresse et une sortie vers internet. Je me demande ce qui distingue un nom interne d'un nom public, et qui sait répondre pour chacun.
    2. Je regarde quel serveur DNS le Mac interroge (la ligne `SERVER` de `dig`, ou `scutil --dns`), puis qui le lui a donné : c'est le DHCP du nouveau réseau.
    3. Pour la variante A, je compare l'adresse du wiki avec l'adresse du réseau de la box d'ada. Pour la variante B, je regarde l'adresse IP du Mac : une adresse en `169.254` veut dire que le DHCP n'a rien donné, et je me demande ce qu'il lui reste à distribuer.

### Corrigé attendu

#### La démarche : du bas vers le haut

1. **Périmètre** : tout le bureau, un seul réseau Wi-Fi, seulement les noms internes, depuis le changement de bornes. Les sites publics s'ouvrent, donc l'adresse, la passerelle et la sortie internet marchent. Je soupçonne le DNS, mais je le vérifie au lieu de le supposer.
2. **Chaque étage a sa commande**, et je m'arrête au premier qui échoue :

```mermaid
flowchart TD
    A["Le Mac a-t-il une adresse IP valide ?"] -->|"non, 169.254.x.x"| A1["DHCP : réseau, bail, adresses restantes"]
    A -->|"oui"| B["La passerelle répond-elle au ping ?"]
    B -->|"non"| B1["Wi-Fi, borne, réseau local"]
    B -->|"oui"| C["Une adresse publique répond-elle, par son IP ?"]
    C -->|"non"| C1["Sortie internet, pare-feu"]
    C -->|"oui"| D["Le nom se résout-il, et par quel serveur DNS ?"]
    D -->|"non"| D1["DNS : résolveur distribué, zone interne"]
    D -->|"oui"| E["La route vers l'adresse obtenue est-elle la bonne ?"]
    E -->|"non"| E1["Routes, VPN, réseaux qui se chevauchent"]
    E -->|"oui"| F["Au-dessus : pare-feu, proxy, application"]
```

``` { .bash .ex-ref title="Référence · les commandes de chaque étage (macOS)" }
# Exemple : adresse IP du Mac sur le Wi-Fi, puis tout ce que le DHCP lui a donné
ipconfig getifaddr en0
ipconfig getpacket en0
# Exemple : la passerelle répond-elle ? une adresse publique répond-elle, sans passer par le DNS ?
ping -c 3 10.20.4.1
ping -c 3 1.1.1.1
# Exemple : le nom se résout-il, et quel serveur a répondu ?
dig wiki.corp.acme.example
# Exemple : la même question, posée directement au DNS interne
dig @192.168.1.10 wiki.corp.acme.example +short
# Exemple : par où part le trafic vers une adresse, et quels routeurs il traverse
route -n get 192.168.1.25
traceroute -n 192.168.1.25
```

`nslookup wiki.corp.acme.example` donne la même information que `dig`, en moins détaillé ; sous Windows, `ipconfig /all` remplace `ipconfig getpacket`.

#### Le cas de l'énoncé : le nouveau Wi-Fi distribue un DNS public

Les deux premiers étages passent : le Mac de grace a l'adresse `10.20.4.57`, la passerelle et `1.1.1.1` répondent. Le troisième échoue :

``` { .text .ex-illus title="Illustration · dig sur le Mac de grace (forme réelle, valeurs inventées)" }
; <<>> DiG 9.10.6 <<>> wiki.corp.acme.example
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 41213
;; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1

;; QUESTION SECTION:
;wiki.corp.acme.example.        IN      A

;; Query time: 18 msec
;; SERVER: 8.8.8.8#53(8.8.8.8)
;; WHEN: Mon Dec 07 09:24:11 CET 2026
```

Deux lignes suffisent : `status: NXDOMAIN` (« ce nom n'existe pas ») et `SERVER: 8.8.8.8`. Le Mac a posé la question au résolveur public de Google, qui ne connaît pas la zone `corp.acme.example` : elle n'existe que sur les deux serveurs DNS internes. La même question posée directement au DNS interne répond `192.168.1.25`. Le paquet DHCP confirme d'où vient le mauvais résolveur :

``` { .text .ex-illus title="Illustration · ipconfig getpacket en0, extrait (forme réelle, valeurs inventées)" }
yiaddr = 10.20.4.57
dhcp_message_type (uint8): ACK 0x5
server_identifier (ip): 10.20.4.1
lease_time (uint32): 0x93a80
subnet_mask (ip): 255.255.255.0
router (ip_mult): {10.20.4.1}
domain_name_server (ip_mult): {8.8.8.8, 8.8.4.4}
```

Le prestataire a laissé les résolveurs par défaut de son modèle dans le DHCP du nouveau réseau. Les salariés sous VPN n'ont rien vu, parce que le client VPN leur donne les résolveurs internes.

``` { .bash .ex-bad title="À éviter" }
# À éviter : contourner sur chaque poste en écrivant l'adresse à la main
sudo sh -c 'echo "192.168.1.25 wiki.corp.acme.example" >> /etc/hosts'
```

Ce qui se passe : la ligne répare un seul nom sur les dizaines d'applications internes, sur un seul Mac, et elle reste là pour toujours. Le jour où le wiki change d'adresse, ces Macs tombent en panne sans que personne ne comprenne pourquoi.

``` { .text .ex-good title="Recommandé · options DHCP du réseau acme-staff (forme générique, la syntaxe dépend du pare-feu)" }
# Bien : le DHCP distribue les résolveurs internes, qui savent aussi résoudre les noms publics
subnet              10.20.4.0/24
router              10.20.4.1
domain-name-servers 192.168.1.10, 192.168.1.11
domain-search       corp.acme.example
```

Après la correction, je demande un nouveau bail sur le Mac de grace (déconnecter puis reconnecter le Wi-Fi), je vide le cache DNS (`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`), et je refais `dig` : `status: NOERROR`, `SERVER: 192.168.1.10`. Puis je préviens le bureau que le Wi-Fi est réparé, et qu'il suffit de le couper et de le rallumer.

**Risques.** Avec les résolveurs internes, tout le bureau dépend de deux serveurs : s'ils tombent tous les deux, plus aucun nom ne se résout, même public. Je garde donc deux serveurs sur deux machines différentes, et une sonde qui les surveille.

#### Variante A : le nom se résout, mais la page ne charge jamais

`dig` répond bien `192.168.1.25` par le résolveur du VPN. Mais `ping 192.168.1.25` ne répond pas, et la route montre le problème :

``` { .text .ex-illus title="Illustration · route -n get 192.168.1.25 sur le Mac d'ada (forme réelle, valeurs inventées)" }
   route to: 192.168.1.25
destination: 192.168.1.0
       mask: 255.255.255.0
  interface: en0
```

Le trafic part par `en0`, le Wi-Fi de la maison, au lieu de l'interface du VPN (`utun3`, par exemple). La box d'ada utilise le réseau `192.168.1.0/24`, le même que le réseau des serveurs de l'entreprise. Pour le Mac, `192.168.1.25` est « juste à côté », sur le réseau de la maison : il ne l'envoie jamais dans le tunnel. `traceroute -n 192.168.1.25` n'affiche que des étoiles, dès le premier saut.

La correction immédiate : ada change la plage d'adresses de sa box (par exemple `192.168.50.0/24`), avec l'aide du support. La correction durable : ne plus dépendre d'une plage aussi courante. Soit je renumérote le réseau des serveurs dans une plage peu utilisée par les box, soit, mieux, je publie les applications internes par <span class="term" data-term="ztna">ZTNA</span>, qui donne accès à chaque application par son nom sans ajouter de route sur le poste. Je compte aussi les tickets « VPN connecté mais rien ne marche » : s'ils sont nombreux, le chevauchement de réseaux en explique une bonne partie.

#### Variante B : après 10 h, les nouveaux arrivants n'ont plus d'adresse

`ipconfig getifaddr en0` répond `169.254.33.7` : le Mac n'a reçu aucune réponse du <span class="term" data-term="dhcp">DHCP</span> et s'est donné une adresse tout seul. Dans le pare-feu, le DHCP du réseau `acme-staff` affiche 253 baux attribués sur 253 : il n'a plus rien à distribuer. Le prestataire a gardé une plage d'environ 250 adresses (un `/24`) et une durée de bail de 7 jours. Or 80 personnes, avec un portable et un téléphone chacune, plus les téléphones dont l'adresse Wi-Fi privée change régulièrement (chaque nouvelle adresse prend un nouveau bail, à vérifier selon la version d'iOS et de macOS), remplissent la plage en une matinée. Les premiers arrivés ont leur bail ; les suivants n'ont rien.

La correction : une plage plus grande (un `/22`, environ 1 000 adresses), un bail de 8 heures, les téléphones personnels envoyés sur le Wi-Fi invité, et une alerte quand 80 % de la plage est attribuée [seuils d'exemple].

| Symptôme | Où regarder en premier | Cause probable |
|---|---|---|
| noms internes en échec, sites publics corrects, au bureau seulement | ligne `SERVER` de `dig`, options du DHCP | DHCP qui distribue un résolveur public |
| nom résolu, mais rien ne répond, en télétravail sous VPN | `route -n get`, réseau de la box | réseau de la maison qui chevauche celui de l'entreprise |
| Wi-Fi « connecté », adresse en `169.254`, pour les derniers arrivés | baux du DHCP | plage d'adresses épuisée |
| tout échoue, même `ping` vers la passerelle | Wi-Fi, borne, certificat <span class="term" data-term="ieee-8021x">802.1X</span> | association au Wi-Fi refusée ou borne en panne |

#### Ce qu'un Workplace Engineer ajoute

- Un **article pour le support de niveau 1** : les quatre commandes dans l'ordre, ce qu'une sortie normale affiche, et le tableau des symptômes. Le support trouve seul la plupart des cas.
- Une **sonde au bureau** qui résout un nom interne et un nom public chaque minute, depuis le réseau `acme-staff`, avec une alerte : la panne de ce lundi aurait été vue dimanche soir.
- Une **liste de vérifications après chaque changement réseau**, imposée au prestataire : résolution d'un nom interne, options DHCP, place restante dans la plage, connexion 802.1X d'un poste géré.

#### Réponse orale possible

> « Je réduis d'abord : tout le bureau, un seul Wi-Fi, seulement les noms internes, depuis le changement de bornes. Puis je monte étage par étage : adresse IP, passerelle, une adresse publique par son IP, puis le DNS. dig répond NXDOMAIN, et surtout la ligne SERVER dit 8.8.8.8 : le nouveau DHCP distribue un résolveur public qui ne connaît pas notre zone interne. Je corrige les options du DHCP, pas les postes un par un, et je vérifie avec dig. Si le nom se résout sous VPN mais que rien ne répond, je regarde la route : souvent la box de la maison utilise le même réseau que nos serveurs. Si les derniers arrivés ont une adresse en 169.254, la plage du DHCP est pleine. Ensuite, un article pour le niveau 1 et une sonde qui résout un nom interne chaque minute. »

:material-book-open-variant: Doc de référence : [RFC 1035, Domain Names: Implementation and Specification](https://datatracker.ietf.org/doc/html/rfc1035) (1987) ; [RFC 2131, Dynamic Host Configuration Protocol](https://datatracker.ietf.org/doc/html/rfc2131) (1997) ; [BIND 9, pages de manuel dont dig](https://bind9.readthedocs.io/en/latest/manpages.html) (consultée en décembre 2026)
{ .doc-ref }

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser qui est touché, où, depuis quand et quels sites, et je relie le symptôme au changement de bornes du week-end | /5 |
| Raisonnement technique | je monte étage par étage (adresse, passerelle, IP publique, DNS, route), je lis `status` et `SERVER` dans `dig`, et j'explique les trois causes sans deviner | /5 |
| Sécurité et gestion des risques | je refuse le contournement par `/etc/hosts`, je garde deux résolveurs internes, et je propose ZTNA plutôt que d'élargir les routes du VPN | /5 |
| Communication et priorisation | je corrige d'abord le DHCP qui touche 80 personnes, je préviens le bureau du geste à faire, puis j'outille le niveau 1 et la surveillance | /5 |
| **Total** | | **/20** |

**À relire** : [Réseau du bureau](../../knowledge/workplace.md#reseau-du-bureau), [Trouver la cause : déboguer méthodiquement](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement), [Niveaux de support et escalade](../../knowledge/workplace.md#niveaux-de-support-et-escalade), [Documenter pour le helpdesk et pour les salariés](../../knowledge/workplace.md#documenter-pour-le-helpdesk-et-pour-les-salaries)

## Exercice 12. Comprendre pourquoi nos mails arrivent en indésirables chez Gmail

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** Depuis lundi, des clients de l'entreprise qui utilisent Gmail trouvent nos factures dans leurs indésirables, et certains ne les voient pas du tout. La comptabilité s'inquiète : des factures non lues, ce sont des paiements en retard. Je dois comprendre pourquoi Gmail se méfie de nos mails, en lisant les en-têtes d'un message et les enregistrements DNS du domaine, puis réparer sans ouvrir la porte aux usurpateurs.

**Les mots à connaître.**

- **En-têtes d'un mail** : les lignes techniques cachées au-dessus du message, qui disent par quels serveurs il est passé et quels contrôles il a réussis. Dans Gmail : menu du message, « Afficher l'original ».
- **MX** : l'enregistrement DNS qui dit où livrer les mails **destinés** à `acme.example`. Il ne dit rien de qui a le droit d'envoyer.
- **SPF** : la liste, publiée dans le DNS, des serveurs autorisés à envoyer pour un domaine. Elle est vérifiée sur l'adresse d'enveloppe (`Return-Path`), pas sur l'adresse affichée.
- **DKIM** : une signature ajoutée à chaque mail par le serveur d'envoi ; le champ `d=` dit quel domaine signe.
- **DMARC** : la règle publiée par le propriétaire du domaine affiché dans `From:`. Le mail passe DMARC seulement si SPF ou DKIM réussit **pour ce même domaine** ; sinon, le domaine dit quoi faire (rien, indésirables, rejet).
- **Alignement** : le fait que le domaine contrôlé par SPF ou par DKIM soit le même que celui de `From:`. Un SPF réussi pour le domaine d'un prestataire ne compte pas pour `acme.example`.

!!! noob "As noob"
    C'est une lettre recommandée envoyée au nom de l'entreprise par une agence. Le destinataire regarde l'en-tête de la lettre (« acme.example »), puis le tampon (« certifié par l'agence »). Les deux sont vrais, mais ils ne parlent pas de la même société : l'entreprise a demandé, par une règle publique, qu'on se méfie d'une lettre à son nom sans son propre tampon. **Il ne suffit pas qu'un contrôle réussisse : il doit réussir pour le domaine affiché.**

**Ce que le recruteur regarde.** Que je lise les en-têtes au lieu de deviner, que je comprenne l'alignement (le piège de cet exercice), que je ne confonde pas MX et SPF, et que je ne « répare » pas en affaiblissant la protection du domaine.

### Énoncé

`acme.example` envoie ses factures par un outil de facturation en ligne, `billing-saas.example`, avec l'adresse `factures@acme.example`. Jeudi dernier, l'équipe IT a fait passer DMARC de `p=none` à `p=quarantine`, comme prévu dans le plan de durcissement du domaine. Depuis lundi, plusieurs clients sur Gmail trouvent les factures dans leurs indésirables. Un client me transfère l'original d'une facture. Je peux lancer `dig` et lire la console de l'outil de facturation ; quand je regarde quelque chose, le recruteur me dit ce que j'y vois.

Ensuite, deux variantes, à traiter chacune comme un nouvel incident :

- **Variante A** : un client répond à une facture et reçoit un message d'erreur : l'adresse `factures@acme.example` n'existe pas.
- **Variante B** : un mois plus tard, ce sont les réponses de l'outil de support client qui partent en indésirables, juste après que le marketing a ajouté un nouvel outil d'emailing au SPF.

**Ce qu'on me demande**, en 30 minutes :

1. Les lignes d'en-tête que je lis, et ce qu'elles disent.
2. Les enregistrements DNS que je vérifie, avec les commandes.
3. La cause et la correction du cas de départ et de chaque variante, et ce que je fais pour les factures déjà parties.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Qu'est-ce qui a changé juste avant ? » (DMARC est passé en `p=quarantine` jeudi. Rien d'autre côté IT.)
- « Tous les destinataires sont-ils touchés, ou surtout Gmail ? » (Surtout Gmail ; quelques clients sur d'autres messageries ne signalent rien, sans certitude.)
- « Quels outils envoient au nom du domaine, et l'outil de facturation signe-t-il avec notre domaine ? » (Google Workspace, l'outil de facturation, l'outil de support client et l'outil d'emailing du marketing. Pour la signature, personne ne sait.)
- « Lit-on les rapports DMARC ? » (Ils arrivent dans une boîte `dmarc-reports@acme.example` que personne n'ouvre.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Dans l'original du mail, je cherche la ligne `Authentication-Results` ajoutée par Gmail : elle donne le résultat de SPF, DKIM et DMARC, et pour quel domaine chacun a été vérifié.
    2. SPF et DKIM peuvent réussir tous les deux pendant que DMARC échoue. Je compare le domaine de `smtp.mailfrom` et celui de `header.d` avec celui de `header.from`.
    3. La correction se fait dans l'outil de facturation : lui faire signer avec le domaine `acme.example`. Pour la variante A, je regarde à quoi sert MX ; pour la variante B, je compte les recherches DNS du SPF.

### Corrigé attendu

#### Lire les en-têtes

Dans « Afficher l'original », Gmail résume les trois contrôles en haut de la page, puis montre les en-têtes complets. Les lignes utiles :

``` { .text .ex-illus title="Illustration · en-têtes de la facture reçue par le client (forme réelle des en-têtes Gmail, valeurs inventées)" }
Return-Path: <bounces+8812@mail.billing-saas.example>
From: Acme Facturation <factures@acme.example>
DKIM-Signature: v=1; a=rsa-sha256; d=billing-saas.example; s=s1; ...
Authentication-Results: mx.google.com;
       dkim=pass header.i=@billing-saas.example header.s=s1;
       spf=pass (google.com: domain of bounces+8812@mail.billing-saas.example designates 198.51.100.24 as permitted sender) smtp.mailfrom=bounces+8812@mail.billing-saas.example;
       dmarc=fail (p=QUARANTINE sp=QUARANTINE dis=QUARANTINE) header.from=acme.example
```

Je lis trois domaines :

| Contrôle | Résultat | Domaine vérifié | Aligné avec `From: acme.example` ? |
|---|---|---|---|
| SPF | pass | `mail.billing-saas.example` (adresse d'enveloppe) | non |
| DKIM | pass | `billing-saas.example` (champ `d=`) | non |
| DMARC | fail | `acme.example` | il faut au moins un des deux contrôles aligné |

L'outil de facturation envoie correctement, mais en son propre nom technique. Tant que DMARC était en `p=none`, l'échec ne changeait rien. Depuis jeudi, `acme.example` demande lui-même de mettre en indésirables les mails qui échouent : Gmail obéit, `dis=QUARANTINE` le confirme.

#### Vérifier le DNS du domaine

``` { .bash .ex-ref title="Référence · lire les enregistrements du domaine avec dig" }
# Exemple : la règle DMARC du domaine
dig +short TXT _dmarc.acme.example
# Exemple : la liste SPF des serveurs autorisés
dig +short TXT acme.example
# Exemple : la clé DKIM d'un sélecteur, ici celui que l'outil de facturation devrait utiliser
dig +short TXT bill1._domainkey.acme.example
# Exemple : où arrivent les mails destinés au domaine
dig +short MX acme.example
```

``` { .text .ex-illus title="Illustration · réponses obtenues (valeurs inventées)" }
"v=DMARC1; p=quarantine; rua=mailto:dmarc-reports@acme.example"
"v=spf1 include:_spf.google.com include:mail.billing-saas.example ~all"
(aucune réponse pour bill1._domainkey.acme.example)
1 smtp.google.com.
```

Rien n'est faux dans ces enregistrements : ce qui manque, c'est la signature DKIM de l'outil de facturation au nom d'`acme.example`. Inscrire l'outil dans SPF ne suffit pas, puisque SPF est vérifié sur l'adresse d'enveloppe, qui reste chez l'outil. Les outils d'envoi proposent presque tous un réglage de « domaine authentifié » (le nom varie selon l'outil, à vérifier) : ils donnent deux ou trois enregistrements à publier, et signent ensuite avec `d=acme.example`.

#### Réparer sans affaiblir le domaine

``` { .text .ex-bad title="À éviter · zone DNS de acme.example" }
; À éviter : ouvrir SPF à n'importe quel serveur de la planète
acme.example.  TXT  "v=spf1 +all"
```

Ce qui se passe : DMARC échoue toujours, puisque le problème est l'alignement et pas la liste ; en prime, n'importe qui peut maintenant envoyer un mail qui passe SPF pour `acme.example`. Supprimer l'enregistrement DMARC serait aussi une mauvaise idée : je perds les rapports et la protection contre l'usurpation, pour tous les mails du domaine.

``` { .text .ex-good title="Recommandé · zone DNS de acme.example (noms fournis par l'outil, à vérifier dans sa console)" }
; Bien : l'outil de facturation signe avec d=acme.example, grâce à sa clé publiée chez nous
bill1._domainkey.acme.example.  CNAME  bill1.dkim.billing-saas.example.
bill2._domainkey.acme.example.  CNAME  bill2.dkim.billing-saas.example.
; Bien : l'adresse d'enveloppe passe sous notre domaine, donc SPF s'aligne aussi
bounces.acme.example.           CNAME  bounces.billing-saas.example.
```

Après publication, l'outil vérifie les enregistrements, j'envoie une facture de test à une boîte Gmail, et je relis `Authentication-Results` : `dkim=pass header.i=@acme.example`, `dmarc=pass`. Je garde `p=quarantine`.

Et si la correction prend plusieurs jours (l'outil de facturation doit ouvrir un ticket chez son éditeur, par exemple) ? Je peux repasser DMARC en `p=none` **pour une durée écrite**, avec la comptabilité et la sécurité d'accord, plutôt que de laisser des factures en indésirables. C'est un <span class="term" data-term="accepted-risk">risque accepté</span>, daté, avec une date de retour à `p=quarantine` notée dans le ticket.

Pour les factures déjà parties : la comptabilité sort la liste des factures envoyées depuis jeudi à des adresses Gmail, et les renvoie une fois la signature corrigée, avec un mot pour les clients qui ont un paiement en retard.

#### Variante A : un client ne peut pas répondre

Le message d'erreur reçu par le client dit `550 5.1.1 The email account that you tried to reach does not exist`. L'enregistrement <span class="term" data-term="mx-record">MX</span> pointe bien vers Google (`smtp.google.com`) : le mail arrive chez Google Workspace, qui ne trouve aucune boîte ni aucun groupe `factures@acme.example`. L'outil de facturation envoie avec cette adresse, mais personne ne l'a jamais créée côté Google. La correction : un groupe Google `factures@acme.example`, en boîte collaborative, avec la comptabilité dedans, et la réception des mails venant de l'extérieur autorisée. Le point à retenir : **MX dit où arrivent les mails, SPF, DKIM et DMARC disent qui peut envoyer**.

#### Variante B : le SPF casse après l'ajout d'un outil

Les en-têtes d'une réponse de l'outil de support disent `spf=permerror`. La norme SPF limite à 10 le nombre de recherches DNS faites pour évaluer la liste (RFC 7208) ; chaque `include:` en compte au moins une, et les `include:` des fournisseurs en contiennent d'autres. Avec le nouvel outil du marketing, la liste dépasse la limite : SPF échoue pour **tous** les mails du domaine. Les mails envoyés par Google ou par l'outil de facturation passent quand même DMARC grâce à leur DKIM aligné ; l'outil de support, qui ne compte que sur SPF, tombe en indésirables. La correction : retirer les `include:` d'outils qui n'envoient plus, configurer le DKIM aligné de l'outil de support, et vérifier le compte de recherches avant chaque ajout.

| Symptôme | Ligne à lire | Cause probable |
|---|---|---|
| `spf=pass`, `dkim=pass`, `dmarc=fail` | domaines de `smtp.mailfrom`, `header.d`, `header.from` | outil tiers qui signe avec son propre domaine |
| `spf=permerror` | `Authentication-Results`, compte des `include:` | plus de 10 recherches DNS dans SPF |
| `dkim=fail (body hash did not verify)` | `DKIM-Signature` | message modifié après signature (pied de page ajouté par une passerelle) |
| erreur `550 5.1.1` sur une réponse | MX, puis la console d'administration | adresse jamais créée côté réception |

#### Ce qu'un Workplace Engineer ajoute

- **Les rapports DMARC lus** chaque semaine, par un outil qui les agrège : ils auraient montré l'outil de facturation non aligné **avant** le passage en `p=quarantine`. C'est le critère qui manquait au plan.
- **Un inventaire des expéditeurs** (outil, adresse utilisée, SPF ou DKIM aligné, propriétaire), mis à jour à chaque nouvel outil ; le marketing ne publie plus d'`include:` sans relecture.
- **Google Postmaster Tools** pour suivre la réputation du domaine et le taux de plaintes pour spam, que Google demande de garder sous 0,3 % (consignes aux expéditeurs, à vérifier).

#### Réponse orale possible

> « Je demande l'original d'une facture et je lis Authentication-Results. SPF et DKIM réussissent, mais pour le domaine de l'outil de facturation, pas pour acme.example : DMARC échoue faute d'alignement. Tant qu'on était en p=none, ça ne se voyait pas ; depuis jeudi, on demande nous-mêmes à Gmail de mettre ces mails en indésirables. Je fais signer l'outil avec notre domaine, en publiant ses enregistrements DKIM, et j'aligne l'adresse d'enveloppe. Je n'ouvre pas SPF et je ne supprime pas DMARC. Si la correction traîne, je repasse en p=none pour une durée écrite. Je fais renvoyer les factures parties depuis jeudi, et je mets en place la lecture des rapports DMARC avant tout durcissement. »

:material-book-open-variant: Doc de référence : [RFC 7489, DMARC](https://datatracker.ietf.org/doc/html/rfc7489) (2015) ; [RFC 7208, SPF](https://datatracker.ietf.org/doc/html/rfc7208) (2014) ; [RFC 6376, DKIM](https://datatracker.ietf.org/doc/html/rfc6376) (2011) ; [Gmail, « Trace an email with its full header »](https://support.google.com/mail/answer/29436?hl=en) (consultée en décembre 2026) ; [Google, « Email sender guidelines »](https://support.google.com/a/answer/81126?hl=en) (consultée en décembre 2026)
{ .doc-ref }

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je relie l'apparition du problème au passage en `p=quarantine`, et je distingue réception (MX) et envoi (SPF, DKIM, DMARC) | /5 |
| Raisonnement technique | je lis `Authentication-Results`, j'explique l'alignement avec les trois domaines, et je trouve la limite des 10 recherches SPF dans la variante B | /5 |
| Sécurité et gestion des risques | je refuse `+all` et la suppression de DMARC, et un éventuel retour en `p=none` est daté, validé et suivi | /5 |
| Communication et priorisation | je traite d'abord les factures (signature, renvoi, mot aux clients), puis l'inventaire des expéditeurs et la lecture des rapports | /5 |
| **Total** | | **/20** |

**À relire** : [Gmail : authentifier le domaine et bloquer l'hameçonnage](../../knowledge/workplace.md#gmail-authentifier-le-domaine-et-bloquer-lhameconnage), [Durcir un tenant : la liste de contrôle](../../knowledge/workplace.md#durcir-un-tenant-la-liste-de-controle), [Console d'administration, unités organisationnelles et groupes](../../knowledge/workplace.md#console-dadministration-unites-organisationnelles-et-groupes), [Exercice 10](#exercice-10-durcir-un-tenant-google-workspace-herite)

## Exercice 13. Un Mac ne s'inscrit plus dans le MDM

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** ada arrive lundi. Le support lui a préparé l'ancien MacBook de grace, partie le mois dernier : il l'a effacé, comme d'habitude. Mais au premier démarrage, le Mac ne propose pas l'écran de gestion de l'entreprise : il s'installe comme un Mac personnel, sans chiffrement imposé ni applications. Je dois trouver pourquoi, puis le recruteur me donne trois autres versions de la panne, dont une qui touche tout le parc.

**Les mots à connaître.**

- **MDM** : l'outil qui gère les Mac de l'entreprise à distance (réglages, applications, chiffrement, verrouillage).
- **Apple Business Manager** (ABM) : le registre d'Apple qui dit « ce numéro de série appartient à acme.example, et il doit aller chez tel serveur MDM ».
- **Assistant réglages** : les écrans du premier démarrage. Un Mac rattaché à l'entreprise y affiche un écran « Gestion à distance » et s'inscrit au MDM sans qu'on puisse refuser.
- **APNs** (*Apple Push Notification service*) : le service d'Apple qui réveille un Mac pour lui dire « ton MDM a une commande pour toi ». Le MDM y accède avec un **certificat push**, valable un an.
- **Libérer un appareil** : dans ABM, retirer définitivement un numéro de série du compte de l'entreprise. C'est fait pour une revente, et ça ne s'annule pas.
- **Inspection HTTPS** : un pare-feu ou un proxy qui déchiffre le trafic chiffré pour l'analyser, en se faisant passer pour le site visité.

!!! noob "As noob"
    Le Mac neuf est un nouvel employé qui arrive à l'accueil d'un grand immeuble. Il demande au registre central (ABM) : « pour quelle entreprise je travaille, et à quel étage je dois aller ? ». Si le registre l'envoie à l'ancien étage, s'il ne le connaît plus, si l'interphone de l'étage est en panne (APNs), ou si le vigile de l'entrée fouille son courrier scellé (l'inspection HTTPS), il ne trouve jamais son bureau. **Je vérifie dans l'ordre : le registre, l'adresse donnée, l'interphone, la route.**

**Ce que le recruteur regarde.** Que je sépare un problème d'un seul Mac d'un problème de tout le parc, que je sache où lire l'état d'inscription sur le Mac et dans ABM, que je connaisse les échéances annuelles qui cassent tout, et que je n'inscrive pas le Mac « à la main » pour aller vite.

### Énoncé

`acme.example` a 420 Mac, achetés chez un revendeur qui les rattache au compte ABM de l'entreprise. L'an dernier, l'entreprise a changé de MDM : l'ancien serveur, `legacy-mdm`, existe encore dans ABM, à côté du nouveau, `mdm-acme`. Lundi, le MacBook de grace, effacé pour ada, s'installe comme un Mac personnel. Je dispose de la console ABM, de la console du MDM, et d'un terminal sur le Mac. Quand je regarde quelque chose, le recruteur me dit ce que j'y vois.

Ensuite, trois variantes, à traiter chacune comme un nouvel incident :

- **Variante A** : un mardi matin, plus aucune commande n'arrive aux Mac (verrouillage, installation d'application), et les Mac neufs échouent à l'inscription. La console du MDM affiche une bannière rouge.
- **Variante B** : un autre Mac, effacé pour une nouvelle recrue, est introuvable dans ABM quand je cherche son numéro de série.
- **Variante C** : les Mac neufs s'inscrivent sans souci chez les salariés en télétravail, mais restent bloqués à l'écran « Gestion à distance » quand on les installe au bureau, depuis le changement de pare-feu.

**Ce qu'on me demande**, en 30 minutes :

1. Ma démarche : comment je sais si le problème touche un Mac ou tout le parc, et où je regarde.
2. La cause et la correction du cas de départ et de chaque variante.
3. Ce que je mets en place pour que ces pannes ne reviennent pas.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Un seul Mac est-il touché, ou aussi les Mac neufs livrés cette semaine ? » (Seulement ce Mac. Deux Mac neufs se sont inscrits normalement vendredi.)
- « Ce Mac a-t-il déjà été géré par le MDM actuel ? » (Non : grace l'a reçu il y a deux ans, avant la migration, et il a été passé sur le nouveau MDM par un profil installé à la main.)
- « Qui gère le compte ABM et le certificat push, et avec quel compte Apple ? » (L'équipe IT gère ABM. Le certificat push a été créé par un ancien administrateur, avec son compte Apple à lui.)
- « Le Mac est-il installé au bureau ou ailleurs ? » (Au bureau, sur le Wi-Fi des salariés.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Deux Mac neufs se sont inscrits vendredi : le MDM, APNs et le réseau marchent. Le problème est propre à ce Mac, donc à sa fiche dans ABM.
    2. Sur le Mac, `sudo profiles show -type enrollment` affiche ce que l'Assistant réglages a reçu d'Apple, dont l'adresse du serveur MDM. Je la compare avec celle du MDM actuel.
    3. Pour la variante A, je cherche ce qui expire chaque année ; pour la variante B, je regarde le journal d'activité d'ABM ; pour la variante C, je regarde qui a signé le certificat présenté par les serveurs d'Apple depuis le bureau.

### Corrigé attendu

#### La démarche : un Mac ou tout le parc ?

| Question | Si oui | Où je regarde |
|---|---|---|
| tous les Mac, y compris ceux déjà inscrits, ne reçoivent plus rien ? | panne commune : certificat push, jeton ABM, MDM | bannières de la console du MDM, dates d'expiration |
| seulement les Mac installés à un endroit donné ? | réseau : filtrage, proxy, inspection HTTPS | même Mac sur un autre réseau, certificat présenté |
| un seul Mac ? | sa fiche ABM : absent, libéré, attribué au mauvais serveur | ABM, puis `profiles` sur le Mac |

Ici, deux Mac neufs se sont inscrits vendredi au même bureau : je regarde la fiche de ce Mac.

#### Le cas de l'énoncé : attribué à l'ancien serveur MDM

``` { .bash .ex-ref title="Référence · état d'inscription vu par le Mac (macOS, à lancer en administrateur)" }
# Exemple : le Mac est-il inscrit, et par l'inscription automatique ?
sudo profiles status -type enrollment
# Exemple : ce qu'Apple a répondu au premier démarrage, dont l'adresse du serveur MDM
sudo profiles show -type enrollment
```

``` { .text .ex-illus title="Illustration · sortie sur le Mac de grace (forme approximative, valeurs inventées, à vérifier)" }
Enrolled via DEP: No
MDM enrollment: No

Device Enrollment configuration:
{
    ConfigurationURL = "https://legacy-mdm.acme.example/enroll";
    IsMDMUnremovable = 1;
    IsSupervised = 1;
    OrganizationName = "acme.example";
}
```

L'adresse est celle de l'ancien MDM, arrêté depuis la migration : le Mac l'appelle, n'obtient rien, et l'Assistant réglages continue comme pour un Mac personnel. Dans ABM, la fiche du numéro de série le confirme : « Serveur MDM : legacy-mdm ». Lors de la migration, l'équipe a changé la règle par défaut pour les Mac **neufs**, mais pas les Mac déjà en service, passés sur le nouveau MDM par un profil manuel. Chaque Mac de cette époque effacé et réattribué tombera dans le même piège.

``` { .bash .ex-bad title="À éviter" }
# À éviter : inscrire le Mac à la main avec le profil téléchargé, pour qu'ada ait son poste à 9 h
open ~/Downloads/acme-enroll.mobileconfig
```

Ce qui se passe : le Mac est inscrit, mais pas supervisé, et ada peut retirer le profil de gestion dans les Réglages. Certains réglages réservés aux Mac supervisés ne s'appliquent pas, et si le Mac est volé puis effacé, il ne se réinscrit pas : l'entreprise ne peut plus le verrouiller.

``` { .text .ex-good title="Recommandé" }
1. ABM : fiche du numéro de série, « Modifier la gestion des appareils », serveur mdm-acme
2. ABM : liste de tous les Mac encore attribués à legacy-mdm, réattribués en une fois
3. MDM : synchronisation avec ABM, le Mac apparaît dans les appareils en attente
4. Mac : effacement, puis Assistant réglages ; l'écran « Gestion à distance » apparaît
5. Vérification : sudo profiles status -type enrollment répond « Enrolled via DEP: Yes »
```

Si la réattribution ne peut pas être faite avant 9 h, ada reçoit un Mac de prêt du stock, déjà inscrit, et je lui rends le sien dans la journée : elle ne commence pas sur un poste non géré.

Sur un Mac déjà installé, `sudo profiles renew -type enrollment` relance la demande à Apple sans effacer (à vérifier selon la version de macOS) ; pour un Mac réattribué à une recrue, j'efface quand même, pour lui remettre un poste propre. Enfin, je supprime `legacy-mdm` d'ABM une fois qu'il n'a plus aucun appareil : un serveur fantôme attire toujours une erreur d'attribution.

#### Variante A : plus rien ne passe, sur tout le parc

La bannière dit que le certificat push a expiré hier. Le <span class="term" data-term="apns">certificat APNs</span> se renouvelle chaque année sur le portail des certificats push d'Apple. Sans lui, le MDM ne peut plus réveiller les Mac : aucune commande ne part, aucune inscription n'aboutit.

Le piège est dans la façon de le renouveler. Il faut **renouveler** le certificat existant, avec le même compte Apple que celui qui l'a créé. Si je crée un **nouveau** certificat à la place, les Mac ne reconnaissent plus leur MDM, et chacun des 420 doit être réinscrit (à vérifier dans la documentation du MDM). Or le certificat a été créé avec le compte Apple personnel d'un ancien administrateur : la première étape est de retrouver ce compte, avec la RH et la personne si besoin, pas de cliquer sur « créer ».

La prévention : un compte Apple géré, appartenant à l'équipe et pas à une personne, avec deux administrateurs ; une alerte 30 jours avant l'échéance du certificat push, et une autre pour le jeton du serveur MDM dans ABM, qui expire lui aussi chaque année (à vérifier).

#### Variante B : le Mac a disparu d'ABM

Le journal d'activité d'ABM montre que le numéro de série a été **libéré** au départ de son ancien utilisateur, par un technicien qui pensait « libérer la place » avant de réattribuer le Mac. Une libération est définitive : le Mac n'appartient plus à l'entreprise aux yeux d'Apple, et il ne se réinscrit plus jamais seul.

La correction : rajouter le Mac au compte ABM avec Apple Configurator sur iPhone, qui sait ajouter un Mac déjà acheté. Pendant une période provisoire (30 jours, à vérifier), l'utilisateur peut encore retirer la gestion. Puis je corrige la procédure de départ : on **réattribue** un Mac dans le MDM, on ne le **libère** dans ABM qu'à la revente ou au recyclage, et cette étape est réservée à deux personnes.

#### Variante C : ça marche à la maison, pas au bureau

Depuis le bureau, je regarde qui a signé le certificat présenté par le serveur d'inscription d'Apple :

``` { .bash .ex-ref title="Référence · qui signe le certificat présenté par un serveur d'Apple ?" }
# Exemple : émetteur du certificat reçu pour le service d'inscription
openssl s_client -connect mdmenrollment.apple.com:443 -servername mdmenrollment.apple.com </dev/null 2>/dev/null | openssl x509 -noout -issuer
# Exemple : le port des notifications push est-il ouvert ?
nc -vz -w 5 1-courier.push.apple.com 5223
```

``` { .text .ex-illus title="Illustration · réponses au bureau, puis à la maison (valeurs inventées)" }
issuer=CN=acme-office-firewall-ca
nc: connectx to 1-courier.push.apple.com port 5223 (tcp) failed: Operation timed out

issuer=C=US, O=Apple Inc., CN=Apple Public Server RSA CA 12 - G1
Connection to 1-courier.push.apple.com port 5223 [tcp] succeeded!
```

Au bureau, le certificat est signé par l'autorité du pare-feu : le nouveau pare-feu fait de l'inspection HTTPS. Apple l'écrit dans sa page sur les réseaux d'entreprise : ses services coupent toute connexion dont le trafic HTTPS est intercepté. En plus, le port 5223 des notifications push est fermé. La correction, sur le pare-feu : pas d'inspection vers les noms d'Apple listés dans cette page, et sortie autorisée vers `*.push.apple.com` sur les ports 443, 80, 5223 et 2197, ainsi que vers `deviceenrollment.apple.com`, `mdmenrollment.apple.com` et `iprofiles.apple.com` sur le port 443. Si le pare-feu ne filtre que par adresse IP, Apple indique la plage `17.0.0.0/8`.

**Risques.** Une exception d'inspection trop large (« tout ce qui finit par .com ») ouvre un trou bien plus grand que nécessaire : je m'en tiens aux noms de la page d'Apple, et je relis cette page à chaque mise à jour, puisqu'elle change (dernière modification signalée en juillet 2026 lors de ma lecture).

#### Ce qu'un Workplace Engineer ajoute

- **Une alerte calendrier et une alerte du MDM** pour les deux échéances annuelles (certificat push, jeton ABM), avec un propriétaire nommé et la procédure de renouvellement écrite.
- **Une vérification mensuelle** : aucun Mac attribué à un serveur MDM inexistant, aucun Mac du parc absent d'ABM, en comparant l'inventaire du MDM et la liste d'ABM.
- **Le cycle de vie complet** dans la procédure : réattribution avec effacement, libération seulement à la sortie du parc.
- **Un Mac de test** inscrit depuis le bureau après chaque changement de pare-feu.

#### Réponse orale possible

> « Je sépare d'abord un Mac de tout le parc : deux Mac neufs se sont inscrits vendredi, donc le MDM, le certificat push et le réseau marchent, et je regarde la fiche de ce Mac. profiles show me donne l'adresse du serveur reçue d'Apple : c'est l'ancien MDM. Dans ABM, le Mac est encore attribué à legacy-mdm ; je le réattribue, avec tous ceux de son époque, je synchronise et j'efface. Je ne l'inscris pas à la main, il ne serait pas supervisé. Si tout le parc tombe, je pense au certificat push expiré, que je renouvelle avec le même compte Apple, sans en créer un nouveau. Si le Mac a disparu d'ABM, il a été libéré : je le rajoute avec Apple Configurator. Si ça ne marche qu'au bureau, je cherche l'inspection HTTPS et le port 5223. »

:material-book-open-variant: Doc de référence : [Apple, « Use Apple products on enterprise networks »](https://support.apple.com/en-us/101555) (consultée en décembre 2026) ; [Apple, « Apple Business Manager User Guide »](https://support.apple.com/guide/apple-business-manager/welcome/web) (consultée en décembre 2026) ; [Apple, « Automated Device Enrollment and device management »](https://support.apple.com/guide/deployment/automated-device-enrollment-management-dep73069dd57/web) (consultée en décembre 2026)
{ .doc-ref }

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je sépare tout de suite « un Mac », « un lieu » et « tout le parc », et je relie le cas de départ à la migration de MDM | /5 |
| Raisonnement technique | je lis l'état d'inscription avec `profiles`, je sais où agir dans ABM, et j'explique le certificat push, la libération et l'inspection HTTPS | /5 |
| Sécurité et gestion des risques | je refuse l'inscription manuelle non supervisée, je ne crée pas de nouveau certificat push, et je limite l'exception d'inspection aux noms d'Apple | /5 |
| Communication et priorisation | je traite d'abord la panne de tout le parc quand elle arrive, je donne une solution d'attente à ada, et je mets les échéances dans un calendrier avec propriétaire | /5 |
| **Total** | | **/20** |

**À relire** : [Enrôlement zero-touch](../../knowledge/workplace.md#enrolement-zero-touch), [MDM et profils de configuration](../../knowledge/workplace.md#mdm-et-profils-de-configuration), [Parc matériel et cycle de vie](../../knowledge/workplace.md#parc-materiel-et-cycle-de-vie), [Réseau du bureau](../../knowledge/workplace.md#reseau-du-bureau), [Exercice 4](#exercice-4-concevoir-larrivee-zero-touch-dune-recrue-a-distance)

## Exercice 14. Un salarié a trop de droits dans Google Drive

**Niveau** : intermédiaire (diagnostiquer et proposer une solution)

### En clair

**La situation.** ada travaillait à la finance. Il y a quatre mois, elle est passée dans l'équipe de développement `team-core`. Pendant la revue d'accès du trimestre, on découvre qu'elle peut encore modifier les documents du drive partagé de la finance, et ouvrir le fichier des salaires. Je dois trouver **par quels chemins** elle a encore accès, fermer chacun à la source, et faire en sorte que le prochain changement d'équipe ne laisse pas la même trace.

**Les mots à connaître.**

- **Drive partagé** : un espace de Google Drive qui appartient à l'organisation, pas à une personne. Ses membres ont un rôle sur **tout** son contenu.
- **Rôles d'un drive partagé** : du plus fort au plus faible, Gestionnaire, Gestionnaire de contenu, Contributeur, Commentateur, Lecteur.
- **Accès hérité** : un droit qui ne vient pas du fichier lui-même, mais du drive partagé ou du dossier qui le contient.
- **Groupe** : une liste de personnes ; donner un accès à un groupe le donne à tous ses membres, et un groupe peut contenir d'autres groupes.
- **Partage par lien** : « toute personne de acme.example disposant du lien » ou « toute personne disposant du lien » ; celui qui a le lien entre, sans être nommé nulle part.
- **Partage externe** : un accès donné à une adresse hors de l'entreprise.

!!! noob "As noob"
    ada a déménagé de bureau, mais elle a encore trois façons d'entrer dans l'ancien : une clé à son nom, le badge de l'équipe finance qu'on ne lui a jamais repris, et le code de la porte, affiché sur un post-it que tout le monde connaît. Lui reprendre la clé ne suffit pas. **Je liste toutes les façons d'entrer avant d'en fermer une, et je ferme chacune là où elle est donnée.**

**Ce que le recruteur regarde.** Que je cherche tous les chemins d'accès (personne, groupe, héritage, lien, extérieur) avant de couper, que je corrige la cause (le changement d'équipe mal traité) et pas seulement le cas d'ada, et que je traite le sujet sans accuser ada.

### Énoncé

`acme.example` est sur Google Workspace. Le drive partagé « Finance - Clôtures » contient, dans un sous-dossier « Paie », le fichier « Salaires 2027 ». ada est passée de la finance à `team-core` il y a quatre mois. La revue d'accès montre qu'elle a encore le rôle Gestionnaire de contenu sur le drive partagé, et qu'elle peut ouvrir « Salaires 2027 ». La même revue signale qu'un dossier « Échanges cabinet » de ce drive est partagé avec `contact@ancien-cabinet.example`, un cabinet comptable qui ne travaille plus avec l'entreprise depuis juin. Je dispose de la console d'administration, de l'outil d'enquête de sécurité et de l'API Drive. Quand je regarde quelque chose, le recruteur me dit ce que j'y vois.

**Ce qu'on me demande**, en 30 minutes :

1. Comment je trouve tous les chemins par lesquels ada a accès, et ce que je lis.
2. Ce que je corrige, dans quel ordre, et avec qui.
3. Ce que je change pour que le prochain changement d'équipe ne laisse pas d'accès derrière lui.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « ada a-t-elle encore besoin d'un accès à la finance, même en lecture ? » (Non, d'après son manager actuel et la responsable financière.)
- « Comment les membres du drive partagé sont-ils ajoutés : par groupe, ou personne par personne ? » (Les deux : le groupe `finance@acme.example`, plus quelques personnes ajoutées à la main par la responsable financière.)
- « Le groupe `finance@` est-il rempli depuis le SIRH, ou à la main ? » (À la main, par la responsable financière.)
- « Ai-je le droit de regarder ce qu'ada a ouvert depuis son changement d'équipe ? » (Seulement avec la sécurité et la RH, selon la charte informatique.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Un accès à un fichier Drive peut venir de cinq endroits : la personne nommée, un groupe, le drive partagé ou un dossier parent, un lien partagé, ou un partage externe. Je les vérifie tous avant de couper quoi que ce soit.
    2. L'API Drive renvoie, pour chaque autorisation d'un fichier, son type (`user`, `group`, `domain`, `anyone`), son rôle, et si elle est héritée (`permissionDetails`, `inherited`, `inheritedFrom`).
    3. Le cas d'ada n'est que le symptôme : la vraie question est pourquoi un changement d'équipe ne retire rien. Je regarde comment le groupe `finance@` est rempli.

### Corrigé attendu

#### Lister tous les chemins avant de couper

``` { .text .ex-bad title="À éviter" }
1. je retire ada des membres du drive partagé « Finance - Clôtures »
2. je ferme le ticket de la revue d'accès
```

Ce qui se passe : ada garde l'accès par le groupe `finance@`, qui est aussi membre du drive, et quiconque a le lien de « Salaires 2027 » l'ouvre encore. La revue suivante trouvera exactement la même chose.

Je demande donc les autorisations du fichier sensible à l'API Drive :

``` { .http .ex-ref title="Référence · lister les autorisations d'un fichier (API Drive v3)" }
GET https://www.googleapis.com/drive/v3/files/1AbCsalaires2027/permissions?supportsAllDrives=true&fields=permissions(id,type,role,emailAddress,domain,allowFileDiscovery,permissionDetails)
```

``` { .json .ex-ref title="Référence · réponse de permissions.list (forme de la doc, valeurs inventées)" }
{
  "permissions": [
    {
      "type": "group",
      "role": "writer",
      "emailAddress": "finance@acme.example",
      "permissionDetails": [
        {"permissionType": "member", "role": "writer", "inherited": true, "inheritedFrom": "0AFinanceClotures"}
      ]
    },
    {
      "type": "user",
      "role": "fileOrganizer",
      "emailAddress": "ada@acme.example",
      "permissionDetails": [
        {"permissionType": "member", "role": "fileOrganizer", "inherited": true, "inheritedFrom": "0AFinanceClotures"}
      ]
    },
    {
      "type": "domain",
      "role": "reader",
      "domain": "acme.example",
      "allowFileDiscovery": false,
      "permissionDetails": [
        {"permissionType": "file", "role": "reader", "inherited": false}
      ]
    }
  ]
}
```

Je lis trois chemins pour ce fichier, plus un quatrième sur le dossier voisin :

| Chemin | Ce que je lis | D'où il vient |
|---|---|---|
| ada nommée sur le drive | `type: user`, `fileOrganizer` (Gestionnaire de contenu), `inherited: true` | ajoutée à la main il y a deux ans |
| groupe `finance@` | `type: group`, `writer` (Contributeur), hérité du drive | ada est restée dans le groupe, rempli à la main |
| lien interne | `type: domain`, `reader`, `inherited: false`, `allowFileDiscovery: false` | partagé sur le fichier lui-même : toute personne de l'entreprise qui a le lien peut lire les salaires |
| partage externe | `type: user`, `contact@ancien-cabinet.example` sur « Échanges cabinet » | partenaire terminé, accès jamais retiré |

`fileOrganizer` correspond au rôle Gestionnaire de contenu ; `organizer` serait Gestionnaire. La correspondance entre les noms de l'API et ceux de l'interface est à vérifier dans la doc de l'API.

#### Corriger chaque chemin à la source

1. **Avec la responsable financière**, propriétaire métier du drive : je lui montre le tableau, et elle valide chaque retrait. Ce n'est pas à moi de décider seul qui doit voir la paie.
2. **ada nommée** : retirée des membres du drive.
3. **Groupe `finance@`** : ada retirée du groupe, et le groupe passe en règle calculée depuis l'attribut d'équipe du SIRH (voir l'[exercice 9](#exercice-9-gerer-les-groupes-du-fournisseur-didentite-en-terraform)). Le prochain changement d'équipe le mettra à jour seul.
4. **Lien interne sur « Salaires 2027 »** : passé en « Accès restreint ». Je cherche les autres fichiers du drive partagés par lien avec l'outil d'enquête de sécurité.
5. **Paie dans un drive à part** : dans un <span class="term" data-term="shared-drive">drive partagé</span>, chaque membre a son rôle sur tout le contenu. Un sous-dossier « Paie » au milieu de « Finance - Clôtures » est donc lisible par toute la finance. Je déplace la paie dans un drive « Finance - Paie » avec trois membres. Google permet aussi désormais de restreindre un dossier à certains membres d'un drive partagé (à vérifier selon l'édition) ; un drive séparé reste plus simple à comprendre et à revoir.
6. **Partage externe** : `contact@ancien-cabinet.example` retiré. Pour l'unité organisationnelle de la finance, le partage externe passe en « domaines de confiance seulement », avec le cabinet actuel dans la liste.

Est-ce qu'ada a ouvert « Salaires 2027 » depuis son changement d'équipe ? Le journal d'audit de Drive le dit. Mais regarder l'activité d'une personne précise se fait avec la sécurité et la RH, comme le prévoit la charte, et ada n'a rien demandé : l'accès lui a été laissé par le processus. Je ne lance pas d'enquête sur elle de ma propre initiative, et je ne la mets pas en cause dans le compte rendu.

**Risques.** Couper vite, sans le tableau, peut retirer un accès dont quelqu'un a vraiment besoin la veille d'une clôture : je fais valider la liste par la propriétaire du drive. À l'inverse, ne fermer que l'accès d'ada laisse le lien interne ouvert à 300 personnes : je corrige d'abord ce qui expose le plus de monde.

#### Empêcher que ça revienne

| Cause | Correction durable |
|---|---|
| groupe d'équipe rempli à la main | groupe calculé depuis le SIRH ; le changement d'équipe le met à jour |
| personnes ajoutées une par une sur le drive | membres du drive seulement par groupe ; alerte si une personne est ajoutée en direct |
| fichiers sensibles dans un grand drive | un drive partagé par niveau de sensibilité, peu de membres |
| liens de partage ouverts sur la paie | partage par lien interdit pour la finance, ou étiquette de sensibilité et règle de prévention des fuites |
| partage externe jamais revu | domaines de confiance, et revue des partages externes chaque trimestre |
| changement d'équipe non traité | étape « mover » du processus : retrait des groupes de l'ancienne équipe, revue d'accès par le manager à J+30 |

#### Ce qu'un Workplace Engineer ajoute

- **Une revue d'accès trimestrielle** envoyée aux gestionnaires de chaque drive sensible, avec la liste des membres, des groupes et des partages externes, et une réponse obligatoire « garder ou retirer ».
- **Un rapport automatique** des fichiers partagés par lien ou vers l'extérieur dans les drives de la finance et de la RH, tiré de l'outil d'enquête ou d'un script sur l'API Drive.
- **Une mesure** : nombre de personnes ayant accès à un drive sensible sans être dans l'équipe propriétaire, à zéro, et délai entre un changement d'équipe et le retrait des anciens accès.

#### Réponse orale possible

> « Avant de couper, je liste tous les chemins : ada nommée sur le drive, le groupe finance dont elle n'est jamais sortie, un lien interne sur le fichier des salaires, et un partage externe oublié sur un dossier voisin. L'API Drive me dit pour chaque autorisation son type, son rôle et si elle est héritée du drive. Je fais valider la liste par la responsable financière, puis je ferme chaque chemin à la source, en commençant par le lien ouvert à toute l'entreprise. Je sors la paie dans un drive à part, parce qu'un membre d'un drive partagé voit tout son contenu. Et je corrige la cause : le groupe finance devient calculé depuis le SIRH, et le changement d'équipe retire les anciens groupes. Je ne mets pas ada en cause : c'est le processus qui lui a laissé l'accès. »

:material-book-open-variant: Doc de référence : [Google Workspace, « How file access works in shared drives »](https://support.google.com/a/users/answer/12380484?hl=en) (consultée en décembre 2026) ; [API Google Drive v3, ressource « permissions »](https://developers.google.com/workspace/drive/api/reference/rest/v3/permissions) (consultée en décembre 2026) ; [Google Workspace, « Investigate file sharing »](https://support.google.com/a/answer/7584076?hl=en) (consultée en décembre 2026)
{ .doc-ref }

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je vois que le cas d'ada est le symptôme d'un changement d'équipe mal traité, et je fais préciser qui possède le drive et qui a encore besoin d'accès | /5 |
| Raisonnement technique | je trouve les quatre chemins (personne, groupe, lien, extérieur), je lis `permissionDetails` et l'héritage, et j'explique pourquoi un sous-dossier sensible dans un grand drive est un problème | /5 |
| Sécurité et gestion des risques | je ferme d'abord le lien ouvert à toute l'entreprise, je fais valider par la propriétaire, et je respecte la charte avant de regarder l'activité d'ada | /5 |
| Communication et priorisation | je présente un tableau clair à la responsable financière, je ne mets pas ada en cause, et je propose les corrections durables avec un indicateur | /5 |
| **Total** | | **/20** |

**À relire** : [Drive : drives partagés et partage externe](../../knowledge/workplace.md#drive-drives-partages-et-partage-externe), [Groupes, rôles et revues d'accès](../../knowledge/workplace.md#groupes-roles-et-revues-dacces), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Prévention des fuites de données (DLP)](../../knowledge/workplace.md#prevention-des-fuites-de-donnees-dlp)

## Exercice 15. Une panne de Google Workspace touche 300 salariés

**Niveau** : avancé (concevoir, gérer les risques et les cas limites)

### En clair

**La situation.** Mercredi matin, Gmail ne charge plus, les visios Meet coupent, et Drive rame pour les 300 salariés de l'entreprise. Le canal de support est dans Google Chat : il est en panne aussi. Je dois savoir vite si la panne vient de Google ou de chez nous, prévenir tout le monde sans les outils habituels, permettre au travail important de continuer, puis tirer les leçons. Le recruteur me donne ensuite une variante où la panne vient de chez nous.

**Les mots à connaître.**

- **Tableau de bord d'état de Google Workspace** (*Status Dashboard*) : la page publique où Google affiche les incidents en cours sur Gmail, Drive, Meet et les autres services.
- **Panne locale ou globale** : une panne globale touche les clients de Google partout ; une panne locale ne touche que nous (notre réseau, notre fournisseur d'identité, un réglage changé chez nous).
- **Canal de secours** : un moyen de prévenir les salariés qui ne dépend pas de l'outil en panne : SMS, page de statut hébergée ailleurs, appel aux managers.
- **Continuité d'activité** : ce qui permet au travail important de continuer pendant la panne, préparé avant (mode hors connexion, outil de visio de secours, liste de contacts imprimée).
- **Responsable de coordination** : la personne qui pilote l'incident, distribue les rôles et décide ; elle ne cherche pas la cause elle-même.
- **Postmortem** : le compte rendu écrit après l'incident, sans recherche de coupable, qui se termine par des actions avec un responsable et une date.

!!! noob "As noob"
    L'électricité est coupée dans l'immeuble. Avant d'appeler l'électricien, je regarde par la fenêtre : si toute la rue est dans le noir, c'est le fournisseur, et je ne peux qu'attendre et m'organiser. Si seul mon immeuble est éteint, c'est peut-être notre disjoncteur. Dans les deux cas, je préviens les voisins en frappant aux portes, puisque l'interphone ne marche plus, et je sors les lampes de poche rangées pour ça. **Je situe la panne, je préviens par un autre chemin, je fais tourner l'essentiel, et j'apprends pour la prochaine fois.**

**Ce que le recruteur regarde.** Que je sépare vite « Google » de « nous », que j'aie un canal de communication qui ne dépend pas de Google, que je pense aux activités critiques du jour, et que je ne promette pas une heure de retour que je ne maîtrise pas.

### Énoncé

Mercredi 10 h 05, `acme.example`, 300 salariés, tout sur Google Workspace : mail, agenda, Drive, Meet et Google Chat, où se trouve aussi le canal de support. Le fournisseur d'identité est Okta, qui ouvre la session Google par SAML. Le support reçoit des appels sur la ligne fixe : Gmail affiche « Erreur temporaire (502) », les visios coupent, Drive met une minute à ouvrir un fichier. Aujourd'hui, la finance doit envoyer les virements de paie avant 15 h, et le support client répond aux clients par mail. Je suis de permanence.

Ensuite, une variante :

- **Variante** : mêmes symptômes un autre jour, mais le tableau de bord de Google reste vert, et un salarié dit que sa boîte Gmail personnelle marche très bien sur son téléphone.

**Ce qu'on me demande**, en 45 minutes, à l'oral :

1. Comment je sais, en dix minutes, si la panne vient de Google ou de chez nous.
2. Comment je préviens les 300 salariés et la direction, et ce que je leur dis.
3. Ce qui permet au travail critique de continuer aujourd'hui.
4. Le postmortem : ce que je regarde, et les actions que j'en tire.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quels moyens de communication avons-nous en dehors de Google ? » (Les numéros de mobile professionnels des salariés, dans le SIRH, qui sait envoyer des SMS. Une page de statut hébergée chez un autre fournisseur existe, mais personne ne l'a mise à jour depuis un an.)
- « Qu'est-ce qui est critique aujourd'hui ? » (Les virements de paie avant 15 h, faits dans l'outil bancaire, qui ne dépend pas de Google ; mais les validations se font par mail. Et le support client.)
- « Un changement a-t-il été fait chez nous ce matin ? » (Rien d'annoncé.)
- « Avons-nous un outil de visio en dehors de Google ? » (Quelques licences d'un autre outil de visio, au support client.)

??? tip "Indices progressifs (à ouvrir un par un si je bloque)"
    1. Je compare trois points de vue : le tableau de bord de Google, un compte Google qui n'est pas le nôtre sur un réseau qui n'est pas le nôtre (un téléphone en 4G), et un compte acme sur ce même téléphone.
    2. Pour prévenir, je n'utilise rien qui passe par Google, et je donne une heure de prochain point plutôt qu'une heure de retour.
    3. Dans la variante, si les comptes personnels marchent et pas les nôtres, la panne est entre nos salariés et Google : le fournisseur d'identité, ou un réglage d'accès changé chez nous ce matin.

### Corrigé attendu

#### Les dix premières minutes : Google ou nous ?

```mermaid
flowchart TD
    A["Symptômes sur plusieurs services Google"] --> B{"Le tableau de bord de Google signale-t-il un incident ?"}
    B -->|"oui"| G["Panne chez Google : je communique et j'organise la continuité"]
    B -->|"non, ou pas encore"| C{"Un compte Google personnel marche-t-il en 4G ?"}
    C -->|"non"| G
    C -->|"oui"| D{"Un compte acme marche-t-il en 4G ?"}
    D -->|"non"| E["Chez nous, côté compte : SSO, accès contextuel, réglage du matin"]
    D -->|"oui"| F["Chez nous, côté bureau : réseau, DNS, proxy"]
```

Le tableau de bord n'est pas instantané : il signale souvent un incident plusieurs minutes après les premiers symptômes. Un tableau vert à 10 h 10 ne prouve donc rien. Je ne m'arrête pas là, et je fais les deux tests en 4G.

À 10 h 15, ici : un compte personnel ne charge pas Gmail non plus, en 4G ; à 10 h 25, le tableau de bord passe à l'orange pour Gmail, Meet et Drive. La panne est chez Google. Je ne peux pas la réparer : mon travail devient la communication et la continuité.

#### Les rôles et la chronologie

``` { .text .ex-illus title="Illustration · chronologie de la matinée" }
10:05  premiers appels sur la ligne fixe du support
10:08  j'ouvre l'incident ; je prends la coordination, une collègue du support prend la communication, une autre note tout avec l'heure
10:15  test en 4G : un compte personnel échoue aussi ; Okta répond normalement
10:20  SMS aux 300 salariés, depuis le SIRH ; page de statut externe mise à jour
10:25  le tableau de bord de Google confirme l'incident sur Gmail, Meet et Drive
10:30  appel à la direction financière : plan pour les virements de paie
10:45  point avec le support client : réponses par téléphone, visio de secours pour les rendez-vous
11:20  deuxième SMS : toujours en panne, prochain point à 12 h
12:05  Gmail revient ; Google indique un retour progressif
12:30  dernier message : retour à la normale, ce qu'il faut vérifier
```

Sur la manière de piloter, je reprends celle de [Les rôles pendant l'incident](../../knowledge/incidents.md#les-roles-pendant-lincident) : une personne coordonne, une communique, une note ; personne ne fait les trois.

#### Prévenir sans Google

``` { .text .ex-bad title="À éviter" }
Message dans Google Chat, espace « Tout le monde » :
« Google est en panne, on ne sait pas quand ça revient. »
```

Ce qui se passe : le message ne part pas, puisque Chat est en panne. Et même s'il partait, il ne dit ni quoi faire ni quand viendra la suite : chacun rappelle le support pour savoir, et la ligne sature.

``` { .text .ex-good title="Recommandé · SMS envoyé à 10 h 20" }
[IT acme] Gmail, Meet, Drive et Chat sont en panne chez Google depuis 10 h 05, pour tout le monde.
Ce n'est pas votre poste : inutile de redémarrer.
En attendant : Docs et Gmail restent lisibles sur les ordinateurs où le mode hors connexion est activé ;
réunions urgentes par téléphone ; questions au support au 04 00 00 00 00.
Prochain point par SMS à 11 h 20, ou plus tôt si ça revient.
```

Le message dit ce qui marche et ce qui ne marche pas, rassure sur le poste, donne un geste à faire et une heure de prochain point. Il ne promet **aucune** heure de retour : je ne la connais pas, Google non plus au début. La même information va sur la <span class="term" data-term="status-page">page de statut</span> externe, et la direction reçoit un appel avec, en plus, l'impact sur les activités critiques.

#### Faire tourner l'essentiel

| Activité critique | Ce qui casse | Ce que je mets en place |
|---|---|---|
| virements de paie avant 15 h | les validations se font par mail | validation par téléphone entre la responsable financière et le directeur financier, notée avec l'heure dans le journal de l'incident ; l'outil bancaire, lui, marche |
| support client | les clients écrivent par mail, l'équipe ne peut pas répondre | réponses par téléphone aux clients urgents ; les mails entrants ne sont pas perdus : les serveurs d'envoi réessaient pendant plusieurs jours (à vérifier selon la panne et l'expéditeur) |
| rendez-vous clients en visio | Meet coupe | l'outil de visio de secours du support client, liens envoyés par SMS ou par téléphone |
| documents nécessaires aujourd'hui | Drive inaccessible | copies hors connexion pour ceux qui l'avaient activé ; sinon, attendre |

Je n'improvise pas un contournement risqué pendant la panne : faire envoyer des documents de paie depuis des messageries personnelles, par exemple, crée une fuite de données pour gagner une heure. Si une activité ne peut pas attendre et n'a pas de solution prévue, c'est la direction qui décide, et je note la décision.

#### Variante : le tableau de bord est vert, et Gmail personnel marche

Les deux tests en 4G disent : compte personnel correct, compte acme en échec, avec la page « Vous n'avez pas accès à cette application » au lieu d'une erreur 502. La panne est chez nous, côté compte. Je regarde ce qui a changé ce matin : le journal d'audit de la console d'administration montre qu'à 9 h 55, une règle d'<span class="term" data-term="context-aware-access">accès contextuel</span> a été appliquée à toute l'organisation au lieu de l'unité pilote. Elle exige un niveau d'appareil que les postes ne déclarent pas encore. Je la remets sur l'unité pilote (retour arrière), je vérifie avec un compte de test, puis je préviens par SMS. Si le journal ne montre rien, mon suspect suivant est le fournisseur d'identité : un certificat SAML renouvelé d'un seul côté donne aussi « tout le monde, depuis une heure précise » (voir l'[exercice 2](#exercice-2-deboguer-une-connexion-saml-qui-echoue)).

#### Le postmortem

Dans les deux jours, un <span class="term" data-term="postmortem">postmortem</span> sans recherche de coupable, avec la chronologie notée pendant l'incident. Si Google est la cause, je ne peux pas corriger la panne, mais je contrôle tout le reste :

| Question | Constat d'exemple | Action, responsable, date |
|---|---|---|
| combien de temps pour prévenir ? | 15 minutes, page de statut vieille d'un an | page de statut tenue à jour, modèle de SMS prêt, test chaque trimestre ; équipe IT, fin du mois |
| qui savait quoi faire ? | personne n'avait de liste des activités critiques | liste des activités critiques avec leur solution de secours, validée par chaque direction ; avec la direction, sous deux mois |
| quels outils de secours existent ? | visio de secours seulement au support | mode hors connexion de Gmail et Docs activé sur les postes gérés, visio de secours pour la direction et la finance ; à chiffrer |
| la panne était-elle couverte par le contrat ? | engagement de Google de 99,9 % de disponibilité mensuelle | lecture du rapport d'incident publié par Google, demande de crédit si le seuil n'est pas tenu (à vérifier selon les conditions du contrat) |

Dans la variante, le postmortem regarde le changement : pourquoi la règle a-t-elle pu toucher toute l'organisation d'un coup ? L'action vise le processus (passage obligatoire par l'unité pilote, relecture à deux), pas la personne qui a cliqué.

**Risques.** Tout miser sur un seul fournisseur rend la panne totale ; doubler chaque outil coûte cher et complique le quotidien. Je ne double que les activités critiques identifiées avec les directions, et j'accepte par écrit d'attendre pour le reste.

#### Ce qu'un Workplace Engineer ajoute

- **Un exercice de panne deux fois par an** : « Google est indisponible pendant deux heures, que fait-on ? ». On découvre en une heure ce qui manque, au lieu de le découvrir un jour de paie.
- **Un canal de secours qui ne dépend de rien d'interne** : SMS depuis un outil hors Google, page de statut chez un autre fournisseur, et une liste de numéros des managers imprimée à l'accueil.
- **Les mesures** : délai entre les premiers symptômes et le premier message aux salariés, nombre d'appels au support pendant la panne, part des activités critiques qui ont tenu.

#### Réponse orale possible

> « Je situe la panne en dix minutes : le tableau de bord de Google, mais il est souvent en retard, donc aussi un compte personnel et un compte acme sur un téléphone en 4G. Si le compte personnel échoue aussi, c'est Google : je ne répare rien, je coordonne. Je prends le rôle de coordination, une collègue communique, une autre note. Je préviens par SMS et par la page de statut externe, jamais par Chat : ce qui marche, ce qui ne marche pas, quoi faire, et l'heure du prochain point, sans promettre d'heure de retour. Je protège les activités du jour : validations de paie par téléphone, support client par téléphone, visio de secours. Si seul notre compte échoue, je cherche un changement du matin, comme une règle d'accès appliquée à tout le monde, et je reviens en arrière. Le postmortem vise ce que je contrôle : canal de secours, mode hors connexion, liste des activités critiques, et un exercice de panne deux fois par an. »

:material-book-open-variant: Doc de référence : [Google Workspace Status Dashboard](https://www.google.com/appsstatus/dashboard/) (consultée en décembre 2026) ; [Google Workspace, accord de niveau de service](https://workspace.google.com/terms/sla.html) (consultée en décembre 2026) ; [Google SRE Book, « Postmortem Culture: Learning from Failure »](https://sre.google/sre-book/postmortem-culture/) (2016) ; [ISO 22301:2019, Business continuity management systems](https://www.iso.org/standard/75106.html) (2019)
{ .doc-ref }

**Je me note** (sur 20, juste après ma réponse orale) :

| Critère | Ce qui vaut 5/5 | Ma note |
|---|---|---|
| Compréhension du problème | je fais préciser les activités critiques du jour et les canaux hors Google avant de parler technique | /5 |
| Raisonnement technique | je sépare Google et nous avec trois tests (tableau de bord, compte personnel en 4G, compte acme en 4G), je sais que le tableau de bord est en retard, et je trouve le changement du matin dans la variante | /5 |
| Sécurité et gestion des risques | je refuse les contournements qui font fuir des données, je garde une trace des validations par téléphone, et je reviens en arrière sur la règle fautive | /5 |
| Communication et priorisation | rôles séparés, message hors Google avec geste à faire et heure du prochain point, aucune promesse d'heure de retour, postmortem avec responsables et dates | /5 |
| **Total** | | **/20** |

**À relire** : [Continuité d'activité](../../knowledge/workplace.md#continuite-dactivite), [Communiquer](../../knowledge/incidents.md#communiquer), [Les rôles pendant l'incident](../../knowledge/incidents.md#les-roles-pendant-lincident), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [Applications tierces, accès contextuel et centre d'alertes](../../knowledge/workplace.md#applications-tierces-acces-contextuel-et-centre-dalertes)

## Grille de préparation pour un exercice en direct

Avant de conclure une réponse, je vérifie que j'ai abordé :

- [ ] **Source de vérité** : ai-je dit d'où vient l'information qui déclenche (SIRH, MDM, ticket) ?
- [ ] **Chaîne complète** : ai-je déroulé les étapes de bout en bout, dans le bon ordre ?
- [ ] **Échec et rejeu** : ai-je dit ce qui se passe si une étape échoue ou si un événement arrive deux fois ?
- [ ] **Retour arrière** : ai-je prévu comment revenir en arrière, ou dit pourquoi ce n'est pas possible ?
- [ ] **Sécurité** : ai-je parlé des droits, des secrets et de l'ingénierie sociale ?
- [ ] **Vie privée** : ai-je dit ce qui est collecté sur les salariés, et qui le lit ?
- [ ] **Mesure** : ai-je défini le chiffre de départ, le chiffre après et un garde-fou ?
- [ ] **Preuve** : ai-je dit quelle trace reste pour l'audit ?

### Si je bloque pendant l'entretien

Je peux verbaliser :

> « Je vais partir de la personne concernée et de la source de vérité, dérouler la chaîne étape par étape, puis regarder ce qui se passe quand une étape échoue, et comment je le mesure. »

C'est préférable à une réponse précipitée. Pour un workplace engineer, l'ordre des étapes et le retour arrière comptent autant que la commande exacte.

### Priorité de révision si je manque de temps

1. Arrivées et départs automatisés ([exercice 1](#exercice-1-automatiser-arrivees-et-departs-depuis-le-sirh)).
2. Compte compromis ([exercice 6](#exercice-6-repondre-a-un-compte-compromis)).
3. Connexion SAML qui échoue ([exercice 2](#exercice-2-deboguer-une-connexion-saml-qui-echoue)).
4. Arrivée zero-touch à distance ([exercice 4](#exercice-4-concevoir-larrivee-zero-touch-dune-recrue-a-distance)).
5. Version majeure de macOS par anneaux ([exercice 5](#exercice-5-planifier-une-montee-de-version-majeure-de-macos)).
6. Postes non conformes avec osquery ([exercice 3](#exercice-3-trouver-les-postes-non-conformes-avec-osquery)).
7. Groupes en Terraform ([exercice 9](#exercice-9-gerer-les-groupes-du-fournisseur-didentite-en-terraform)).
8. Export de tickets et départ côté SaaS ([exercices 7](#exercice-7-choisir-quoi-automatiser-a-partir-dun-export-de-tickets) et [8](#exercice-8-concevoir-le-depart-cote-saas-avec-transfert-des-donnees)).
9. Durcir un tenant Google Workspace ([exercice 10](#exercice-10-durcir-un-tenant-google-workspace-herite)) : à remonter en tête si le poste est centré sur Google Workspace.
10. Réflexes réseau et panne de la suite ([exercices 11](#exercice-11-diagnostiquer-un-probleme-de-dns-de-wi-fi-ou-de-vpn) et [15](#exercice-15-une-panne-de-google-workspace-touche-300-salaries)) : à remonter si le poste est de niveau 3.
11. Délivrabilité Gmail, Mac qui ne s'inscrit plus, droits Drive ([exercices 12](#exercice-12-comprendre-pourquoi-nos-mails-arrivent-en-indesirables-chez-gmail), [13](#exercice-13-un-mac-ne-sinscrit-plus-dans-le-mdm) et [14](#exercice-14-un-salarie-a-trop-de-droits-dans-google-drive)).

Je ne récite pas ces réponses mot pour mot. Je les utilise comme structures, puis je les relie à mes propres expériences : un départ que j'ai automatisé, un incident de compte que j'ai traité, une mise à jour que j'ai déployée, avec mes chiffres.

## Mesurer le succès

Je sais que mon entraînement marche quand je résous un exercice en temps limité sans oublier l'échec ni la mesure, pas quand j'ai lu tous les corrigés. Avant de commencer, je note une **base** : je fais trois exercices à blanc, chronométrés, et je compte les cases de la grille que j'ai couvertes. Je refais **la même mesure** une semaine plus tard sur trois autres exercices. La **métrique garde-fou** est la part de mes réponses qui s'appuient sur une histoire vécue : si elle baisse pendant que ma vitesse monte, je suis en train de réciter les corrigés.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| exercice chronométré, à voix haute | minutes pour arriver à une solution complète et expliquée | 20 minutes au plus pour un exercice de code [À prendre avec précaution : durée d'exemple, selon le format de l'entretien] | sans objet : pas de contrat externe |
| grille de préparation relue en fin de réponse | cases de la grille couvertes, sur 8 | au moins 7 sur 8, trois exercices sur trois [À prendre avec précaution : seuil d'exemple] | sans objet : pas de contrat externe |
| questions posées avant de répondre | nombre de questions de clarification posées au début | au moins deux à chaque exercice | sans objet : pas de contrat externe |
| échec traité avant le cas nominal | part des réponses qui citent rejeu, retour arrière ou plafond de sécurité | 100 % des exercices 1, 5, 6 et 9 | sans objet : pas de contrat externe |
| histoire vécue en conclusion | part des exercices conclus par un exemple vécu et chiffré | 100 % des cinq premières priorités | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Coder tout de suite** : j'écris le traitement du webhook dès la fin de l'énoncé. | J'oublie les doublons, les dates futures et la signature, que le recruteur attendait. | Je pose d'abord les questions de l'exercice ([Comment utiliser ces exercices](#comment-utiliser-ces-exercices)). |
| **Supprimer au lieu de désactiver** : mon script supprime le compte au départ. | Historique et fichiers partagés perdus, et aucun retour arrière en cas d'erreur. | Je désactive, puis je supprime après la durée de conservation ([Exercice 1](#exercice-1-automatiser-arrivees-et-departs-depuis-le-sirh)). |
| **Réparer SAML en baissant la garde** : je désactive la vérification de signature ou je monte la tolérance d'horloge. | La connexion remarche, et n'importe qui peut fabriquer ou rejouer une assertion. | Je corrige le certificat ou l'horloge ([Exercice 2](#exercice-2-deboguer-une-connexion-saml-qui-echoue)). |
| **Comparer des versions comme des textes** : `'99.0' < '131.0'` dans une requête. | Les postes les plus en retard disparaissent du rapport. | Je compare la version majeure comme un nombre ([Exercice 3](#exercice-3-trouver-les-postes-non-conformes-avec-osquery)). |
| **Mot de passe initial par mail** : j'envoie le premier secret sur l'adresse personnelle. | Quiconque lit la boîte peut inscrire sa MFA avant la recrue. | Visio avec pièce d'identité et code temporaire d'une heure ([Exercice 4](#exercice-4-concevoir-larrivee-zero-touch-dune-recrue-a-distance)). |
| **Changer seulement le mot de passe** : je traite un compte compromis par une réinitialisation. | Sessions, jetons OAuth et règle de transfert continuent de servir l'attaquant. | Contenir dans l'ordre, puis préserver les preuves ([Exercice 6](#exercice-6-repondre-a-un-compte-compromis)). |
| **Classer les tickets par nombre** : j'automatise la catégorie la plus fréquente. | Je gagne peu d'heures et je rate les arrivées, rares mais chères. | Je classe par temps passé et taux de réouverture ([Exercice 7](#exercice-7-choisir-quoi-automatiser-a-partir-dun-export-de-tickets)). |
| **DMARC en rejet la première semaine** : je publie `p=reject` sans lire les rapports. | Les bulletins de paie envoyés par la plateforme de paie sont rejetés le jour de la paie. | Observation, inventaire des expéditeurs, puis durcissement par étapes ([Exercice 10](#exercice-10-durcir-un-tenant-google-workspace-herite)). |
| **Désactiver la seule administratrice** : je coupe tous les comptes d'un coup. | Un outil payé reste sans administrateur, avec les données dedans. | Je transfère la propriété avant de désactiver ([Exercice 8](#exercice-8-concevoir-le-depart-cote-saas-avec-transfert-des-donnees)). |
