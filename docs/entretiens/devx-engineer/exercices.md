# Entretien DevX Engineer : les exercices

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : ingénieur DevX, ingénieur plateforme, ingénieur DevOps ou SRE, tech lead chargé de l'outillage.
    - **Usages** : je m'entraîne à un exercice en direct où l'on me demande d'accélérer un pipeline de CI ; je veux un corrigé de référence pour un script `doctor` ou une requête DORA ; je prépare une étude de cas orale, comme le déploiement d'un assistant de code IA ; je vérifie avec la grille finale que ma réponse n'oublie ni la mesure ni l'adoption.

Cette page rassemble des exercices pratiques avec corrigés détaillés. Elle complète [Entretien DevX Engineer : les questions](questions.md). Il n'existe pas de réponse unique : je dispose ici de **réponses de référence concrètes** (configuration de CI, scripts, requêtes de mesure, plans d'adoption) et d'une formulation orale.

Chaque exercice commence par une partie **En clair** : la situation racontée simplement, les mots à connaître avant de lire l'énoncé, une image de la vie courante, et ce que le recruteur cherche vraiment. Si je découvre le sujet, je lis cette partie d'abord.

Le poste vise à améliorer le quotidien de nombreux développeurs : boucle interne, CI/CD, environnements, templates, documentation, mesure et adoption. Les exercices mêlent donc configuration et code, et des études de cas où la difficulté est de convaincre et de mesurer.

## Comment utiliser ces exercices

En entretien en direct, le recruteur regarde surtout **comment** je cherche, pas seulement ce que je trouve. Pour chaque exercice :

1. Je lis l'énoncé sans regarder le corrigé.
2. **Je pose deux ou trois questions avant de répondre** : « combien de développeurs ? », « combien de pipelines par jour ? », « qu'est-ce qui est déjà en place ? ». Je montre ainsi que je pars des utilisateurs, pas d'un outil à la mode.
3. **Je mesure avant de proposer** : je demande ou j'estime le chiffre de départ (durée, délai, taux). Une amélioration DevX sans <span class="term" data-term="baseline">mesure de départ</span> ne se démontre pas.
4. **Je pense à voix haute** : j'explique ce que je vérifie et pourquoi, même pendant que j'écris du YAML ou du code.
5. Je donne une solution simple, puis ses limites, son coût de maintenance et la façon dont les équipes vont l'adopter.
6. **Je termine par un exemple vécu** : « dans mon poste actuel, j'ai réduit la CI de... ». Les corrigés sont théoriques, c'est mon expérience chiffrée qui fait la différence.

Les exemples sont volontairement petits pour tenir dans un entretien. Ils sont en Python, en YAML (GitLab CI, <span class="term" data-term="docker-compose">Docker Compose</span>), en SQL (PostgreSQL) et en Dockerfile. Les versions d'outils citées sont des exemples, à vérifier et à adapter au dépôt réel.

## Exercice 1. Diviser par deux la durée d'un pipeline de CI

### En clair

**La situation.** À chaque modification de code, une suite de vérifications automatiques se lance : c'est le pipeline. Ici il dure 28 minutes, donc les développeurs attendent, passent à autre chose et perdent le fil. Je dois le rendre deux fois plus court, sans le rendre moins fiable, et dire combien je gagne à chaque étape.

**Les mots à connaître.**

- **Pipeline de CI** : la suite d'étapes que GitLab lance tout seul à chaque push : installer, vérifier le style, tester, construire l'image.
- **Job** : une étape du pipeline, lancée sur une machine à part. Par exemple le job `lint`.
- **Runner** : la machine qui exécute un job. S'il n'y en a pas de libre, le job attend.
- **Chemin critique** : la suite d'étapes la plus longue qui doivent se faire l'une après l'autre. C'est elle qui fixe la durée totale.
- **Cache** : des fichiers gardés d'un pipeline à l'autre, pour ne pas tout retélécharger. Par exemple les dépendances Python.
- **Shard** : un morceau de la suite de tests. Avec 4 shards, 4 machines lancent chacune un quart des tests en même temps.

!!! noob "As noob"
    C'est une cuisine où un seul cuisinier épluche, puis cuit, puis dresse, puis fait la vaisselle, chaque tâche après l'autre. Je mets plusieurs cuisiniers en parallèle sur ce qui peut se faire en même temps, je garde les légumes déjà épluchés de la veille, et je partage la plus grosse tâche en quatre. Limite de l'image : ajouter des cuisiniers ne sert à rien s'il n'y a pas assez de plans de travail, comme des runners. **Le temps total, c'est la plus longue file de tâches qui s'attendent, pas la somme de tout.**

