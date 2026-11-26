# Reporting réglementaire

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : data analyst en contrôle de la donnée réglementaire, analyste reporting réglementaire, business analyst en finance de marché, data engineer qui alimente les rapports, QA d'une application de reporting, chargé de conformité.
    - **Usages** : je prépare un entretien pour une équipe de contrôle du reporting EMIR ou MiFIR et je veux le vocabulaire et les ordres de grandeur ; un contrôle est en échec ce matin et je dois dire si l'anomalie est grave pour le régulateur ; je reçois des rejets du référentiel central et je veux comprendre d'où ils viennent ; je dois expliquer à une équipe IT pourquoi un champ mal rempli compte autant qu'un rapport manquant.

Une banque qui achète ou vend des produits financiers doit le déclarer à ses autorités de contrôle, transaction par transaction, souvent dès le lendemain. Cette page explique pourquoi ces rapports existent, quels sont les principaux régimes européens, comment un rapport part du système de négociation jusqu'au régulateur, ce qui le fait rejeter, et comment juger la gravité d'une anomalie. La banque `my-bank`, ses applications (`trade-store`, la base des transactions ; `report-builder`, qui fabrique les rapports ; `ctrl-hub`, l'outil de contrôle) et tous les chiffres sont des exemples inventés. Les contrôles eux-mêmes (dimensions de la qualité, réconciliation, cause racine, pandas) sont dans [Contrôler la qualité de la donnée](donnees-decision.md#controler-la-qualite-de-la-donnee).

!!! info "État établi en novembre 2026"
    Les régimes de reporting changent souvent (révisions, nouvelles normes techniques, nouveaux formats). Les dates, nombres de champs et délais de cette page sont ceux que j'ai relevés en novembre 2026, plusieurs sont marqués « à vérifier » : je vérifie toujours le texte en vigueur et les questions-réponses de l'autorité avant de m'appuyer dessus.

## Vocabulaire

**<span class="term" data-term="regulatory-reporting">Reporting réglementaire</span>** : les rapports qu'une entreprise financière doit envoyer à ses autorités de contrôle. Le **reporting transactionnel** en est la partie la plus volumineuse : une ligne par transaction (un swap, une obligation achetée, un prêt de titres), avec des dizaines de champs.

**<span class="term" data-term="competent-authority">Autorité compétente</span>** : l'organisme public qui contrôle une entreprise et reçoit certains rapports. En France, l'AMF (Autorité des marchés financiers) pour les marchés, l'ACPR et la Banque de France pour les banques ; au Royaume-Uni, la FCA ; au niveau européen, l'ESMA (Autorité européenne des marchés financiers) coordonne et écrit les normes techniques, la BCE collecte certaines statistiques.

**<span class="term" data-term="trade-repository">Référentiel central</span>** (trade repository, TR) : une société agréée qui reçoit les déclarations de dérivés ou de financements de titres, les vérifie, et les met à disposition des régulateurs. Exemples publics : DTCC, REGIS-TR (liste des référentiels agréés à vérifier sur le site de l'ESMA).

**ARM** (Approved Reporting Mechanism, mécanisme de déclaration agréé) : un intermédiaire agréé qui transmet les déclarations de transactions MiFIR à l'autorité, à la place de la banque.

**<span class="term" data-term="lei">LEI</span>** (Legal Entity Identifier, norme ISO 17442) : un code de 20 caractères qui identifie une entité juridique (la banque, son client, un fonds) partout dans le monde. Il doit être renouvelé chaque année : un LEI « expiré » (statut LAPSED) fait rejeter des déclarations.

**<span class="term" data-term="uti">UTI</span>** (Unique Transaction Identifier) : l'identifiant unique d'une transaction déclarée, partagé par les deux contreparties pour que le régulateur puisse rapprocher leurs deux déclarations. **UPI** (Unique Product Identifier, norme ISO 4914) : l'identifiant du type de produit dérivé. **ISIN** (ISO 6166) : l'identifiant d'un titre ou d'un instrument coté.

**ACK / NACK** : l'accusé de réception que renvoie le référentiel ou l'autorité. ACK, la déclaration est acceptée ; NACK, elle est rejetée, avec un code d'erreur. Une déclaration rejetée n'existe pas pour le régulateur : elle compte comme non déclarée tant qu'elle n'est pas corrigée et renvoyée.

**T+1** : le jour ouvré qui suit la transaction. « Déclarer en T+1 », c'est envoyer au plus tard le lendemain de la conclusion.

**<span class="term" data-term="sli">SLI</span>** (Service Level Indicator) : l'indicateur que je mesure vraiment, par exemple la part des transactions déclarées à temps et acceptées du premier coup. **<span class="term" data-term="slo">SLO</span>** (Service Level Objective) : la cible interne que l'équipe se fixe sur cet indicateur, par exemple 99,5 %. **<span class="term" data-term="sla">SLA</span>** (Service Level Agreement) : la promesse écrite dans un contrat, avec une pénalité. Ici, l'obligation vient de la loi, pas d'un contrat : un SLA n'existe qu'entre la banque et un prestataire (un ARM, un éditeur) ou un client pour qui elle déclare.

!!! noob "As noob"
    Le reporting transactionnel, c'est le ticket de caisse que chaque magasin enverrait chaque soir au fisc, ligne par ligne, avec le nom de chaque client. Si une ligne manque, si un prix est faux ou si le client est mal identifié, le fisc ne voit pas la vraie activité du magasin. La phrase à retenir : **le régulateur ne voit le marché qu'à travers ces lignes, donc une ligne fausse est un trou dans sa vision, pas un simple détail.**

## Pourquoi ces rapports existent

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

En 2008, quand la banque Lehman Brothers fait faillite, les régulateurs ne savent pas qui lui doit quoi sur les marchés de dérivés de gré à gré : ces contrats se négociaient directement entre banques, sans registre central. En septembre 2009, le G20 de Pittsburgh décide que tous les contrats dérivés de gré à gré devront être déclarés à des référentiels centraux. L'Europe le traduit par EMIR (2012), puis étend la logique à d'autres marchés : les transactions sur titres (MiFIR), les financements de titres (SFTR), le marché monétaire (MMSR).

**Pourquoi c'est utile au régulateur** : repérer une accumulation de risque chez un acteur, détecter un abus de marché (un délit d'initié se voit dans les transactions juste avant une annonce), calculer des statistiques pour la politique monétaire. **Ce que ça coûte à la banque** : des équipes, des applications, des contrôles, et des amendes quand les rapports sont faux, incomplets ou en retard.

**Risques.** Quand une banque déclare mal, le régulateur peut ouvrir une enquête, exiger de redéclarer des années de transactions et infliger une amende ; en 2019, la FCA a ainsi sanctionné une grande banque d'investissement de plus de 34 millions de livres pour des déclarations MiFID erronées ou manquantes sur environ 220 millions de transactions [À prendre avec précaution : chiffres lus dans la presse et le communiqué de la FCA de mars 2019, à vérifier à la source]. Le coût d'une redéclaration massive dépasse souvent celui de l'amende : je préfère détecter l'erreur le lendemain plutôt qu'au contrôle du régulateur.

:material-book-open-variant: Doc de référence : [ESMA, EMIR Reporting](https://www.esma.europa.eu/data-reporting/emir-reporting) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | l'équipe connaît les régimes auxquels la banque est soumise et qui en répond, même si la liste vit dans un tableur |
    | N2 | chaque régime a un propriétaire, un inventaire des flux qui l'alimentent et des contrôles quotidiens automatisés |
    | N3 | une anomalie grave déclenche seule l'alerte, le ticket et la notification au responsable, sans attendre qu'un analyste la repère |
    | N4 | l'équipe suit le taux d'acceptation et le stock d'anomalies par régime, et investit d'abord là où les erreurs coûtent le plus |

    **Je mesure** : le taux de déclarations acceptées du premier coup par régime, lu dans les retours du référentiel ; le nombre d'anomalies ouvertes de plus de 30 jours, lu dans l'outil de suivi.

## Les principaux régimes

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026 ; dates et nombres de champs à vérifier dans les textes en vigueur">Valable · 11/2026</span>

J'ai besoin de savoir, pour chaque régime, quoi déclarer, à qui, dans quel délai, et qui déclare : c'est ce qui dit si une anomalie touche une obligation légale.

| Régime | Ce qu'on déclare | À qui | Délai | Depuis |
|---|---|---|---|---|
| EMIR (règlement UE 648/2012) et EMIR Refit | les contrats dérivés, de gré à gré et cotés, et leurs mises à jour (valorisation, marges) | un référentiel central | T+1 | 2014 ; nouvelles normes techniques et format ISO 20022 depuis le 29 avril 2024 (à vérifier) |
| MiFID II / MiFIR (règlement UE 600/2014, article 26) | les transactions sur instruments financiers admis à la négociation (actions, obligations, dérivés cotés) | l'autorité compétente, souvent via un ARM | T+1 | 3 janvier 2018 |
| SFTR (règlement UE 2015/2365) | les opérations de financement sur titres : pensions (repos), prêts et emprunts de titres, achats-reventes | un référentiel central | T+1 | 2020 pour les banques (à vérifier) |
| MMSR (règlement BCE 1333/2014) | les transactions du marché monétaire des plus grandes banques de la zone euro (emprunts, prêts, swaps de change courts) | la banque centrale nationale, pour la BCE | chaque jour, le lendemain matin | 2016 (à vérifier) |
| UK EMIR, UK MiFIR, SMMD | les équivalents britanniques depuis le Brexit, et les données du marché monétaire en livre sterling | la FCA, la Banque d'Angleterre | T+1 en général | UK EMIR Refit depuis le 30 septembre 2024 (à vérifier) |
| Dodd-Frank (États-Unis), règles canadiennes | les swaps, déclarés à des référentiels américains (SDR) ou selon les règles des provinces canadiennes | CFTC, SEC, autorités provinciales | selon la règle, souvent en temps quasi réel | 2012 environ (à vérifier) |

Trois différences qui reviennent en entretien :

- **double ou simple déclaration** : sous EMIR et SFTR, les deux contreparties déclarent (ou l'une pour l'autre, par délégation), et les référentiels rapprochent les deux déclarations par l'UTI ; sous MiFIR, chaque entreprise d'investissement déclare sa propre exécution ;
- **flux ou stock** : MiFIR déclare des exécutions (un événement), EMIR suit un contrat vivant pendant toute sa durée (conclusion, modifications, valorisation chaque jour, fin) ;
- **destinataire** : un référentiel privé agréé (EMIR, SFTR) ou directement l'autorité (MiFIR, MMSR).

:material-book-open-variant: Doc de référence : [ESMA, MiFIR Reporting](https://www.esma.europa.eu/data-reporting/mifir-reporting) (consultée en novembre 2026) ; [ESMA, SFTR Reporting](https://www.esma.europa.eu/data-reporting/sftr-reporting) (consultée en novembre 2026) ; [BCE, Money market statistics](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/money_market/html/index.en.html) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | chaque analyste sait sur quels régimes il travaille et où lire le texte de référence |
    | N2 | une table relie chaque champ déclaré à son régime, sa règle de validation et sa source dans les systèmes de la banque |
    | N3 | un changement de norme technique publié par l'ESMA déclenche automatiquement l'analyse d'impact des champs touchés |
    | N4 | l'équipe compare ses taux de rejet par régime d'un trimestre à l'autre et priorise les régimes où ils montent |

    **Je mesure** : la part des champs déclarés qui ont une source et une règle documentées, lue dans le dictionnaire de données ; le délai entre la publication d'une nouvelle norme et l'analyse d'impact terminée.

## La chaîne d'un rapport transactionnel

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Quand un contrôle échoue, je dois savoir à quel maillon l'erreur est née. Un rapport passe par cinq étapes, et chacune a ses erreurs typiques :

```mermaid
flowchart LR
    FO["Front office<br/>le trader saisit le swap"] --> TS[("trade-store<br/>base des transactions")]
    REF[("Données de référence<br/>LEI, ISIN, clients")] --> RB
    TS --> RB["report-builder<br/>enrichissement et mapping"]
    RB --> VAL{"Validation interne<br/>règles du régulateur"}
    VAL -- "ok" --> TR["Référentiel central<br/>ou ARM"]
    VAL -- "rejet interne" --> Q["File d'anomalies"]
    TR -- "ACK" --> REG["Régulateur"]
    TR -- "NACK" --> Q
    TR -- "rapport de rapprochement" --> RECON["Réconciliation<br/>avec l'autre contrepartie"]
    RECON --> Q
```

| Étape | Ce qui se passe | Erreur typique | Ce que voit le contrôle |
|---|---|---|---|
| saisie (sourcing) | le trader ou un système de négociation enregistre la transaction | une transaction saisie dans un système que le reporting ne lit pas | une transaction présente dans la source et absente du rapport |
| enrichissement | on ajoute les données de référence : LEI du client, ISIN, devise | le client n'a pas de LEI, ou son LEI a expiré | un champ obligatoire vide, un rejet du référentiel |
| mapping | chaque champ interne est traduit en champ réglementaire | une nouvelle valeur interne (un nouveau type de produit) tombe dans une valeur par défaut | une répartition anormale des valeurs d'un champ |
| transformation | calculs : notionnel, conversion de devise, horodatage en UTC | un montant multiplié deux fois, une heure locale prise pour une heure UTC | un écart de montant ou d'horodatage avec la source |
| envoi et retour | fichier envoyé, accusé reçu | un fichier non envoyé, un NACK non traité | un écart entre envoyé et accepté |

Un exemple de journée, pour un swap conclu le lundi :

``` { .text .ex-illus title="Illustration" }
lundi    15:42  le trader conclut un swap de taux avec le client « fonds-alpha »
lundi    15:43  trade-store enregistre la transaction T-88213
lundi    22:00  report-builder enrichit (LEI, UPI) et construit la déclaration EMIR
lundi    23:30  ctrl-hub lance les contrôles : complétude, formats, valeurs autorisées
mardi    01:00  envoi du fichier au référentiel central
mardi    06:00  retour : 12 480 ACK, 37 NACK (dont 21 « LEI de contrepartie expiré »)
mardi    09:00  l'analyste ouvre les anomalies, corrige ce qui peut l'être et renvoie avant la fin de T+1
```

**Quand** je lis cette chaîne : à chaque contrôle en échec, pour remonter de l'endroit où l'erreur se voit à celui où elle est née. **Pourquoi** : corriger le rapport à la main règle la journée, corriger le maillon fautif règle toutes les suivantes. **Comment** : je prends une transaction en erreur et je compare sa valeur à chaque étape (source, après enrichissement, après mapping, fichier envoyé), comme dans [Enquêter sur une anomalie](donnees-decision.md#enqueter-sur-une-anomalie-la-cause-racine).

**Risques.** Si chaque maillon appartient à une équipe différente sans <span class="term" data-term="data-lineage">lignage</span> documenté, une enquête prend des jours : je garde une carte des flux à jour, avec le propriétaire de chaque étape.

:material-book-open-variant: Doc de référence : [ESMA, EMIR Reporting](https://www.esma.europa.eu/data-reporting/emir-reporting) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | l'équipe sait dessiner la chaîne au tableau et nommer le propriétaire de chaque étape |
    | N2 | le lignage de chaque champ déclaré est documenté et des contrôles automatiques tournent après chaque étape |
    | N3 | une étape en erreur bloque l'envoi des lignes touchées et ouvre l'anomalie chez le propriétaire, sans tri manuel |
    | N4 | l'équipe compte les anomalies par étape d'origine et corrige d'abord l'étape qui en produit le plus |

    **Je mesure** : la répartition des anomalies du mois par étape d'origine (sourcing, enrichissement, mapping, transformation, envoi), lue dans l'outil de suivi ; le temps moyen pour trouver l'étape fautive.

## Les identifiants qui font tomber les rapports

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Une grande partie des rejets vient des identifiants : un LEI absent, mal formé ou expiré, un UTI différent de celui de la contrepartie, un ISIN inconnu. Je les contrôle avant l'envoi plutôt que d'attendre le NACK.

Le LEI a une forme vérifiable : 20 caractères, les deux derniers sont une clé de contrôle calculée selon ISO 7064 (MOD 97-10, la même méthode que l'IBAN). Je convertis les lettres en nombres (A = 10, B = 11, jusqu'à Z = 35) et le grand nombre obtenu doit donner un reste de 1 quand je le divise par 97.

À éviter : vérifier seulement la longueur. Un LEI avec un caractère mal recopié passe ce contrôle, la déclaration part et revient en NACK le lendemain, ce qui consomme le délai T+1.

``` { .python .ex-bad title="À éviter" }
# À éviter : la longueur seule laisse passer une faute de frappe
def is_valid_lei(lei: str) -> bool:
    return len(lei) == 20
```

``` { .python .ex-good title="Recommandé · lei.py" }
"""Check the format and the ISO 7064 MOD 97-10 check digits of a LEI."""

import re

LEI_PATTERN = re.compile(r"^[A-Z0-9]{18}[0-9]{2}$")
MOD = 97
EXPECTED_REMAINDER = 1


# Bien : format, puis clé de contrôle, comme le fait le référentiel
def is_valid_lei(lei: str) -> bool:
    """Return True when the LEI has the right shape and valid check digits."""
    if not LEI_PATTERN.match(lei):
        return False
    digits = "".join(str(int(char, 36)) for char in lei)
    return int(digits) % MOD == EXPECTED_REMAINDER
```

La clé de contrôle ne dit pas que le LEI existe ni qu'il est valide aujourd'hui : je croise aussi avec le fichier public de la GLEIF (la fondation qui gère les LEI), mis à jour plusieurs fois par jour, pour vérifier le statut (ISSUED ou LAPSED).

| Identifiant | Ce qui le fait rejeter | Contrôle avant envoi |
|---|---|---|
| LEI | absent, mal formé, expiré, ou celui de la maison mère au lieu de la filiale | format et clé, statut dans le fichier GLEIF, rapprochement avec la fiche client |
| UTI | différent de celui de la contrepartie, ou réutilisé pour une autre transaction | unicité dans le stock, règle de génération partagée avec la contrepartie |
| ISIN, UPI | inconnu de la base de référence de l'ESMA ou de l'ANNA DSB (qui attribue les UPI) | présence dans la base de référence du jour |
| horodatage | heure locale déclarée comme UTC, précision insuffisante | fuseau explicite, comparaison avec l'heure de la source |

:material-book-open-variant: Doc de référence : [GLEIF, Introducing the Legal Entity Identifier](https://www.gleif.org/en/about-lei/introducing-the-legal-entity-identifier-lei) (consultée en novembre 2026) ; [GLEIF, Golden Copy](https://www.gleif.org/en/lei-data/gleif-golden-copy) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | un analyste vérifie à la main les LEI des rejets du jour |
    | N2 | format, clé et statut des LEI sont contrôlés automatiquement avant chaque envoi |
    | N3 | un LEI qui expire dans 30 jours déclenche seul une relance du client par l'équipe en charge des données client |
    | N4 | l'équipe suit le nombre de rejets dus aux identifiants et la part de clients au LEI expiré, et les fait baisser chaque trimestre |

    **Je mesure** : la part des NACK dus à un identifiant, lue dans les retours du référentiel ; le nombre de clients actifs au LEI expiré, lu dans la base de référence croisée avec le fichier GLEIF.

## Rejets, corrections et déclarations tardives

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026 ; codes d'action à vérifier dans les normes techniques">Valable · 11/2026</span>

Une erreur découverte ne se corrige pas en modifiant une ligne dans une base : il faut envoyer au régulateur un nouveau message qui dit quoi faire de l'ancien. Sous EMIR Refit, chaque déclaration porte un **type d'action** : par exemple `NEWT` (nouvelle transaction), `MODI` (modification du contrat), `CORR` (correction d'une erreur de déclaration), `TERM` (fin anticipée), `EROR` (déclaration faite par erreur), `REVI` (réactivation), `VALU` (valorisation) (liste complète et règles dans les normes techniques de 2022, à vérifier). Sous MiFIR, on annule la déclaration fautive et on en envoie une nouvelle.

| Situation | Ce que je fais | Pourquoi |
|---|---|---|
| un NACK reçu ce matin pour une transaction d'hier | je corrige la donnée à la source si possible, puis je renvoie avant la fin du délai | une déclaration rejetée compte comme non déclarée |
| une erreur de champ découverte sur des déclarations acceptées depuis trois mois | je corrige à la source, puis j'envoie des corrections (`CORR` sous EMIR, annulation et nouvelle déclaration sous MiFIR) pour tout l'historique touché | le régulateur doit voir la bonne valeur, y compris sur le passé |
| une population entière jamais déclarée | je la déclare en rattrapage, et j'évalue avec la conformité s'il faut prévenir l'autorité | l'oubli est souvent plus grave que l'erreur de champ |
| une déclaration envoyée pour une transaction qui n'existe pas | je l'annule (`EROR` sous EMIR) | une fausse transaction fausse la vision du régulateur |

Sous EMIR Refit, une contrepartie doit prévenir son autorité compétente des erreurs et omissions significatives, avec un formulaire type fourni par l'ESMA (seuils et modalités à vérifier dans les orientations de l'ESMA sur le reporting EMIR). Ce n'est pas l'analyste qui décide seul : il qualifie l'anomalie, la conformité décide de la notification.

!!! noob "As noob"
    Corriger une déclaration, c'est comme corriger une facture déjà envoyée : je ne gomme pas l'ancienne, j'envoie un avoir et une nouvelle facture, pour que le client garde la trace des deux. La phrase à retenir : **on ne réécrit pas l'histoire chez le régulateur, on lui envoie un message qui corrige l'ancien.**

**Risques.** Corriger le rapport sans corriger la source fait revenir l'erreur le lendemain, et chaque nouvelle journée s'ajoute au stock à redéclarer. Corriger en masse sans contrôle peut créer une seconde erreur, plus grosse que la première : je teste la correction sur un petit lot, je vérifie les ACK, puis j'élargis.

:material-book-open-variant: Doc de référence : [ESMA, Questions and Answers](https://www.esma.europa.eu/questions-and-answers) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les NACK sont lus chaque matin et renvoyés à la main |
    | N2 | chaque NACK ouvre une anomalie classée par code d'erreur, et les corrections historiques suivent une procédure écrite |
    | N3 | les rejets dus à une cause connue (LEI expiré, valeur par défaut) sont corrigés et renvoyés sans intervention humaine |
    | N4 | l'équipe suit le délai de correction des rejets et le volume redéclaré par trimestre, et vise la baisse des deux |

    **Je mesure** : la part des NACK corrigés et renvoyés dans le délai, lue dans les retours du référentiel ; le nombre de transactions redéclarées sur le trimestre.

## Évaluer l'impact d'une anomalie

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le matin, j'ai souvent plus d'anomalies que de temps. Je dois dire vite lesquelles comptent pour le régulateur et lesquelles peuvent attendre. Je ne juge pas au nombre de lignes : 3 transactions jamais déclarées peuvent compter plus que 3 000 avec une heure arrondie.

Je qualifie chaque anomalie sur six questions :

| Question | Moins grave | Plus grave |
|---|---|---|
| quelle obligation ? | un champ facultatif | un champ obligatoire, ou une transaction absente |
| quel champ ? | un champ descriptif | un champ qui change la lecture du risque : notionnel, contrepartie, sens (achat ou vente), prix |
| combien ? | quelques lignes | une population entière, un produit, un client |
| depuis quand ? | depuis hier | depuis des mois, donc un historique à redéclarer |
| déjà envoyé ? | bloqué avant l'envoi | accepté par le régulateur avec une valeur fausse |
| ça continue ? | cas isolé, cause corrigée | cause active, le stock grossit chaque jour |

Puis je classe :

``` { .text .ex-illus title="Illustration · qualification de trois anomalies du jour" }
A-1041  21 NACK « LEI expiré » sur fonds-alpha, depuis hier, cause connue
        impact : moyen, délai T+1 encore tenable      priorité : aujourd'hui, relance du client
A-1042  3 400 swaps avec un notionnel en milliers au lieu d'unités, depuis le 2 juin
        impact : fort, champ clé, acceptés, historique  priorité : immédiate, conformité prévenue
A-1043  heure d'exécution arrondie à la seconde au lieu de la milliseconde, 800 lignes
        impact : faible à moyen selon le régime         priorité : plan d'action, cette semaine
```

**Quand** : à chaque anomalie nouvelle, avant de chercher la cause en détail. **Pourquoi** : sans grille, je traite les anomalies dans l'ordre d'arrivée, et la plus grave attend derrière les plus bruyantes. **Comment** : les six questions, une priorité, et une phrase d'impact écrite pour un non-spécialiste (« depuis le 2 juin, le régulateur voit nos swaps mille fois plus petits qu'en réalité »).

**Risques.** Sous-qualifier une anomalie pour éviter une notification expose la banque bien plus qu'une notification faite à temps. Sur-qualifier tout en « critique » épuise les équipes IT, qui ne savent plus quoi traiter d'abord : je garde la priorité maximale pour ce qui touche un champ clé déjà envoyé.

:material-book-open-variant: Doc de référence : [BCBS 239, Principles for effective risk data aggregation and risk reporting](https://www.bis.org/publ/bcbs239.htm) (Comité de Bâle, janvier 2013)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | chaque analyste juge la gravité à sa façon, à l'expérience |
    | N2 | une grille écrite qualifie chaque anomalie, et la qualification est enregistrée dans le ticket |
    | N3 | l'outil de contrôle propose la qualification à partir du champ, du volume et de l'ancienneté, et l'analyste la valide |
    | N4 | l'équipe vérifie après coup si ses qualifications étaient justes (anomalies sous-estimées) et ajuste la grille |

    **Je mesure** : le délai entre la détection d'une anomalie grave et la conformité prévenue, lu dans les tickets ; le nombre d'anomalies requalifiées à la hausse après enquête.

## Le dispositif de contrôle

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le régulateur attend de la banque qu'elle prouve la qualité de ses rapports, pas seulement qu'elle les envoie. Les principes BCBS 239 du Comité de Bâle (janvier 2013) demandent des données de risque exactes, complètes, à temps et adaptables, et une gouvernance qui le démontre ; les orientations de l'ESMA sur EMIR demandent aussi des contrôles de qualité des données déclarées (à vérifier dans le texte en vigueur).

Concrètement, une équipe de contrôle de la donnée réglementaire tient trois types de contrôles :

| Type | Question | Exemple |
|---|---|---|
| complétude | tout ce qui devait être déclaré l'a-t-il été ? | chaque transaction éligible de `trade-store` a une déclaration acceptée |
| exactitude | ce qui est déclaré est-il juste ? | le notionnel déclaré égale le notionnel de la source, à la tolérance d'arrondi près |
| ponctualité | est-ce arrivé à temps ? | la déclaration est acceptée avant la fin de T+1 |

S'ajoutent les contrôles de format et de cohérence (une date de fin après la date de début), et la réconciliation avec la contrepartie sous EMIR et SFTR. Comment concevoir, écrire et recetter ces contrôles : [Contrôler la qualité de la donnée](donnees-decision.md#controler-la-qualite-de-la-donnee) et [Expression de besoin et recette](conception-tests.md#expression-de-besoin-et-recette).

**Risques.** Un dispositif qui empile des centaines de contrôles bruyants noie les vraies anomalies : je retire ou je réécris un contrôle qui ne produit que des faux positifs. Un dispositif où l'équipe de contrôle corrige elle-même les données à la main cache la cause : la correction pérenne revient à l'équipe propriétaire du maillon fautif.

:material-book-open-variant: Doc de référence : [BCBS 239](https://www.bis.org/publ/bcbs239.htm) (Comité de Bâle, janvier 2013)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | des requêtes de contrôle existent et un analyste les lance chaque matin |
    | N2 | les contrôles tournent seuls chaque jour dans un outil, avec un propriétaire, un seuil et une gravité |
    | N3 | un contrôle grave en échec bloque l'envoi des lignes touchées ou les met en attente |
    | N4 | l'équipe suit pour chaque contrôle son taux de faux positifs et les anomalies qu'il a trouvées, et retire ceux qui ne servent pas |

    **Je mesure** : la part des anomalies trouvées par nos contrôles plutôt que par le référentiel ou le régulateur, lue dans l'outil de suivi ; le taux de faux positifs par contrôle.

## Calculs exacts et rapports rejouables

Un rapport réglementaire est déterministe deux fois : chaque montant doit être **exact** au centime selon une règle d'arrondi écrite, et un rapport envoyé il y a un an doit pouvoir être **recalculé à l'identique** quand un auditeur le demande. Le socle (graine, horloge, ordre) est dans [Déterminisme](determinisme.md) ; voici ce qui est propre aux chiffres réglementaires.

### Montants exacts : décimaux et règle d'arrondi

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Je calcule le montant notionnel d'une position en flottants : `0.1 + 0.2` vaut `0.30000000000000004`, et une somme de milliers de transactions finit par s'écarter d'un centime de la valeur que calcule la contrepartie. Les deux rapports ne se rapprochent plus, et le rapprochement du référentiel central signale un écart. Un nombre à virgule flottante est stocké en base 2 : la plupart des montants décimaux n'ont pas de représentation exacte. Un <span class="term" data-term="decimal-arithmetic">nombre décimal</span> (type `Decimal` en Python, `BigDecimal` en Java, `NUMERIC` en SQL) stocke le montant en base 10, exactement comme il est écrit.

``` { .python .ex-bad title="À éviter" }
# À éviter : flottants et arrondi implicite, 2.675 devient 2.67 parce que 2.675 n'existe pas en base 2
fee = 2.675
print(round(fee, 2))  # 2.67
```

``` { .python .ex-good title="Recommandé" }
# Bien : montant en décimal construit depuis une chaîne, règle d'arrondi nommée et appliquée une seule fois
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
fee = Decimal("2.675")
print(fee.quantize(CENT, rounding=ROUND_HALF_UP))  # 2.68
```

La règle d'arrondi n'est pas un détail technique : arrondi « au plus proche, moitié vers le haut » (`ROUND_HALF_UP`) ou « moitié vers le pair », dit arrondi du banquier (`ROUND_HALF_EVEN`, qui donne `2.66` pour `2.665`), et le moment où j'arrondis (chaque ligne puis la somme, ou la somme seulement) changent le total. Je prends la règle dans le texte du régime ou de la spécification de validation, je l'écris dans le code sous un nom explicite, et je la teste sur ses valeurs limites.

**Risques.** Un `Decimal(2.675)` construit depuis un flottant garde l'erreur du flottant : je construis toujours depuis une chaîne ou un entier. Une conversion en flottant cachée (une bibliothèque de dataframes, un export JSON) réintroduit l'écart : je teste le montant à la sortie du fichier, pas seulement dans le calcul.

:material-book-open-variant: Doc de référence : [Python, decimal, Decimal fixed-point and floating-point arithmetic](https://docs.python.org/3/library/decimal.html) (consultée en novembre 2026)
{ .doc-ref }

### Recalculer un rapport passé à l'identique

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un auditeur me demande en novembre de justifier le rapport du 31 mars, envoyé le 1er avril. Si je relance le calcul aujourd'hui, il lit les référentiels d'aujourd'hui : un LEI a changé de statut en juin, un taux de change a été corrigé en mai. Le total ne correspond plus au fichier envoyé, et je ne peux plus prouver d'où il venait. Le recalcul demande deux dates : la date **à laquelle** les faits s'appliquent (le 31 mars) et la date **à laquelle** je les connaissais (le 1er avril). C'est le modèle <span class="term" data-term="bitemporal-data">bitemporel</span>.

``` { .sql .ex-bad title="À éviter" }
-- À éviter : le référentiel d'aujourd'hui, le recalcul du rapport de mars change avec le temps
SELECT t.uti, t.notional, c.lei_status
FROM trades t JOIN counterparties c ON c.lei = t.counterparty_lei
WHERE t.trade_date <= DATE '2026-03-31';
```

``` { .sql .ex-good title="Recommandé" }
-- Bien : la version du référentiel valable le 31 mars, telle qu'elle était connue à l'envoi du 1er avril
SELECT t.uti, t.notional, c.lei_status
FROM trades t JOIN counterparties_history c
  ON c.lei = t.counterparty_lei
 AND c.valid_from <= DATE '2026-03-31' AND DATE '2026-03-31' < c.valid_to
 AND c.recorded_at <= TIMESTAMP '2026-04-01 06:00:00'
 AND (c.superseded_at IS NULL OR c.superseded_at > TIMESTAMP '2026-04-01 06:00:00')
WHERE t.trade_date <= DATE '2026-03-31';
```

Avec chaque rapport envoyé, je garde aussi la version du code qui l'a produit et une empreinte (SHA-256) du fichier. Le fichier lui-même est généré de façon déterministe : lignes triées sur une clé unique (l'UTI), format des nombres et des dates fixé, aucune heure de génération dans le contenu. Le recalcul est validé quand il redonne la même empreinte.

**Quand.** Tout rapport qu'un régulateur ou un auditeur peut demander de justifier, et toute correction d'un rapport passé. **Pourquoi.** Je peux prouver d'où vient chaque chiffre déclaré, et une correction ultérieure se calcule sur la bonne base. **Risques.** L'historique bitemporel coûte en stockage et complique chaque requête : je le réserve aux référentiels qui entrent dans un rapport, et je cache la complexité dans des vues « au » (as-of) testées.

:material-book-open-variant: Doc de référence : [Martin Fowler, Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html) (2021) ; [Comité de Bâle, BCBS 239, Principles for effective risk data aggregation and risk reporting](https://www.bis.org/publ/bcbs239.htm) (janvier 2013)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les montants sont en décimaux et la règle d'arrondi est connue, mais un rapport passé se recalcule à la main, sans garantie |
    | N2 | la règle d'arrondi est écrite dans le code et testée ; les référentiels utilisés dans les rapports sont historisés ; chaque rapport envoyé garde sa version de code et son empreinte |
    | N3 | un job recalcule régulièrement un échantillon de rapports passés et compare l'empreinte au fichier envoyé, sans intervention |
    | N4 | l'équipe suit les écarts d'arrondi signalés par les contreparties ou le référentiel central et les recalculs qui ne redonnent pas la même empreinte, et vise zéro |

    **Je mesure** : la part des rapports passés dont le recalcul redonne la même empreinte, lue dans le job de contrôle ; le nombre d'écarts d'arrondi au rapprochement, par mois.

## Mesurer le succès

Je sais que le dispositif marche quand les erreurs sont trouvées par nous, tôt, et corrigées à la source. Avant de changer quelque chose (un nouveau contrôle, une correction de mapping), je note une **base** sur un mois : par exemple le taux d'acceptation du premier coup et le nombre d'anomalies trouvées par le référentiel plutôt que par nos contrôles. Je reprends **la même mesure** le mois suivant. La **métrique garde-fou** est le taux de faux positifs : un contrôle qui trouve plus d'anomalies en criant au loup tous les jours n'est pas un progrès.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| montants exacts et rapports rejouables ([Calculs exacts et rapports rejouables](#calculs-exacts-et-rapports-rejouables)) | part des rapports passés dont le recalcul redonne la même empreinte | 100 % sur l'échantillon contrôlé | sans objet entre la banque et le régulateur : l'obligation est réglementaire, pas contractuelle |
| contrôles avant envoi | part des déclarations acceptées du premier coup | au moins 99,5 % [À prendre avec précaution : valeur d'exemple, selon le régime et le volume] | sans objet : l'obligation vient de la loi, pas d'un contrat |
| contrôle de complétude | part des transactions éligibles déclarées et acceptées en T+1 | au moins 99,9 % [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| traitement des NACK | part des rejets corrigés et renvoyés dans le délai | au moins 95 % [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |
| délégation de déclaration pour un client | part des déclarations du client envoyées à temps | au moins 99,5 % | selon le contrat de délégation signé avec le client |
| ARM ou prestataire de transmission | disponibilité du service de transmission | au moins 99,9 % | selon le contrat du prestataire, avec pénalités |
| plans de remédiation | anomalies graves ouvertes depuis plus de 30 jours | aucune [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Corriger le rapport, pas la source** : je modifie la valeur dans le fichier avant l'envoi. | L'erreur revient le lendemain, et personne ne corrige le maillon fautif. | Je remonte la chaîne jusqu'à l'étape fautive et je fais corriger là ([La chaîne d'un rapport](#la-chaine-dun-rapport-transactionnel)). |
| **Oublier ce qui manque** : je contrôle les champs des déclarations envoyées, jamais ce qui n'a pas été envoyé. | Une population entière manque pendant des mois sans qu'aucun contrôle ne s'allume. | Un contrôle de complétude part de la source, pas du rapport ([Le dispositif de contrôle](#le-dispositif-de-controle)). |
| **Croire à l'ACK** : une déclaration acceptée me semble juste. | Le référentiel vérifie le format, pas la vérité : un notionnel mille fois trop petit passe. | Je contrôle l'exactitude contre la source, en plus des rejets ([Le dispositif de contrôle](#le-dispositif-de-controle)). |
| **Juger au volume** : je traite d'abord l'anomalie qui touche le plus de lignes. | Trois transactions jamais déclarées attendent derrière une heure arrondie. | Les six questions de qualification ([Évaluer l'impact](#evaluer-limpact-dune-anomalie)). |
| **Décider seul de la notification** : je juge qu'une erreur ancienne « n'est pas grave ». | La banque découvre plus tard qu'elle aurait dû prévenir l'autorité. | Je qualifie et je documente, la conformité décide ([Rejets, corrections](#rejets-corrections-et-declarations-tardives)). |
| **Vérifier la longueur d'un LEI** : je contrôle 20 caractères et rien d'autre. | Une faute de frappe part et revient en NACK le lendemain. | Format, clé de contrôle et statut GLEIF ([Les identifiants](#les-identifiants-qui-font-tomber-les-rapports)). |
| **Corriger en masse d'un coup** : j'envoie 50 000 corrections sans essai. | Une erreur dans la correction crée une seconde anomalie, plus grosse. | Un petit lot, vérification des ACK, puis le reste ([Rejets, corrections](#rejets-corrections-et-declarations-tardives)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Un auditeur te demande de justifier un rapport envoyé il y a six mois : que fais-tu ? » Pour répondre : je recalcule avec les référentiels tels qu'ils étaient connus à la date d'envoi (bitemporel), avec la version du code de l'époque, et je compare l'empreinte au fichier envoyé ; les montants sont en décimaux avec une règle d'arrondi écrite ([Calculs exacts et rapports rejouables](#calculs-exacts-et-rapports-rejouables)).
- « Pourquoi les banques doivent-elles déclarer leurs transactions ? » Pour répondre : la crise de 2008, le G20 de 2009, ce que le régulateur fait des données (risque, abus de marché, statistiques) ([Pourquoi ces rapports existent](#pourquoi-ces-rapports-existent)).
- « Quelle différence entre EMIR et MiFIR ? », « Qu'est-ce que SFTR, MMSR ? » Pour répondre : quoi, à qui, quel délai, double ou simple déclaration, flux ou contrat vivant ([Les principaux régimes](#les-principaux-regimes)).
- « Qu'est-ce qu'un LEI, un UTI ? Pourquoi une déclaration est-elle rejetée ? » Pour répondre : je définis chaque identifiant, je cite les rejets les plus fréquents et le contrôle de clé MOD 97-10 ([Les identifiants](#les-identifiants-qui-font-tomber-les-rapports)).
- « Tu découvres qu'un champ est faux depuis trois mois, que fais-tu ? » Pour répondre : qualifier, corriger à la source, corriger l'historique par lot, faire décider la conformité sur la notification ([Rejets, corrections](#rejets-corrections-et-declarations-tardives), [Évaluer l'impact](#evaluer-limpact-dune-anomalie)).
- « Comment priorises-tu les anomalies du matin ? » Pour répondre : les six questions de qualification, avec un exemple où peu de lignes passent devant beaucoup ([Évaluer l'impact](#evaluer-limpact-dune-anomalie)).
- « Une déclaration acceptée est-elle forcément juste ? » Pour répondre : non, l'ACK valide le format ; je décris les contrôles de complétude et d'exactitude contre la source ([Le dispositif de contrôle](#le-dispositif-de-controle)).

Ce qui fait une bonne réponse : partir de ce que le régulateur ne voit pas à cause de l'erreur, puis de l'étape qui l'a produite, avant de citer un outil ou un article de loi.

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [Data Analyst](../entretiens/data-analyst/questions.md).

## Quoi utiliser dans quelle situation

| Situation | J'utilise |
|---|---|
| un auditeur demande de recalculer le rapport du 31 mars, et les référentiels ont changé depuis | requête bitemporelle, version du code et empreinte gardées avec chaque rapport |
| je reçois 37 NACK ce matin et je veux savoir lesquels traiter avant la fin du délai | le code d'erreur de chaque rejet, puis la grille de qualification |
| un contrôle signale des notionnels étranges sur une partie des swaps | la chaîne du rapport, étape par étape, sur une transaction en erreur |
| je dois prouver que tout ce qui devait être déclaré l'a été | un contrôle de complétude qui part de la source |
| je découvre qu'un champ est faux depuis des mois | correction à la source, corrections historiques par lot, conformité prévenue |
| un client se plaint que ses déclarations sont rejetées pour un LEI | format, clé et statut GLEIF du LEI, puis relance du client |
| je dois expliquer à une équipe IT pourquoi corriger ce champ est urgent | une phrase d'impact pour le régulateur, avec le volume et l'ancienneté |

## Sources

- [ESMA, EMIR Reporting (consultée en novembre 2026)](https://www.esma.europa.eu/data-reporting/emir-reporting)
- [ESMA, MiFIR Reporting (consultée en novembre 2026)](https://www.esma.europa.eu/data-reporting/mifir-reporting)
- [ESMA, SFTR Reporting (consultée en novembre 2026)](https://www.esma.europa.eu/data-reporting/sftr-reporting)
- [ESMA, Questions and Answers (consultée en novembre 2026)](https://www.esma.europa.eu/questions-and-answers)
- [Règlement (UE) n° 648/2012, EMIR (2012)](https://eur-lex.europa.eu/eli/reg/2012/648/oj)
- [Règlement (UE) n° 600/2014, MiFIR (2014)](https://eur-lex.europa.eu/eli/reg/2014/600/oj)
- [Règlement (UE) 2015/2365, SFTR (2015)](https://eur-lex.europa.eu/eli/reg/2015/2365/oj)
- [BCE, Money market statistics (consultée en novembre 2026)](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/money_market/html/index.en.html)
- [FCA, Transaction reporting (consultée en novembre 2026)](https://www.fca.org.uk/markets/transaction-reporting)
- [Comité de Bâle, BCBS 239, Principles for effective risk data aggregation and risk reporting (janvier 2013)](https://www.bis.org/publ/bcbs239.htm)
- [GLEIF, Introducing the Legal Entity Identifier (consultée en novembre 2026)](https://www.gleif.org/en/about-lei/introducing-the-legal-entity-identifier-lei)
- [Python, decimal (consultée en novembre 2026)](https://docs.python.org/3/library/decimal.html)
- [Martin Fowler, Bitemporal History (2021)](https://martinfowler.com/articles/bitemporal-history.html)

