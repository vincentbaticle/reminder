# Mes exécutions

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : toute personne qui prépare un entretien technique avec les exercices de ce site, développeur, QA, AI engineer, data analyst, architecte.
    - **Usages** : je lis le corrigé d'un exercice et je veux voir ses tests passer sans rien installer ; je modifie un corrigé sur ma machine et je veux savoir si je l'ai cassé ; je veux lancer d'un coup tous les exercices d'un métier avant un entretien ; un exercice demande une vraie base ou un vrai navigateur et je veux savoir comment le lancer.

Le code des exercices de ce site n'est pas seulement à lire : il tourne. Chaque exercice exécutable a son dossier, avec le code du corrigé et ses tests, et les pages d'exercices affichent ces fichiers tels quels. Je peux donc les lancer de deux façons : **dans le navigateur**, avec un bouton sous l'exercice, sans rien installer ; ou **en local**, après avoir cloné le dépôt, ce qui est obligatoire pour les exercices qui ont besoin de <span class="term" data-term="docker">Docker</span>.

La règle est simple : tout ce qui peut tourner dans le navigateur y tourne. Un exercice qui a besoin d'un vrai service (une base Postgres, un navigateur piloté par Playwright, un outil de charge comme k6, PHP) est marqué « Local, Docker » : je clone le dépôt et je le lance sur ma machine.

## Vocabulaire

**<span class="term" data-term="webassembly">WebAssembly</span>** : un format de programme que les navigateurs savent exécuter presque aussi vite que du code natif. Il permet de faire tourner dans une page web un programme écrit pour un ordinateur, comme l'interpréteur Python.

**<span class="term" data-term="pyodide">Pyodide</span>** : l'interpréteur Python officiel compilé en WebAssembly, avec une partie de l'écosystème (pytest, Pydantic, pandas, DuckDB). C'est lui qui exécute les exercices dans le navigateur, sur ma machine : le code n'est envoyé à aucun serveur.

**<span class="term" data-term="duckdb">DuckDB</span>** : une base de données SQL qui tient dans une bibliothèque, sans serveur, et dont le SQL est proche de celui de PostgreSQL. Les exercices SQL qui n'ont pas besoin d'un vrai Postgres tournent avec elle, dans le navigateur comme en local.

**Exécution locale** : je <span class="term" data-term="git-clone">clone</span> le dépôt et je lance les exercices sur ma machine avec <span class="term" data-term="mise">mise</span>. Les exercices marqués « Local, Docker » démarrent leurs services dans des <span class="term" data-term="container">conteneurs</span>.

**<span class="term" data-term="sli">SLI</span>**, **<span class="term" data-term="slo">SLO</span>**, **<span class="term" data-term="sla">SLA</span>** : l'indicateur que je mesure, la cible que je me fixe, la promesse faite à un client ; utilisés dans [Mesurer le succès](#mesurer-le-succes).

## Deux façons d'exécuter

| | Dans le navigateur | En local |
|---|---|---|
| Ce qu'il faut | un navigateur récent | Git, [mise](https://mise.jdx.dev/), et Docker pour les exercices marqués « Local, Docker » |
| Ce qui tourne | les exercices marqués « Navigateur » : Python, pytest, Pydantic, pandas, PyYAML, SQL avec DuckDB ou SQLite | tous les exercices |
| Où tourne le code | sur ma machine, dans l'onglet ; rien n'est envoyé à un serveur | sur ma machine |
| Premier lancement | quelques secondes et plusieurs Mo à télécharger (Pyodide), puis en cache | l'installation des bibliothèques, une fois |
| Quand je m'en sers | je lis un corrigé et je veux voir ses tests passer, ou les modifier dans ma tête | je modifie un corrigé, je veux tout relancer, ou l'exercice a besoin de Docker |

```mermaid
flowchart LR
  F["docs/my-executions/métier/exercice<br/>exercise.toml, fr/, en/"] --> P["Page d'exercice<br/>le code affiché est inclus depuis ces fichiers"]
  F --> C["catalog.json<br/>écrit à la construction du site"]
  C --> B["Bouton dans la page<br/>Pyodide dans le navigateur"]
  F --> L["mise run executions<br/>en local, Docker si besoin"]
  F --> CI["CI GitHub Actions<br/>le site n'est publié que si tout passe"]
```

## Dans le navigateur

Sous chaque exercice exécutable, un encadré propose **Exécuter dans le navigateur**. Au premier clic, la page charge <span class="term" data-term="pyodide">Pyodide</span> 0.27.7 depuis le <span class="term" data-term="cdn">CDN</span> jsDelivr, puis les fichiers de l'exercice, et lance chaque étape : les tests avec <span class="term" data-term="pytest">pytest</span>, puis, quand il y en a un, le script dont la sortie est affichée dans la page, comparée au fichier attendu.

- Le code s'exécute dans l'onglet, sur ma machine. Aucun exercice n'appelle un vrai modèle d'IA ni une vraie API : les exercices d'IA rejouent des réponses enregistrées.
- Les fichiers chargés sont ceux de la langue de la page : les commentaires et les messages sont en français ici, en anglais sur le site anglais.
- Les versions des bibliothèques en local sont les mêmes que dans Pyodide 0.27.7 (`requirements-executions.txt`), pour qu'un test vert ici soit vert là-bas.

## En local

``` { .bash .ex-ref title="Référence · lancer les exercices sur ma machine" }
# Exemple : cloner une fois, puis lancer tout ou une partie des exercices
git clone https://github.com/vincentbaticle/reminder.git
cd reminder
mise trust
mise run executions                                # tous les exercices, en français et en anglais
mise run executions -- ai-engineer                 # un métier
mise run executions -- ai-engineer/03 --lang fr    # un exercice, une langue
mise run executions -- --runtime docker            # seulement ceux qui ont besoin de Docker
```