**Ce que le recruteur regarde.** Que je mesure avant de toucher à quoi que ce soit, que je raisonne sur le chemin critique, et que je cite les risques (tests qui dépendent de l'ordre, runners pas assez nombreux).

### Énoncé

Le pipeline de `my-api` (Python, environ 1 500 tests) dure 28 minutes. Tout est séquentiel : installation des dépendances (3 min), lint (4 min), tests (15 min), construction de l'image Docker (6 min). Les développeurs relancent souvent le pipeline.

**Ce qu'on me demande**, en 30 minutes :

1. Le nouveau fichier `.gitlab-ci.yml`, en GitLab CI.
2. Le gain attendu de chaque réglage, et la nouvelle durée du chemin critique.
3. Les risques du changement, et comment je les surveille.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « D'où viennent les relances : de pushes successifs ou d'échecs au hasard ? » (Surtout de pushes successifs sur la même MR, plus quelques tests qui échouent au hasard.)
- « Les durées données sont-elles mesurées job par job ? » (Ce sont des moyennes approximatives, rien n'est suivi au p95.)
- « Combien de runners sont disponibles, et Docker-in-Docker est-il autorisé ? » (Au moins quatre runners partagés sont libres la plupart du temps, et Docker-in-Docker est autorisé.)
- « Les dépendances sont-elles figées dans un lockfile ? » (Oui : le projet utilise déjà uv, avec un `uv.lock` versionné.)
- « Puis-je ajouter un plugin pytest, et quand l'image sert-elle ? » (Oui pour le plugin, déclaré dans les dépendances de développement. L'image est poussée dans le registre GitLab, et une MR qui ne touche que la documentation n'en a pas besoin.)

### Corrigé attendu

#### Étape 1 : mesurer avant de modifier

Sur deux semaines, je collecte :

- la durée de chaque <span class="term" data-term="ci-job">job</span>, au p50 et au <span class="term" data-term="p95">p95</span> ;
- le temps d'attente avant qu'un <span class="term" data-term="runner">runner</span> prenne le job ;
- le taux d'échec par job, et le taux de relance sans changement de code ;
- le nombre de pipelines par jour, pour chiffrer le gain total.

Ces chiffres servent de point de comparaison, et ils m'évitent d'optimiser un job qui n'est pas sur le <span class="term" data-term="critical-path">chemin critique</span>.

#### Étape 2 : la nouvelle configuration

La configuration de départ, en série : chaque stage attend le précédent, donc les 28 minutes s'additionnent.

``` { .yaml .ex-bad title="À éviter · .gitlab-ci.before.yml" }
--8<-- "devx-engineer/01-ci-pipeline/fr/.gitlab-ci.before.yml"
```

La version qui parallélise, met en cache et découpe les tests :

``` { .yaml .ex-good title="Recommandé · .gitlab-ci.yml" }
--8<-- "devx-engineer/01-ci-pipeline/fr/.gitlab-ci.yml"
```

#### uv et le lockfile

<span class="term" data-term="uv">uv</span> est un gestionnaire de paquets et d'environnements Python (écrit en Rust, par Astral). Il remplace à lui seul `pip`, `venv` et `pip-tools`. Il note dans le fichier `uv.lock` la version exacte de chaque dépendance, y compris les dépendances indirectes, c'est-à-dire les bibliothèques dont mes bibliothèques ont besoin.

`uv sync --frozen` installe exactement ce que dit `uv.lock`, sans jamais le recalculer. Si `pyproject.toml` et le lockfile ne correspondent plus (par exemple, quelqu'un a ajouté une dépendance sans mettre à jour le lockfile), la commande échoue. Sans `--frozen`, elle choisirait de nouvelles versions sans prévenir, et la CI ne testerait plus le même code que mon poste.

| | `pip install -r requirements.txt` | `uv sync --frozen` |
|---|---|---|
| Versions installées | celles du fichier, les dépendances indirectes non figées sont résolues au moment de l'installation | exactement celles de `uv.lock`, indirectes comprises |
| Environnement virtuel | à créer soi-même (`python -m venv`) | créé ou mis à jour dans `.venv` |
| Paquet en trop dans l'environnement | reste installé | retiré, l'environnement suit le lockfile |
| Vitesse | téléchargements et installation séquentiels | cache global et installation parallèle, nettement plus rapide [À prendre avec précaution : chiffres de l'éditeur Astral, à vérifier sur mon projet] |

#### Ce que chaque réglage apporte

| Réglage | Effet | Gain estimé (exemple) |
|---|---|---|
| `needs: []` | lint, tests et image démarrent ensemble, sans attendre un stage précédent | les 4 min de lint et les 6 min d'image sortent du chemin critique |
| cache dont la clé est `uv.lock` | les dépendances ne sont retéléchargées que si le <span class="term" data-term="lockfile">lockfile</span> change | de 3 min à environ 30 s |
| `parallel: 4` et pytest-split | les tests sont répartis en 4 <span class="term" data-term="test-shard">shards</span> de durée proche | de 15 min à environ 4 min |
| `rules: changes` | l'image n'est construite que si le code ou les dépendances changent | une MR de documentation ne construit pas d'image |
| `interruptible: true` | un nouveau push annule l'ancien pipeline | moins de runners occupés pour rien |
| `--cache-from` | les couches Docker inchangées sont réutilisées | de 6 min à 2 ou 3 min |

Chemin critique attendu : installation depuis le cache, puis le shard de tests le plus long, soit environ 5 minutes, plus l'attente de runner. Chiffres d'exemple, à mesurer.

pytest-split a besoin de connaître la durée de chaque test pour faire quatre paquets de durée proche. Il la lit dans un fichier `.test_durations`, que génère `pytest --store-durations`. Si ce fichier n'est pas mis à jour de temps en temps, les nouveaux tests ou ceux qui ont ralenti sont mal répartis. Un shard finit alors bien après les autres, et c'est lui qui fixe la durée du pipeline.

Le YAML est illustratif : versions d'images, options de cache Docker et mots-clés sont à vérifier pour la version de GitLab utilisée.

#### Les pièges à signaler

- **Tests dépendants de l'ordre** : découper en shards révèle des tests qui ne passaient que parce qu'un autre test s'exécutait avant. Je surveille le taux d'échec pendant deux semaines.
- **Cache trop large** : si je garde d'un pipeline à l'autre tout l'environnement virtuel (`.venv`), un paquet installé un jour à la main y reste. Les tests passent grâce à lui, alors qu'il manque dans le lockfile, et l'erreur n'apparaît qu'en production ou sur un poste neuf. Je garde donc seulement le cache de téléchargement de uv (les fichiers déjà téléchargés), et `.venv` est reconstruit à partir du lockfile à chaque fois.
- **Parallélisme sans runners** : quatre shards n'aident que si quatre runners sont libres. Sinon j'ajoute de l'attente.

#### Ce qu'un DevX Engineer ajoute

- Je transforme ce pipeline en **composant de CI partagé**, pour que les autres dépôts Python profitent du même gain sans copier le fichier.
- Je publie le **avant et après** : durée au p95, nombre de relances, heures récupérées par jour pour l'organisation.
- J'ajoute un tableau de bord de durée de CI par dépôt, pour repérer les prochains dépôts lents.

#### Réponse orale possible

> « Je mesure d'abord la durée de chaque job et l'attente de runner, pour trouver le chemin critique. Ici tout est en série, donc je commence par `needs` pour paralléliser lint, tests et image. Ensuite un cache basé sur le lockfile, et je découpe les tests en quatre shards. On devrait passer d'environ 28 à 5 minutes de chemin critique. Je surveille les tests qui dépendent de l'ordre pendant deux semaines, et j'en fais un composant partagé pour les autres dépôts. »

<div class="exec-run" data-exercise="devx-engineer/01-ci-pipeline"></div>

**À relire** : [Une CI rapide et fiable](../../knowledge/devx.md#une-ci-rapide-et-fiable), [Composant de CI partagé et versionné](../../knowledge/devx.md#composant-de-ci-partage-et-versionne), [Paralléliser sans casser](../../knowledge/qualite.md#paralleliser-sans-casser), [Python : pip, uv](../../knowledge/gestionnaires-paquets.md#python-pip-uv-poetry-pdm-conda), [Théorie des contraintes](../../knowledge/culture-entreprise.md#theorie-des-contraintes)

## Exercice 2. Rendre un Dockerfile rapide à reconstruire

### En clair

**La situation.** Une image Docker est le paquet qui contient l'application et tout ce qu'il faut pour la lancer. Ici, changer une seule ligne de code oblige à tout réinstaller, et le paquet pèse 1,1 Go. Je réécris la recette de l'image (le Dockerfile) pour qu'elle se reconstruise vite et donne une image plus légère, pour le poste comme pour la production.

**Les mots à connaître.**

- **Dockerfile** : la recette de l'image, une instruction par ligne (`FROM`, `COPY`, `RUN`).
- **Couche** : chaque instruction du Dockerfile produit une couche, un étage de l'image que Docker garde en mémoire.
- **Cache de couches** : si une instruction et ce qu'elle reçoit n'ont pas changé, Docker réutilise la couche déjà construite au lieu de la refaire.
- **Multi-stage build** : un Dockerfile en plusieurs étapes nommées, d'où je tire plusieurs images. Par exemple une cible `dev` et une cible `prod`.
- **`.dockerignore`** : la liste des fichiers que Docker ne doit pas envoyer à la construction, comme `.git` ou `.venv`.
- **Root** : l'utilisateur qui a tous les droits. Un programme qui tourne en root peut tout casser s'il est attaqué.

!!! noob "As noob"
    Le Dockerfile, c'est une pile de crêpes fourrées : chaque instruction ajoute une crêpe. Si je change une crêpe, je dois refaire toutes celles du dessus, mais pas celles du dessous. Donc je mets en bas ce qui change rarement (les dépendances), et en haut ce qui change tout le temps (mon code). **L'ordre des instructions décide de ce que Docker peut réutiliser.**

**Ce que le recruteur regarde.** Que je trouve l'ordre des couches comme cause principale, puis que je pense aussi à la taille, à la sécurité (pas de root) et à l'usage en développement.

### Énoncé

Voici le Dockerfile de `my-api`. Chaque modification d'une ligne de code relance l'installation de toutes les dépendances, et l'image fait 1,1 Go. Je propose une meilleure version, utilisable à la fois en développement et en production.

``` { .dockerfile .ex-bad title="À éviter" }
# À éviter : tout le code est copié avant l'installation, le cache ne sert jamais
FROM python:3.12
WORKDIR /app
COPY . .
RUN pip install uv && uv sync
CMD ["uv", "run", "uvicorn", "my_api.main:app", "--host", "0.0.0.0"]
```

Le dépôt contient `pyproject.toml` et `uv.lock` (les outils de test et de lint sont dans le groupe de développement), le code dans `src/my_api/` et les tests dans `tests/`. En développement, Docker Compose monte le code dans le conteneur.

**Ce qu'on me demande**, en 25 minutes :

1. Le Dockerfile corrigé, avec une cible de développement et une cible de production.
2. Le fichier `.dockerignore`.
3. Les problèmes du fichier actuel, et pourquoi ma version se reconstruit plus vite.

### Corrigé attendu

#### Problèmes à relever

- **`COPY . .` avant l'installation** : Docker réutilise une couche seulement si rien de ce qu'elle reçoit n'a changé. Ici, la couche `COPY . .` reçoit tout le dépôt, donc la moindre ligne modifiée la rend périmée. Toutes les couches du dessus sont alors refaites, y compris l'installation des dépendances. Le cache de couches de Docker ne sert donc jamais.
- **Image complète `python:3.12`** : elle contient des compilateurs et des outils inutiles en production. D'où la taille.
- **Pas de lockfile figé** : `uv sync` sans `--frozen` peut résoudre des versions différentes d'une construction à l'autre.
- **Outils de développement en production** : les dépendances de test et de lint finissent dans l'image.
- **Exécution en root** : le processus tourne avec tous les droits dans le conteneur.
- **Pas de `.dockerignore`** : `.git`, `.venv` ou des fichiers locaux partent dans le contexte de construction.

#### Proposition

``` { .dockerfile .ex-good title="Recommandé · Dockerfile" }
--8<-- "devx-engineer/02-dockerfile/fr/Dockerfile"
```

Et un `.dockerignore` :

``` { .text .ex-good title="Recommandé · .dockerignore" }
--8<-- "devx-engineer/02-dockerfile/fr/.dockerignore"
```

#### Pourquoi c'est plus rapide

| Modification | Avant | Après |
|---|---|---|
| Une ligne de code dans `src/` | réinstallation complète des dépendances | seule la dernière couche est reconstruite |
| Ajout d'une dépendance | réinstallation complète | réinstallation, mais le cache `--mount=type=cache` évite de tout retélécharger |
| Développement local | reconstruction à chaque essai | cible `dev`, code monté en volume, rechargement automatique |

La construction en plusieurs étapes (<span class="term" data-term="multi-stage-build">multi-stage build</span>) donne deux <span class="term" data-term="docker-image">images</span> depuis un seul fichier :

- `docker build --target dev` pour le poste, avec les outils de test et de lint ;
- `docker build --target prod` pour la CI et la production, sans ces outils, donc plus légère.

Les deux images partent de la même couche de dépendances. Docker ne la construit qu'une fois et la réutilise pour l'autre grâce au <span class="term" data-term="docker-layer-cache">cache de couches</span>.

Options de uv et version de l'image uv à vérifier dans leur documentation au moment de l'utilisation.

#### Ce qu'un DevX Engineer ajoute

- Je fournis ce Dockerfile dans le **template de service**, pour que les nouveaux services partent directement de la bonne version.
- J'ajoute un **lint de Dockerfile** (hadolint) dans le composant de CI commun, qui signale par exemple l'absence de `USER`.
- Je mesure la durée de construction et la taille de l'image avant et après, et je publie le résultat.

#### Réponse orale possible

> « Le problème principal est l'ordre des couches : on copie tout le code avant d'installer les dépendances, donc le cache ne sert jamais. Je copie d'abord le lockfile, j'installe, puis je copie le code. Je sépare une cible de développement et une cible de production, avec une image slim et un utilisateur non root. Une modification de code ne reconstruit plus que la dernière couche. Ensuite, je mets ce Dockerfile dans le template pour que tous les nouveaux services en profitent. »

<div class="exec-run" data-exercise="devx-engineer/02-dockerfile"></div>

**À relire** : [Image multi-étapes](../../knowledge/kubernetes.md#image-multi-etapes-rapide-a-reconstruire-legere-en-production), [Docker : l'image](../../knowledge/kubernetes.md#docker-limage), [Docker Compose et code monté par un volume](../../knowledge/devx.md#docker-compose-et-code-monte-par-un-volume), [Golden paths et templates](../../knowledge/devx.md#golden-paths-et-templates)

## Exercice 3. Écrire un script de diagnostic du poste (doctor)

### En clair

**La situation.** Les nouveaux arrivants perdent des heures parce que leur ordinateur n'est pas prêt : Docker éteint, mauvaise version de Python, réglage manquant. J'écris un petit programme, le « doctor », qui vérifie tout d'un coup et dit pour chaque problème comment le corriger. Puis j'écris ses tests.

**Les mots à connaître.**

- **Doctor** : un script de diagnostic qui vérifie le poste, comme `brew doctor` ou `flutter doctor`.
- **mise** : un outil qui installe pour chaque dépôt les bonnes versions de Python, uv ou Node, décrites dans un fichier `mise.toml`.
- **Variable d'environnement** : un réglage lu par le programme au démarrage, comme `DATABASE_URL`, l'adresse de la base de données.
- **Port** : le numéro de « porte » sur lequel l'API attend les requêtes, ici 8000. Un seul programme à la fois peut l'occuper.
- **Code de sortie** : le nombre qu'un programme renvoie en finissant : 0 si tout va bien, autre chose si un problème a été trouvé. La CI s'en sert pour savoir si l'étape a réussi.

!!! noob "As noob"
    C'est la check-list d'un pilote avant le décollage : carburant, volets, radio. Elle ne répare rien, elle dit ce qui manque et comment le régler, et elle va jusqu'au bout au lieu de s'arrêter au premier problème. **Le doctor diagnostique et explique, il n'installe rien tout seul.**

**Ce que le recruteur regarde.** Un message de correction pour chaque erreur, des tests qui ne dépendent pas de ma machine, et un script qui marche sur un poste encore vide.

### Énoncé

Les nouveaux arrivants d'`orders-service` passent des heures sur des erreurs d'installation : Docker non démarré, mauvaise version de Python, variable d'environnement manquante, port déjà utilisé. Le dépôt a déjà un `mise.toml` qui fixe Python 3.12 et uv, et qui charge `DATABASE_URL`. Pour travailler, il faut aussi `docker` et `git`, et l'API écoute sur le port 8000.

**Ce qu'on me demande**, en 30 minutes, en Python :

1. Un script `doctor.py` qui vérifie le poste et dit comment corriger chaque problème.
2. Ses tests, sans dépendre du poste qui les lance.
3. Les choix que j'explique : dépendances du script, installation automatique ou non.

### Corrigé attendu

#### Ce que le script doit faire

1. Lancer une série de vérifications indépendantes.
2. Pour chaque vérification, afficher le résultat **et la correction**.
3. Ne jamais s'arrêter à la première erreur : tout afficher d'un coup.
4. Retourner un <span class="term" data-term="exit-code">code de sortie</span> non nul si une vérification échoue, pour pouvoir l'utiliser dans la CI.

#### Le rôle de mise

<span class="term" data-term="mise">mise</span> est un outil en ligne de commande qui installe, dépôt par dépôt, les bonnes versions des outils (Python, uv, Node), charge les variables d'environnement du projet et lance ses tâches, le tout décrit dans un fichier `mise.toml` versionné. Le doctor s'appuie dessus : quand une vérification échoue, la correction proposée est souvent `mise install`.

``` { .toml .ex-ref title="Référence · mise.toml" }
# Exemple : versions d'outils figées pour tout le dépôt
[tools]
python = "3.12"
uv = "0.4.30"

# Exemple : variables chargées pour chaque commande lancée dans le dépôt
[env]
DATABASE_URL = "postgresql://localhost:5432/orders"

# Exemple : une tâche lancée par mise run setup
[tasks.setup]
run = "uv sync --frozen"
```

Avec ce fichier, `mise install` installe Python 3.12 et uv 0.4.30, chaque commande lancée dans le dépôt reçoit `DATABASE_URL`, et `mise run setup` installe les dépendances.

#### Proposition

``` { .python .ex-good title="Recommandé · doctor.py" }
--8<-- "devx-engineer/03-doctor/fr/doctor.py"
```

Exemple de sortie :

``` { .text .ex-illus title="Illustration · sortie de doctor.py" }
[OK ] Python >= 3.12
[OK ] commande `docker`
[OK ] commande `uv`
[OK ] commande `git`
[KO ] Docker démarré
       correction : démarrer Docker
[OK ] variable DATABASE_URL
[OK ] port 8000 libre

6/7 vérifications OK
```

#### Tests

``` { .python .ex-good title="Recommandé · test_doctor.py" }
--8<-- "devx-engineer/03-doctor/fr/test_doctor.py"
```

#### Choix à expliquer

- **Une correction par erreur** : un message « Docker KO » sans solution renvoie le nouvel arrivant vers un collègue.
- **Pas d'installation automatique dans le doctor** : il diagnostique, `mise install` et `mise run setup` installent. Séparer les deux rend le script sûr à lancer à tout moment.
- **Bibliothèque standard seulement** : le script doit marcher avant même que les dépendances du projet soient installées.
- **Le port 8000 doit être libre avant de lancer l'API** : lancé pendant que l'API tourne, le contrôle échoue, c'est attendu.

#### Ce qu'un DevX Engineer ajoute

- Je lance `setup` puis `doctor` puis les tests dans un **job de CI hebdomadaire sur une image vierge**, pour détecter une mise en route cassée avant le prochain nouvel arrivant.
- J'ajoute chaque nouvelle erreur rencontrée par un arrivant comme nouvelle vérification : le script devient la mémoire des problèmes.
- J'en fais un modèle commun, avec des vérifications propres à chaque dépôt dans un petit fichier de configuration.

#### Réponse orale possible

> « Le doctor lance des vérifications indépendantes, affiche tout d'un coup, et donne une correction pour chaque échec. Il ne dépend que de la bibliothèque standard, parce qu'il doit marcher sur un poste vide. Il retourne 1 en cas d'échec pour être utilisable en CI. Et je le fais tourner chaque semaine sur une image vierge, pour que la mise en route ne casse pas en silence. »

<div class="exec-run" data-exercise="devx-engineer/03-doctor"></div>

**À relire** : [Mettre un projet en route en une commande](../../knowledge/devx.md#mettre-un-projet-en-route-en-une-commande), [Outils de développement : mise, uv](../../knowledge/outils.md#outils-de-developpement-mise-uv-ruff-yarn), [Onboarding](../../knowledge/devx.md#onboarding)

## Exercice 4. Détecter et mettre en quarantaine les tests instables

### En clair

**La situation.** Certains tests échouent au hasard : je relance le pipeline et ils passent. Du coup, un pipeline sur cinq est relancé « pour voir », et plus personne ne fait confiance aux tests. Je dois trouver ces tests de façon fiable, puis les mettre de côté sans les cacher, le temps que leur équipe les répare.

**Les mots à connaître.**

- **Test instable** (*flaky*) : un test qui échoue puis réussit sans que le code ait changé.
- **Commit** : une version précise du code, avec un identifiant unique. Même commit veut dire même code.
- **JUnit XML** : un format de fichier standard pour les résultats de tests, que pytest sait produire.
- **Quarantaine** : le test continue de tourner, mais son échec ne bloque plus la MR.
- **CODEOWNERS** : un fichier qui dit quelle équipe est responsable de quel dossier du dépôt.

!!! noob "As noob"
    C'est une alarme incendie qui sonne parfois sans fumée. Si je la débranche, je ne saurai pas quand il y aura un vrai feu. Je la garde allumée, je note chaque fausse alerte, et je ne fais plus évacuer l'immeuble pour elle jusqu'à ce qu'un technicien la répare. **Je mets le test de côté, mais je continue de le regarder.**

**Ce que le recruteur regarde.** Une définition précise (« échoue et réussit sur le même commit »), et un mécanisme qui ne cache pas le problème, avec un responsable et une date limite.

### Énoncé

Dans l'organisation, environ un pipeline sur cinq est relancé « pour voir ». Les rapports de tests <span class="term" data-term="junit-xml">JUnit XML</span> de chaque pipeline sont disponibles comme artefacts. Je propose un moyen de trouver les tests instables, puis un mécanisme de quarantaine.

**Ce qu'on me demande**, en 45 minutes :

1. Ma définition d'un test instable.
2. Un collecteur Python qui lit les rapports JUnit, et la requête SQL qui classe les tests instables.
3. Un mécanisme de quarantaine pour pytest, et les règles qui l'encadrent.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Où puis-je stocker les résultats ? » (Une base PostgreSQL de l'équipe DevX est disponible, rien n'y est collecté aujourd'hui.)
- « Quel outil de test les dépôts utilisent-ils ? » (pytest partout, lancé avec `--junitxml`.)
- « Sait-on à quelle équipe appartient chaque test ? » (Oui, chaque dépôt a un fichier `CODEOWNERS`.)
- « Les tests échoués sont-ils relancés automatiquement ? » (Non, les développeurs relancent le pipeline entier à la main.)

### Corrigé attendu

#### 1. Définir ce qu'on cherche

Un <span class="term" data-term="flaky-test">test instable</span> est un test qui a échoué **et** réussi sur le **même commit**. C'est la seule définition qui ne confond pas instabilité et vraie régression : une régression échoue à chaque fois sur le commit fautif.

#### 2. Collecter les résultats

Un petit collecteur lit le rapport JUnit à la fin de chaque pipeline et écrit une ligne par test dans une table `test_runs`. Un rapport JUnit XML est le format de résultats que produisent pytest (`--junitxml=report.xml`) et la plupart des outils de test : une balise `<testcase>` par test, avec une balise `<failure>` à l'intérieur quand il échoue.

``` { .xml .ex-ref title="Référence · report.xml" }
--8<-- "devx-engineer/04-flaky-tests/fr/report.xml"
```

``` { .python .ex-good title="Recommandé · collector.py" }
--8<-- "devx-engineer/04-flaky-tests/fr/collector.py"
```

Pourquoi `defusedxml` et pas `xml.etree`, le module standard ? Le rapport vient d'un pipeline, donc d'un fichier que je ne contrôle pas totalement. Or `xml.etree` n'est pas protégé contre les fichiers XML piégés : un fichier de quelques lignes peut définir un mot comme dix fois un autre mot, lui-même défini comme dix fois un autre, et ainsi de suite (c'est une attaque par entités). À la lecture, il grossit jusqu'à remplir la mémoire. `defusedxml` refuse ces fichiers, et les analyseurs de sécurité comme bandit signalent `xml.etree` dans ce cas.

#### 3. Classer les tests instables

``` { .sql .ex-good title="Recommandé · flaky_tests.sql" }
--8<-- "devx-engineer/04-flaky-tests/fr/flaky_tests.sql"
```

La colonne `owner_team` vient d'un fichier de propriété du code (<span class="term" data-term="codeowners">CODEOWNERS</span>) ou du catalogue de services. Sans propriétaire, le test instable ne sera jamais réparé. `CODEOWNERS` associe un chemin à une équipe, ligne par ligne :

``` { .text .ex-ref title="Référence · CODEOWNERS" }
# Exemple : tout ce qui est sous tests/payments/ appartient à team-core
/tests/payments/  @team-core
```

Un test dont le fichier est sous `tests/payments/` est donc attribué à `team-core`.

#### 4. Le mécanisme de quarantaine

Un fichier `quarantine.txt` à la racine du dépôt liste les tests en quarantaine, un par ligne, avec le ticket associé :

``` { .text .ex-illus title="Illustration · quarantine.txt" }
--8<-- "devx-engineer/04-flaky-tests/fr/demo_repo/quarantine.txt"
```

Le réflexe à éviter : ignorer le test. Il disparaît du rapport, et plus personne ne voit s'il est réparé ou s'il cache un vrai bug.

``` { .python .ex-bad title="À éviter" }
import pytest


# À éviter : skip cache le test, son résultat n'apparaît plus nulle part
@pytest.mark.skip(reason="instable")
def test_cancel_after_payment():
    ...
```

Un hook pytest dans `conftest.py` marque plutôt les tests listés comme non bloquants :

``` { .python .ex-good title="Recommandé · conftest.py" }
--8<-- "devx-engineer/04-flaky-tests/fr/demo_repo/tests/conftest.py"
```

Le test continue de tourner, son résultat reste visible dans le rapport, mais il ne bloque plus la MR. C'est la différence avec un `skip`, qui cache le problème.

#### Règles d'organisation

| Règle | Pourquoi |
|---|---|
| Un test en <span class="term" data-term="test-quarantine">quarantaine</span> a un ticket et une date limite | sinon la quarantaine devient un cimetière |
| La quarantaine est limitée, par exemple 10 tests par dépôt | pour garder la pression de réparation |
| Pas de relance automatique silencieuse comme solution durable | elle cache l'instabilité et coûte du temps de CI |
| Indicateur publié : pipelines échoués à cause d'un test instable | pour suivre l'effet dans le temps |

#### Ce qu'un DevX Engineer ajoute

- J'intègre la lecture de `quarantine.txt` dans le **composant de CI commun**, pour que tous les dépôts aient le mécanisme sans effort.
- Je publie un classement par équipe chaque semaine, et je souligne les équipes qui réparent, pas seulement celles qui ont des tests instables.
- Je classe les causes trouvées (ordre, horloge, réseau, données partagées) pour écrire un guide qui évite les suivantes.

#### Réponse orale possible

> « Je définis un test instable comme un test qui échoue et réussit sur le même commit. Je collecte les rapports JUnit de tous les pipelines dans une table, et une requête me donne le classement. Les pires passent en quarantaine : ils tournent toujours mais ne bloquent plus, avec un ticket et une date limite pour l'équipe propriétaire. Je mets le mécanisme dans le modèle de CI commun et je suis le taux de relance chaque semaine. »

<div class="exec-run" data-exercise="devx-engineer/04-flaky-tests"></div>

**À relire** : [Test instable](../../knowledge/qualite.md#test-instable-flaky), [Stratégie face à un test instable](../../knowledge/qualite.md#strategie-face-a-un-test-instable), [Causes d'instabilité](../../knowledge/qualite.md#causes-dinstabilite-qui-ne-sont-pas-des-bugs-de-test), [Garder l'historique](../../knowledge/qualite.md#garder-lhistorique), [Une CI rapide et fiable](../../knowledge/devx.md#une-ci-rapide-et-fiable), [Mettre en quarantaine sans bloquer](../../knowledge/qualite.md#mettre-en-quarantaine-sans-bloquer)

## Exercice 5. Calculer les métriques DORA à partir des données

### En clair

**La situation.** La direction veut savoir si les équipes livrent vite et sans casse. Il existe quatre mesures reconnues pour ça, les métriques DORA. J'écris les requêtes SQL qui les calculent à partir des tables de déploiements, de commits et d'incidents, et je dis ce qui peut fausser les chiffres.

**Les mots à connaître.**

- **Métriques DORA** : quatre mesures de la livraison : à quelle fréquence je déploie, combien de temps un changement met pour arriver en production, quelle part des déploiements cause un incident, et en combien de temps je répare.
- **Délai de livraison** (*lead time*) : le temps entre un commit et sa mise en production.
- **Incident** : une panne ou un problème en production, ouvert puis résolu.
- **Retour arrière** (*rollback*) : je remets la version précédente parce que la nouvelle pose problème.
- **Médiane** : la valeur du milieu quand je range tous les chiffres. Contrairement à la moyenne, quelques valeurs extrêmes ne la tirent pas.

!!! noob "As noob"
    C'est le tableau de bord d'une voiture : la vitesse seule ne dit rien si le voyant moteur est allumé. Les quatre métriques se lisent ensemble, deux pour la vitesse, deux pour la casse. Et un compteur mal branché affiche un chiffre faux sans prévenir. **Je calcule les quatre ensemble, et je dis où les données peuvent mentir.**

**Ce que le recruteur regarde.** Des requêtes justes, mais surtout les limites que je signale : commits regroupés dans un déploiement, incidents non reliés, comparaison injuste entre équipes.

### Énoncé

Je dispose de trois tables PostgreSQL alimentées par l'outil de déploiement et l'outil d'incidents. J'écris les requêtes qui donnent les quatre <span class="term" data-term="dora-metrics">métriques DORA</span> par service, sur les 90 derniers jours.

``` { .sql .ex-illus title="Illustration · schema.sql" }
--8<-- "devx-engineer/05-dora-metrics/fr/schema.sql"
```

Dans `deployments`, `environment` vaut `staging` ou `production`, et `status` vaut `success` ou `failed` : un retour arrière est enregistré comme un nouveau déploiement réussi. Dans `incidents`, `deployment_id` reste vide quand personne n'a relié l'incident à un déploiement, et `resolved_at` reste vide tant que l'incident est ouvert.

**Ce qu'on me demande**, en 30 minutes, en SQL (PostgreSQL) :

1. Une requête par métrique, avec un résultat par service.
2. Les limites de chaque requête, et ce qui peut fausser le tableau de bord.

### Corrigé attendu

#### 1. Fréquence de déploiement

``` { .sql .ex-good title="Recommandé · deployment_frequency.sql" }
--8<-- "devx-engineer/05-dora-metrics/fr/deployment_frequency.sql"
```

#### 2. Délai de livraison des changements

Le délai va du commit à son déploiement en production. Je prends la médiane, pas la moyenne, pour ne pas être faussé par quelques commits restés des semaines sur une branche.

``` { .sql .ex-good title="Recommandé · lead_time.sql" }
--8<-- "devx-engineer/05-dora-metrics/fr/lead_time.sql"
```

Limite de cette version : un déploiement contient souvent plusieurs commits, et la requête ne mesure que le dernier. Exemple : un commit écrit lundi et un autre écrit jeudi partent ensemble en production vendredi. La requête voit un délai d'un jour (jeudi à vendredi), alors que le commit de lundi a attendu quatre jours. Le délai affiché est donc trop beau. Pour être exact, je relie chaque commit au premier déploiement qui le contient, en suivant l'historique Git. Je le signale en entretien : c'est précisément le genre de détail qui fausse un tableau de bord.

#### 3. Taux d'échec des changements

``` { .sql .ex-good title="Recommandé · change_failure_rate.sql" }
--8<-- "devx-engineer/05-dora-metrics/fr/change_failure_rate.sql"
```

#### 4. Temps de restauration

``` { .sql .ex-good title="Recommandé · time_to_restore.sql" }
--8<-- "devx-engineer/05-dora-metrics/fr/time_to_restore.sql"
```

#### Les pièges à expliquer

| Piège | Conséquence | Correction |
|---|---|---|
| Incidents non reliés à un déploiement | taux d'échec sous-estimé | demander le lien dans l'outil d'incidents, ou l'estimer par fenêtre de temps |
| Retours arrière comptés comme déploiements réussis | fréquence gonflée | marquer les <span class="term" data-term="rollback">rollbacks</span> avec un statut dédié |
| Comparaison entre équipes | classement injuste, chiffres manipulés | comparer chaque service à lui-même dans le temps |
| Moyenne au lieu de médiane | valeurs extrêmes qui écrasent le reste | médiane, et p90 si besoin |
| Saisie manuelle | données fausses ou absentes | calcul automatique depuis les outils |

#### Ce qu'un DevX Engineer ajoute

- J'affiche les quatre métriques **ensemble**, pour qu'on ne pousse pas la vitesse au détriment de la stabilité.
- Je découpe le <span class="term" data-term="lead-time">délai de livraison</span> en étapes (revue, CI, attente du déploiement) pour savoir où agir.
- Je croise avec l'enquête développeurs : un délai court mais vécu comme stressant n'est pas une réussite.

#### Réponse orale possible

> « Je calcule les quatre métriques automatiquement à partir des déploiements, des commits et des incidents, en médiane sur 90 jours. Je signale les limites : un déploiement contient plusieurs commits, et les incidents doivent être reliés aux déploiements. J'affiche les quatre ensemble, par service, comparés à eux-mêmes dans le temps, et je découpe le délai pour savoir quelle étape traiter. »

<div class="exec-run" data-exercise="devx-engineer/05-dora-metrics"></div>

**À relire** : [Mesurer la livraison : DORA](../../knowledge/livraison.md#mesurer-la-livraison-dora), [Mesurer sans surveiller](../../knowledge/devx.md#mesurer-sans-surveiller), [Accelerate](../../knowledge/textes-fondateurs.md#forsgren-humble-et-kim-accelerate-2018)

## Exercice 6. Analyser une enquête développeurs sans exposer personne

### En clair

**La situation.** Chaque trimestre, les développeurs répondent à une enquête sur leur quotidien (CI, documentation, mise en route). J'écris le script qui résume les réponses par équipe et par question, et qui montre l'évolution. La règle absolue : personne ne doit pouvoir deviner qui a répondu quoi.

**Les mots à connaître.**

- **Part favorable** : le pourcentage de réponses à 4 ou 5 sur 5. Exemple : « 62 % sont satisfaits ».
- **Seuil d'anonymat** : en dessous d'un nombre de répondants (ici 5), je n'affiche pas le résultat d'une équipe seule.
- **Croisement** : combiner plusieurs critères (équipe, ancienneté, lieu). Trop de critères ensemble finissent par désigner une seule personne.
- **Pseudonyme** : un identifiant qui remplace le nom, comme `r-042`. Il cache le nom, mais pas forcément la personne.
- **Évolution en points** : l'écart entre deux pourcentages. De 29 % à 41 %, c'est +12 points.

!!! noob "As noob"
    C'est le vote à bulletin secret d'une association. Si un bureau de vote n'a que deux votants, publier son résultat révèle leurs votes. Donc je compte ces bulletins dans le total général, sans afficher le bureau seul. **Un résultat publié ne doit jamais permettre de pointer quelqu'un du doigt.**

**Ce que le recruteur regarde.** Que je pose les règles d'anonymat avant d'écrire le code, que je les teste, et que la restitution mène à des actions.

### Énoncé

L'enquête trimestrielle vient de se terminer : 180 réponses, 12 questions notées de 1 à 5, une colonne équipe. J'écris un script qui produit, pour chaque équipe et chaque question, la part de réponses favorables et l'évolution par rapport au trimestre précédent, sans jamais permettre de reconnaître une personne.

**Ce qu'on me demande**, en 40 minutes, en Python :

1. Le script qui calcule la part favorable par équipe et par question, et l'évolution.
2. Les tests de la règle d'anonymat.
3. Un exemple de restitution pour l'organisation.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Sous quelle forme sont les réponses ? » (Une ligne par personne et par question : un identifiant pseudonyme `respondent_id`, l'équipe, la question et la note.)
- « Y a-t-il d'autres informations sur les répondants ? » (Oui : l'ancienneté, le lieu, et une question libre à la fin.)
- « Quelle taille ont les équipes ? » (De 3 à 20 personnes, et plusieurs équipes ont moins de 5 répondants.)
- « Ai-je les résultats du trimestre précédent ? » (Oui, déjà agrégés par équipe et par question. Une question est nouvelle ce trimestre, et l'équipe DevX a accéléré la CI pendant le trimestre.)
- « Qui verra les résultats ? » (Toute l'organisation. Les réponses brutes restent à l'équipe DevX.)

### Corrigé attendu

#### Les règles à poser avant d'écrire le code

- **Part favorable plutôt que moyenne** : la part de 4 et de 5 se lit plus facilement (« 62 % sont satisfaits ») et ne cache pas une équipe divisée en deux.
- **<span class="term" data-term="anonymity-threshold">Seuil d'anonymat</span>** : une équipe de moins de 5 répondants n'est pas affichée seule. Ses réponses comptent dans le total de l'organisation.
- **Pas de croisement fin** : équipe, ancienneté et lieu ensemble permettent de retrouver une personne. Je n'affiche qu'un critère à la fois.
- **Les réponses brutes ne quittent pas l'équipe DevX**, et les réponses libres sont relues pour retirer les détails identifiants.

#### Proposition

``` { .python .ex-good title="Recommandé · survey.py" }
--8<-- "devx-engineer/06-survey/fr/survey.py"
```

#### Tests

``` { .python .ex-good title="Recommandé · test_survey.py" }
--8<-- "devx-engineer/06-survey/fr/test_survey.py"
```

#### Exemple de restitution

Chiffres d'exemple. Chaque pourcentage est la part de réponses favorables (4 ou 5 sur 5). Évolution : écart avec l'enquête précédente, en points. Dernière colonne : nombre d'équipes de moins de 5 répondants, masquées pour protéger l'anonymat.

| Question | Organisation | Évolution | team-core | team-web | Équipes masquées (moins de 5) |
|---|---|---|---|---|---|
| La CI est assez rapide pour rester concentré | 41 % | +12 pts | 55 % | 30 % | 2 |
| Je trouve la documentation dont j'ai besoin | 48 % | +3 pts | 50 % | 44 % | 2 |
| Je peux lancer un projet inconnu en moins d'une heure | 35 % | nouvelle | 40 % | 22 % | 2 |

Lecture : la CI progresse nettement après le chantier du trimestre, la mise en route est le point le plus faible et devient le chantier suivant.

#### Ce qu'un DevX Engineer ajoute

- Je publie la synthèse **dans les deux semaines**, avec trois actions et leurs responsables, et je dis ce qu'on ne traite pas.
- Je croise chaque question avec une **mesure système** (durée de CI, temps de mise en route) pour vérifier que ressenti et données vont dans le même sens.
- Je garde **les mêmes questions** d'un trimestre à l'autre, sinon les évolutions ne veulent rien dire.

#### Réponse orale possible

> « Je calcule la part de réponses favorables par équipe et par question, et l'évolution depuis le trimestre précédent. Une équipe de moins de cinq répondants n'est jamais affichée seule, mais compte dans le total. Je publie la synthèse en deux semaines avec trois actions, et je croise chaque question avec une mesure système. »

<div class="exec-run" data-exercise="devx-engineer/06-survey"></div>

**À relire** : [Mesurer sans surveiller](../../knowledge/devx.md#mesurer-sans-surveiller), [SPACE et DevEx](../../knowledge/livraison.md#mesurer-lexperience-developpeur-space-et-devex), [Anonymisation ou pseudonymisation](../../knowledge/ia-entreprise.md#pourquoi-le-mode-anonyme-est-en-realite-de-la-pseudonymisation)

## Exercice 7. Tester un template de service et suivre sa dérive

### En clair

**La situation.** L'équipe DevX fournit un modèle de projet (un template) d'où partent tous les nouveaux services. Une modification de ce modèle a produit des projets cassés, et personne ne sait quels services ont une vieille version. Je mets en place des tests qui génèrent un vrai projet, puis un rapport qui liste les services en retard.

**Les mots à connaître.**

- **Template** : un projet modèle avec des trous à remplir (nom du service, équipe, version de Python).
- **Copier** : l'outil Python qui remplit ces trous et génère le projet. Il sait aussi appliquer plus tard les nouveautés du template (`copier update`).
- **Dérive** : l'écart entre la version du template d'un service et la dernière version publiée.
- **SemVer** : une façon de numéroter les versions, `majeure.mineure.correctif`, comme `4.2.0`. La majeure change quand quelque chose casse.
- **Matrice** (`parallel: matrix`) : GitLab lance le même job plusieurs fois, une fois par combinaison de réglages.
- **Renovate** : un robot qui ouvre tout seul des MR pour mettre à jour les dépendances.

!!! noob "As noob"
    Le template, c'est le plan type d'une maison qu'un promoteur réutilise. Pour savoir si le plan est bon, je ne le relis pas : je construis une maison témoin et je vérifie que les portes ferment. Et je tiens la liste des maisons construites avec un vieux plan, pour leur proposer les améliorations. Limite de l'image : un logiciel, lui, peut se mettre à jour après coup. **Je teste le template par ce qu'il produit, et je mesure qui est resté en arrière.**

**Ce que le recruteur regarde.** Que je traite le template comme un produit testé, et que je réduise la dérive à la source au lieu de seulement la mesurer.

### Énoncé

L'équipe DevX maintient un template <span class="term" data-term="copier">Copier</span> `python-service-template`, utilisé par 35 services. Deux problèmes : une modification du template a récemment généré des projets dont les tests ne passaient pas, et personne ne sait quels services utilisent une vieille version. Je propose la CI du template et un rapport de dérive.

**Ce qu'on me demande**, en 40 minutes :

1. La CI du template, en GitLab CI, qui prouve qu'un projet généré fonctionne.
2. Un script Python qui liste les services en retard de version.
3. Comment je réduis la dérive ensuite.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quelles questions pose le template ? » (Trois : le nom du service, l'équipe propriétaire et la version de Python, 3.11 ou 3.12. Seule la version de Python change les fichiers générés.)
- « Comment le template est-il versionné ? » (Par tags SemVer `vX.Y.Z`. La dernière version publiée est la 4.2.0.)
- « Ai-je accès à tous les dépôts des services ? » (Oui, ils sont clonés dans `~/src/all-repos`, et chacun garde le fichier `.copier-answers.yml` écrit par Copier.)
- « Un bot de mise à jour des dépendances tourne-t-il déjà ? » (Oui, Renovate, sur tous les dépôts.)

### Corrigé attendu

#### 1. Tester le template en générant un vrai projet

Copier est un outil Python qui génère un projet à partir d'un dépôt template et des réponses à quelques questions (nom du service, équipe, version de Python). Il sait aussi rejouer plus tard les évolutions du template dans un projet déjà généré (`copier update`).

La seule preuve qu'un template fonctionne, c'est un projet généré dont la CI passe. Le job génère un projet avec des réponses par défaut, puis lance ses contrôles.

``` { .yaml .ex-good title="Recommandé · .gitlab-ci.yml du template" }
--8<-- "devx-engineer/07-template-drift/fr/template/.gitlab-ci.yml"
```

Avec `parallel: matrix`, GitLab lance le même job une fois par valeur listée : ici une fois avec Python 3.11 et une fois avec Python 3.12. Je n'y mets que les réponses qui changent les fichiers générés. Le nom du service, lui, ne change que du texte, donc une seule valeur suffit. Si plus tard le template propose une option qui ajoute des fichiers (une base de données, un worker), elle doit aussi avoir sa ligne dans la matrice, sinon ces fichiers ne sont jamais testés.

#### 2. Mesurer la dérive

Copier écrit dans chaque projet un fichier `.copier-answers.yml`, qui contient `_commit`, la version du template utilisée. Un script lit ce fichier dans chaque dépôt et le compare à la dernière version publiée.

``` { .yaml .ex-ref title="Référence · .copier-answers.yml" }
--8<-- "devx-engineer/07-template-drift/fr/repos/orders-service/.copier-answers.yml"
```

``` { .python .ex-good title="Recommandé · drift_report.py" }
--8<-- "devx-engineer/07-template-drift/fr/drift_report.py"
```

Utilisation sur un dossier où tous les dépôts sont clonés :

``` { .bash .ex-illus title="Illustration" }
# Exemple : rapport de dérive par rapport à la version 4.2.0 du template
python drift_report.py ~/src/all-repos 4.2.0
```

#### 3. Réduire la dérive

| Levier | Effet |
|---|---|
| Sortir du template ce qui évolue souvent (CI, logs) vers des briques versionnées | les mises à jour arrivent par <span class="term" data-term="dependency-update-bot">Renovate</span>, sans `copier update` |
| Une MR automatique `copier update` par service à chaque version majeure | l'équipe relit et fusionne, au lieu de refaire le travail |
| Afficher la version du template dans le catalogue de services | la dérive devient visible pour tous |
| Garder un journal des changements du template | l'équipe sait ce qu'elle reçoit |

#### Ce qu'un DevX Engineer ajoute

- Je fixe un objectif simple : **90 % des services à moins d'une version majeure** du template, suivi chaque mois.
- Je traite la <span class="term" data-term="template-drift">dérive</span> comme un signal : un service qui refuse toujours les mises à jour a peut-être un besoin que le template ignore.
- Je limite le <span class="term" data-term="scaffolding">scaffolding</span> à ce qui ne peut vraiment pas être partagé.

#### Réponse orale possible

> « Je teste le template comme un produit : la CI génère un projet pour chaque combinaison importante de réponses et lance ses tests. Pour la dérive, je lis la version du template enregistrée dans chaque dépôt et je la compare à la dernière. Ensuite, je réduis la dérive en sortant du template ce qui évolue souvent, et en ouvrant des MR de mise à jour automatiques. »

<div class="exec-run" data-exercise="devx-engineer/07-template-drift"></div>

**À relire** : [Golden paths et templates](../../knowledge/devx.md#golden-paths-et-templates), [Composant de CI partagé et versionné](../../knowledge/devx.md#composant-de-ci-partage-et-versionne), [Mettre à jour les dépendances](../../knowledge/gestionnaires-paquets.md#mettre-a-jour-les-dependances), [Portail développeur et catalogue](../../knowledge/devx.md#portail-developpeur-et-catalogue)

## Exercice 8. Préparer le retrait d'une bibliothèque interne

### En clair

**La situation.** Une vieille bibliothèque interne n'a plus personne pour la maintenir, et elle empêche de passer à Python 3.12. Il faut la retirer de tous les services qui l'utilisent. Je compte d'abord précisément qui l'utilise et comment, puis je prépare le calendrier et le message aux équipes.

**Les mots à connaître.**

- **Bibliothèque interne** : du code partagé, écrit par l'entreprise, que les services importent (`import legacy_config`).
- **Arbre syntaxique** (AST) : la structure du code telle que Python la comprend : ceci est un import, ceci est un appel de fonction. Plus fiable qu'une recherche de texte.
- **Codemod** : un script qui modifie le code automatiquement dans beaucoup de dépôts, par exemple pour remplacer un import.
- **Dépréciation** : annoncer qu'un outil va disparaître, avec une date, avant de le retirer.
- **Règle de lint** : une vérification automatique du code, ici une règle ruff qui refuse le nouvel import.
- **Loi de Hyrum** : quand assez de gens utilisent un outil, quelqu'un finit par dépendre de chacun de ses détails, même ceux qui n'étaient pas prévus pour.

!!! noob "As noob"
    C'est fermer une vieille route. Je compte d'abord les voitures qui l'empruntent et d'où elles viennent, j'annonce la date de fermeture, je pose un panneau qui interdit les nouveaux accès, et je guide moi-même les derniers riverains vers la nouvelle route. **On ne retire pas un outil : on accompagne ses utilisateurs vers le suivant.**

**Ce que le recruteur regarde.** Un inventaire fiable (pas un simple `grep`), un calendrier réaliste, et le fait que l'équipe qui retire l'outil porte le gros du travail.

### Énoncé

La bibliothèque interne `legacy_config` n'a plus de mainteneur et bloque le passage à Python 3.12. Elle serait utilisée par « une soixantaine de services ». Tous les dépôts sont clonés dans un même dossier. J'écris un script d'inventaire, puis je propose le plan de retrait.

**Ce qu'on me demande**, en 45 minutes :

1. Un script Python qui inventorie les usages de `legacy_config`, fonction par fonction.
2. Le plan de retrait, avec son calendrier.
3. Le message d'annonce aux équipes.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Le remplaçant existe-t-il déjà ? » (Oui. `load` et `get_secret` ont un équivalent direct dans la nouvelle bibliothèque, les autres fonctions non.)
- « Quelle est l'échéance ? » (Nous sommes début octobre. Le passage à Python 3.12 est prévu en mai, donc `legacy_config` doit disparaître au plus tard le 30 avril.)
- « Qui fait le travail de migration ? » (L'équipe DevX, `team-devx`, qui peut ouvrir des MR dans tous les dépôts.)
- « Tous les dépôts utilisent-ils ruff ? » (Oui, avec une configuration ruff partagée.)

### Corrigé attendu

#### 1. Inventorier avec l'arbre syntaxique, pas avec une regex

Une recherche texte sur `legacy_config` trouve aussi les commentaires et les chaînes, et rate `import legacy_config as cfg` suivi de `cfg.load()`.

``` { .bash .ex-bad title="À éviter" }
# À éviter : compte les commentaires et rate cfg.load() après un import avec alias
grep -rn "legacy_config\." ~/src/all-repos --include="*.py"
```

Le module `ast` de Python lit la structure réelle du code.

``` { .python .ex-good title="Recommandé · inventory.py" }
--8<-- "devx-engineer/08-library-removal/fr/inventory.py"
```

Exemple de sortie (chiffres d'exemple) :

``` { .text .ex-illus title="Illustration · sortie de inventory.py" }
57 dépôts utilisent legacy_config
  load                 212 usages
  get_secret           97 usages
  reload               6 usages
  _parse_env           3 usages
```

La dernière ligne illustre la <span class="term" data-term="hyrum-law">loi de Hyrum</span>. `_parse_env` commence par un tiret bas : en Python, c'est la convention pour dire « fonction interne, ne pas l'utiliser hors de la bibliothèque ». Trois dépôts l'utilisent quand même. Personne n'aurait pensé à lui prévoir un remplaçant, donc sans l'inventaire, ces trois services auraient cassé le jour du retrait.

#### 2. Le plan de retrait

| Étape | Quand | Action | Mesure |
|---|---|---|---|
| Annonce | mois 0 | page de migration, date de fin, `DeprecationWarning` à l'import | annonce lue par chaque équipe propriétaire |
| Migration automatique | mois 1 | <span class="term" data-term="codemod">codemod</span> pour `load` et `get_secret`, une MR par dépôt | MR ouvertes, CI verte |
| Gel | mois 2 | <span class="term" data-term="lint-rule">règle de lint</span> qui refuse tout nouvel import | zéro nouvel usage |
| Accompagnement | mois 3 à 5 | binôme avec les équipes restantes, cas `reload` et `_parse_env` | dépôts restants |
| Arrêt | mois 6 | dépôt archivé, paquet retiré du registre interne | zéro dépôt restant |

Le gel s'écrit avec la règle `banned-api` de ruff (code `TID251`), dans le `pyproject.toml` de chaque dépôt ou dans la configuration ruff partagée :

``` { .toml .ex-good title="Recommandé · pyproject.toml" }
--8<-- "devx-engineer/08-library-removal/fr/pyproject.toml"
```

Un nouvel import fait alors échouer la CI :

``` { .text .ex-ref title="Référence · sortie de ruff" }
$ ruff check --output-format=concise .
src/my_api/settings.py:3:8: TID251 `legacy_config` is banned: retirée le 30 avril, voir le guide de migration
```

Un problème : la règle refuse aussi les imports déjà présents, donc les 57 dépôts échoueraient d'un coup. Je lance une fois `ruff check --add-noqa .`, qui ajoute le commentaire `# noqa: TID251` (« ignorer cette règle ici ») au bout de chaque ligne existante. Les anciens usages passent, et seuls les nouveaux bloquent la CI. Format exact du message à vérifier selon la version de ruff.

#### 3. Le message d'annonce

``` { .markdown .ex-illus title="Illustration · annonce" }
**legacy_config sera retirée le 30 avril**

Pourquoi : plus de mainteneur, et elle bloque Python 3.12.

Ce qui change pour chaque équipe :
- Un service qui n'utilise que `load` et `get_secret` (50 services sur 57)
  reçoit une MR automatique en novembre. Il suffit de la relire.
- Pour les autres services, team-devx contacte l'équipe pour migrer ensemble.

Guide de migration : https://docs.example.com/migrate-config
Liste des services concernés : https://dashboard.example.com/legacy-config
Questions : canal #devx
```

#### Ce qu'un DevX Engineer ajoute

- **Je porte le coût de la migration** : c'est l'équipe qui retire l'outil qui écrit le codemod et ouvre les MR, pas chaque équipe seule.
- Je tiens un **tableau public** des dépôts restants, mis à jour automatiquement par le script d'inventaire.
- J'en tire les leçons : la nouvelle bibliothèque a un propriétaire, une interface publique claire et une politique de <span class="term" data-term="deprecation">dépréciation</span> écrite.

#### Réponse orale possible

> « Je commence par un inventaire fiable avec l'arbre syntaxique, pas une regex, pour savoir quels dépôts utilisent quelles fonctions. Ça me dit ce qu'un codemod peut migrer automatiquement et ce qui demande un accompagnement. J'annonce un calendrier en cinq étapes, j'ouvre les MR moi-même, je gèle les nouveaux usages par une règle de lint, et j'aide directement les dernières équipes. »

<div class="exec-run" data-exercise="devx-engineer/08-library-removal"></div>

**À relire** : [Migrations à grande échelle](../../knowledge/devx.md#migrations-a-grande-echelle), [Exemple de codemod](../../knowledge/devx.md#exemple-de-codemod-changer-un-import-dans-48-depots), [SemVer et dépréciation](../../knowledge/devx.md#semver-le-contrat-dune-bibliotheque-dune-cli-ou-dun-composant-interne), [Loi de Hyrum](../../knowledge/lois-et-principes.md#loi-de-hyrum), [Geler les nouveaux usages d'un module déprécié](../../knowledge/devx.md#geler-les-nouveaux-usages-dun-module-deprecie)

## Exercice 9. Mesurer l'usage d'une CLI interne sans surveiller les développeurs

### En clair

**La situation.** L'équipe DevX fournit un outil en ligne de commande, `devx`, et ne sait pas quelles commandes servent, lesquelles sont lentes ou plantent. Je veux que l'outil envoie quelques informations à chaque utilisation. Mais les développeurs ne doivent pas se sentir surveillés, et l'outil ne doit jamais devenir plus lent ou planter à cause de cette mesure.

**Les mots à connaître.**

- **CLI** : un programme qu'on utilise en tapant des commandes dans un terminal, comme `devx env-create`.
- **Télémétrie d'usage** : les informations qu'un outil envoie sur la façon dont il est utilisé : quelle commande, combien de temps, succès ou échec.
- **Donnée personnelle** : toute information qui permet de retrouver une personne : nom, e-mail, nom de la machine.
- **Opt-out** : la collecte est active par défaut, mais chacun peut la couper simplement.
- **p95** : la durée sous laquelle passent 95 % des exécutions. Elle montre les cas lents que la moyenne cache.

!!! noob "As noob"
    C'est un compteur de passages à l'entrée d'un parc : il compte combien de visiteurs prennent chaque allée et combien de temps ils y restent, sans prendre de photo de qui que ce soit. Et le portillon ne doit jamais se bloquer parce que le compteur est en panne. **Je mesure l'outil, pas les personnes, et la mesure ne gêne jamais l'utilisateur.**

**Ce que le recruteur regarde.** Les règles de collecte posées avant le code, et un envoi qui ne peut ni faire échouer ni ralentir la commande.

### Énoncé

L'équipe DevX maintient une CLI interne `devx` (créer un environnement, lancer les tests, ouvrir le tableau de bord d'un service). On veut savoir quelles commandes sont utilisées, combien de temps elles prennent et lesquelles échouent. Je propose une <span class="term" data-term="usage-telemetry">télémétrie d'usage</span> acceptable pour les développeurs, et son code.

**Ce qu'on me demande**, en 40 minutes :

1. Les règles de collecte : ce qui part, et ce qui ne part jamais.
2. Le code Python qui mesure chaque commande de la CLI.
3. Une requête SQL sur les données collectées, et les décisions qu'elle permet.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « En quel langage est écrite la CLI ? » (En Python. La version actuelle est la 1.8.0.)
- « Existe-t-il un service pour recevoir les événements ? » (Oui, une API interne `https://telemetry.example.com/v1/events` qui range chaque événement dans une table PostgreSQL `cli_events`, avec sa date de réception `received_at`.)
- « La CLI connaît-elle l'équipe de la personne ? » (Oui, l'équipe est dans le fichier de configuration de la CLI.)
- « Qui doit valider la collecte ? » (Les équipes sécurité et protection des données veulent être consultées. Elles n'exigent pas d'accord préalable de chaque développeur si aucune donnée personnelle ne part.)

### Corrigé attendu

#### Les règles avant le code

| Règle | Pourquoi |
|---|---|
| Aucune donnée personnelle : ni nom, ni e-mail, ni nom de machine | on mesure l'outil, pas les personnes |
| Pas les arguments ni les chemins | ils peuvent contenir des noms de projets, des secrets |
| Équipe seulement, lue dans la configuration | assez pour prioriser, pas assez pour identifier |
| <span class="term" data-term="opt-out">Opt-out</span> simple et documenté | la confiance compte plus que l'exhaustivité |
| La télémétrie ne fait jamais échouer ni ralentir la commande | sinon elle dégrade l'expérience qu'elle veut mesurer |
| Données publiées aux développeurs | ils voient ce qui est collecté et à quoi ça sert |

#### Proposition

``` { .python .ex-good title="Recommandé · telemetry.py" }
--8<-- "devx-engineer/09-cli-telemetry/fr/telemetry.py"
```

Utilisation :

``` { .python .ex-illus title="Illustration" }
# Exemple : une commande de la CLI suivie par la télémétrie
@tracked("env-create", team=config.team)
def env_create(service: str) -> int:
    """Create a preview environment for a service."""
    ...
    return 0
```

Une limite de cette version : l'envoi attend au plus 0,5 seconde la réponse du serveur. Si le serveur est lent, chaque commande prend donc une demi-seconde de plus, et ça se sent. Une version plus robuste ne fait pas attendre l'utilisateur : elle écrit l'événement dans un fichier local et l'envoie au lancement suivant, ou elle confie l'envoi à un processus séparé qui tourne en arrière-plan.

#### Ce qu'on en tire

Requête d'exemple sur les événements collectés :

``` { .sql .ex-good title="Recommandé · command_usage.sql" }
--8<-- "devx-engineer/09-cli-telemetry/fr/command_usage.sql"
```

| Commande | Exécutions | Équipes | p95 | Échecs | Décision (exemple) |
|---|---|---|---|---|---|
| `test` | 9 400 | 18 | 42 s | 3 % | rien à faire |
| `env-create` | 610 | 7 | 6 min | 21 % | chantier prioritaire : lent et fragile |
| `dashboard` | 35 | 2 | 1 s | 0 % | candidate au retrait |

Sur les 30 derniers jours. Exécutions : nombre de lancements de la commande. Équipes : nombre d'équipes qui l'ont lancée. p95 : durée sous laquelle passent 95 % des exécutions. Échecs : part des exécutions terminées en erreur.

#### Ce qu'un DevX Engineer ajoute

- J'écris la **page « ce que collecte la CLI »** avant le premier envoi, avec l'exemple exact d'un événement.
- Je valide le dispositif avec les équipes sécurité et protection des données, même sans donnée personnelle : c'est plus simple avant qu'après.
- J'utilise ces données pour **retirer** des commandes, pas seulement pour en ajouter.

#### Réponse orale possible

> « Je collecte le strict nécessaire pour améliorer l'outil : commande, durée, code de sortie, version, système, équipe. Jamais de nom, ni d'arguments. L'envoi ne peut ni échouer ni bloquer la commande, et un opt-out est documenté. Avec ces données, je vois que `env-create` est lent et échoue une fois sur cinq : c'est le prochain chantier. »

<div class="exec-run" data-exercise="devx-engineer/09-cli-telemetry"></div>

**À relire** : [Faire adopter un outil sans l'imposer](../../knowledge/devx.md#faire-adopter-un-outil-sans-limposer), [Mesurer l'usage d'un assistant IA en équipe](../../knowledge/ia-entreprise.md#mesurer-lusage-dun-assistant-ia-en-equipe), [Laisser le choix à chaque personne](../../knowledge/ia-entreprise.md#laisser-le-choix-a-chaque-personne), [Mesurer sans surveiller](../../knowledge/devx.md#mesurer-sans-surveiller), [Télémétrie d'usage d'un outil interne ou d'une CLI](../../knowledge/devx.md#telemetrie-dusage-dun-outil-interne-ou-dune-cli)

## Exercice 10. Étude de cas : déployer un assistant de code IA

!!! info "Exercice rédigé en novembre 2026"
    Les études citées et les outils compatibles évoluent vite : chiffres et noms à vérifier au moment de la lecture.

### En clair

**La situation.** La direction veut acheter un assistant de code IA pour 200 développeurs, et le vendeur promet 55 % de productivité en plus. Je dois proposer un essai sur un trimestre, dire comment je mesurerai si ça aide vraiment, et fixer à l'avance ce qui mènera à généraliser, ajuster ou arrêter.

**Les mots à connaître.**

- **Assistant de code IA** : un outil qui propose du code pendant que je tape, ou qui écrit et modifie du code à ma demande.
- **Mode agent** : l'assistant ne se contente pas de proposer, il lance lui-même des commandes (tests, modifications de fichiers).
- **Pilote** : un essai sur quelques équipes avant de décider pour tout le monde.
- **Groupe de comparaison** : des équipes semblables qui n'ont pas l'outil, pour voir ce qui aurait changé de toute façon.
- **Politique d'usage** : une page de règles : ce qu'on n'envoie pas à l'outil, qui relit le code produit, ce qu'un agent a le droit de faire.

!!! noob "As noob"
    C'est tester un nouvel engrais. Si je ne le mets que sur les plus belles parcelles, et que je ne regarde pas les parcelles voisines sans engrais, je ne sais pas si la récolte vient de l'engrais ou de la météo. Le chiffre écrit sur le sac ne vaut pas mon propre essai. **Je compare des équipes avec et sans l'outil, et je décide sur mes chiffres, pas sur ceux du vendeur.**

**Ce que le recruteur regarde.** Le cadre posé d'abord (données, contrat, droits de l'agent), des mesures qui ne se limitent pas à la vitesse, et un regard critique sur le chiffre du vendeur.

### Énoncé

La direction veut équiper les 200 développeurs d'un <span class="term" data-term="ai-coding-assistant">assistant de code IA</span> et demande à l'équipe DevX un plan de déploiement sur un trimestre, avec une recommandation finale : généraliser, ajuster ou arrêter. Le fournisseur annonce « 55 % de productivité en plus ».

Le déploiement a lieu de janvier à mars 2027. Parmi les équipes : `team-core` (back-end), `team-web` (front-end), `team-data` et `team-legacy` (une application ancienne). Les données de la forge sont exportées chaque nuit dans une table PostgreSQL `merge_requests` (équipe, dates d'ouverture et de fusion, lignes ajoutées et supprimées), les incidents sont suivis dans un outil dédié, et une enquête développeurs a lieu chaque trimestre.

**Ce qu'on me demande**, en 45 minutes, à l'oral, avec un support d'une page :

1. Le plan sur un trimestre, avec le choix des équipes pilotes.
2. Les mesures qui diront si l'outil aide, et une requête d'exemple.
3. Ma lecture du chiffre du fournisseur, et la grille qui mène à la recommandation finale.

### Corrigé attendu

#### 1. Questions à poser d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Quelles données le fournisseur conserve-t-il, et sont-elles utilisées pour l'entraînement ? Le contrat le dit-il ? (Le contrat entreprise exclut l'entraînement sur notre code. La durée de conservation reste à confirmer avec le service juridique pendant le cadrage.)
- Quels dépôts sont exclus (code sous contrat client, secrets historiques) ? (Les dépôts sous contrat client, et ceux qui ont eu des secrets dans leur historique.)
- L'outil propose-t-il un mode agent qui exécute des commandes ? Avec quels droits ? (Oui, ce mode existe et peut être désactivé. C'est à moi de proposer ses droits.)
- Quel budget, et quelle décision la direction veut-elle prendre à la fin du trimestre ? (Le budget couvre les 200 licences pendant un an. Fin mars, la direction veut décider de généraliser, d'ajuster ou d'arrêter.)

#### 2. Le plan sur un trimestre

```mermaid
gantt
    title Déploiement de l'assistant IA
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Cadre
    Contrat, données, politique d'usage   :a1, 2027-01-04, 14d
    section Pilote
    Mesure de départ des équipes pilotes  :a2, 2027-01-04, 14d
    Pilote avec 4 équipes variées         :a3, after a1, 42d
    Sessions de pratique par langage      :a4, after a1, 42d
    section Décision
    Analyse et recommandation             :a5, after a3, 14d
```

Choix des équipes pilotes : une équipe back-end, une front-end, une équipe data et une équipe sur du code ancien. Un pilote limité aux volontaires les plus enthousiastes surestime toujours le gain.

#### 3. Les mesures

| Indicateur | Source | Pourquoi |
|---|---|---|
| Délai de livraison médian | forge et déploiements | effet sur le flux réel |
| Taux d'échec des changements | outil d'incidents | la vitesse ne doit pas dégrader la stabilité |
| Taille médiane des MR, durée de revue | forge | du code généré peu relu grossit les MR |
| Ressenti (3 questions sur 5) | enquête | adoption et confort |
| Usage hebdomadaire par équipe | statistiques du fournisseur | adoption, pas productivité |

Comparaison : chaque équipe pilote avec son propre trimestre précédent, et avec des équipes semblables sans l'outil, le <span class="term" data-term="comparison-group">groupe de comparaison</span>.

Requête d'exemple pour la taille des MR :

``` { .sql .ex-good title="Recommandé · mr_size.sql" }
--8<-- "devx-engineer/10-ai-assistant/fr/mr_size.sql"
```

#### 4. Lire le chiffre du fournisseur

Deux études donnent des résultats opposés :

- **Le chiffre du fournisseur, 55 %**, vient d'une expérience contrôlée sur une tâche courte : écrire un serveur HTTP en JavaScript. Elle a été publiée en prépublication en 2023 par des chercheurs liés au fournisseur [À prendre avec précaution : une seule tâche, auteurs liés au fournisseur, pas de relecture par les pairs au moment de la publication]. Une tâche courte et isolée ressemble peu au travail réel dans un gros dépôt existant.
- **Une étude de METR (juillet 2025)** a suivi 16 développeurs open source expérimentés, dans leurs propres dépôts. Elle a mesuré un ralentissement de 19 %, alors que les participants pensaient avoir gagné du temps [À prendre avec précaution : petit échantillon, outils du début de 2025]. Donc le ressenti seul ne suffit pas non plus.

Conclusion : aucun chiffre externe ne remplace une mesure sur notre propre flux.

#### 5. La grille de décision

| Résultat après le pilote | Recommandation |
|---|---|
| Délai en baisse, taux d'échec stable, ressenti positif | généraliser, avec la formation et la <span class="term" data-term="ai-usage-policy">politique d'usage</span> |
| Délai en baisse, taux d'échec ou taille des MR en hausse | ajuster : règles de revue, taille des MR, formation, puis nouvelle mesure |
| Aucun effet mesurable, ressenti positif | généraliser seulement si le coût est faible, en le présentant comme un outil de confort |
| Aucun effet et ressenti neutre ou négatif | arrêter ou changer d'outil |

#### Ce qu'un DevX Engineer ajoute

- Une **politique d'usage d'une page**, prête avant le pilote : données interdites, revue humaine obligatoire, droits limités pour les agents. Quatre rubriques suffisent :
    1. **Données** : ce qui ne doit jamais être collé ou envoyé (secrets, données personnelles, code sous contrat client).
    2. **Outils et droits** : outils autorisés, ce qu'un agent peut exécuter, sur quels dépôts.
    3. **Revue et responsabilité** : tout code généré passe en revue humaine, l'auteur de la MR en reste responsable.
    4. **Signaler un problème** : qui contacter en cas de fuite ou de comportement inattendu.
- Des **fichiers d'instructions dans les dépôts** (commandes de test, conventions), utiles à l'assistant comme aux nouveaux arrivants. Un fichier `AGENTS.md` à la racine, lu par plusieurs assistants (liste des outils compatibles à vérifier) :

    ``` { .markdown .ex-illus title="Illustration · AGENTS.md" }
    # orders-service
    ## Commandes
    - Tests : `uv run pytest`
    - Lint : `uv run ruff check . && uv run ruff format --check .`
    ## Conventions
    - Pas de SQL brut hors de `src/orders/repository.py`.
    ```

- Une restitution honnête, y compris si le résultat est décevant : c'est ce qui rend crédible la recommandation suivante.

#### Réponse orale possible

> « Je pose d'abord le cadre : données, contrat, droits des agents. Ensuite un pilote de six semaines avec quatre équipes variées, des mesures de départ, et un groupe de comparaison. Je mesure le délai, le taux d'échec, la taille des MR et le ressenti, pas le taux d'acceptation des suggestions. Le chiffre de 55 % vient d'une tâche isolée : je ne m'en sers pas pour décider. À la fin, une grille dit à l'avance ce qui mène à généraliser, ajuster ou arrêter. »

<div class="exec-run" data-exercise="devx-engineer/10-ai-assistant"></div>

**À relire** : [Assistants de code IA](../../knowledge/devx.md#assistants-de-code-ia), [Écrire un fichier d'instructions efficace](../../knowledge/ia-agents.md#ecrire-un-fichier-dinstructions-efficace), [Ce que l'AI Act change pour une équipe de dev](../../knowledge/ia-entreprise.md#ce-que-ca-change-pour-une-equipe-de-dev-et-de-qa), [Décider avec les données](../../knowledge/donnees-decision.md#decider-avec-les-donnees), [Prouver la valeur d'un outil par un pilote](../../knowledge/devx.md#prouver-la-valeur-dun-outil-par-un-pilote)

## Grille de préparation pour un exercice en direct

Avant de conclure une réponse, je vérifie que j'ai abordé :

- [ ] **Utilisateurs** : ai-je dit quels développeurs sont touchés, et combien ?
- [ ] **Mesure de départ** : ai-je demandé ou estimé le chiffre actuel ?
- [ ] **Solution minimale** : ai-je proposé une approche concrète, la plus légère qui suffit ?
- [ ] **Risques** : ai-je parlé de sécurité, de données personnelles, de fiabilité ou de coût quand c'est pertinent ?
- [ ] **Tests** : ai-je expliqué comment vérifier que l'outil ou la configuration fonctionne, et continue de fonctionner ?
- [ ] **Adoption** : ai-je dit comment les équipes vont découvrir, essayer et migrer, sans obligation inutile ?
- [ ] **Mesure du résultat** : ai-je défini comment prouver le gain ?
- [ ] **Maintenance** : ai-je dit qui maintient la solution, et comment elle évite de vieillir ?

### Si je bloque pendant l'entretien

Je peux verbaliser :

> « Je vais commencer par clarifier qui est concerné et quel est le chiffre de départ, puis proposer la solution la plus simple. Ensuite je regarderai les risques, l'adoption et la façon de mesurer le résultat. »

C'est préférable à une réponse précipitée. Pour un DevX Engineer, la capacité à partir des utilisateurs, à mesurer et à faire adopter une solution compte autant que la solution technique elle-même.

### Priorité de révision si je manque de temps

1. Accélérer un pipeline de CI ([exercice 1](#exercice-1-diviser-par-deux-la-duree-dun-pipeline-de-ci)).
2. Mesurer : métriques DORA et enquête développeurs ([exercices 5](#exercice-5-calculer-les-metriques-dora-a-partir-des-donnees) et [6](#exercice-6-analyser-une-enquete-developpeurs-sans-exposer-personne)).
3. Tests instables et quarantaine ([exercice 4](#exercice-4-detecter-et-mettre-en-quarantaine-les-tests-instables)).
4. Mise en route et Dockerfile ([exercices 2](#exercice-2-rendre-un-dockerfile-rapide-a-reconstruire) et [3](#exercice-3-ecrire-un-script-de-diagnostic-du-poste-doctor)).
5. Déployer un assistant de code IA ([exercice 10](#exercice-10-etude-de-cas-deployer-un-assistant-de-code-ia)).
6. Retirer un outil et mener une migration ([exercice 8](#exercice-8-preparer-le-retrait-dune-bibliotheque-interne)).
7. Templates et dérive ([exercice 7](#exercice-7-tester-un-template-de-service-et-suivre-sa-derive)).
8. Télémétrie d'usage d'un outil interne ([exercice 9](#exercice-9-mesurer-lusage-dune-cli-interne-sans-surveiller-les-developpeurs)).

Je ne récite pas ces réponses mot pour mot. Je les utilise comme structures, puis je les relie à mes propres expériences : un pipeline que j'ai accéléré, un outil que j'ai fait adopter, une migration que j'ai menée, avec mes chiffres.

## Mesurer le succès

Je sais que mon entraînement marche quand je résous un exercice en temps limité sans oublier la mesure ni l'adoption, pas quand j'ai lu tous les corrigés. Avant de commencer, je note une **base** : je fais trois exercices à blanc, chronométrés, et je compte les cases de la grille que j'ai couvertes. Je refais **la même mesure** une semaine plus tard sur trois autres exercices. La **métrique garde-fou** est la part de mes réponses qui s'appuient sur une histoire vécue : si elle baisse pendant que ma vitesse monte, je suis en train de réciter les corrigés.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| exercice chronométré, à voix haute | minutes pour arriver à une solution complète et expliquée | 20 minutes au plus pour un exercice de configuration [À prendre avec précaution : durée d'exemple, selon le format de l'entretien] | sans objet : pas de contrat externe |
| grille de préparation relue en fin de réponse | cases de la grille couvertes, sur 8 | au moins 7 sur 8, trois exercices sur trois [À prendre avec précaution : seuil d'exemple] | sans objet : pas de contrat externe |
| questions posées avant de répondre | nombre de questions de clarification posées au début | au moins deux à chaque exercice | sans objet : pas de contrat externe |
| histoire vécue en conclusion | part des exercices conclus par un exemple vécu et chiffré | 100 % des exercices des cinq premières priorités | sans objet : pas de contrat externe |
| code écrit sans corrigé sous les yeux | part des scripts qui tournent du premier coup sur l'exemple de l'énoncé | trois sur quatre [À prendre avec précaution : valeur d'exemple] | sans objet : pas de contrat externe |

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Coder tout de suite** : j'écris le YAML dès la fin de l'énoncé. | J'optimise peut-être un job hors du chemin critique, et je ne montre pas que je pars des utilisateurs. | Je pose deux ou trois questions et je mesure d'abord ([Comment utiliser ces exercices](#comment-utiliser-ces-exercices)). |
| **Mettre `.venv` en cache** : je mets tout l'environnement virtuel dans le cache de CI. | Une dépendance absente du lockfile passe inaperçue jusqu'à la production. | Je mets en cache le cache de téléchargement, clé sur le lockfile ([Exercice 1](#exercice-1-diviser-par-deux-la-duree-dun-pipeline-de-ci)). |
| **Ignorer un test instable** : je le marque `skip` pour débloquer la MR. | Il disparaît du rapport et peut cacher un vrai bug de concurrence. | Quarantaine non bloquante, avec ticket et date limite ([Exercice 4](#exercice-4-detecter-et-mettre-en-quarantaine-les-tests-instables)). |
| **Moyenne au lieu de médiane** : je calcule le délai de livraison en moyenne. | Quelques branches oubliées écrasent le chiffre. | Médiane, et je signale qu'un déploiement contient plusieurs commits ([Exercice 5](#exercice-5-calculer-les-metriques-dora-a-partir-des-donnees)). |
| **Afficher une petite équipe** : je publie les résultats d'une équipe de trois personnes. | Chacun devine qui a répondu quoi, et le taux de réponse s'effondre. | Seuil d'anonymat, pas de croisement fin ([Exercice 6](#exercice-6-analyser-une-enquete-developpeurs-sans-exposer-personne)). |
| **Inventorier avec une regex** : je cherche les usages d'une bibliothèque par recherche texte. | Je compte les commentaires et je rate les alias, donc le codemod oublie des dépôts. | J'utilise l'arbre syntaxique ([Exercice 8](#exercice-8-preparer-le-retrait-dune-bibliotheque-interne)). |
| **Télémétrie bavarde** : j'envoie les arguments de la commande et le nom de la machine. | Je collecte des secrets et des données personnelles, et les développeurs désactivent tout. | Le strict nécessaire, opt-out, envoi qui ne bloque jamais ([Exercice 9](#exercice-9-mesurer-lusage-dune-cli-interne-sans-surveiller-les-developpeurs)). |
