# Entretien Workplace Engineer : les exercices

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : workplace engineer (ou corporate engineer), administrateur systèmes, ingénieur IT qui automatise le support, ingénieur sécurité tourné vers l'identité et les postes.
    - **Usages** : je m'entraîne à un exercice en direct où l'on me demande d'écrire l'automatisation des arrivées et des départs ; je veux un corrigé de référence pour une requête osquery ou un module Terraform du fournisseur d'identité ; je prépare une étude de cas orale, comme un compte compromis à 2 h du matin ; je vérifie avec la grille finale que ma réponse n'oublie ni le retour arrière ni la preuve pour l'audit.

Cette page rassemble des exercices pratiques avec corrigés détaillés. Elle complète [Entretien Workplace Engineer : les questions](questions.md). Il n'existe pas de réponse unique : je dispose ici de **réponses de référence concrètes** (scripts, requêtes, configurations, plans et chronologies) et d'une formulation orale.

Le poste vise à rendre justes et rapides l'identité, les postes et le support de tous les salariés. Les exercices mêlent donc du code (Python, SQL pour osquery, Terraform), du débogage, et des études de cas où la difficulté est l'ordre des étapes, le retour arrière et la coordination avec la sécurité et la RH. L'entreprise `acme.example`, l'équipe `team-core` et les personnes `ada` et `grace` sont fictives ; tous les chiffres sont des exemples.

## Comment utiliser ces exercices

En entretien en direct, le recruteur regarde surtout **comment** je cherche, pas seulement ce que je trouve. Pour chaque exercice :

1. Je lis l'énoncé sans regarder le corrigé.
2. **Je pose deux ou trois questions avant de répondre** : « quelle est la source de vérité ? », « combien de personnes et d'appareils ? », « qu'est-ce qui est déjà automatisé ? ». Chaque exercice liste les questions que je pose d'abord.
3. **Je pense à l'échec avant le cas nominal** : que se passe-t-il si l'appel échoue à mi-chemin, si l'événement arrive deux fois, si l'adresse est fausse ?
4. **Je pense à voix haute** : j'explique ce que je vérifie et pourquoi, même pendant que j'écris du code.
5. Je donne une solution simple, puis son retour arrière, ses risques pour la sécurité et la vie privée, et la façon de la mesurer.
6. **Je termine par un exemple vécu** : « dans mon poste actuel, j'ai ramené la coupure des accès de trois jours à une heure... ». Les corrigés sont théoriques, c'est mon expérience chiffrée qui fait la différence.

Les exemples sont volontairement petits pour tenir dans un entretien. Le Python vise la version 3.12 ; les noms d'API, de tables osquery et de ressources Terraform sont à vérifier dans la documentation de la version utilisée.

## Exercice 1. Automatiser arrivées et départs depuis le SIRH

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

Ce qui se passe concrètement : n'importe qui sur internet peut envoyer un faux départ et supprimer le compte du directeur financier ; un événement renvoyé crée une erreur ou un doublon ; le départ de grace, prévu le 30 novembre, coupe ses accès dès sa saisie le 4 ; la suppression efface l'historique et casse le partage de ses fichiers ; un appel qui échoue renvoie quand même `ok`, donc le SIRH ne réessaie jamais et personne ne le sait.

#### La version recommandée

``` { .python .ex-good title="Recommandé · jml.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/jml.py"
```

La couche web, quelques lignes autour de `handle_event`, traduit le résultat en code HTTP :