``` { .text .ex-ref title="Référence · sortie" }
PASS ai-engineer/03-eval-stats [fr] pytest
PASS ai-engineer/03-eval-stats [fr] python eval_stats.py
...
22 passed, 0 failed, 0 skipped
```

Un exercice marqué « Local, Docker » est sauté, avec un message, quand la commande `docker` est introuvable. Docker Desktop, Rancher Desktop, OrbStack ou Colima conviennent ; ses étapes lancent elles-mêmes leurs conteneurs.

## Le catalogue

<div id="exec-catalog" markdown>
Le tableau des exercices s'affiche ici quand JavaScript est actif. Sans JavaScript, la liste se lance en local avec `python tools/my_executions.py list`.
</div>

## Ajouter un exercice

Chaque exercice est un dossier, et la page d'exercices inclut ses fichiers au lieu de les recopier : le code affiché est donc toujours celui qui a été testé.

``` { .text .ex-ref title="Référence · arborescence d'un exercice" }
docs/my-executions/
└── ai-engineer/
    └── 03-eval-stats/
        ├── exercise.toml        le manifeste : titre, page, environnement, étapes
        ├── fr/                  le code avec ses commentaires en français
        │   ├── eval_stats.py
        │   ├── test_eval_stats.py
        │   └── output.txt       la sortie attendue du script, affichée dans la page
        └── en/                  le même code, commentaires en anglais
```

``` { .toml .ex-ref title="Référence · exercise.toml" }
# Exemple : le manifeste de l'exercice 3 du métier AI Engineer
title.fr = "Comparer deux prompts avec une eval"
title.en = "Compare two prompts with an eval"
page = "entretiens/ai-engineer/exercices"
anchor.fr = "exercice-3-comparer-deux-prompts-avec-une-eval"
anchor.en = "exercise-3-compare-two-prompts-with-an-eval"
runtime = "browser"        # browser, ou docker si un vrai service est nécessaire
packages = []              # paquets Pyodide en plus de pytest, comme "pydantic" ou "duckdb"

[[steps]]
run = "pytest"

[[steps]]
run = "python eval_stats.py"
expect = "output.txt"
```

Dans la page d'exercices, le bloc de code inclut le fichier, et un encadré place le bouton :

```` { .markdown .ex-ref title="Référence · dans exercices.md" }
``` { .python .ex-good title="Recommandé · eval_stats.py" }
;--8<-- "ai-engineer/03-eval-stats/fr/eval_stats.py"
```

<div class="exec-run" data-exercise="ai-engineer/03-eval-stats"></div>
````

Un exercice `docker` décrit ses services dans un `compose.yaml` de son dossier, et ses étapes sont des commandes shell, comme `docker compose run --rm tests`.

## Mesurer le succès

Je sais que cet espace sert quand le code des pages reste juste dans le temps. Ma base : avant cet espace, le code des exercices était recopié à la main dans les pages, et rien ne disait s'il tournait encore. Après : chaque exercice exécutable est lancé par la CI à chaque push, en français et en anglais. La métrique garde-fou est la durée de la CI : si elle dépasse une dizaine de minutes, je sépare les exercices Docker dans un job à part.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| inclure le code depuis les fichiers testés | part des blocs de code des exercices exécutables inclus depuis `docs/my-executions` | 100 % des exercices exécutables | sans objet : pas de contrat externe |
| lancer les exercices en CI | part des push où tous les exercices passent | 100 %, puisque le site n'est pas publié sinon | sans objet : pas de contrat externe |
| exécuter dans le navigateur | part des exercices exécutables qui tournent dans le navigateur | au moins 8 sur 10 [À prendre avec précaution : valeur d'exemple, dépend des exercices qui demandent un vrai service] | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
| --- | --- | --- |
| **Recopier le code dans la page** : je colle le corrigé au lieu de l'inclure. | La page et le code testé divergent au premier changement. | J'inclus le fichier avec `--8<--` ([Ajouter un exercice](#ajouter-un-exercice)). |
| **Oublier une langue** : je corrige `fr/` et pas `en/`. | Le site anglais montre un code qui ne correspond plus. | Le runner lance les deux langues par défaut ([En local](#en-local)). |
| **Appeler un vrai service dans un exercice navigateur** : un test appelle une API ou un modèle. | Le test échoue hors ligne, coûte de l'argent, ou expose une clé. | Réponses enregistrées dans le navigateur ; un vrai service seulement dans un exercice `docker`. |
| **Diverger de Pyodide** : j'installe en local une version plus récente d'une bibliothèque. | Un test vert en local échoue dans le navigateur. | Je garde `requirements-executions.txt` aligné sur Pyodide 0.27.7. |
| **Lancer un sous-processus** : un test démarre `python` avec `subprocess`. | Le navigateur ne sait pas lancer de processus, le test échoue. | Je teste la fonction directement, avec `monkeypatch` et `capsys`. |

## Ce qu'on demande en entretien

- « Comment sais-tu que le code de ta documentation fonctionne encore ? » Pour répondre : le code affiché est inclus depuis des fichiers testés en CI, jamais recopié ([Ajouter un exercice](#ajouter-un-exercice)).
- « Comment fais-tu tourner un exercice de code sans rien installer ? » Pour répondre : Python compilé en WebAssembly (Pyodide) dans le navigateur, et Docker en local pour ce qui demande un vrai service ([Deux façons d'exécuter](#deux-facons-dexecuter)).
