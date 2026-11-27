# Déterminisme et IA

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : QA, développeur, développeur de jeux vidéo, rédacteur technique, product manager d'un produit à base d'IA, ingénieur logiciel de dispositif médical, architecte
    - **Usages** : je veux qu'une IA m'aide à écrire des tests sans que mes tests deviennent instables ; je veux que l'assistant de documentation donne la même réponse à la même question ; je mets un personnage piloté par un modèle de langage dans un jeu en réseau sans désynchroniser les joueurs ; je dois expliquer à un auditeur pourquoi l'IA d'un dispositif médical a donné ce résultat ; je prépare une question d'entretien sur l'IA et la qualité

!!! abstract "Les échelles"
    Les pastilles de couleur sous les titres disent à quelle échelle une notion s'applique :

    - <span class="pill pill-scope pill-scope-code">Code</span> les classes, fonctions et modules d'un programme ;
    - <span class="pill pill-scope pill-scope-app">Application</span> un service ou une application et son découpage interne ;
    - <span class="pill pill-scope pill-scope-system">Système</span> plusieurs services qui communiquent par le réseau ;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> les serveurs, le réseau, les zones et les clusters, physiques ou virtuels ;
    - <span class="pill pill-scope pill-scope-enterprise">Entreprise</span> le système d'information entier et son organisation.

    Détail et mots ambigus : [carte des échelles](architecture.md#carte-des-echelles).

Un modèle d'IA ne répond pas deux fois de la même façon, alors que la plupart des usages ont besoin de résultats stables : un test doit être rouge ou vert pour une raison, une documentation doit dire la même chose à tout le monde, une partie en réseau doit être la même chez tous les joueurs, un résultat médical doit pouvoir être expliqué et refait. Cette page part de cette tension. Elle explique d'abord d'où vient la variation et la stratégie qui marche partout (**l'IA à la conception, le déterminisme à l'exécution**), puis l'applique domaine par domaine : écrire et enregistrer des tests, fournir de l'information et de la documentation, le jeu vidéo, le médical, et d'autres domaines (finance, juridique, support, extraction de documents, revue de code).

Le socle sans IA (graine, horloge, ordre, isolation du réseau) est dans [Déterminisme](determinisme.md). Le réglage de la température et les mécanismes d'un agent (hooks, permissions, sortie structurée) sont dans [Le déterminisme : où le mettre](ia-capacites.md#le-determinisme-ou-le-mettre).

Dans les exemples, `ada` et `grace` sont des utilisatrices fictives, et les chiffres sont des exemples.

:material-swap-horizontal: Les outils cités dans cette page : lesquels se remplacent, lesquels se combinent ? Voir [Complémentaires ou concurrents](outils.md#complementaires-ou-concurrents).
{ .doc-ref }

## Vocabulaire

### Déterminisme, reproductibilité, version de modèle

- **<span class="term" data-term="determinism">Déterministe</span>** : avec les mêmes entrées, le système donne toujours la même sortie. Un modèle de langage ne l'est pas, même avec les mêmes entrées.
- **Reproductible** : je peux refaire une exécution précise et retrouver le même résultat, parce que j'ai gardé tout ce qui variait. Avec un modèle, le plus sûr est souvent de **garder la réponse elle-même**, plutôt que d'espérer la regénérer.
- **<span class="term" data-term="llm-temperature">Température</span>** : le réglage qui dit à quel point le modèle ose choisir des mots moins probables. À 0, il prend le plus probable, sans garantie d'obtenir deux fois la même réponse.
- **<span class="term" data-term="model-version-pinning">Version de modèle épinglée</span>** : j'appelle une version datée et précise du modèle, pas un alias qui suit la dernière version. Sinon, le fournisseur change le modèle sous mes pieds et mes résultats bougent sans aucun changement de mon côté.
- **<span class="term" data-term="desync">Désynchronisation</span>** et **<span class="term" data-term="state-hash">hash d'état</span>** : dans un jeu en réseau, deux machines censées calculer la même partie divergent ; une empreinte de l'état calculée à chaque tour montre à quel tour.

``` { .text .ex-illus title="Illustration" }
même question à l'assistant de documentation, 5 fois

« Quel est le délai de remboursement ? »
1  14 jours après réception du retour
2  14 jours après réception du retour
3  sous 14 jours
4  14 jours après réception du retour, 30 jours pour les clients premium   <- inventé
5  14 jours après réception du retour
```

:material-book-open-variant: Doc de référence : [Thinking Machines, Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) (septembre 2025)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)** : l'indicateur que je mesure vraiment, en part de bons événements. Exemple : la part des questions de référence pour lesquelles l'assistant donne la réponse attendue, sur 100 lancements.

**SLO (Service Level Objective)** : un objectif chiffré interne sur un <span class="term" data-term="sli">SLI</span>, par exemple « au moins 95 % de bonnes réponses sur le jeu de référence, mesuré chaque nuit ».

**SLA (Service Level Agreement)** : la promesse écrite dans le contrat d'un client, avec une pénalité. Peu de fournisseurs signent un <span class="term" data-term="sla">SLA</span> sur la justesse des réponses d'un modèle ; les contrats portent plutôt sur la disponibilité et le délai. Le <span class="term" data-term="slo">SLO</span> interne de justesse reste donc l'outil principal.

:material-book-open-variant: Doc de référence : [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Pourquoi un modèle d'IA n'est pas déterministe

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a>

### Les sources de variation

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Avant de choisir une parade, je nomme la source. Le modèle n'est qu'une des causes ; tout ce qui entre dans le contexte peut aussi changer.

| Source | Ce qui change | Exemple | Ce que je fais |
|---|---|---|---|
| **échantillonnage** | le modèle tire chaque mot parmi les plus probables | deux formulations du même résumé | température basse, et surtout ne pas exiger un texte identique |
| **calcul côté serveur** | le regroupement des requêtes change les arrondis, donc parfois le mot choisi | réponse différente à température 0 | garder la réponse plutôt que la regénérer |
| **version du modèle** | le fournisseur met à jour le modèle derrière un alias | la skill qui marchait se déclenche moins bien depuis mardi | version datée épinglée, evals avant de changer |
| **contexte** | les documents trouvés, l'ordre des résultats d'outils, l'historique de conversation | l'assistant cite un autre article depuis la mise à jour de l'index | index versionné, tri stable, contexte construit par du code |
| **consigne** | une phrase du prompt ou de la skill modifiée | « sois concis » ajouté, la réponse oublie un cas | prompt versionné comme du code, evals à chaque changement |
| **outils externes** | une recherche web, une API qui répond autre chose | la date du jour, un prix | résultat d'outil enregistré avec la réponse |

### Ce que les réglages promettent vraiment

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

- **Température 0** : réponses plus répétables, pas identiques, et pas plus justes (détail dans [Le déterminisme : où le mettre](ia-capacites.md#le-determinisme-ou-le-mettre)).
- **Paramètre `seed`** : certaines API en proposent un. OpenAI le décrit comme un effort « au mieux », et renvoie une empreinte de la configuration du serveur (`system_fingerprint`) qui change quand le serveur change : la même graine ne garantit rien si l'empreinte a changé. [À vérifier : la présence et le comportement de ce paramètre varient d'un fournisseur à l'autre.]
- **Version datée** : elle protège des mises à jour silencieuses, pas de la variation entre deux appels.

Conclusion : aucun réglage ne rend un modèle déterministe. Le déterminisme se construit **autour** du modèle.

!!! noob "As noob"
    Demander deux fois la même chose à un modèle, c'est comme demander deux fois son chemin à un passant : il dira presque la même chose, avec d'autres mots, et parfois il se trompera de rue. Si je veux que tout le monde suive le même chemin, je ne redemande pas au passant à chaque fois : je dessine le plan une fois, je le vérifie, puis je le photocopie. La phrase à retenir : **je fige ce que l'IA produit, je ne compte pas sur elle pour reproduire.**

:material-book-open-variant: Doc de référence : [OpenAI Cookbook, How to make your completions outputs consistent with the seed parameter](https://cookbook.openai.com/examples/reproducible_outputs_with_the_seed_parameter) (2023)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | l'équipe sait que le modèle ne répond pas toujours pareil et ne compare pas ses sorties à un texte exact |
    | N2 | la version du modèle est épinglée, les prompts sont versionnés dans le dépôt, le contexte est construit par du code |
    | N3 | un changement de modèle ou de prompt ne passe qu'après une eval automatique contre la version actuelle |
    | N4 | l'équipe suit la variation des réponses sur un jeu de référence et sait laquelle des sources du tableau domine |

    **Je mesure** : la part des réponses identiques ou équivalentes sur 10 lancements d'un jeu de questions de référence, lue dans l'historique des evals.

## La stratégie : l'IA à la conception, le déterminisme à l'exécution

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

Une seule idée règle la plupart des cas : **l'IA travaille au moment où je conçois, et ce qu'elle produit est relu puis figé ; à l'exécution, c'est du code ou des données déterministes qui tournent.** Quand ce n'est pas possible (l'IA doit répondre en direct), je l'entoure de code déterministe, je garde ses réponses, et je mesure en taux.

```mermaid
flowchart LR
  subgraph conception["Conception : l'IA propose"]
    G["génère un test, une doc,<br/>un dialogue, une règle"] --> R["relecture humaine"]
    R --> F["figé dans le dépôt<br/>versionné"]
  end
  subgraph execution["Exécution : rien ne varie"]
    F --> E["le test, la doc, le jeu<br/>tournent sans modèle"]
  end
  subgraph direct["Si l'IA doit répondre en direct"]
    M["modèle"] --> V["coquille déterministe<br/>schéma, règles, seuils"]
    V --> L["réponse gardée<br/>avec version et contexte"]
    L --> T["mesure en taux<br/>evals"]
  end
```

### Générer une fois, relire, figer

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Le cas le plus simple et le plus solide : l'IA écrit un artefact (code, test, page de doc, jeu de données, texte de dialogue), un humain le relit en MR, et l'artefact est committé. À partir de là, il est déterministe comme n'importe quel fichier : il ne bouge que si quelqu'un le change en revue.

**Quand.** Tout ce qui peut être produit à l'avance. **Pourquoi.** On garde la vitesse de l'IA sans sa variation ; la relecture attrape ses erreurs une fois pour toutes. **Risques.** Une relecture rapide d'un gros volume généré laisse passer des erreurs plausibles : je génère par petits morceaux et je teste ce qui est testable.

### Une coquille déterministe autour du modèle

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Quand le modèle doit répondre en direct, son texte ne va jamais directement à l'utilisateur ou à un autre système. Du code vérifie la forme (une <span class="term" data-term="structured-output">sortie structurée</span> avec un schéma), applique les règles métier qui ne se discutent pas, et envoie à un humain ce qui ne passe pas.

``` { .python .ex-bad title="À éviter" }
# À éviter : le texte libre du modèle décide seul de la priorité du ticket
answer = llm.complete(f"Quelle priorité pour ce ticket ? {ticket.text}")
ticket.priority = answer.strip().lower()
```

``` { .python .ex-good title="Recommandé" }
# Bien : schéma imposé, règles métier appliquées par le code, doute envoyé à un humain
class Triage(BaseModel):
    priority: Literal["low", "normal", "urgent"]
    confidence: float

def triage(ticket) -> str:
    result = Triage.model_validate_json(llm.complete_json(TRIAGE_PROMPT, ticket.text))
    if ticket.customer_tier == "enterprise" and "panne" in ticket.text.lower():
        return "urgent"
    if result.confidence < 0.7:
        return send_to_human_queue(ticket)
    return result.priority
```

La première version range tôt ou tard un ticket en « Urgent ! » ou en « moyenne », que le reste du système ne connaît pas. La seconde ne peut produire que trois valeurs, applique la règle client « entreprise et panne » à chaque fois, et ne décide pas seule quand le modèle doute.

**Risques.** La confiance renvoyée par un modèle n'est pas une probabilité calibrée : je règle le seuil sur une eval, pas au jugé.

### Enregistrer et rejouer les réponses

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Pour tester le code autour du modèle, et pour pouvoir expliquer une réponse après coup, je garde chaque réponse avec ce qui l'a produite. En test, je rejoue ces réponses comme une <span class="term" data-term="http-cassette">cassette</span> HTTP : le code est testé de façon déterministe, sans appeler le modèle.

``` { .python .ex-good title="Recommandé" }
# Bien : chaque appel est rangé sous une clé qui dépend de tout ce qui l'a produit, et rejoué en test
def call_model(model: str, prompt: str, params: dict, mode: str = "live") -> str:
    key = hashlib.sha256(json.dumps([model, prompt, params], sort_keys=True).encode()).hexdigest()
    path = Path("recordings") / f"{key}.json"
    if mode == "replay":
        return json.loads(path.read_text())["output"]
    output = client.complete(model=model, prompt=prompt, **params)
    path.write_text(json.dumps({"model": model, "params": params, "output": output}))
    return output
```

**Risques.** Une réponse enregistrée vieillit : un nouveau modèle répond autrement, le test reste vert. Je réenregistre à chaque changement de modèle, en revue, et les evals couvrent le comportement réel.

### Mesurer en taux quand on ne peut pas figer

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Ce qui reste variable (le choix du modèle, la formulation) ne se teste pas en un lancement. Je mesure un taux sur un jeu de cas fixes, rejoué plusieurs fois : c'est une <span class="term" data-term="llm-eval">eval</span>. pass@k (au moins un essai sur k réussit) convient quand un humain choisit parmi des propositions ; <span class="term" data-term="pass-at-k">pass^k</span> (les k essais réussissent) quand le système agit seul. La méthode complète est dans [Tester un système à base d'agents](ia-capacites.md#tester-un-systeme-a-base-dagents) et, pour une skill, dans [Tester une skill](ia-capacites.md#tester-une-skill).

### Garder un humain là où l'erreur coûte cher

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Quand une erreur coûte cher (diagnostic, décision de crédit, réponse juridique), le modèle propose et un humain décide : c'est l'<span class="term" data-term="human-in-the-loop">humain dans la boucle</span>. Le déterminisme se reporte alors sur le processus : qui a validé, sur quelle proposition, avec quelle version du modèle.

**Risques.** Un humain qui valide cent propositions par heure finit par tout accepter (biais d'automatisation) : je mesure la part des propositions qu'il corrige, et je m'inquiète quand elle tombe à zéro.

| Je veux... | J'utilise... |
|---|---|
| un artefact qui ne bouge plus, comme un test, une page de doc ou un jeu de données | générer une fois, relire en MR, committer |
| que la réponse du modèle n'envoie jamais une valeur inconnue au reste du système | sortie structurée, règles métier en code, file humaine pour le doute |
| tester mon code autour du modèle sans l'appeler | réponses enregistrées rejouées |
| savoir si un changement de prompt ou de modèle améliore les choses | eval sur un jeu fixe, plusieurs lancements |
| éviter qu'une erreur du modèle devienne une décision grave | humain dans la boucle, traçabilité de la validation |

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | ce que l'IA produit est relu avant d'être utilisé |
    | N2 | les artefacts générés sont committés et relus en MR ; les appels en direct passent par un schéma et des règles en code |
    | N3 | les réponses sont enregistrées avec modèle, prompt et contexte, rejouées en test, et une eval bloque les changements qui dégradent le taux |
    | N4 | l'équipe choisit pour chaque usage entre figer, encadrer et mesurer, d'après le coût d'une erreur et les taux mesurés |

    **Je mesure** : la part des usages de l'IA dont le résultat est figé ou encadré par du code, et le taux de réussite des evals par usage.

## Écrire et enregistrer des tests avec l'IA

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

Un test est un juge : il doit dire la même chose à chaque lancement. L'IA est utile pour écrire des tests, pas pour décider à l'exécution si le test passe.

### Du scénario enregistré au test figé

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

*Playwright : concurrent de Cypress, Selenium ; complémentaire de Checkly*
{ .tool-rel }

Le PO enregistre un parcours avec Playwright Codegen : il clique, l'outil écrit le script brut. L'IA transforme ce brouillon en test lisible qui suit les conventions du dépôt (objets de page, sélecteurs par rôle, données créées par le test, assertions sur le résultat attendu). Le test est relu en MR et committé : il tourne ensuite sans aucun modèle.

``` { .typescript .ex-ref title="Référence · sortie brute de Playwright Codegen" }
await page.goto('https://shop.example/');
await page.locator('#root > div > div:nth-child(3) > button').click();
await page.getByPlaceholder('Code promo').fill('NOEL10');
await page.getByRole('button', { name: 'Appliquer' }).click();
```

``` { .typescript .ex-good title="Recommandé" }
// Bien : le test réécrit par l'IA puis relu, sélecteurs stables, résultat vérifié, aucun modèle à l'exécution
test('un code promo valide réduit le total de 10 %', async ({ page, cart }) => {
  await cart.withItem({ sku: 'A1', price: 50 });
  await page.goto('/cart');
  await page.getByPlaceholder('Code promo').fill('NOEL10');
  await page.getByRole('button', { name: 'Appliquer' }).click();
  await expect(page.getByTestId('cart-total')).toHaveText('45,00 €');
});
```

Playwright propose aussi des agents de test (un planificateur, un générateur et un réparateur, apparus avec la version 1.56, 2025) qui explorent l'application et écrivent les fichiers de test. Leur sortie suit la même règle : relue, committée, puis exécutée sans IA.

**Quand.** Pour transformer un scénario métier ou un enregistrement en test durable. **Pourquoi.** L'écriture va plus vite, et le test reste un fichier déterministe que tout le monde peut lire. **Risques.** L'IA invente une assertion qui passe mais ne vérifie rien d'utile (« la page s'affiche ») : la relecture vérifie d'abord que le résultat attendu vient du scénario, pas du comportement actuel. Le détail de l'enregistrement est dans [Scénario enregistré](conception-tests.md#scenario-enregistre-playwright-codegen).

:material-book-open-variant: Doc de référence : [Playwright, Test generator](https://playwright.dev/docs/codegen) (consultée en novembre 2026) ; [Playwright, Test Agents](https://playwright.dev/docs/test-agents) (consultée en novembre 2026)
{ .doc-ref }

### Réparer un test : proposer, pas improviser à l'exécution

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un bouton change de libellé et vingt tests cassent. Certains outils proposent un <span class="term" data-term="self-healing-test">test auto-réparant</span> : à l'exécution, une IA cherche « le bon bouton » quand le sélecteur échoue. Le test devient alors non déterministe, et pire, il peut passer sur le mauvais élément : un bouton « Annuler » trouvé à la place de « Payer » rend le test vert alors que le paiement est cassé.

``` { .typescript .ex-bad title="À éviter" }
// À éviter : le modèle choisit l'élément pendant le test, le résultat change d'un lancement à l'autre
const selector = await ai.findSelector(page, 'le bouton pour payer');
await page.locator(selector).click();
```

La bonne place de l'IA est **en dehors** du lancement : quand le test casse, un agent analyse la trace et propose une correction du sélecteur en MR. Un humain la relit ; le test reste fixe.

``` { .text .ex-good title="Recommandé" }
CI rouge : checkout.spec.ts, getByRole('button', { name: 'Payer' }) introuvable
agent    : le bouton s'appelle maintenant « Payer maintenant » depuis le commit 4f2a1c
MR #812  : selectors/checkout.ts
           - payButton: { role: 'button', name: 'Payer' }
           + payButton: { role: 'button', name: 'Payer maintenant' }
revue    : ada vérifie que le changement de libellé est voulu, puis fusionne
```

**Risques.** Même proposée en MR, une réparation peut masquer un vrai bug (le bouton a disparu parce que le paiement est cassé) : l'agent dit pourquoi l'élément a changé, et la MR montre le commit qui l'a changé.

### Données et cas de test générés : une fois, avec une graine

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

L'IA est très bonne pour inventer des données réalistes (clients, adresses, commentaires) et des idées de cas limites. Mais appelée à chaque lancement, elle donne d'autres données à chaque fois : un échec ne se rejoue plus.

``` { .python .ex-bad title="À éviter" }
# À éviter : de nouvelles données inventées par le modèle à chaque lancement de la suite
@pytest.fixture
def customers():
    return json.loads(llm.complete("Génère 20 clients français réalistes en JSON"))
```

``` { .python .ex-good title="Recommandé" }
# Bien : générées une fois par un script, relues, committées avec le modèle utilisé ; la suite lit le fichier
@pytest.fixture
def customers():
    return json.loads(Path("tests/fixtures/customers.json").read_text())
```

Le fichier `customers.json` porte en tête le modèle et la date de génération ; le script qui l'a produit est dans le dépôt. Pour des cas en volume, je combine : l'IA propose les catégories de cas (noms avec apostrophe, adresses sans code postal), un générateur à graine les produit en nombre.

**Risques.** Des données inventées peuvent ressembler à de vraies personnes, ou contenir des données réelles apprises par le modèle : je vérifie qu'aucune donnée personnelle réelle n'y figure avant de committer.

### Tester les skills et les agents

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Quand c'est l'IA elle-même qu'il faut tester (une skill, un agent), la règle est la même : tout ce qui peut être déterministe (fichiers, scripts, code qui lit la réponse) est testé à chaque MR, et le reste est mesuré en taux. La méthode en quatre niveaux est dans [Tester une skill](ia-capacites.md#tester-une-skill).

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | l'IA aide à écrire des tests, relus avant fusion |
    | N2 | aucun test n'appelle un modèle à l'exécution ; les données générées sont committées avec leur origine |
    | N3 | un test rouge déclenche une proposition de correction en MR, jamais une réparation silencieuse à l'exécution |
    | N4 | l'équipe suit la part des tests écrits avec l'IA qui ont attrapé un vrai défaut, et la part des réparations proposées refusées en revue |

    **Je mesure** : le nombre d'appels à un modèle pendant l'exécution des tests (zéro attendu, lu par un lint ou les journaux réseau de la CI) et la part des réparations proposées acceptées en revue.

## Fournir de l'information et de la documentation

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Une information n'a de valeur que si tout le monde reçoit la même : deux clients qui posent la même question au support doivent avoir la même réponse, deux développeurs qui lisent la doc la même règle.

### Documentation générée : générer, relire, versionner

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

L'IA rédige vite un guide, une page de référence ou des notes de version. La page est ensuite traitée comme du code (<span class="term" data-term="docs-as-code">docs as code</span>) : relue en MR, versionnée, publiée. Ce que les lecteurs lisent ne change que par une MR.

Je sépare deux sortes de contenu :

| Contenu | Comment le produire | Pourquoi |
|---|---|---|
| référence exacte (paramètres d'API, codes d'erreur, options de CLI) | généré par un outil déterministe depuis la source (OpenAPI, code) | doit être juste au caractère près, et se regénérer à l'identique |
| explication (guide, tutoriel, pourquoi) | rédigé avec l'IA, relu par un humain, committé | demande des choix de rédaction qu'un humain valide |

``` { .text .ex-bad title="À éviter" }
docs/api/errors.md   rédigé par l'IA à partir de « liste nos codes d'erreur »
  -> invente un code 4029 qui n'existe pas, oublie le 4091 ajouté la semaine dernière
```

``` { .text .ex-good title="Recommandé" }
docs/api/errors.md   généré par scripts/gen_errors.py depuis openapi.yaml, à chaque build
docs/guides/retry.md rédigé avec l'IA, relu en MR par grace, explique quand réessayer quel code
```

**Risques.** Une page générée et jamais relue après coup vieillit comme une autre : la date de dernière relecture est affichée, et un test vérifie que chaque code cité dans les guides existe dans `openapi.yaml`.

:material-book-open-variant: Doc de référence : [Write the Docs, Docs as Code](https://www.writethedocs.org/guide/docs-as-code/) (consultée en novembre 2026)
{ .doc-ref }

### Répondre aux questions : même question, même réponse

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

L'assistant de documentation répond en direct, à partir des pages trouvées par une recherche (<span class="term" data-term="rag">RAG</span>). Deux clients posent la même question et reçoivent deux délais de remboursement différents, dont un inventé. Pour réduire cette variation :

- **une recherche déterministe** : index versionné, et départage stable quand deux pages ont le même score (sinon l'ordre change et le modèle s'appuie sur une autre page) ;
- **des réponses canoniques** pour les questions fréquentes et sensibles (prix, délais, conditions légales) : la réponse est écrite et validée une fois, et l'assistant la renvoie telle quelle ;
- **des citations** : chaque réponse cite les pages utilisées, et du code vérifie que la page citée existe et contient le chiffre donné ;
- **un refus explicite** quand aucune page ne répond, plutôt qu'une réponse inventée.

``` { .python .ex-bad title="À éviter" }
# À éviter : ordre des pages non stable, aucune réponse de référence, chiffre jamais vérifié
docs = index.search(question, k=4)
return llm.complete(f"Réponds avec ces documents : {docs}\nQuestion : {question}")
```

``` { .python .ex-good title="Recommandé" }
# Bien : réponse canonique d'abord, recherche triée de façon stable, chiffres vérifiés dans les sources citées
def answer(question: str) -> Answer:
    if (canonical := CANONICAL.match(question)) is not None:
        return canonical
    hits = sorted(index_v42.search(question, k=4), key=lambda h: (-h.score, h.doc_id))
    draft = Answer.model_validate_json(llm.complete_json(ANSWER_PROMPT, question, hits))
    if not draft.citations or not all_numbers_found(draft, hits):
        return Answer.refuse("Je n'ai pas trouvé cette information dans la documentation.")
    return draft
```

**Quand.** Assistant de documentation, de support ou interne. **Pourquoi.** Les questions qui engagent l'entreprise ont une seule réponse, et les autres sont appuyées sur des sources vérifiables. **Risques.** Trop de réponses canoniques transforment l'assistant en FAQ rigide : je les réserve aux sujets où une variation coûte (argent, droit, sécurité), et je mesure le taux de refus pour voir les trous de la documentation.

:material-book-open-variant: Doc de référence : [Anthropic, Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (septembre 2024)
{ .doc-ref }

### Tracer chaque réponse

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un client conteste : « votre assistant m'a dit 30 jours ». Sans trace, je ne peux ni le vérifier ni comprendre. Je garde dans un <span class="term" data-term="audit-log">journal d'audit</span>, pour chaque réponse, tout ce qu'il faut pour l'expliquer :

``` { .json .ex-illus title="Illustration" }
{"at": "2026-11-27T10:14:03Z", "question": "Quel est le délai de remboursement ?",
 "model": "model-2026-09-15", "prompt_version": "answer-v7", "index_version": "v42",
 "retrieved": ["refunds.md#delai", "premium.md#avantages"],
 "answer": "14 jours après réception du retour.", "citations": ["refunds.md#delai"],
 "canonical": false}
```

**Risques.** Le journal contient les questions des clients, donc parfois des données personnelles : durée de conservation fixée, accès restreint, pseudonymisation si possible.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | les pages rédigées avec l'IA sont relues avant publication |
    | N2 | la référence exacte est générée depuis la source ; l'assistant cite ses sources et a des réponses canoniques pour les sujets sensibles |
    | N3 | chaque réponse est tracée avec modèle, prompt et version d'index ; une eval de nuit vérifie les réponses aux questions de référence |
    | N4 | l'équipe suit le taux de réponses contestées et le taux de refus, et complète la documentation là où l'assistant refuse ou se trompe |

    **Je mesure** : la part des questions de référence qui reçoivent la réponse attendue sur 10 lancements, et le nombre de réponses contestées par mois.

## Jeu vidéo et IA

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a>

Le jeu vidéo est le domaine qui a poussé le déterminisme le plus loin : envoyer très peu de données sur le réseau, rejouer n'importe quelle partie, générer des mondes entiers à partir d'un nombre. L'IA y arrive de deux façons (des contenus générés par un modèle, et des agents qui jouent pour tester), et doit respecter ce déterminisme au lieu de le casser. Les sous-sections suivantes décrivent d'abord ce que le jeu exige, puis la place de l'IA.

### Ce que le déterminisme apporte à un jeu

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

| Besoin | Ce que le déterminisme permet | Exemple connu |
|---|---|---|
| jouer en réseau avec des centaines d'unités | n'envoyer que les commandes des joueurs, chaque machine recalcule la même partie | jeux de stratégie en temps réel (Age of Empires, d'après l'article de Bettner et Terrano, 2001) |
| rejouer une partie | un replay n'est qu'une graine et une liste d'entrées, quelques kilo-octets pour une heure de jeu | replays des jeux de stratégie et de combat |
| combattre en ligne sans latence ressentie | prédire l'entrée de l'adversaire, puis revenir en arrière et recalculer si la prédiction était fausse | jeux de combat avec rollback (GGPO) |
| générer un monde | la même graine donne la même carte à tous les joueurs, sans la stocker | mondes générés de type bac à sable, « seed » partagée entre joueurs |
| reproduire un bug signalé | le joueur envoie son replay, l'équipe voit exactement ce qu'il a vu | outils de QA internes des studios (à vérifier selon le studio) |

### La simulation

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a>

La simulation est la seule partie du jeu qui doit être déterministe. L'affichage, le son et les effets visuels peuvent varier d'une machine à l'autre sans rien casser, tant qu'ils ne modifient jamais l'état de la partie.

#### Boucle à pas fixe

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La boucle d'un jeu avance la simulation, puis affiche. Si la physique avance du temps réel écoulé depuis l'image précédente (`dt`), une machine à 144 images par seconde fait 144 petits pas par seconde, une machine à 30 images en fait 30 grands. Les arrondis s'accumulent différemment : le saut d'un personnage n'atteint pas la même hauteur, et deux joueurs n'ont plus la même partie. La <span class="term" data-term="fixed-timestep">boucle à pas fixe</span> fait avancer la simulation par pas de durée constante, et l'affichage suit à son propre rythme.

``` { .python .ex-bad title="À éviter" }
# À éviter : la physique avance du temps réel écoulé, différent sur chaque machine
while running:
    dt = clock.tick() / 1000
    world.step(dt)
    render(world)
```

``` { .python .ex-good title="Recommandé" }
# Bien : la simulation avance par pas fixes de 1/60 s, l'affichage interpole entre deux états
STEP = 1 / 60
accumulator = 0.0
while running:
    accumulator += clock.tick() / 1000
    while accumulator >= STEP:
        world.step(STEP)
        accumulator -= STEP
    render(world, alpha=accumulator / STEP)
```

!!! noob "As noob"
    C'est la différence entre un métronome et un musicien qui suit son humeur : avec le métronome, deux orchestres dans deux villes jouent la même mesure au même moment, même si l'un a une meilleure acoustique. L'affichage, c'est l'acoustique : il peut être plus ou moins fluide sans changer la partition. La phrase à retenir : **la simulation compte en pas, pas en secondes réelles.**

**Quand.** Toute simulation qui doit être rejouée ou partagée : physique, IA des ennemis, logique de jeu. **Pourquoi.** Même suite de pas, même résultat, quelle que soit la machine. **Risques.** Si une image prend trop de temps, l'accumulateur grossit et la boucle enchaîne des dizaines de pas pour rattraper, ce qui ralentit encore : je plafonne le nombre de pas par image (la « spirale de la mort » décrite par Glenn Fiedler).

:material-book-open-variant: Doc de référence : [Glenn Fiedler, Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/) (2004)
{ .doc-ref }

#### Flottants, plateformes et virgule fixe

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Sur PC et sur console ARM, la même partie diverge au bout de trois minutes. La cause classique : le calcul en virgule flottante. Le résultat d'une opération simple (addition, multiplication) est défini au bit près par la norme IEEE 754, mais plusieurs choses le font varier entre machines :

- **l'option « fast-math »** du compilateur réordonne les calculs pour aller plus vite, donc change les arrondis ;
- **l'instruction FMA** (multiplication et addition fusionnées, un seul arrondi au lieu de deux) est utilisée par certains compilateurs et processeurs et pas par d'autres ;
- **les fonctions mathématiques** (`sin`, `cos`, `exp`) de la bibliothèque C ne sont pas les mêmes d'un système à l'autre ;
- **le multithreading** : si des threads ajoutent leurs résultats dans une liste dans l'ordre où ils finissent, l'ordre change d'une exécution à l'autre, et une somme de flottants dans un autre ordre donne un autre arrondi.

Erin Catto, auteur du moteur physique Box2D, décrit en 2024 comment la version 3 obtient un résultat identique sur x64 et ARM, avec MSVC, GCC et Clang : pas de fast-math, FMA désactivé (`-ffp-contract=off` sur GCC et Clang), ses propres fonctions trigonométriques, et un ordre de résultats qui ne dépend pas de la vitesse des threads. Un test en CI simule une scène et compare deux nombres à chaque modification : le nombre de pas avant que tout s'arrête et un hash des positions finales.

L'autre voie, historique, est la <span class="term" data-term="fixed-point-arithmetic">virgule fixe</span> : je stocke les positions en entiers (en millièmes de pixel, par exemple), et les calculs entiers sont identiques partout. C'est plus lent à écrire et limite la précision, mais ne dépend d'aucun compilateur.

**Quand.** Dès qu'un jeu en lockstep, en rollback ou avec des replays tourne sur plusieurs plateformes. **Risques.** Le déterminisme flottant se casse sans bruit à une mise à jour du compilateur : sans test automatique qui compare un hash sur chaque plateforme, je l'apprends par les joueurs.

:material-book-open-variant: Doc de référence : [Erin Catto, Determinism](https://box2d.org/posts/2024/08/determinism/) (août 2024) ; [Glenn Fiedler, Floating Point Determinism](https://gafferongames.com/post/floating_point_determinism/) (2010)
{ .doc-ref }

### Le réseau

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a>

#### Lockstep et rollback : le réseau des jeux

<a class="pill pill-scope pill-scope-system" href="../architecture/#carte-des-echelles">Échelle · Système</a> <span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Dans un jeu de stratégie avec 1 500 unités, envoyer la position de chaque unité vingt fois par seconde sature la connexion. Le <span class="term" data-term="lockstep">lockstep déterministe</span> n'envoie que les **commandes** des joueurs (« ces 12 unités vont là »). Chaque machine attend les commandes de tous pour le tour N, puis applique la même simulation : comme elle est déterministe, toutes les machines arrivent au même état.

```mermaid
sequenceDiagram
  participant A as Machine de ada
  participant B as Machine de grace
  A->>B: commandes du tour 42 : unités 1 à 12 vers (80, 40)
  B->>A: commandes du tour 42 : aucune
  Note over A,B: chacun simule le tour 42 avec les mêmes commandes
  A->>B: hash d'état du tour 42 : 88c752e4
  B->>A: hash d'état du tour 42 : 88c752e4
  Note over A,B: hash égaux, pas de désynchronisation
```

Le défaut du lockstep : tout le monde attend le joueur le plus lent. Les jeux de combat, où 50 ms se sentent, utilisent le <span class="term" data-term="rollback-netcode">rollback</span> : chaque machine avance tout de suite en **prédisant** que l'adversaire répète sa dernière entrée ; quand l'entrée réelle arrive et diffère, elle revient à l'état sauvegardé de cette image, réapplique la bonne entrée et recalcule jusqu'à maintenant, le tout en une seule image. Ça n'est possible que si la simulation est déterministe et sait sauvegarder et recharger son état très vite.

*GGPO : bibliothèque de rollback ouverte ; GGRS en est un portage en Rust (à vérifier)*
{ .tool-rel }

**Quand.** Lockstep pour beaucoup d'objets et peu de joueurs (stratégie) ; rollback pour peu d'objets et une latence critique (combat). **Pourquoi.** Très peu de bande passante, et un état identique partout sans serveur qui fait autorité. **Risques.** Une seule différence de calcul entre deux machines (un flottant, un ordre de parcours) et la partie diverge pour toujours : je compare un hash d'état tous les N tours pour détecter la désynchronisation au plus tôt et l'enregistrer avec le replay. Le lockstep ne cache rien au client, donc un tricheur peut lire tout l'état (le « maphack ») : c'est un choix de conception à assumer.

:material-book-open-variant: Doc de référence : [Paul Bettner et Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond) (2001) ; [Glenn Fiedler, Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/) (2014) ; [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode](https://words.infil.net/w02-netcode.html) (2019)
{ .doc-ref }

### Mondes générés et replays

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a>

#### Génération procédurale par graine

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

La <span class="term" data-term="procedural-generation">génération procédurale</span> fabrique un contenu (carte, donjon, galaxie) par un algorithme plutôt qu'à la main. Avec une graine, le jeu n'a pas besoin de stocker le monde : il le recalcule. Deux joueurs qui partagent la graine 42 explorent la même île.

Le piège classique : je corrige un bug dans le générateur de rivières, et toutes les cartes générées avec les anciennes graines changent. Les sauvegardes des joueurs pointent vers des coffres qui n'existent plus.

``` { .python .ex-good title="Recommandé" }
# Bien : la version du générateur fait partie de la graine, un monde ancien reste identique
def generate_world(seed: int, generator_version: int) -> World:
    if generator_version == 1:
        return generate_v1(random.Random(seed))
    return generate_v2(random.Random(seed))

# Bien : un test golden par version, qui casse si quelqu'un modifie un générateur publié
def test_world_v1_seed_42_never_changes():
    assert generate_world(42, generator_version=1).state_hash() == "3f9a0c1e7b22"
```

**Risques.** Garder toutes les versions du générateur coûte en code : je ne garde que celles qui ont des sauvegardes de joueurs en circulation, et je migre les autres.

#### Enregistrer les entrées, rejouer la partie

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Si la simulation est déterministe, un <span class="term" data-term="input-replay">replay</span> n'a besoin que de trois choses : la version du jeu, la graine, et les entrées de chaque tour. Voici une simulation minimale qui respecte toutes les règles précédentes : positions en entiers, générateur à graine propre à la simulation, pas fixe, et hash d'état à chaque tour.

``` { .python .ex-illus title="Illustration · game.py" }
# Exemple : une simulation minimale, déterministe et rejouable
import hashlib
import json
import random
from dataclasses import dataclass, field

SPEED = 3

@dataclass
class World:
    seed: int
    tick: int = 0
    x: int = 0
    gold: int = 0
    rng: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.rng = random.Random(self.seed)

    def step(self, inputs: frozenset[str]) -> None:
        if "right" in inputs:
            self.x += SPEED
        if "left" in inputs:
            self.x -= SPEED
        if "open_chest" in inputs:
            self.gold += self.rng.randint(1, 100)
        self.tick += 1

    def state_hash(self) -> str:
        state = {"tick": self.tick, "x": self.x, "gold": self.gold}
        data = json.dumps(state, sort_keys=True).encode()
        return hashlib.sha256(data).hexdigest()[:12]

# Exemple : joue une partie et renvoie le hash de chaque tour
def play(seed: int, inputs: list[frozenset[str]]) -> list[str]:
    world = World(seed)
    hashes = []
    for tick_inputs in inputs:
        world.step(tick_inputs)
        hashes.append(world.state_hash())
    return hashes

# Exemple : le premier tour où deux parties divergent, ou None
def first_desync(a: list[str], b: list[str]) -> int | None:
    return next((tick for tick, (ha, hb) in enumerate(zip(a, b)) if ha != hb), None)
```

Le replay enregistré quand le joueur signale un bug :

``` { .json .ex-illus title="Illustration · replays/boss_fight.json" }
{"game_version": "1.4.0", "seed": 1234,
 "inputs": [["right"], ["right"], [], ["open_chest"], ["left", "open_chest"]],
 "final_hash": "88c752e4f7d5"}
```

**Risques.** Un replay n'est valable que pour la version du jeu qui l'a produit : une correction d'équilibrage change la suite. J'enregistre la version, et je garde une poignée de replays de référence que je régénère volontairement, en revue, à chaque changement de logique.

### Tester un jeu déterministe

<a class="pill pill-scope pill-scope-code" href="../architecture/#carte-des-echelles">Échelle · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

#### Replays de référence, propriétés et bots

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Avec cette base, trois sortes de tests deviennent possibles, et les trois tournent sans écran ni joueur :

1. **le replay de référence** (un <span class="term" data-term="golden-master">golden master</span>) : je rejoue une partie enregistrée et je compare le hash final. Un changement involontaire de la logique casse le test ;
2. **la propriété de déterminisme** : la même graine et les mêmes entrées donnent la même partie, pour des milliers de graines et de suites d'entrées générées par <span class="term" data-term="property-based-testing">test par propriétés</span> ;
3. **le bot d'endurance** : un bot joue au hasard (avec une graine affichée) pendant 100 000 tours et vérifie des invariants (l'or n'est jamais négatif, le personnage ne sort jamais de la carte). Un échec donne la graine, donc la partie exacte à rejouer.

*Hypothesis : complémentaire de pytest, Schemathesis*
{ .tool-rel }

``` { .python .ex-good title="Recommandé · test_game.py" }
# Bien : le replay enregistré redonne le même état final
import json
from pathlib import Path

from hypothesis import given, strategies as st

from game import first_desync, play

ACTIONS = st.sampled_from(["left", "right", "open_chest"])
INPUTS = st.lists(st.frozensets(ACTIONS), max_size=300)

def test_boss_fight_replay_matches_recorded_hash():
    replay = json.loads(Path("replays/boss_fight.json").read_text())
    inputs = [frozenset(tick) for tick in replay["inputs"]]
    assert play(replay["seed"], inputs)[-1] == replay["final_hash"]

# Bien : pour toute graine et toute suite d'entrées, deux parties ne divergent jamais
@given(seed=st.integers(0, 2**32 - 1), inputs=INPUTS)
def test_same_seed_same_inputs_same_game(seed, inputs):
    assert first_desync(play(seed, inputs), play(seed, inputs)) is None
```

Deux parties dans le **même** processus ne détectent pas une différence entre plateformes. Pour ça, la CI lance le même replay sur chaque plateforme cible et compare les hash, comme le fait Box2D :

``` { .text .ex-illus title="Illustration · matrice de CI" }
replay boss_fight.json, game 1.4.0

linux-x64-gcc      tour 5000 : 88c752e4f7d5
windows-x64-msvc   tour 5000 : 88c752e4f7d5
macos-arm64-clang  tour 5000 : 1b07d93a40ce   <- désynchronisation
premier tour divergent : 3112 (first_desync sur les hash des trois runs)
```

**Quand.** Dès qu'un jeu a du réseau en lockstep ou en rollback, des replays, ou plusieurs plateformes. **Pourquoi.** Une régression de déterminisme est trouvée par la CI le jour du commit, au tour près, au lieu d'être signalée par des joueurs des semaines plus tard. **Risques.** Un replay de référence qu'on régénère à chaque échec sans regarder pourquoi ne protège plus rien : la régénération passe en revue, avec la raison écrite dans le commit.

:material-book-open-variant: Doc de référence : [Hypothesis, Documentation](https://hypothesis.readthedocs.io/) (consultée en novembre 2026)
{ .doc-ref }

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la simulation tourne à pas fixe, et un replay peut être rejoué à la main pour reproduire un bug |
    | N2 | des replays de référence et un test de propriété de déterminisme tournent à chaque MR |
    | N3 | la CI compare les hash d'état sur chaque plateforme cible et bloque la fusion au premier écart ; les replays de bugs signalés deviennent des tests |
    | N4 | l'équipe suit le nombre de désynchronisations remontées par les joueurs par version, et ajoute des scénarios de bots là où elles apparaissent |

    **Je mesure** : le nombre de désynchronisations par million de parties en ligne (lu dans la télémétrie du jeu, qui compare les hash), et la part des bugs signalés avec un replay rejouable.

### L'IA dans un jeu déterministe

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

**Contenu généré par un modèle.** Un personnage répond au joueur avec un dialogue écrit par un modèle de langage. Si chaque machine appelle le modèle, chacune reçoit une autre réplique, et si la réplique change le jeu (le marchand baisse son prix), la partie se désynchronise. Deux façons de le faire proprement :

- **hors ligne** : les dialogues, quêtes ou descriptions sont générés pendant le développement, relus, et livrés comme données du jeu ; une graine choisit lequel afficher ;
- **en direct, par une seule autorité** : seul le serveur (ou l'hôte) appelle le modèle, et envoie le résultat aux autres comme une **commande**, au même titre qu'une entrée de joueur. Le replay enregistre la commande, pas l'appel.

``` { .python .ex-bad title="À éviter" }
# À éviter : chaque machine appelle le modèle pendant la simulation, la partie diverge
def on_talk_to_merchant(world, player):
    reply = llm.complete(f"Le marchand négocie avec {player.name}")
    world.merchant.price = parse_price(reply)
```

``` { .python .ex-good title="Recommandé" }
# Bien : l'hôte appelle le modèle hors de la simulation et diffuse le résultat comme une commande enregistrée
def host_on_talk_to_merchant(session, player):
    reply = Offer.model_validate_json(llm.complete_json(MERCHANT_PROMPT, player.name))
    session.broadcast({"type": "merchant_offer", "price": reply.price, "line": reply.line})

def apply(world, command):
    if command["type"] == "merchant_offer":
        world.merchant.price = command["price"]
```

**Agents qui jouent pour tester.** Un agent d'IA (apprentissage par renforcement ou modèle de langage) explore le jeu pendant des heures pour trouver des blocages, des crashs ou des failles d'équilibrage. Il n'est utile que si chaque trouvaille se rejoue : l'agent enregistre la version, la graine et les entrées de sa partie, exactement comme un joueur, et le bug devient un replay de référence. Un agent dont les parties ne se rejouent pas produit des rapports que personne ne peut reproduire.

**Risques.** Un contenu généré en direct peut être inapproprié ou casser l'équilibre : filtres et règles en code (prix minimum et maximum, mots interdits) entre le modèle et la commande diffusée.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la simulation tourne à pas fixe, séparée de l'affichage, et un replay se rejoue à la main |
    | N2 | les options de compilation qui cassent le déterminisme sont interdites, les replays de référence tournent à chaque MR, le contenu généré par un modèle est livré comme donnée ou diffusé comme commande |
    | N3 | la CI compare les hash d'état sur chaque plateforme cible ; les bugs trouvés par les joueurs ou les agents de test arrivent avec un replay et deviennent des tests |
    | N4 | l'équipe suit les désynchronisations par million de parties et par version, et durcit simulation, réseau ou usage de l'IA là où elles apparaissent |

    **Je mesure** : le nombre de désynchronisations par million de parties en ligne, et la part des bugs signalés (par des joueurs ou des agents) qui arrivent avec un replay rejouable.

## Médical et santé

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a> <a class="pill pill-scope pill-scope-enterprise" href="../architecture/#carte-des-echelles">Échelle · Entreprise</a>

Un logiciel qui aide à poser un diagnostic est un dispositif médical : il doit être validé, et chaque résultat doit pouvoir être expliqué et refait. Le déterminisme y est une exigence réglementaire autant que technique. [À vérifier : les textes et leurs dates d'application évoluent, relire les sources officielles avant toute décision.]

### Algorithme verrouillé ou qui apprend

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un modèle qui repère des nodules sur des radios peut être **verrouillé** : une fois validé, il donne toujours le même résultat pour la même image, et toute modification passe par une nouvelle validation. Ou il peut **continuer d'apprendre** sur les nouvelles données : son comportement change avec le temps, ce qui rend la validation initiale insuffisante. La FDA américaine parle d'<span class="term" data-term="locked-algorithm">algorithme verrouillé</span> depuis son document de réflexion de 2019 ; pour encadrer les évolutions prévues, sa recommandation finale de décembre 2024 décrit un <span class="term" data-term="pccp">plan de contrôle des changements prédéterminé</span> (PCCP) : le fabricant décrit à l'avance quelles modifications le modèle pourra subir, comment elles seront validées, et comment leur impact sera évalué.

En Europe, le logiciel de diagnostic relève du règlement sur les dispositifs médicaux (MDR, 2017/745), et l'AI Act (règlement 2024/1689) classe à haut risque les systèmes d'IA qui sont des dispositifs médicaux soumis à un organisme notifié. La date d'application de ces obligations, prévue au 2 août 2027, fait l'objet d'un report vers 2028 dans le cadre de l'« omnibus numérique » [à vérifier : accord politique annoncé en mai 2026, texte final à confirmer au Journal officiel].

**Quand.** Tout logiciel dont le résultat influence un diagnostic ou un traitement. **Pourquoi.** Le médecin, le patient et l'autorité doivent pouvoir compter sur un comportement validé, pas sur un modèle qui a changé depuis. **Risques.** Un modèle verrouillé vieillit : la population ou les appareils d'imagerie changent, et sa performance baisse sans qu'il ait bougé. Je surveille la performance en conditions réelles et je prépare les mises à jour par le PCCP, au lieu de les éviter.

:material-book-open-variant: Doc de référence : [FDA, Marketing Submission Recommendations for a Predetermined Change Control Plan for AI-Enabled Device Software Functions, avis au Federal Register](https://www.govinfo.gov/content/pkg/FR-2024-12-04/html/2024-28361.htm) (décembre 2024) ; [Règlement (UE) 2024/1689, AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) (2024)
{ .doc-ref }

### Un résultat reproductible et traçable

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Six mois après un examen, un médecin demande pourquoi le logiciel a classé une lésion comme bénigne. Je dois pouvoir rejouer **exactement** le même calcul : même image, même version du modèle, mêmes paramètres, même prétraitement. Concrètement :

- le fichier du modèle est identifié par son empreinte, et le logiciel refuse de tourner avec un autre ;
- l'inférence tourne en mode déterministe, validée sur le matériel de production (un autre GPU peut donner d'autres arrondis, voir [Calcul parallèle et sommes de flottants](donnees-decision.md#calcul-parallele-et-sommes-de-flottants)) ;
- chaque résultat est enregistré avec l'identifiant de l'examen, l'empreinte du modèle et la version du logiciel.

``` { .python .ex-good title="Recommandé" }
# Bien : le logiciel refuse un modèle non validé, et chaque résultat garde ce qui l'a produit
VALIDATED_MODEL_SHA256 = "9c4e...a17f"

def load_model(path: Path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != VALIDATED_MODEL_SHA256:
        raise RuntimeError(f"modèle non validé : {digest}")
    torch.use_deterministic_algorithms(True)
    return torch.load(path, weights_only=True)

def classify(model, study) -> dict:
    score = float(model(preprocess(study.image)))
    return {"study_id": study.id, "score": score, "model_sha256": VALIDATED_MODEL_SHA256,
            "software_version": __version__}
```

La norme IEC 62304 (cycle de vie du logiciel de dispositif médical, 2006, amendée en 2015) demande en plus de gérer la configuration : chaque version livrée doit pouvoir être reconstruite à l'identique (voir [Builds reproductibles](gestionnaires-paquets.md#builds-reproductibles)).

**Risques.** Le prétraitement (redimensionnement de l'image, bibliothèque de décodage) change souvent sans qu'on y pense, et change le résultat autant que le modèle : il fait partie de la version validée.

### Les modèles de langage dans les documents cliniques

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un modèle de langage résume une consultation ou propose un compte rendu. Le texte varie d'une fois à l'autre et peut contenir une <span class="term" data-term="hallucination">hallucination</span> (un traitement jamais prescrit). Les règles qui s'imposent :

- le modèle **propose**, le soignant valide et signe ; le document final est le texte validé, figé ;
- les éléments qui comptent (médicaments, doses, allergies) sont extraits dans des champs structurés, vérifiés par du code contre le dossier du patient, et tout écart est signalé au lieu d'être corrigé en silence ;
- aucune décision de soin n'est prise automatiquement sur un texte généré.

**Risques.** Le gain de temps pousse à valider sans lire : je mesure la part des propositions modifiées par les soignants, et une baisse brutale vers zéro est une alerte, pas une victoire.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | la version du modèle utilisée en production est connue et documentée |
    | N2 | le logiciel vérifie l'empreinte du modèle, l'inférence est déterministe sur le matériel validé, chaque résultat est tracé |
    | N3 | un rejeu automatique d'un échantillon d'examens passés vérifie que les résultats sont identiques, et les modifications prévues suivent un plan de changement validé |
    | N4 | la performance en conditions réelles est suivie par population et par appareil, et déclenche la préparation d'une mise à jour validée |

    **Je mesure** : la part des examens rejoués qui redonnent le même résultat, et l'écart de performance entre validation et conditions réelles, par trimestre.

## Autres domaines

<a class="pill pill-scope pill-scope-app" href="../architecture/#carte-des-echelles">Échelle · Application</a>

La même stratégie (figer, encadrer, tracer, mesurer) se retrouve partout où un résultat engage quelqu'un.

### Finance : décisions et calculs

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Une banque utilise un modèle pour proposer une décision de crédit ou classer des transactions suspectes. Le régulateur attend que chaque décision soit expliquée et rejouable, et que le modèle soit validé et surveillé comme n'importe quel modèle de risque (aux États-Unis, la lettre SR 11-7 de 2011, remplacée par SR 26-2 en avril 2026 [à vérifier]). Un modèle de langage n'a pas sa place dans le calcul d'un montant : il extrait ou classe, du code calcule en décimaux (voir [Calculs exacts et rapports rejouables](reporting-reglementaire.md#calculs-exacts-et-rapports-rejouables)), et la décision garde la version du modèle et les données utilisées.

### Juridique et conformité

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un modèle relit des contrats et signale les clauses de résiliation. Deux lectures du même contrat ne doivent pas signaler deux clauses différentes. Je fixe une liste fermée de types de clauses (sortie structurée), j'exige la citation exacte du texte, et du code vérifie que la citation existe mot pour mot dans le contrat. L'avis juridique final reste humain.

### Support client

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Deux clients qui posent la même question doivent recevoir la même réponse, surtout sur un remboursement ou un geste commercial. Les engagements (montants, délais, compensations) viennent d'une table de règles appliquée par du code ; le modèle formule la réponse autour. Le reste suit [Répondre aux questions](#repondre-aux-questions-meme-question-meme-reponse).

### Extraction de documents

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un modèle lit des factures fournisseurs et en extrait montant, date et numéro de TVA. L'extraction est encadrée : schéma fixe, règles de cohérence en code (total = somme des lignes + TVA, numéro de TVA au bon format), seuil de confiance, et file humaine pour ce qui ne passe pas. Une facture déjà traitée n'est jamais réextraite : le résultat validé est gardé, sinon un nouveau passage du modèle pourrait changer un montant déjà payé.

``` { .python .ex-good title="Recommandé" }
# Bien : les règles de cohérence décident, pas la confiance du modèle seule
def accept(invoice: Extracted) -> bool:
    lines_total = sum(line.amount for line in invoice.lines)
    return (invoice.total == lines_total + invoice.vat
            and VAT_NUMBER.fullmatch(invoice.vat_number) is not None
            and invoice.confidence >= 0.9)
```

### Revue de code et CI avec des agents

<span class="pill pill-status pill-status-ok" title="Toujours valable, vérifié en novembre 2026">Valable · 11/2026</span>

Un agent relit chaque MR. Relancé sur la même MR, il ne fait pas les mêmes remarques : un nouveau push ne doit pas faire réapparaître une remarque déjà traitée, ni en ajouter dix nouvelles sans rapport. Je fige ce qui peut l'être (version du modèle, consigne versionnée, liste des fichiers modifiés calculée par du code), je déduplique les remarques par fichier et par ligne, et l'agent ne bloque jamais la fusion sur une seule exécution : les vérifications bloquantes restent les tests et les linters, déterministes. Le détail est dans [Mode non interactif](ia-capacites.md#mode-non-interactif-headless).

**Risques communs.** Dans tous ces domaines, le risque est le même : laisser une sortie de modèle devenir une décision ou un chiffre sans passer par du code ou un humain. Je cherche, pour chaque usage, l'endroit précis où la sortie du modèle est vérifiée.

!!! maturity "Mesurer la maturité"
    | Niveau | Ce que j'observe dans l'équipe |
    |---|---|
    | N1 | chaque usage de l'IA a un responsable humain qui valide ses sorties importantes |
    | N2 | chaque usage a son schéma, ses règles en code et sa trace ; les montants et les décisions ne viennent jamais d'un texte libre |
    | N3 | les sorties qui ne passent pas les règles vont automatiquement en file humaine, et les evals tournent à chaque changement de modèle |
    | N4 | l'équipe suit par usage le taux d'erreurs attrapées par les règles, par les humains et par les clients, et déplace les contrôles là où les erreurs passent |

    **Je mesure** : la part des erreurs du modèle attrapées avant d'atteindre un client ou une décision, lue dans les files humaines et les réclamations.

## Mesurer le succès

Je sais qu'une pratique de cette page marche quand un chiffre a bougé, pas quand elle est en place. Je relève une référence avant (par exemple 12 % de réponses différentes sur les questions de référence, 5 tests instables dus à un appel de modèle et 3 désynchronisations par semaine, chiffres d'exemple), je mesure la même chose de la même façon après, sur une fenêtre assez longue (un mois), et je garde une métrique garde-fou qui ne doit pas se dégrader : le taux de refus de l'assistant ne doit pas exploser parce que j'ai durci les contrôles.

| Solution | Indicateur de succès (SLI) | SLO probable | SLA probable |
|---|---|---|---|
| tests écrits avec l'IA puis figés | appels à un modèle pendant l'exécution des tests | 0 | sans objet : pas de contrat externe |
| réparation de tests proposée en MR | part des réparations proposées acceptées en revue | au moins 70 % | sans objet : pas de contrat externe |
| assistant de documentation encadré | part des questions de référence avec la réponse attendue, sur 10 lancements | au moins 95 % | rarement un SLA sur la justesse ; disponibilité de l'assistant si un client paie le service |
| réponses canoniques sur les sujets sensibles | réponses contestées par mois sur prix, délais et conditions | 0 | sans objet : pas de contrat externe |
| IA dans un jeu déterministe | désynchronisations par million de parties en ligne | moins de 1 | sans objet pour le grand public |
| dispositif médical à modèle verrouillé | part des examens rejoués qui redonnent le même résultat | 100 % | sans objet : l'engagement passe par l'autorisation réglementaire |
| extraction de documents encadrée | montants erronés arrivés jusqu'au paiement, par trimestre | 0 | sans objet : pas de contrat externe |

[À prendre avec précaution : valeurs d'exemple, à fixer selon le produit et le coût d'une erreur]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **La température 0 prise pour du déterminisme** : je la règle et je compare les sorties à un texte exact. | Le test casse au hasard, ou la réponse change après une mise à jour du serveur. | Figer la réponse, ou mesurer en taux ([Ce que les réglages promettent](#ce-que-les-reglages-promettent-vraiment)). |
| **Un alias de modèle** : j'appelle « le dernier modèle » sans version. | Le comportement change un mardi sans aucun commit. | Version datée épinglée, eval avant de changer ([Les sources de variation](#les-sources-de-variation)). |
| **Le test auto-réparant à l'exécution** : l'IA choisit le bouton pendant le test. | Le test passe sur le mauvais élément et cache un vrai bug. | Correction proposée en MR, test figé ([Réparer un test](#reparer-un-test-proposer-pas-improviser-a-lexecution)). |
| **Des données générées à chaque lancement** : la fixture appelle le modèle. | Un échec ne se rejoue jamais. | Données générées une fois et committées ([Données générées](#donnees-et-cas-de-test-generes-une-fois-avec-une-graine)). |
| **La référence d'API rédigée par l'IA** : je lui demande la liste des codes d'erreur. | Un code inventé, un code oublié. | Référence générée depuis la source par un outil déterministe ([Documentation générée](#documentation-generee-generer-relire-versionner)). |
| **Chaque joueur appelle le modèle** : le dialogue généré change le prix du marchand. | La partie se désynchronise. | Contenu hors ligne, ou résultat diffusé comme commande ([L'IA dans un jeu déterministe](#lia-dans-un-jeu-deterministe)). |
| **Un modèle médical qui change sans validation** : je remplace le fichier du modèle « par une version meilleure ». | Les résultats changent sans validation, et un examen passé ne se rejoue plus. | Empreinte vérifiée, changements par plan validé ([Algorithme verrouillé](#algorithme-verrouille-ou-qui-apprend)). |
| **Une facture réextraite** : je relance l'extraction sur tout le stock après une mise à jour du modèle. | Un montant déjà payé change. | Résultat validé gardé, jamais réextrait ([Extraction de documents](#extraction-de-documents)). |

## Ce qu'on demande en entretien

Les questions typiques :

- « Comment rends-tu fiable un système à base de LLM alors que ses réponses varient ? » Pour répondre : je nomme les sources de variation, puis la stratégie : figer ce qui peut l'être, entourer le direct de code (schéma, règles, file humaine), garder les réponses, mesurer en taux ([La stratégie](#la-strategie-lia-a-la-conception-le-determinisme-a-lexecution)).
- « Utiliserais-tu un test qui se répare tout seul ? » Pour répondre : pas à l'exécution, parce que le juge doit être stable ; une proposition de correction en MR, oui ([Réparer un test](#reparer-un-test-proposer-pas-improviser-a-lexecution)).
- « Comment fais-tu pour que l'assistant de documentation donne la même réponse à tout le monde ? » Pour répondre : réponses canoniques sur les sujets sensibles, recherche stable, citations vérifiées, refus explicite, trace de chaque réponse ([Répondre aux questions](#repondre-aux-questions-meme-question-meme-reponse)).
- « Comment un jeu en réseau garde-t-il la même partie chez tous les joueurs, et où mettrais-tu un modèle de langage ? » Pour répondre : simulation à pas fixe, lockstep ou rollback, hash d'état ; le modèle hors de la simulation, son résultat diffusé comme une commande ([Jeu vidéo et IA](#jeu-video-et-ia)).
- « Qu'est-ce qu'un algorithme verrouillé en santé, et comment fait-on évoluer un modèle médical ? » Pour répondre : même entrée, même résultat après validation ; évolutions décrites à l'avance dans un plan de changement (PCCP) ; empreinte et traçabilité de chaque résultat ([Médical et santé](#medical-et-sante)).

Ce qui fait une bonne réponse : dire où exactement la sortie du modèle est vérifiée, et ce que la vérification ne couvre pas.

Les questions par métier, avec des réponses plus détaillées et des exercices corrigés : [QA Engineer](../entretiens/qa-engineer/questions.md), [Software Engineer](../entretiens/software-engineer/questions.md), [Product Manager](../entretiens/product-manager/questions.md).

## Quoi utiliser dans quelle situation

| Situation | J'utilise |
|---|---|
| le PO a enregistré un parcours et je veux un test durable | IA pour réécrire le script en test aux conventions du dépôt, relu en MR, exécuté sans modèle |
| vingt tests cassent parce qu'un libellé a changé | agent qui propose la correction en MR, jamais de réparation à l'exécution |
| j'ai besoin de données de test réalistes | génération une fois, fichier committé avec son origine |
| je publie la liste des codes d'erreur de mon API | génération déterministe depuis OpenAPI |
| l'assistant de support doit donner le même délai de remboursement à tout le monde | réponse canonique, citations vérifiées, trace |
| un personnage de mon jeu en ligne parle grâce à un modèle | dialogues hors ligne, ou appel par l'hôte et diffusion comme commande |
| je veux rejouer exactement la partie qu'un joueur ou un agent de test a signalée | replay : version, graine, entrées |
| mon logiciel d'imagerie médicale doit pouvoir réexpliquer un résultat dans six mois | modèle verrouillé vérifié par empreinte, inférence déterministe, trace |
| un modèle extrait des montants de factures | schéma, règles de cohérence, seuil, file humaine, pas de réextraction |
| un agent relit nos MR | modèle épinglé, remarques dédupliquées, jamais bloquant seul |

## Sources

- [Thinking Machines, Defeating Nondeterminism in LLM Inference (septembre 2025)](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [OpenAI Cookbook, How to make your completions outputs consistent with the seed parameter (2023)](https://cookbook.openai.com/examples/reproducible_outputs_with_the_seed_parameter)
- [Anthropic, Demystifying evals for AI agents (janvier 2026)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Anthropic, Introducing Contextual Retrieval (septembre 2024)](https://www.anthropic.com/news/contextual-retrieval)
- [Hamel Husain, Your AI Product Needs Evals (mars 2024)](https://hamel.dev/blog/posts/evals/)
- [Playwright, Test generator (consultée en novembre 2026)](https://playwright.dev/docs/codegen)
- [Playwright, Test Agents (consultée en novembre 2026)](https://playwright.dev/docs/test-agents)
- [Write the Docs, Docs as Code (consultée en novembre 2026)](https://www.writethedocs.org/guide/docs-as-code/)
- [Glenn Fiedler, Fix Your Timestep! (2004)](https://gafferongames.com/post/fix_your_timestep/)
- [Glenn Fiedler, Floating Point Determinism (2010)](https://gafferongames.com/post/floating_point_determinism/)
- [Glenn Fiedler, Deterministic Lockstep (2014)](https://gafferongames.com/post/deterministic_lockstep/)
- [Paul Bettner et Mark Terrano, 1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond (2001)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Infil, Netcode: explaining how fighting games use delay-based and rollback netcode (2019)](https://words.infil.net/w02-netcode.html)
- [GGPO (consultée en novembre 2026)](https://github.com/pond3r/ggpo)
- [Erin Catto, Determinism (août 2024)](https://box2d.org/posts/2024/08/determinism/)
- [Hypothesis, Documentation (consultée en novembre 2026)](https://hypothesis.readthedocs.io/)
- [FDA, PCCP for AI-Enabled Device Software Functions, avis au Federal Register (décembre 2024)](https://www.govinfo.gov/content/pkg/FR-2024-12-04/html/2024-28361.htm)
- [Règlement (UE) 2024/1689, AI Act (2024)](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- IEC 62304, Medical device software, Software life cycle processes (2006, amendement 1 en 2015)
- Federal Reserve et OCC, SR 11-7, Guidance on Model Risk Management (avril 2011)
- [Federal Reserve, SR 26-2, qui remplace SR 11-7 (avril 2026)](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.pdf)
- [PyTorch, Reproducibility (consultée en novembre 2026)](https://pytorch.org/docs/stable/notes/randomness.html)
- [Google SRE Book, Service Level Objectives (2016)](https://sre.google/sre-book/service-level-objectives/)