| Résultat | Réponse au SIRH | Pourquoi |
|---|---|---|
| `rejected` | 401 | un faux appel ne doit rien déclencher, et je reçois une alerte |
| `duplicate`, `applied` | 200 | le SIRH arrête de renvoyer |
| `deferred` | 202 | départ futur, ou arrivée créée inactive en avance : l'événement est gardé dans une file, et un job toutes les 15 minutes rejoue les événements arrivés à échéance (le départ désactive, l'arrivée active la veille au soir) |
| exception (SCIM en erreur, délai dépassé) | 500 | le SIRH renvoie plus tard ; comme le traitement est <span class="term" data-term="idempotency">idempotent</span>, le rejeu ne crée rien en double |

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
| événements déjà appliqués mémorisés | un doublon quand le SIRH renvoie |
| départ futur différé | des accès coupés trois semaines trop tôt |
| arrivée anticipée créée inactive puis différée | un compte actif trois semaines avant l'arrivée, ou un compte jamais activé parce que personne ne rejoue l'événement |
| désactivation, jamais suppression | la perte de l'historique et des fichiers partagés |
| <span class="term" data-term="dry-run">mode simulation</span> | une première exécution réelle sans relecture |
| équipe envoyée dans `department`, groupes calculés par règle | un script qui doit connaître chaque groupe (voir l'[exercice 9](#exercice-9-gerer-les-groupes-du-fournisseur-didentite-en-terraform)) |

`processed` est un ensemble en mémoire pour l'exemple ; en vrai, c'est une table avec une contrainte d'unicité sur `event_id`, pour survivre à un redémarrage.

#### Tests

``` { .python .ex-good title="Recommandé · test_jml.py" }
--8<-- "workplace-engineer/01-jml-webhook/fr/test_jml.py"
```

#### Ce qu'un Workplace Engineer ajoute

- Une **réconciliation nocturne** : je compare la liste des personnes actives du SIRH à celle du fournisseur d'identité, pour rattraper un webhook perdu. Elle s'arrête et demande une validation humaine si elle veut désactiver plus de 20 comptes d'un coup [seuil d'exemple] : un export SIRH vide ne doit pas couper toute l'entreprise.
- Un **geste d'urgence** pour un départ immédiat (licenciement), qui appelle la même fonction avec une date effective à maintenant.
- Les **mesures** : délai entre l'heure de départ et la désactivation, nombre d'événements en erreur par semaine, comptes actifs sans personne active dans le SIRH.

#### Réponse orale possible

> « Le SIRH est la source de vérité, donc je pars de son webhook. Je vérifie d'abord la signature, sinon n'importe qui peut couper un compte. Je cherche le compte par l'identifiant du SIRH, pas par l'adresse mail. La décision est une fonction pure, testée sans réseau : créer, activer la veille, désactiver à l'heure du départ, jamais supprimer. Le traitement est idempotent, parce que le SIRH renvoie les événements, et il a un mode simulation. Une réconciliation chaque nuit rattrape les événements perdus, avec un plafond qui bloque un départ massif suspect. »

<div class="exec-run" data-exercise="workplace-engineer/01-jml-webhook"></div>

**À relire** : [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Provisioning automatique : SCIM](../../knowledge/workplace.md#provisioning-automatique-scim), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration), [Webhook](../../knowledge/api-rest-async.md#webhook), [Idempotence](../../knowledge/architecture.md#idempotence)

## Exercice 2. Déboguer une connexion SAML qui échoue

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

Le module `xml.etree` de la bibliothèque standard n'est pas protégé contre les documents XML malveillants (expansion d'entités qui sature la mémoire) : la documentation Python recommande `defusedxml` pour une donnée non fiable.

``` { .python .ex-good title="Recommandé · saml_inspect.py" }
--8<-- "workplace-engineer/02-saml-inspect/fr/saml_inspect.py"
```

#### Le cas de l'énoncé : un certificat renouvelé d'un seul côté

Le journal de l'application dit `Signature validation failed`. L'empreinte affichée par le script ne correspond pas à celle enregistrée dans l'application. Dans la console du fournisseur d'identité, un nouveau <span class="term" data-term="x509-certificate">certificat</span> de signature est devenu actif dimanche à minuit : quelqu'un l'a activé avant de le publier dans l'application.

``` { .bash .ex-ref title="Référence · lire le certificat publié par le fournisseur d'identité" }
# Exemple : sujet, date d'expiration et empreinte SHA-256 du certificat
openssl x509 -in idp-signing.pem -noout -subject -enddate -fingerprint -sha256
```

La correction : publier le nouveau certificat dans l'application (ou lui faire relire les métadonnées), vérifier une connexion, puis inscrire l'échéance du suivant dans le calendrier de l'équipe. La rotation propre se fait en deux temps : le nouveau certificat est publié à côté de l'ancien, et la bascule n'a lieu qu'une fois toutes les applications prêtes.

#### Variante A : une connexion sur deux échoue

Le journal dit `Assertion is not yet valid`, sur un seul des deux serveurs de l'application. `NotBefore` vaut 09:04:58, et le serveur fautif pense qu'il est 09:02:11 : son horloge retarde de près de trois minutes, c'est un <span class="term" data-term="clock-skew">décalage d'horloge</span>. Le répartiteur de charge envoie une connexion sur deux vers ce serveur.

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

<div class="exec-run" data-exercise="workplace-engineer/02-saml-inspect"></div>

**À relire** : [Déboguer une connexion SAML](../../knowledge/workplace.md#deboguer-une-connexion-saml), [Fournisseur d'identité et SSO](../../knowledge/workplace.md#fournisseur-didentite-et-sso), [Trouver la cause : déboguer méthodiquement](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement)

## Exercice 3. Trouver les postes non conformes avec osquery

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

En comparaison de textes, `'99.0' < '131.0'` est faux, parce que `9` vient après `1` : les postes les plus en retard disparaissent du résultat, exactement ceux que je cherche. Je compare le numéro de version majeure comme un nombre.

``` { .sql .ex-good title="Recommandé · chrome_good.sql" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/chrome_good.sql"
```

`split` fait partie des fonctions SQL ajoutées par osquery (à vérifier pour la version déployée). Pour macOS lui-même, la table `os_version` donne déjà les numéros séparés :

``` { .sql .ex-ref title="Référence · osquery, version de macOS" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/os_version.sql"
```

#### Les règles de conformité dans Fleet

Dans Fleet, une règle (*policy*) **passe si la requête renvoie au moins une ligne**. J'écris donc chaque règle comme « je renvoie une ligne quand le poste est conforme ». La configuration vit dans Git, comme le reste.

``` { .yaml .ex-good title="Recommandé · policies.yml (structure GitOps de Fleet, à vérifier)" }
--8<-- "workplace-engineer/03-osquery-compliance/fr/policies.yml"
```

La règle Chrome est écrite « aucune version vulnérable », pas « Chrome est à jour » : un poste sans Chrome est conforme, alors qu'une requête `SELECT 1 FROM apps WHERE ... >= 131` le marquerait non conforme.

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

<div class="exec-run" data-exercise="workplace-engineer/03-osquery-compliance"></div>

**À relire** : [EDR et osquery](../../knowledge/workplace.md#edr-et-osquery), [Chiffrement du disque](../../knowledge/workplace.md#chiffrement-du-disque), [Conformité et preuves](../../knowledge/workplace.md#conformite-et-preuves), [Confiance de l'appareil et accès conditionnel](../../knowledge/workplace.md#confiance-de-lappareil-et-acces-conditionnel)

## Exercice 4. Concevoir l'arrivée zero-touch d'une recrue à distance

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

### Corrigé attendu

#### La chronologie

``` { .text .ex-illus title="Illustration · arrivée d'ada, lundi 7 décembre" }
J-15  la RH saisit l'arrivée dans le SIRH : team-core, manager grace, poste développeuse
J-15  le fournisseur d'identité crée le compte, désactivé ; équipe envoyée dans department
J-14  la commande du portable part chez le revendeur, numéro de série rattaché à acme.example
J-10  mail sur l'adresse personnelle d'ada : date, matériel prévu, contact, rien de secret
J-4   portable livré chez ada, encore emballé, livraison suivie
J-1   18 h : compte activé, groupes et applications de team-core créés par les règles
J0    8 h 45 : visio de 10 minutes avec le support, pièce d'identité montrée à l'écran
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
J0  visio avec le support ou le manager, pièce d'identité comparée au dossier RH
J0  code d'accès temporaire, à usage unique, valable une heure, donné pendant la visio
J0  ada inscrit une passkey sur le portable géré ; le code ne sert plus
```

Les fournisseurs d'identité proposent ce type de code (le *Temporary Access Pass* d'Entra ID, par exemple, à vérifier selon l'outil).

#### Les cas qui cassent la promesse

| Situation | Conséquence | Ce que je prévois |
|---|---|---|
| la RH saisit l'arrivée trois jours avant | le portable n'arrive pas à temps | un délai de saisie convenu (10 jours ouvrés) et un indicateur de respect publié |
| le portable est bloqué chez le transporteur | ada n'a rien le premier jour | un stock de portables de prêt déjà rattachés, envoyés en express |
| le portable a été acheté sur un site grand public | il n'est pas rattaché, l'inscription automatique ne se fait pas | circuit d'achat imposé ; à défaut, inscription manuelle avec le support |
| ada n'a pas de pièce d'identité à montrer en visio | pas de premier secret sûr | validation par le manager qui la connaît, ou envoi d'une clé de sécurité par courrier suivi |

#### Ce qu'un Workplace Engineer ajoute

- La promesse mesurée : la <span class="term" data-term="day-one-readiness">préparation du premier jour</span>, part des arrivants prêts à 9 h, et le nombre de tickets ouverts dans la première semaine.
- Un **message d'accueil** sur le portable qui dit où trouver de l'aide, et un article court par question fréquente de la première semaine.
- Pour une développeuse, la suite (mettre un projet en route, premier changement en production) relève de l'onboarding des équipes de développement.

#### Réponse orale possible

> « Je pars du SIRH, quinze jours avant. Le compte est créé désactivé, le portable est acheté par un circuit qui le rattache à l'entreprise par numéro de série, et livré emballé chez ada. La veille, le compte s'active et les règles de groupe donnent les accès de team-core. Le matin, le point délicat est le premier secret : pas de mot de passe par mail, mais une visio avec pièce d'identité et un code temporaire d'une heure, puis une passkey sur le poste géré. Je prévois les échecs : saisie tardive, colis bloqué, portable hors circuit. Et je mesure la part d'arrivants prêts à 9 h. »

**À relire** : [Enrôlement zero-touch](../../knowledge/workplace.md#enrolement-zero-touch), [Arrivée et départ comme un produit](../../knowledge/workplace.md#arrivee-et-depart-comme-un-produit), [MFA résistante au phishing](../../knowledge/workplace.md#mfa-resistante-au-phishing), [Ingénierie sociale](../../knowledge/cybersecurite.md#ingenierie-sociale), [Onboarding (DevX)](../../knowledge/devx.md#onboarding)

## Exercice 5. Planifier une montée de version majeure de macOS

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

**À relire** : [Correctifs : cadence et délais](../../knowledge/workplace.md#correctifs-cadence-et-delais), [Déploiement par anneaux](../../knowledge/workplace.md#deploiement-par-anneaux), [Gestion déclarative des appareils Apple](../../knowledge/workplace.md#gestion-declarative-des-appareils-apple), [Déploiement progressif](../../knowledge/livraison.md#deploiement-progressif)

## Exercice 6. Répondre à un compte compromis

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

### Corrigé attendu

#### Lire les signaux

Trois signaux concordent : un <span class="term" data-term="impossible-travel">voyage impossible</span>, une <span class="term" data-term="mfa-fatigue">fatigue de MFA</span> (grace a fini par accepter pour faire cesser les notifications, ou par erreur), et une règle de transfert qui prépare une fraude au virement. Je ne cherche pas à être sûr avant d'agir : suspendre un compte sain coûte une heure de travail à grace, laisser un compte volé ouvert peut coûter un virement.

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
08:30  grace appelée sur son téléphone, explication, nouvelle passkey inscrite en visio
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

> « Les signaux concordent, donc j'agis sans attendre d'être sûr. Je contiens d'abord : suspendre sans supprimer, révoquer les sessions et les jetons, retirer la MFA inscrite cette nuit, les consentements OAuth et la règle de transfert. Changer le mot de passe seul ne sert à rien. Ensuite je préserve : export des journaux avant qu'ils n'expirent. Puis l'étendue avec la sécurité, qui pilote l'enquête. Je préviens grace par téléphone, pas par mail. Je rétablis avec une passkey inscrite en visio, et le postmortem vise la MFA par notification, pas grace. »

<div class="exec-run" data-exercise="workplace-engineer/06-contain-account"></div>

**À relire** : [Compte compromis : contenir, puis enquêter](../../knowledge/workplace.md#compte-compromis-contenir-puis-enqueter), [Le cycle de vie d'un incident](../../knowledge/incidents.md#le-cycle-de-vie-dun-incident), [Les rôles pendant l'incident](../../knowledge/incidents.md#les-roles-pendant-lincident), [Le postmortem sans recherche de coupable](../../knowledge/incidents.md#le-postmortem-sans-recherche-de-coupable), [MFA résistante au phishing](../../knowledge/workplace.md#mfa-resistante-au-phishing)

## Exercice 7. Choisir quoi automatiser à partir d'un export de tickets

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
3. **Wi-Fi et réseau** n'est pas un geste répétitif : 18 % de réouvertures signalent plutôt un problème au sens d'ITIL, une cause unique à trouver, pas une automatisation.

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

<div class="exec-run" data-exercise="workplace-engineer/07-ticket-report"></div>

**À relire** : [Files de tickets, portail en libre-service et base de connaissances](../../knowledge/workplace.md#files-de-tickets-portail-en-libre-service-et-base-de-connaissances), [ITIL 4 : incident, demande, problème, changement](../../knowledge/workplace.md#itil-4-incident-demande-probleme-changement), [Retour sur investissement](../../knowledge/culture-entreprise.md#retour-sur-investissement)

## Exercice 8. Concevoir le départ côté SaaS, avec transfert des données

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
- **Conservation** : la <span class="term" data-term="legal-hold">conservation légale</span> suspend toute suppression ; le plan la vérifie avant J+60.
- **Licences** : une licence d'archivage quand la suite en propose, plutôt qu'une licence complète pour un compte suspendu.

#### Ce qu'un Workplace Engineer ajoute

- Le cas « seule propriétaire » se traite **avant** les départs : une alerte mensuelle liste les applications qui n'ont qu'un administrateur, et je demande un second administrateur.
- L'outil de sondage, découvert par les dépenses, est du <span class="term" data-term="shadow-it">shadow IT</span> : il reçoit un propriétaire d'équipe, et je propose de le brancher au SSO ou de le remplacer.
- La vérification à J+1 devient un indicateur : départs avec au moins un compte actif restant, à zéro.

#### Réponse orale possible

> « Je range les applications en quatre cas : SSO et SCIM, SSO seul, sans SSO, et seule propriétaire. Le piège est le dernier : je transfère l'administration avant de désactiver, sinon l'outil devient orphelin avec les données clients dedans. À l'heure du départ, je suspends et je révoque, SCIM désactive ce qu'il peut, des tâches couvrent le reste. Les fichiers passent au manager, la boîte est partagée quelques semaines dans la limite de la politique, et je vérifie la conservation légale avant de supprimer. Une vérification à J+1 confirme qu'il ne reste rien. »

<div class="exec-run" data-exercise="workplace-engineer/08-offboarding-plan"></div>

**À relire** : [Départ : conserver et transférer les données](../../knowledge/workplace.md#depart-conserver-et-transferer-les-donnees), [Prolifération SaaS et shadow IT](../../knowledge/workplace.md#proliferation-saas-et-shadow-it), [Joiner, mover, leaver](../../knowledge/workplace.md#joiner-mover-leaver-le-cycle-de-vie-pilote-par-le-sirh), [Scripts sur les API d'administration](../../knowledge/workplace.md#scripts-sur-les-api-dadministration)

## Exercice 9. Gérer les groupes du fournisseur d'identité en Terraform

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

Les blocs `data "okta_app_saml"` qui retrouvent les applications par leur nom sont omis ici (fichier `apps.tf` de l'exercice exécutable). `terraform validate` vérifie les noms de ressources et d'arguments contre le schéma du fournisseur Okta 4.20.0, sans compte Okta ; leur comportement reste à vérifier dans la documentation du fournisseur.

#### La revue dans la CI

Chaque merge request lance un <span class="term" data-term="terraform-plan">plan</span>. Un collègue relit le résumé, et un contrôle automatique bloque toute suppression d'un groupe ou d'une règle.

``` { .yaml .ex-good title="Recommandé · .gitlab-ci.yml" }
--8<-- "workplace-engineer/09-terraform-groups/fr/.gitlab-ci.yml"
```

Le contrôle tourne dans son propre job, avec une image Python : l'image `hashicorp/terraform` ne contient pas Python, donc `python3 check_plan.py` y échouerait. Son point d'entrée est la commande `terraform`, d'où `entrypoint: [""]`, pour que GitLab puisse lancer les lignes du script dans un shell. Versions d'images d'exemple.

``` { .python .ex-good title="Recommandé · check_plan.py" }
--8<-- "workplace-engineer/09-terraform-groups/fr/check_plan.py"
```

Un renommage de clé dans `local.teams` apparaît dans le plan comme une destruction suivie d'une création : c'est exactement ce que le contrôle doit attraper, puisque la destruction retire l'accès de toute l'équipe le temps de l'application. Pour renommer, j'utilise un bloc `moved`.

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

<div class="exec-run" data-exercise="workplace-engineer/09-terraform-groups"></div>

**À relire** : [La configuration dans Git](../../knowledge/workplace.md#la-configuration-dans-git), [Groupes, rôles et revues d'accès](../../knowledge/workplace.md#groupes-roles-et-revues-dacces), [Gestionnaires de secrets](../../knowledge/securite.md#gestionnaires-de-secrets-pour-les-machines-et-pour-les-humains), [Modéliser les droits : RBAC](../../knowledge/securite.md#modeliser-les-droits-rbac-abac-rebac)

## Exercice 10. Durcir un tenant Google Workspace hérité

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

**À relire** : [Google Workspace en profondeur](../../knowledge/workplace.md#google-workspace-en-profondeur), [Gmail : authentifier le domaine](../../knowledge/workplace.md#gmail-authentifier-le-domaine-et-bloquer-lhameconnage), [Vault](../../knowledge/workplace.md#vault-conservation-et-conservation-legale), [Applications tierces, accès contextuel et centre d'alertes](../../knowledge/workplace.md#applications-tierces-acces-contextuel-et-centre-dalertes)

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
