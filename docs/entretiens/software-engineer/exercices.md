# Entretien Software Engineer : les exercices en direct

!!! warning "Avertissement"
    Ces notes sont des pense-bêtes personnels, pas une source de vérité. Elles reflètent ma compréhension et mes choix : leur contenu reste subjectif, malgré les citations et les références qu'il contient. Il peut être incomplet, simplifié, inexact ou dépassé. Vérifiez toujours dans la documentation officielle avant de l'appliquer. Ce contenu est fourni tel quel, sans aucune garantie : son utilisation se fait sous votre seule responsabilité.

!!! audience "Pour qui, pour quoi"
    - **Métiers** : développeur back-end, développeur full-stack, développeur qui vise un poste de Software Engineer, QA qui passe au développement, tech lead qui fait passer des entretiens.
    - **Usages** : je m'entraîne en temps limité à un exercice de live coding (refactoring, TDD, N+1) ; je prépare un exercice de conception (endpoint REST, limiteur de débit) et je veux un corrigé de référence ; je répète à voix haute la réponse orale d'un exercice ; je fais passer un entretien et je cherche un exercice avec son corrigé et ses pièges.

Exercices pratiques avec corrigés détaillés. Cette page complète la page [les questions](questions.md). Il n'existe pas de réponse unique : ce sont des **réponses de référence concrètes**, avec le code, les tests, les contrats d'API, le découpage et la formulation orale.

Chaque exercice commence par une partie **En clair** : la situation racontée simplement, les mots à connaître avant de lire l'énoncé, une image de la vie courante, et ce que le recruteur cherche vraiment. Si je découvre le sujet, je lis cette partie d'abord.

Le poste visé est celui d'un développeur qui écrit, teste, relit et met en production son propre code, au sein d'une équipe. Les exercices sont donc surtout pratiques : refactoring, tests, base de données, API, concurrence, revue de code et découpage du travail.

## Comment utiliser cette page

En entretien en direct (live coding, pair programming, exercice au tableau), le recruteur regarde surtout **comment** je travaille, pas seulement si le code final compile. Pour chaque exercice :

1. Je lis l'énoncé sans regarder le corrigé, et je me chronomètre (20 à 40 minutes selon l'exercice).
2. **Je pose deux ou trois questions avant de coder** : « quelles entrées possibles ? », « que faire en cas d'erreur ? », « quel volume ? ». Je montre que je ne fonce pas tête baissée.
3. **Je pense à voix haute** : je dis ce que je vais faire avant de le faire, et pourquoi.
4. **Je commence par un test ou un exemple** : il fixe ce que « juste » veut dire, et il me sauve si je m'égare.
5. Je donne d'abord une solution simple qui marche, puis je l'améliore. Une solution optimale inachevée vaut moins qu'une solution simple terminée et testée.
6. **Je termine par les limites** : cas non gérés, performance, ce que je ferais avec plus de temps.

Les exemples de code sont volontairement petits pour être réalisables en entretien. Quand le même code est montré en plusieurs langages, des onglets `PHP`, `Python` et `Java` permettent de choisir le mien : le choix est gardé d'un exercice à l'autre et sur tout le site. Les autres exercices sont en Python, facile à transposer.

## Exercice 1. Refactorer une fonction longue sans changer son comportement

### En clair

**La situation.** Une fonction calcule le prix total d'une commande. Elle marche, mais elle est si confuse que personne n'ose la modifier. Je dois la rendre lisible sans changer un seul résultat, et prouver que je n'ai rien cassé.

**Les mots à connaître.**

- **Refactorer** : changer la forme du code sans changer ce qu'il fait. Même entrée, même résultat.
- **Test de caractérisation** : un test qui enregistre ce que le code renvoie aujourd'hui, même si c'est discutable, pour remarquer le moindre changement.
- **Nombre magique** : un nombre écrit tel quel dans le code, sans nom, comme `1.2` à la place de `VAT_RATE`.
- **Clause de garde** : un `if` en haut de la fonction qui sort tout de suite dans un cas particulier (commande absente, liste vide), pour ne pas emboîter les `if`.
- **Nombre flottant** : un nombre à virgule que l'ordinateur stocke de façon approchée : `0.1 + 0.2` donne `0.30000000000000004`.

!!! noob "As noob"
    C'est ranger un atelier encombré sans changer ce qu'il fabrique. Avant de déplacer quoi que ce soit, je photographie chaque objet fabriqué aujourd'hui (les tests). Après chaque petit rangement, je refabrique les objets et je les compare aux photos. **Je fige d'abord ce que fait le code, puis je change sa forme par petits pas, en vérifiant à chaque pas.**

**Ce que le recruteur regarde.** Que j'écrive les tests avant de toucher au code, que j'avance par petits pas, et que je refuse de glisser un changement de comportement (comme le passage aux centimes) dans le nettoyage.

### Énoncé

Le recruteur me montre une fonction qui calcule le total d'une commande. Elle fonctionne, mais personne n'ose la modifier. Il me demande de la rendre lisible sans changer son comportement, puis d'expliquer comment je m'assure de ne rien avoir cassé.

=== "PHP"

    ``` { .php .ex-bad title="À éviter" }
    // À éviter : noms sans sens, trois niveaux d'imbrication, nombres magiques
    function calc($o, $t) {
        if ($o !== null) {
            if (count($o['items']) > 0) {
                $s = 0;
                foreach ($o['items'] as $i) {
                    $s = $s + $i['price'] * $i['qty'];
                }
                if ($t === 'gold') {
                    $s = $s - $s * 0.2;
                } elseif ($t === 'silver') {
                    $s = $s - $s * 0.1;
                }
                if ($s < 50) {
                    $s = $s + 4.9;
                }
                $s = $s * 1.2;
                return round($s, 2);
            } else {
                return 0;
            }
        } else {
            throw new Exception('error');
        }
    }
    ```

=== "Python"

    ``` { .python .ex-bad title="À éviter" }
    # À éviter : noms sans sens, trois niveaux d'imbrication, nombres magiques
    def calc(o, t):
        if o is not None:
            if len(o["items"]) > 0:
                s = 0
                for i in o["items"]:
                    s = s + i["price"] * i["qty"]
                if t == "gold":
                    s = s - s * 0.2
                elif t == "silver":
                    s = s - s * 0.1
                if s < 50:
                    s = s + 4.9
                s = s * 1.2
                return round(s, 2)
            else:
                return 0
        else:
            raise Exception("error")
    ```

=== "Java"

    ``` { .java .ex-bad title="À éviter" }
    // À éviter : noms sans sens, trois niveaux d'imbrication, nombres magiques
    static double calc(Map<String, Object> o, String t) {
        if (o != null) {
            List<Map<String, Number>> items = (List<Map<String, Number>>) o.get("items");
            if (items.size() > 0) {
                double s = 0;
                for (Map<String, Number> i : items) {
                    s = s + i.get("price").doubleValue() * i.get("qty").intValue();
                }
                if ("gold".equals(t)) {
                    s = s - s * 0.2;
                } else if ("silver".equals(t)) {
                    s = s - s * 0.1;
                }
                if (s < 50) {
                    s = s + 4.9;
                }
                s = s * 1.2;
                return Math.round(s * 100) / 100.0;
            } else {
                return 0;
            }
        } else {
            throw new RuntimeException("error");
        }
    }
    ```

**Ce qu'on me demande**, en 30 minutes, dans le langage de mon choix parmi PHP, Python et Java :

1. Les tests qui prouvent que le comportement ne change pas.
2. La fonction refactorée, qui donne le même résultat pour toutes les entrées.
3. La liste des problèmes que je vois, et ce que je laisse pour une autre MR.

### Corrigé attendu

#### Problèmes à relever

- **Noms sans sens** : `calc`, `o`, `t`, `s`, `i` obligent à lire tout le code pour comprendre.
- **Imbrication** : trois niveaux de `if` pour un flux simple. Des <span class="term" data-term="guard-clause">clauses de garde</span> l'aplatissent.
- **<span class="term" data-term="magic-number">Nombres magiques</span>** : `0.2`, `0.1`, `50`, `4.9`, `1.2` ne disent pas ce qu'ils représentent (remise, seuil de livraison gratuite, frais, TVA).
- **Plusieurs responsabilités** : sous-total, remise, livraison et TVA dans un seul bloc.
- **Exception générique** : `Exception("error")` ne dit rien à l'appelant.
- **Argent en nombres flottants** : source d'erreurs d'arrondi. C'est un vrai problème, mais le corriger **change le comportement** : ce sera un commit séparé, pas une partie du refactoring.

#### Étape 1 : figer le comportement actuel

Avant de toucher au code, des <span class="term" data-term="characterization-test">tests de caractérisation</span> enregistrent ce que la fonction renvoie aujourd'hui :

``` { .python .ex-good title="Recommandé · test_characterization.py" }
--8<-- "software-engineer/01-refactor-order-total/fr/test_characterization.py"
```

Les cas couvrent chaque branche : chaque niveau de remise, un niveau inconnu, sous le seuil de livraison gratuite et au-dessus, la liste vide, l'absence de commande.

#### Étape 2 : refactorer en petits pas

Ordre des transformations, avec les tests lancés après chacune : renommer, remplacer les nombres par des constantes, aplatir avec des clauses de garde, extraire le sous-total et les frais de port.

=== "PHP"

    ``` { .php .ex-good title="Recommandé" }
    <?php

    declare(strict_types=1);

    // Bien : chaque nombre porte un nom métier
    const DISCOUNT_BY_TIER = ['gold' => 0.20, 'silver' => 0.10];
    const FREE_SHIPPING_THRESHOLD = 50;
    const SHIPPING_FEE = 4.90;
    const VAT_RATE = 0.20;

    // Bien : clauses de garde, puis un calcul qui se lit comme la règle métier
    function orderTotal(?array $order, ?string $tier): float
    {
        if ($order === null) {
            throw new InvalidArgumentException('Order is required.');
        }
        if ($order['items'] === []) {
            return 0;
        }

        $subtotal = itemsSubtotal($order['items']);
        $discounted = $subtotal * (1 - (DISCOUNT_BY_TIER[$tier] ?? 0));
        $withShipping = $discounted + shippingFee($discounted);

        return round($withShipping * (1 + VAT_RATE), 2);
    }

    // Bien : le sous-total extrait dans sa propre fonction
    function itemsSubtotal(array $items): float
    {
        return array_sum(array_map(fn (array $item) => $item['price'] * $item['qty'], $items));
    }

    // Bien : la règle des frais de port, isolée et nommée
    function shippingFee(float $amount): float
    {
        return $amount < FREE_SHIPPING_THRESHOLD ? SHIPPING_FEE : 0;
    }
    ```

=== "Python"

    ``` { .python .ex-good title="Recommandé · order_total.py" }
    --8<-- "software-engineer/01-refactor-order-total/fr/order_total.py"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommandé" }
    // Bien : une classe qui regroupe les constantes nommées et les étapes du calcul
    final class OrderPricing {
        private static final Map<String, Double> DISCOUNT_BY_TIER = Map.of("gold", 0.20, "silver", 0.10);
        private static final double FREE_SHIPPING_THRESHOLD = 50;
        private static final double SHIPPING_FEE = 4.90;
        private static final double VAT_RATE = 0.20;

        record Item(double price, int qty) {}

        // Bien : clauses de garde, puis un calcul qui se lit comme la règle métier
        static double orderTotal(List<Item> items, String tier) {
            if (items == null) {
                throw new IllegalArgumentException("Order is required.");
            }
            if (items.isEmpty()) {
                return 0;
            }

            double subtotal = itemsSubtotal(items);
            double discounted = subtotal * (1 - discountRate(tier));
            double withShipping = discounted + shippingFee(discounted);

            return Math.round(withShipping * (1 + VAT_RATE) * 100) / 100.0;
        }

        // Bien : un niveau inconnu ou absent ne donne aucune remise
        private static double discountRate(String tier) {
            return tier == null ? 0.0 : DISCOUNT_BY_TIER.getOrDefault(tier, 0.0);
        }

        // Bien : le sous-total extrait dans sa propre méthode
        private static double itemsSubtotal(List<Item> items) {
            return items.stream().mapToDouble(item -> item.price() * item.qty()).sum();
        }

        // Bien : la règle des frais de port, isolée et nommée
        private static double shippingFee(double amount) {
            return amount < FREE_SHIPPING_THRESHOLD ? SHIPPING_FEE : 0;
        }
    }
    ```

Les nouvelles exceptions (`InvalidArgumentException` en PHP, `ValueError` en Python, `IllegalArgumentException` en Java) sont plus précises, mais elles héritent toutes de l'exception générique d'origine. Donc un appelant qui attrapait `Exception` les attrape toujours, et continue de fonctionner. Les tests de caractérisation, adaptés au nouveau nom de la fonction, restent verts.

#### Étape 3 : prouver l'équivalence plus largement

Pour une fonction de calcul, je peux comparer l'ancienne et la nouvelle version sur beaucoup d'entrées aléatoires, le temps du refactoring :

``` { .python .ex-good title="Recommandé · test_equivalence.py" }
--8<-- "software-engineer/01-refactor-order-total/fr/test_equivalence.py"
```

Une fois le refactoring fusionné, je supprime `calc` et ce test.

#### Ce que j'ajoute en plus

- Je fais **un commit `refactor:` par transformation**, ou au moins un commit de refactoring séparé du suivant.
- Je signale les questions métier découvertes, sans les corriger en douce : la TVA s'applique-t-elle aux frais de port ? Le seuil de livraison gratuite se calcule-t-il avant ou après remise ?
- Je propose ensuite, dans une MR séparée avec ses propres tests, le passage des montants en centimes entiers : c'est un **changement de comportement** (les arrondis bougent), il doit être visible et validé.

#### Réponse orale possible

> « Je ne touche pas au code avant d'avoir des tests qui figent son comportement actuel, une branche par cas. Ensuite je fais de petites transformations, tests lancés à chaque fois : renommer, nommer les constantes, aplatir avec des clauses de garde, extraire le sous-total et les frais de port. Je ne corrige pas l'usage des flottants dans ce refactoring, parce que ça change les arrondis : je le signale et je le propose dans une MR séparée. Et je note les questions métier que j'ai découvertes, comme la TVA sur les frais de port. »

<div class="exec-run" data-exercise="software-engineer/01-refactor-order-total"></div>

**À relire** : [Refactoring en petits pas](../../knowledge/principes-conception.md#refactoring-en-petits-pas), [Clauses de garde](../../knowledge/principes-conception.md#clauses-de-garde), [Tests de caractérisation et golden master](../../knowledge/conception-tests.md#tests-de-caracterisation-et-golden-master), [Pas de valeur magique](../../knowledge/qualite.md#pas-de-valeur-magique), [L'argent en centimes entiers](../../knowledge/qualite.md#largent-en-centimes-entiers), [Nommer selon l'intention](../../knowledge/principes-conception.md#nommer-selon-lintention).

## Exercice 2. Corriger un bug à partir d'un test qui échoue

### En clair

**La situation.** Une fonction partage une addition entre amis. Pour 10 € entre trois personnes, la somme des parts fait 9,99 € : un centime disparaît. Un collègue a écrit le test qui le montre. Je corrige la fonction et j'ajoute les tests qui manquaient.

**Les mots à connaître.**

- **Division entière** (`//` en Python) : une division qui garde seulement la partie entière : `1000 // 3` donne `333`, et le reste est jeté.
- **Reste** : ce qui reste après la division entière. `divmod(1000, 3)` donne les deux d'un coup : `(333, 1)`.
- **Centimes entiers** : stocker 10 € comme `1000`, pour éviter les erreurs d'arrondi des nombres à virgule.
- **Invariant** : une règle toujours vraie, quelles que soient les entrées. Ici : la somme des parts est égale au total.
- **Test par propriété** : un test qui génère des centaines d'entrées (avec Hypothesis) et vérifie l'invariant sur chacune.

!!! noob "As noob"
    Trois amis se partagent 1 000 pièces d'un centime. Si chacun en prend 333, une pièce reste sur la table. Il faut décider qui la prend, et vérifier qu'aucune pièce ne se perd, quel que soit le montant. **Le total partagé doit toujours retomber exactement sur le total de départ.**

**Ce que le recruteur regarde.** Que je lise l'échec avant de coder, que je pose la question métier (qui paie le centime en plus), et que je teste la règle générale, pas seulement l'exemple du collègue.

### Énoncé

Un client signale qu'un partage d'addition entre amis « perd des centimes ». Un collègue a écrit le test qui reproduit le problème, il échoue. Le recruteur me demande de corriger la fonction.

``` { .python .ex-bad title="À éviter" }
# À éviter : la division entière perd le reste
def split_bill(total_cents: int, people: int) -> list[int]:
    share = total_cents // people
    return [share] * people


# Exemple : le test du collègue, qui reproduit le bug
def test_split_keeps_the_total():
    shares = split_bill(1000, 3)
    assert sum(shares) == 1000
```

``` { .text .ex-ref title="Référence · sortie de pytest" }
FAILED test_split_keeps_the_total - assert 999 == 1000
```

**Ce qu'on me demande**, en 20 minutes, en Python avec pytest (Hypothesis est déjà installé dans le projet) :

1. La correction de `split_bill`, avec le test du collègue au vert.
2. Les tests qui manquaient, cas limites compris.
3. Les questions métier que je pose avant de choisir une règle.

### Corrigé attendu

#### 1. Lire l'échec avant de coder

`1000 // 3` vaut `333`, et `333 x 3` vaut `999`. Le centime restant est perdu. Le test est juste : la somme des parts doit toujours être égale au total. C'est un <span class="term" data-term="invariant">invariant</span> de la fonction.

#### 2. Poser les questions métier

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Qui paie le centime en plus ? » (Les premières personnes de la liste, par convention.)
- « Que faire avec `people = 0` ou un total négatif ? » (Refuser avec une erreur claire.)
- « Les parts doivent-elles différer d'au plus un centime ? » (Oui, sinon le partage n'est pas équitable.)

#### 3. Corriger avec le changement minimal

``` { .python .ex-good title="Recommandé · split_bill.py" }
--8<-- "software-engineer/02-split-bill/fr/split_bill.py"
```

`divmod(1000, 3)` donne `(333, 1)` : la première personne paie 334, les deux autres 333.

#### 4. Ajouter les tests qui manquaient

``` { .python .ex-good title="Recommandé · test_split_bill.py" }
--8<-- "software-engineer/02-split-bill/fr/test_split_bill.py"
```

#### 5. Tester l'invariant sur beaucoup de cas

Un test par propriété vérifie la règle sur des centaines d'entrées générées, au lieu de quelques exemples choisis à la main :

``` { .python .ex-good title="Recommandé · test_split_invariants.py" }
--8<-- "software-engineer/02-split-bill/fr/test_split_invariants.py"
```

#### Ce que j'ajoute en plus

- Je cherche si la même erreur existe ailleurs : toute division d'un montant (remboursement partiel, paiement en plusieurs fois) a le même risque.
- Je vérifie si des données déjà enregistrées sont fausses (des additions partagées avec un centime perdu), et je propose une correction si l'écart a un impact.
- Je mets le test qui échouait dans le même commit que la correction : `fix(bill): keep the total when splitting`.

#### Réponse orale possible

> « Je lis d'abord l'échec : 999 au lieu de 1000, c'est le reste de la division entière qui est perdu. Je pose la question métier de qui paie le centime, puis je fais la correction minimale avec `divmod`. J'ajoute les cas limites, zéro personne et division exacte, et un test par propriété qui vérifie l'invariant : la somme des parts est toujours égale au total, et les parts diffèrent d'au plus un centime. Enfin, je cherche le même motif dans les autres calculs de montants. »

<div class="exec-run" data-exercise="software-engineer/02-split-bill"></div>

**À relire** : [Test par propriétés](../../knowledge/conception-tests.md#test-par-proprietes-property-based-testing), [Partitions d'équivalence et valeurs limites](../../knowledge/conception-tests.md#partitions-dequivalence-et-valeurs-limites), [L'argent en centimes entiers](../../knowledge/qualite.md#largent-en-centimes-entiers), [Trouver la cause : déboguer méthodiquement](../../knowledge/incidents.md#trouver-la-cause-deboguer-methodiquement).

## Exercice 3. Écrire une fonction pure en TDD

### En clair

**La situation.** Une bibliothèque veut calculer les pénalités de retard : 50 centimes par jour, plafonnées à 10 €, et rien pour les abonnés premium. J'écris la fonction en TDD, c'est-à-dire chaque test avant le code qui le fait passer, et je montre chaque étape.

**Les mots à connaître.**

- **TDD** (développement piloté par les tests) : j'écris un test qui échoue, puis le code minimal qui le fait passer, puis je nettoie. Et je recommence.
- **Rouge, vert, nettoyage** : les trois temps d'un cycle. Le test échoue (rouge), il passe (vert), puis j'améliore le code sans casser les tests.
- **Fonction pure** : une fonction dont le résultat dépend seulement de ses paramètres. Elle ne lit ni l'horloge ni la base, donc le même appel donne toujours le même résultat.
- **Valeur limite** : la valeur pile au bord d'une règle, comme 20 jours, qui donnent exactement le plafond de 10 €. C'est là qu'un `<` à la place de `<=` se cache.
- **Test paramétré** : un seul test qui tourne sur une liste de cas, chacun avec ses entrées et son résultat attendu.

!!! noob "As noob"
    C'est monter un meuble en vérifiant chaque étape avant de passer à la suivante. Je ne visse pas tout pour regarder ensuite si ça tient : je vérifie après chaque vis. **Un petit test, un petit bout de code, et je recommence, du cas le plus simple au plus riche.**

**Ce que le recruteur regarde.** Que j'écrive vraiment le test avant le code, par petits cycles, que je teste la valeur pile au plafond, et que la fonction reste pure.

### Énoncé

Une bibliothèque municipale veut calculer les pénalités de retard :

- rendu à temps ou en avance : 0 ;
- 50 centimes par jour de retard ;
- plafond de 10 € par emprunt ;
- les abonnés premium ne paient jamais de pénalité.

Le recruteur me demande d'écrire la fonction en TDD, en montrant les étapes.

**Ce qu'on me demande**, en 30 minutes, dans le langage de mon choix parmi PHP, Python et Java :

1. La fonction, qui reçoit le nombre de jours de retard (déjà calculé ailleurs) et l'information « abonné premium », et renvoie la pénalité.
2. Ses tests, écrits avant le code, un cycle à la fois, en commentant chaque étape à voix haute.

### Corrigé attendu

#### 1. Écrire la liste des tests avant le premier test

Le <span class="term" data-term="tdd">TDD</span> commence par une liste de scénarios, du plus simple au plus riche :

1. 0 jour de retard : 0.
2. 1 jour : 50.
3. 3 jours : 150.
4. 20 jours : 1 000 (exactement le plafond).
5. 30 jours : 1 000 (plafonné).
6. Rendu en avance (jours négatifs) : 0.
7. Abonné premium, 30 jours : 0.

#### 2. Faire passer les tests un par un

Chaque tour suit le même rythme : un test qui échoue, puis le code minimal qui le fait passer.

- **Tour 1** : le test « 0 jour » échoue, parce que la fonction n'existe pas encore. J'écris `return 0`.
- **Tour 2** : le test « 1 jour » échoue. J'écris `return days_late * 50`, et le test « 0 jour » reste vert.
- **Tours 3 et 4** : les tests « 3 jours » et « 20 jours » passent sans rien changer.
- **Tour 5** : le test « 30 jours » échoue, parce que la pénalité dépasse 10 €. J'ajoute le plafond.
- **Tour 6** : le test « rendu en avance » échoue, parce que des jours négatifs donnent une pénalité négative. J'ajoute `max(0, ...)`.
- **Tour 7** : le test « abonné premium » échoue. J'ajoute la règle premium.

Chaque fois que tout est vert, je regarde si le code mérite un nettoyage, par exemple nommer les constantes.

#### 3. Résultat : le code et ses tests

=== "PHP"

    ``` { .php .ex-good title="Recommandé" }
    <?php

    declare(strict_types=1);

    // Bien : une fonction pure, montants en centimes entiers, constantes nommées
    final class LateFee
    {
        private const CENTS_PER_DAY = 50;
        private const CAP_CENTS = 1000;

        // Bien : premium et retour à temps d'abord, puis le plafond
        public static function cents(int $daysLate, bool $isPremium): int
        {
            if ($isPremium || $daysLate <= 0) {
                return 0;
            }

            return min($daysLate * self::CENTS_PER_DAY, self::CAP_CENTS);
        }
    }
    ```

    ``` { .php .ex-good title="Recommandé" }
    <?php

    use PHPUnit\Framework\Attributes\DataProvider;
    use PHPUnit\Framework\TestCase;

    // Bien : la liste des scénarios devient un fournisseur de données lisible
    final class LateFeeTest extends TestCase
    {
        // Bien : un cas nommé par scénario, dont le bord exact du plafond
        public static function cases(): array
        {
            return [
                'on time' => [0, false, 0],
                'one day' => [1, false, 50],
                'three days' => [3, false, 150],
                'exactly the cap' => [20, false, 1000],
                'above the cap' => [30, false, 1000],
                'returned early' => [-2, false, 0],
                'premium member' => [30, true, 0],
            ];
        }

        // Bien : un seul test paramétré
        #[DataProvider('cases')]
        public function testLateFee(int $daysLate, bool $isPremium, int $expected): void
        {
            self::assertSame($expected, LateFee::cents($daysLate, $isPremium));
        }
    }
    ```

=== "Python"

    ``` { .python .ex-good title="Recommandé · late_fee.py" }
    --8<-- "software-engineer/03-late-fee/fr/late_fee.py"
    ```

    ``` { .python .ex-good title="Recommandé · test_late_fee.py" }
    --8<-- "software-engineer/03-late-fee/fr/test_late_fee.py"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommandé" }
    // Bien : une fonction pure, montants en centimes entiers, constantes nommées
    final class LateFee {
        private static final int CENTS_PER_DAY = 50;
        private static final int CAP_CENTS = 1000;

        // Bien : premium et retour à temps d'abord, puis le plafond
        static int cents(int daysLate, boolean isPremium) {
            if (isPremium || daysLate <= 0) {
                return 0;
            }
            return Math.min(daysLate * CENTS_PER_DAY, CAP_CENTS);
        }
    }
    ```

    ``` { .java .ex-good title="Recommandé" }
    import static org.junit.jupiter.api.Assertions.assertEquals;

    import org.junit.jupiter.params.ParameterizedTest;
    import org.junit.jupiter.params.provider.CsvSource;

    // Bien : la liste des scénarios devient un test paramétré
    class LateFeeTest {
        // Bien : un cas par ligne, dont le bord exact du plafond
        @ParameterizedTest(name = "{0} days, premium={1}: {2} cents")
        @CsvSource({
            "0, false, 0",
            "1, false, 50",
            "3, false, 150",
            "20, false, 1000",
            "30, false, 1000",
            "-2, false, 0",
            "30, true, 0"
        })
        void lateFee(int daysLate, boolean isPremium, int expected) {
            assertEquals(expected, LateFee.cents(daysLate, isPremium));
        }
    }
    ```

#### 4. Les choix à expliquer

- **Montants en centimes entiers** : pas d'arrondi de nombre flottant.
- **<span class="term" data-term="pure-function">Fonction pure</span>** : elle reçoit le nombre de jours, elle ne lit pas l'horloge. Le calcul du nombre de jours (avec les fuseaux horaires et les jours de fermeture) est une autre fonction, testée à part.
- **Un test pour chaque bord** : 20 jours tombe exactement sur le plafond, c'est la <span class="term" data-term="edge-case">valeur limite</span> où une erreur `<` au lieu de `<=` se cache.

#### Ce que j'ajoute en plus

- Je demande les règles qui manquent : existe-t-il aussi un plafond par abonné, tous emprunts confondus ? Les jours de fermeture comptent-ils ?
- Je montre la liste des tests au Product Owner : elle se lit comme une spécification.

#### Réponse orale possible

> « J'écris d'abord la liste des cas, du plus simple au plus riche, puis je les transforme un par un en test qui échoue, avec le code minimal pour le faire passer. Les montants sont en centimes, et la fonction ne lit pas l'horloge pour rester pure et facile à tester. Je teste exactement la valeur du plafond, parce que c'est là qu'une erreur de comparaison se cache. À la fin, la liste des tests est la spécification, et je la fais relire par le métier. »

<div class="exec-run" data-exercise="software-engineer/03-late-fee"></div>

**À relire** : [TDD en pratique](../../knowledge/conception-tests.md#tdd-en-pratique), [Partitions d'équivalence et valeurs limites](../../knowledge/conception-tests.md#partitions-dequivalence-et-valeurs-limites), [L'argent en centimes entiers](../../knowledge/qualite.md#largent-en-centimes-entiers).

## Exercice 4. Corriger une requête N+1

### En clair

**La situation.** Une page d'administration affiche 50 commandes et met 3 secondes à s'ouvrir. Le code demande à la base le nom du client et le nombre d'articles commande par commande, dans une boucle. Je trouve le problème, je le corrige, et j'écris un test qui l'empêche de revenir.

**Les mots à connaître.**

- **Requête** : une question envoyée à la base de données, en SQL.
- **Aller-retour** : le trajet d'une requête jusqu'à la base, puis de la réponse jusqu'au programme. Chacun coûte quelques millisecondes, même pour une requête simple.
- **Problème N+1** : 1 requête pour la liste, puis 1 requête de plus pour chacune des N lignes. Pour 50 commandes, 51 requêtes au lieu d'une.
- **Jointure** (`JOIN`) : une requête qui assemble deux tables d'un coup, par exemple chaque commande avec le nom de son client.
- **Index** : une table des matières que la base tient à jour sur une colonne, pour trouver des lignes sans tout parcourir.
- **Plan d'exécution** : la façon dont la base prévoit de lire les données, affichée par `EXPLAIN`.

!!! noob "As noob"
    C'est faire les courses pour 50 recettes en retournant au magasin pour chaque ingrédient, au lieu d'y aller une fois avec une liste. Chaque trajet est court, mais 101 trajets prennent du temps. **Je regroupe les demandes pour que le nombre de trajets ne dépende plus du nombre de lignes.**

**Ce que le recruteur regarde.** Que je repère la requête dans la boucle, que je chiffre le nombre de requêtes, et que je protège la correction par un test qui compte les requêtes.

### Énoncé

La page d'administration des commandes met 3 secondes à s'afficher. Le recruteur me montre la fonction qui prépare les données et me demande de trouver le problème, de le corriger et de l'empêcher de revenir.

``` { .python .ex-bad title="À éviter" }
# À éviter : deux requêtes par commande dans la boucle
def orders_page(conn, limit: int = 50) -> list[dict]:
    orders = conn.execute(
        "SELECT id, customer_id, total_cents FROM orders ORDER BY id DESC LIMIT %s",
        (limit,),
    ).fetchall()
    result = []
    for order in orders:
        customer = conn.execute(
            "SELECT name FROM customers WHERE id = %s", (order.customer_id,)
        ).fetchone()
        item_count = conn.execute(
            "SELECT COUNT(*) FROM order_items WHERE order_id = %s", (order.id,)
        ).fetchone()[0]
        result.append(
            {"id": order.id, "customer": customer.name,
             "total_cents": order.total_cents, "items": item_count}
        )
    return result
```

Les tests du projet ont déjà une fixture pytest `db` (une base jetable) et une fonction `create_orders(db, count, items_per_order)` qui remplit les tables.

**Ce qu'on me demande**, en 30 minutes, en Python :

1. Le nom du problème et le nombre de requêtes qu'il coûte.
2. La fonction corrigée, qui renvoie le même résultat.
3. Un test qui échoue si le problème revient.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « Quelle base, et le projet passe-t-il par un ORM ? » (PostgreSQL, avec du SQL écrit à la main, sans ORM.)
- « Combien de commandes la page affiche-t-elle ? » (50, la valeur par défaut de `limit`.)
- « Sait-on où passent les 3 secondes ? » (Non, personne n'a mesuré : les logs SQL peuvent être activés en développement.)
- « Existe-t-il un index sur `order_items.order_id` ? » (Le recruteur ne sait pas : je le vérifierai avec le plan d'exécution.)

### Corrigé attendu

#### 1. Nommer le problème et le chiffrer

Je compte les requêtes pour une page de 50 commandes :

- 1 requête pour la liste des commandes ;
- 50 requêtes pour le nom du client, une par commande ;
- 50 requêtes pour le nombre d'articles, une par commande.

Soit 101 <span class="term" data-term="round-trip">allers-retours</span> avec la base. C'est un double <span class="term" data-term="n-plus-one">problème N+1</span> : 1 requête pour la liste, puis N requêtes de plus, une par ligne, et ici deux fois. Chaque requête est rapide, mais chaque aller-retour réseau coûte quelques millisecondes, et leur nombre grandit avec la taille de la page. Donc plus la page est grande, plus elle est lente.

Première chose à faire en entretien : le dire, puis proposer de le mesurer (logs SQL, ou un compteur de requêtes dans un test).

#### 2. Option A : une seule requête

``` { .python .ex-good title="Recommandé · orders_page_join.py" }
--8<-- "software-engineer/04-n-plus-one/fr/orders_page_join.py"
```

Points à expliquer :

- Je choisis **d'abord** les 50 commandes de la page (`WITH page`), puis je fais la jointure. Donc je ne compte que les articles de ces 50 commandes, pas ceux de toute la table.
- `LEFT JOIN` et `COUNT(i.id)` : une commande sans article affiche 0 au lieu de disparaître.
- Un index sur `order_items(order_id)` est indispensable. Sans lui, chaque comptage parcourt toute la table pour trouver les articles d'une commande. Je vérifie qu'il est utilisé avec le <span class="term" data-term="execution-plan">plan d'exécution</span>.

#### 3. Option B : deux ou trois requêtes groupées

Si la requête unique devient trop complexe, je garde des requêtes simples mais **en nombre fixe**, avec `IN` ou `ANY` :

``` { .python .ex-good title="Recommandé · orders_page_batched.py" }
--8<-- "software-engineer/04-n-plus-one/fr/orders_page_batched.py"
```

Trois requêtes, quelle que soit la taille de la page. C'est aussi ce que fait un ORM avec un <span class="term" data-term="eager-loading">chargement anticipé</span> « par lot » (`selectinload` en SQLAlchemy).

#### 4. Empêcher le retour du problème

``` { .python .ex-good title="Recommandé · test_query_count.py" }
--8<-- "software-engineer/04-n-plus-one/fr/test_query_count.py"
```

Le test échoue avec l'ancienne version (11 puis 101 requêtes) et reste vert tant que le nombre de requêtes ne dépend pas du nombre de lignes.

#### Ce que j'ajoute en plus

- Je mesure avant et après sur des données réalistes, et je donne le chiffre dans la MR (par exemple « 101 requêtes, 3 s ; 1 requête, 40 ms », chiffres d'exemple).
- Je cherche les autres boucles qui font une requête par élément dans le même module.
- Si le projet utilise un ORM, j'active les logs SQL en développement pour voir ces boucles tout de suite.

#### Réponse orale possible

> « Je vois une requête dans une boucle : 101 requêtes pour 50 commandes, c'est un double N+1. Je choisirais d'abord la page de commandes, puis une jointure pour les clients et un `COUNT` groupé pour les articles, en une seule requête, avec un index sur `order_items.order_id`. Si la requête devient trop complexe, trois requêtes groupées avec `ANY` conviennent aussi : ce qui compte, c'est que leur nombre ne dépende plus du nombre de lignes. Et j'ajoute un test qui compte les requêtes avec 5 et 50 commandes, pour que le problème ne revienne pas. »

<div class="exec-run" data-exercise="software-engineer/04-n-plus-one"></div>

**À relire** : [Le problème N+1](../../knowledge/sql.md#le-probleme-n1), [Chargement paresseux ou anticipé](../../knowledge/sql.md#chargement-paresseux-ou-anticipe), [EXPLAIN](../../knowledge/sql.md#explain), [Quand un index aide](../../knowledge/sql.md#quand-un-index-aide), [Sous-requête et CTE](../../knowledge/sql.md#sous-requete-et-cte-with).

## Exercice 5. Concevoir un petit endpoint REST avec erreurs et pagination

### En clair

**La situation.** L'application mobile doit afficher l'historique des commandes d'un client, du plus récent au plus ancien, et certains clients en ont des dizaines de milliers. Je décris d'abord ce que l'application envoie et ce qu'elle reçoit (le contrat), puis j'écris le code.

**Les mots à connaître.**

- **Endpoint** : une adresse de l'API qui répond à une demande précise, comme `GET /customers/42/orders`.
- **Contrat d'API** : la description de ce qui est envoyé et de ce qui revient, codes d'erreur compris, sur laquelle l'équipe mobile et moi nous mettons d'accord.
- **Pagination par curseur** : au lieu de « page 37 », la réponse donne un marqueur, le curseur, qui veut dire « reprendre après cette commande-là ». L'application le renvoie pour avoir la suite.
- **Code HTTP** : le nombre qui résume la réponse : `200` tout va bien, `404` introuvable, `422` demande mal remplie.
- **Problem Details** : un format standard pour décrire une erreur en JSON, le même dans toute l'API.
- **Index composite** : un index sur plusieurs colonnes à la fois, ici le client, la date et l'identifiant, dans l'ordre où la requête les lit.

!!! noob "As noob"
    Le curseur est un marque-page. Avec « page 37 », si dix commandes arrivent pendant que je lis, tout se décale et je revois des lignes déjà lues. Avec un marque-page posé sur la dernière commande lue, je reprends exactement après elle. Limite de l'image : je ne peux pas sauter directement à la page 37, ce qui convient ici, car le mobile fait seulement « charger plus ». **Je reprends après la dernière ligne vue, pas à un numéro de page.**

**Ce que le recruteur regarde.** Que je pense à l'autorisation (un client ne voit que ses commandes), à des erreurs claires, et à une pagination qui reste juste et rapide sur un gros historique.

### Énoncé

L'application mobile doit afficher l'historique des commandes d'un client, du plus récent au plus ancien, avec un filtre optionnel par statut. Un client B2B peut avoir des dizaines de milliers de commandes. Le recruteur me demande de proposer le contrat de l'API, puis de coder l'endpoint.

La base est PostgreSQL. Les statuts possibles sont `pending`, `paid`, `shipped` et `cancelled`. L'authentification existe déjà : une fonction `current_customer_id(request)` renvoie le client du jeton vérifié, et un `order_repository` exécute les requêtes SQL.

**Ce qu'on me demande**, en 40 minutes :

1. Le contrat : la requête, la réponse et les codes d'erreur.
2. La requête SQL et l'index qu'il lui faut.
3. Le code de l'endpoint, en Python avec FastAPI.
4. La liste des tests que j'écrirais.

### Corrigé attendu

#### 1. Questions à poser

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Le client ne voit-il que ses propres commandes ? (Oui : <span class="term" data-term="authorization">autorisation</span> obligatoire.)
- Le mobile a-t-il besoin d'aller à la page 37 directement, ou seulement de « charger plus » ? (Charger plus : la <span class="term" data-term="cursor-pagination">pagination par curseur</span> convient.)
- Quels champs sont affichés dans la liste ? (L'identifiant, le statut, le total et la date de création : pas le détail des articles.)

#### 2. Le contrat

``` { .http .ex-ref title="Référence · requête HTTP" }
GET /customers/42/orders?status=shipped&limit=20&cursor=eyJjIjoi...
Authorization: Bearer <token>
```

| Situation | Code | Corps |
|---|---|---|
| Succès | `200` | `{"items": [...], "next_cursor": "..."}`, `next_cursor` à `null` sur la dernière page |
| Pas de jeton ou jeton invalide | `401` | Problem Details |
| Client 42 différent de l'appelant | `404` | Problem Details (ne pas confirmer que le client existe) |
| `limit` hors de 1 à 200, `status` inconnu | `422` | Problem Details avec les champs en erreur |
| Curseur illisible | `400` | Problem Details |

Choix à justifier :

- **Pagination par curseur**, triée par `(created_at, id)` (l'`id` départage deux commandes créées au même instant). Deux gains. Si de nouvelles commandes arrivent pendant que l'utilisateur fait défiler, la suite ne se décale pas, donc il ne voit ni doublon ni trou. Et la base saute directement après le curseur grâce à l'index, donc c'est aussi rapide loin dans l'historique qu'au début.
- **Limite maximale côté serveur** (200), même si le client demande plus.
- **Erreurs au format <span class="term" data-term="problem-details">Problem Details</span>** (RFC 9457, 2023) pour toute l'API.

#### 3. La requête SQL

``` { .sql .ex-good title="Recommandé · orders_page.sql" }
--8<-- "software-engineer/05-orders-endpoint/fr/orders_page.sql"
```

La requête s'appuie sur un <span class="term" data-term="composite-index">index composite</span> sur `(customer_id, created_at DESC, id DESC)`. Cet index range déjà les commandes de chaque client dans l'ordre d'affichage, donc la base les lit dans l'ordre, sans les trier. Pour savoir s'il existe une page suivante, je demande `limit + 1` lignes : s'il en revient une de plus que la limite, il y a une suite. Pas besoin d'une requête `COUNT` en plus.

#### 4. Le code (exemple avec FastAPI)

``` { .python .ex-good title="Recommandé · app.py" }
--8<-- "software-engineer/05-orders-endpoint/fr/app.py"
```

Trois détails de ce code :

- `current_customer_id` lit l'identité dans le jeton, déjà vérifié par l'authentification.
- `decode_cursor` vérifie aussi la date avec `datetime.fromisoformat`. Pourquoi ? Un curseur peut être bien formé mais contenir une date illisible. Sans cette vérification, la date arriverait jusqu'à PostgreSQL, qui la refuserait, et l'API répondrait `500` (erreur du serveur) au lieu de `400` (demande invalide).
- Les erreurs de validation propres à FastAPI (`limit=500`) ont leur propre format par défaut. En production, j'ajouterais un gestionnaire pour les convertir aussi en Problem Details.

#### 5. Tests à prévoir

1. Trois pages successives renvoient toutes les commandes, sans doublon ni trou, même si une commande est créée entre deux appels.
2. La dernière page renvoie `next_cursor: null`.
3. Le client A qui demande les commandes du client B reçoit `404`.
4. `limit=500` est refusé, `limit` absent vaut 20.
5. Un curseur modifié à la main renvoie `400` avec `application/problem+json`.
6. Le filtre `status=shipped` ne renvoie que des commandes expédiées.

#### Ce que j'ajoute en plus

- J'écris le contrat (OpenAPI) avant le code et je le partage avec l'équipe mobile : elle peut avancer avec un faux serveur pendant ce temps.
- Je garde le curseur **opaque** : le mobile ne doit pas le construire lui-même, pour que je puisse changer son contenu plus tard.

#### Réponse orale possible

> « Je commence par l'autorisation : un client ne voit que ses commandes, sinon `404`. Pour la pagination, le mobile fait du “charger plus”, donc je prends un curseur trié par date et identifiant, avec un index composite : c'est stable quand de nouvelles commandes arrivent et rapide même loin dans l'historique. Je demande une ligne de plus que la limite pour savoir s'il y a une suite, sans `COUNT`. La limite est plafonnée côté serveur. Toutes les erreurs suivent Problem Details, et le contrat OpenAPI est écrit avant le code pour l'équipe mobile. »

<div class="exec-run" data-exercise="software-engineer/05-orders-endpoint"></div>

**À relire** : [Pagination](../../knowledge/api-rest-async.md#pagination), [Format d'erreur](../../knowledge/api-rest-async.md#format-derreur), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse), [OpenAPI](../../knowledge/api-rest-async.md#openapi), [API first](../../knowledge/api-rest-async.md#api-first), [Tester une API REST](../../knowledge/api-rest-async.md#tester-une-api-rest), [Les failles les plus courantes des API](../../knowledge/securite.md#les-failles-les-plus-courantes-des-api), [Index composite : l'ordre des colonnes et l'index couvrant](../../knowledge/sql.md#index-composite-lordre-des-colonnes-et-lindex-couvrant).

## Exercice 6. Coder un cache LRU

### En clair

**La situation.** Je code un cache : une petite mémoire qui garde un nombre limité de valeurs pour ne pas les recalculer. Quand il est plein, il jette celle qui n'a pas servi depuis le plus longtemps. Lire et écrire doivent prendre le même temps, quelle que soit la taille du cache.

**Les mots à connaître.**

- **Cache** : une copie, gardée sous la main, de données coûteuses à obtenir.
- **LRU** (Least Recently Used, la moins récemment utilisée) : la règle qui choisit quoi jeter : la valeur lue ou écrite il y a le plus longtemps.
- **Éviction** : le fait de retirer une valeur du cache pour faire de la place.
- **O(1), temps constant** : l'opération prend le même temps avec 10 éléments ou avec un million.
- **Table de hachage** : une structure qui retrouve une valeur directement par sa clé, comme un `dict` en Python.
- **Liste doublement chaînée** : une liste où chaque élément connaît son voisin d'avant et son voisin d'après. Je peux donc en retirer un ou le déplacer sans parcourir la liste.

!!! noob "As noob"
    C'est une étagère de trois places pour mes livres du moment. Quand je relis un livre, je le remets tout à droite. Quand j'en ajoute un quatrième, je retire celui de gauche, le moins récemment lu. Un plan au mur me dit où est chaque livre, sans chercher. **Le plan trouve vite, l'ordre de l'étagère dit quoi jeter.**

**Ce que le recruteur regarde.** Que je trouve les deux structures et pourquoi il faut les deux, que je dise clairement si j'utilise celle du langage, et que je teste le scénario d'éviction.

### Énoncé

Le recruteur me demande d'implémenter un cache de taille limitée qui, quand il est plein, supprime l'élément utilisé le moins récemment (LRU, Least Recently Used). `get` et `put` doivent être en temps constant.

**Ce qu'on me demande**, en 30 minutes, dans le langage de mon choix parmi PHP, Python et Java : une classe avec `get(key)` et `put(key, value)` et une capacité fixée à la création, ses tests, et la complexité de chaque opération.

### Corrigé attendu

#### 1. Clarifier avant de coder

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Que renvoie `get` sur une clé absente ? (`null` ou `None`.)
- Un `put` sur une clé existante compte-t-il comme une utilisation ? (Oui.)
- Le cache est-il utilisé par plusieurs threads ? (Non pour cet exercice : je mentionne le verrou sans le coder.)

#### 2. L'idée

Il faut deux choses : retrouver une valeur par sa clé en temps constant (une table de hachage), et connaître l'ordre d'utilisation pour supprimer la plus ancienne (une liste doublement chaînée). Les trois langages ont une structure qui combine les deux : `OrderedDict` en Python, `LinkedHashMap` en Java, et les tableaux PHP, qui gardent l'ordre d'insertion.

Le schéma, avec une capacité de 3, après `put("a", 1)`, `put("b", 2)`, `put("c", 3)` :

``` { .text .ex-illus title="Illustration" }
table de hachage (clé -> nœud de la liste)
  "a" -> nœud a     "b" -> nœud b     "c" -> nœud c

liste doublement chaînée, de la moins récente (après la tête) à la plus récente (avant la queue)
  [tête] <-> [a:1] <-> [b:2] <-> [c:3] <-> [queue]
```

Ce que fait `get("a")` :

1. La table donne directement le nœud `a`, sans parcourir la liste.
2. Je détache `a` en reliant ses deux voisins : `tête.suivant = b`, `b.précédent = tête`.
3. Je le raccroche juste avant la queue : `[tête] <-> [b:2] <-> [c:3] <-> [a:1] <-> [queue]`.
4. Je renvoie `1`. Un `put("d", 4)` évincerait maintenant `b`, le nœud qui suit la tête, et retirerait `"b"` de la table.

Chaque étape modifie un nombre fixe de pointeurs, quelle que soit la taille du cache.

La <span class="term" data-term="time-complexity">complexité</span> attendue : `get` et `put` en O(1).

#### 3. Implémentation

=== "PHP"

    ``` { .php .ex-good title="Recommandé" }
    <?php

    declare(strict_types=1);

    // Bien : un tableau PHP garde l'ordre d'insertion, le premier élément est le moins récent
    final class LruCache
    {
        private array $items = [];

        // Bien : une capacité invalide est refusée dès la construction
        public function __construct(private readonly int $capacity)
        {
            if ($capacity <= 0) {
                throw new InvalidArgumentException('Capacity must be positive.');
            }
        }

        // Bien : lire une clé la replace à la fin, comme la plus récente
        public function get(string $key): mixed
        {
            if (!array_key_exists($key, $this->items)) {
                return null;
            }
            $value = $this->items[$key];
            unset($this->items[$key]);
            $this->items[$key] = $value;

            return $value;
        }

        // Bien : écrire replace la clé à la fin, puis évince la plus ancienne si besoin
        public function put(string $key, mixed $value): void
        {
            unset($this->items[$key]);
            $this->items[$key] = $value;
            if (count($this->items) > $this->capacity) {
                unset($this->items[array_key_first($this->items)]);
            }
        }
    }
    ```

    Un tableau PHP garde l'ordre d'insertion : supprimer puis réinsérer une clé la place à la fin. Le premier élément est donc toujours le moins récemment utilisé.

=== "Python"

    ``` { .python .ex-good title="Recommandé · lru_cache.py" }
    --8<-- "software-engineer/06-lru-cache/fr/lru_cache.py"
    ```

    `move_to_end` et `popitem(last=False)` sont en temps constant. Pour un cache de fonction, `functools.lru_cache` existe déjà : en entretien, je le dis, puis je code la version demandée.

=== "Java"

    ``` { .java .ex-good title="Recommandé" }
    import java.util.LinkedHashMap;
    import java.util.Map;

    // Bien : la classe enveloppe une LinkedHashMap au lieu d'en hériter, et n'expose que get et put
    final class LruCache<K, V> {
        private final Map<K, V> items;

        // Bien : ordre d'accès (true) et éviction automatique de la plus ancienne entrée
        LruCache(int capacity) {
            if (capacity <= 0) {
                throw new IllegalArgumentException("Capacity must be positive.");
            }
            this.items = new LinkedHashMap<>(16, 0.75f, true) {
                // Bien : appelé après chaque ajout, supprime l'entrée la moins récente au-delà de la capacité
                @Override
                protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                    return size() > capacity;
                }
            };
        }

        // Bien : la lecture met à jour l'ordre d'accès
        V get(K key) {
            return items.get(key);
        }

        // Bien : l'écriture peut déclencher l'éviction
        void put(K key, V value) {
            items.put(key, value);
        }
    }
    ```

    Le troisième argument `true` range les entrées par ordre d'accès, et `removeEldestEntry` supprime la plus ancienne après chaque ajout. La classe enveloppe la `LinkedHashMap` au lieu d'en hériter, pour n'exposer que `get` et `put`.

#### 4. Tests

=== "PHP"

    ``` { .php .ex-good title="Recommandé" }
    // Bien : le scénario d'éviction, a est relu donc b est évincé
    public function testEvictsTheLeastRecentlyUsedKey(): void
    {
        $cache = new LruCache(2);
        $cache->put('a', 1);
        $cache->put('b', 2);
        $cache->get('a');
        $cache->put('c', 3);

        self::assertNull($cache->get('b'));
        self::assertSame(1, $cache->get('a'));
        self::assertSame(3, $cache->get('c'));
    }
    ```

=== "Python"

    ``` { .python .ex-good title="Recommandé · test_lru_cache.py" }
    --8<-- "software-engineer/06-lru-cache/fr/test_lru_cache.py"
    ```

=== "Java"

    ``` { .java .ex-good title="Recommandé" }
    // Bien : le scénario d'éviction, a est relu donc b est évincé
    @Test
    void evictsTheLeastRecentlyUsedKey() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.get("a");
        cache.put("c", 3);

        assertNull(cache.get("b"));
        assertEquals(1, cache.get("a"));
        assertEquals(3, cache.get("c"));
    }
    ```

Autres cas à tester : mise à jour d'une clé existante (pas d'éviction, nouvelle valeur), capacité 1, capacité 0 refusée.

#### Ce que j'ajoute en plus

- Si le recruteur interdit `OrderedDict` ou `LinkedHashMap`, j'explique la structure à la main : une table de hachage qui pointe vers les nœuds d'une liste doublement chaînée, avec deux nœuds sentinelles en tête et en queue pour éviter les cas particuliers.
- Je parle de la concurrence : ces implémentations ne sont pas sûres entre threads. Un verrou autour de `get` et `put` suffit pour commencer.
- Je rappelle qu'en production, un <span class="term" data-term="cache-data">cache</span> partagé entre plusieurs instances se met plutôt dans Redis, qui propose une politique d'éviction LRU approximative.

#### Réponse orale possible

> « Il me faut un accès par clé en temps constant et l'ordre d'utilisation : une table de hachage plus une liste doublement chaînée. Le langage me donne les deux avec `OrderedDict` ou `LinkedHashMap`, donc je m'en sers et je le dis. `get` déplace la clé en fin de liste, `put` aussi, puis supprime la tête si on dépasse la capacité. Je teste le scénario d'éviction, la mise à jour d'une clé existante et la capacité invalide. Je précise que ce n'est pas sûr entre threads, et je peux coder la liste chaînée à la main si on me le demande. »

<div class="exec-run" data-exercise="software-engineer/06-lru-cache"></div>

**À relire** : [Où placer un cache](../../knowledge/architecture.md#ou-placer-un-cache), [Cache : Redis](../../knowledge/outils.md#cache-redis), [Composition plutôt qu'héritage](../../knowledge/principes-conception.md#composition-plutot-quheritage), [Complexité algorithmique (notation O)](../../knowledge/lois-et-principes.md#complexite-algorithmique-notation-o).

## Exercice 7. Déboguer un double paiement

### En clair

**La situation.** Des clients sont débités deux fois pour la même commande. Deux demandes de paiement arrivent presque en même temps (un double clic, ou l'application qui renvoie la demande), et le code laisse passer les deux. Je trouve comment, je corrige, et je le prouve par un test.

**Les mots à connaître.**

- **Race condition** (situation de concurrence) : un bug qui n'apparaît que quand deux traitements tournent en même temps et se marchent dessus.
- **Vérifier puis agir** : lire un état (« pas encore payé »), puis agir dessus (débiter). Entre les deux, une autre requête peut lire la même chose.
- **Opération atomique** : une opération que la base fait d'un seul bloc : personne ne peut s'intercaler au milieu.
- **Transaction** et **verrou** : la transaction regroupe des écritures en base ; le verrou empêche une autre transaction de modifier la même ligne tant que la première n'a pas fini.
- **Clé d'idempotence** : un identifiant unique envoyé avec le paiement. Si la même clé revient, le prestataire comprend que c'est la même demande et ne débite pas une seconde fois.
- **Réconciliation** : une tâche qui compare plus tard mon état et celui du prestataire, pour régler les cas restés incertains.

!!! noob "As noob"
    Deux caissiers regardent en même temps le même ticket marqué « non payé », et chacun encaisse le client. La correction : le premier tamponne « en cours » sur le ticket d'un geste que personne ne peut interrompre, et le second voit le tampon et s'arrête. **Une seule requête peut faire passer la commande de « en attente » à « en cours », et c'est la base qui le garantit.**

**Ce que le recruteur regarde.** Que je reconstitue le scénario temps par temps, que je corrige dans la base et pas seulement dans l'interface, et que je pense aux pannes au milieu du paiement et aux clients déjà débités.

### Énoncé

Le support signale que certains clients sont débités deux fois pour la même commande. Les logs du prestataire de paiement montrent deux débits à 120 ms d'intervalle. Le recruteur me montre le code et me demande de trouver la cause, de la corriger et de prouver la correction.

``` { .python .ex-bad title="À éviter" }
# À éviter : vérifier puis agir, deux requêtes simultanées lisent toutes les deux pending
def pay_order(conn, gateway, order_id: int) -> None:
    order = conn.execute(
        "SELECT id, status, amount_cents, card_token FROM orders WHERE id = %s",
        (order_id,),
    ).fetchone()
    if order.status == "paid":
        return
    gateway.charge(order.card_token, order.amount_cents)
    conn.execute("UPDATE orders SET status = 'paid' WHERE id = %s", (order_id,))
```

Le prestataire est appelé par `gateway.charge(card_token, amount_cents)` et lève `gateway.DeclinedError` quand la carte est refusée. Les tests du projet ont déjà une fabrique de connexions `db_factory` sur une base jetable, et une fixture `pending_order_id` qui crée une commande en attente.

**Ce qu'on me demande**, en 40 minutes, en Python :

1. Le scénario qui produit le double débit, étape par étape.
2. La fonction corrigée.
3. Un test qui échoue avec l'ancien code et passe avec le nouveau.

### Questions que je pose d'abord

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- « D'où viennent les deux requêtes ? » (Un double clic, ou l'application qui renvoie la requête après un délai dépassé.)
- « Quelle base ? » (PostgreSQL.)
- « Le prestataire accepte-t-il une clé d'idempotence ? » (Oui, un paramètre facultatif `idempotency_key` de `charge`.)
- « Après un refus de carte, le client peut-il réessayer ? » (Oui, avec une autre carte.)
- « Que fait-on des clients déjà débités deux fois ? » (Le support attend la liste pour les rembourser.)

### Corrigé attendu

#### 1. Reconstituer le scénario

Deux requêtes arrivent presque en même temps : un double clic, ou l'application qui renvoie la requête après un délai dépassé.

| Temps | Requête A | Requête B |
|---|---|---|
| 0 ms | lit la commande : `pending` | |
| 5 ms | | lit la commande : `pending` |
| 10 ms | appelle `gateway.charge` | |
| 15 ms | | appelle `gateway.charge` |
| 300 ms | écrit `paid` | |
| 310 ms | | écrit `paid` |

Les deux requêtes ont lu `pending` avant que l'une des deux écrive `paid`. Donc chacune se croit seule, et chacune débite. C'est une <span class="term" data-term="race-condition">race condition</span> du type « vérifier puis agir » : entre la vérification (le `if`) et l'action (le débit), il reste un trou où une autre requête peut passer. Le `if` protège contre un second clic une minute plus tard, pas contre deux requêtes simultanées. Griser le bouton dans l'interface ne suffit pas non plus : le réseau ou l'application peuvent renvoyer la requête d'eux-mêmes.

#### 2. Corriger : réserver la commande de façon atomique

``` { .python .ex-good title="Recommandé · pay_order.py" }
--8<-- "software-engineer/07-double-payment/fr/pay_order.py"
```

Les mêmes deux requêtes, sessions A et B, avec la correction :

| Temps | Session A | Session B |
|---|---|---|
| 0 ms | `UPDATE ... WHERE id = 42 AND status IN (...)` : verrouille la ligne et la passe à `paying` | |
| 5 ms | | même `UPDATE` : attend le verrou de la ligne 42 |
| 8 ms | fin de la transaction : `paying` est écrit, le verrou est libéré | |
| 9 ms | | revérifie la ligne : `paying` ne correspond plus au `WHERE`, 0 ligne modifiée |
| 10 ms | appelle `gateway.charge` | `fetchone()` renvoie `None` : `PaymentInProgress`, aucun débit |

`RETURNING` fait renvoyer par l'`UPDATE` les colonnes des lignes qu'il vient de modifier, dans la même instruction. Donc :

- A reçoit `amount_cents` et `card_token` sans faire de `SELECT` séparé. Un `SELECT` séparé rouvrirait un trou entre la lecture et l'écriture, c'est-à-dire le bug de départ.
- B reçoit un résultat vide, puisqu'il n'a modifié aucune ligne.

PostgreSQL et SQLite (depuis la version 3.35, 2021) le proposent, MySQL non : à vérifier pour le moteur utilisé.

Ce qui a changé :

- **L'`UPDATE ... WHERE status IN (...)` est <span class="term" data-term="atomic-operation">atomique</span>** : la base ne laisse qu'une seule requête passer de `pending` à `paying`. La seconde ne modifie aucune ligne, et s'arrête avant d'appeler le prestataire.
- **La transaction est courte** : elle se termine avant l'appel HTTP au prestataire, pour ne pas garder un verrou pendant un appel réseau.
- **Une <span class="term" data-term="idempotency-key">clé d'idempotence</span> est envoyée au prestataire** (si son API le permet, à vérifier dans sa documentation) : si le processus tombe après le débit mais avant l'écriture de `paid`, une nouvelle tentative avec la même clé ne débite pas une seconde fois.
- **Un refus remet la commande en `payment_failed`**, ce qui permet de réessayer avec une autre carte.
- **Un délai dépassé laisse la commande en `paying`** : je ne sais pas si le débit a eu lieu. Une tâche de <span class="term" data-term="reconciliation">réconciliation</span> interroge le prestataire pour les commandes restées en `paying` depuis plus de quelques minutes.

#### 3. Prouver la correction par un test concurrent

``` { .python .ex-good title="Recommandé · test_concurrent_payment.py" }
--8<-- "software-engineer/07-double-payment/fr/test_concurrent_payment.py"
```

Trois choix rendent ce test fiable :

- Le faux prestataire attend 50 ms avant de répondre. Cela élargit la fenêtre où les deux paiements se chevauchent, donc l'ancien code se fait prendre à coup sûr.
- Sa clé d'idempotence est facultative, comme dans l'API du prestataire. L'ancienne version, qui n'en envoie pas, passe donc dans le même test, et le faux prestataire voit deux débits.
- Chaque thread utilise sa propre connexion (`db_factory`) sur une vraie base jetable. Un faux objet ne reproduirait pas le comportement de l'`UPDATE` concurrent, puisque c'est la base qui fait attendre la seconde requête.

#### Ce que j'ajoute en plus

- Je retrouve les clients déjà débités deux fois (en croisant les débits du prestataire et les commandes) et je lance les remboursements avec le support.
- J'ajoute une alerte sur les commandes restées en `paying` trop longtemps.
- Côté client, je génère la clé d'idempotence une seule fois par intention de payer, et je la renvoie à chaque nouvelle tentative.

#### Réponse orale possible

> « Deux requêtes lisent `pending` en même temps, chacune débite : c'est un “vérifier puis agir” non atomique. Je remplace la lecture par un `UPDATE` conditionnel qui fait passer la commande de `pending` à `paying` : la base n'en laisse passer qu'une. La transaction se termine avant l'appel au prestataire, et j'envoie une clé d'idempotence pour qu'une nouvelle tentative après une panne ne débite pas deux fois. Je le prouve avec un test qui lance deux paiements en parallèle sur une vraie base, et je n'oublie pas de rembourser les clients déjà touchés. »

<div class="exec-run" data-exercise="software-engineer/07-double-payment"></div>

**À relire** : [Race condition et mise à jour perdue](../../knowledge/sql.md#race-condition-et-mise-a-jour-perdue), [Verrou pessimiste](../../knowledge/sql.md#verrou-pessimiste-for-update), [Idempotence](../../knowledge/architecture.md#idempotence), [Les méthodes HTTP](../../knowledge/api-rest-async.md#les-methodes-http), [Tests d'intégration avec Testcontainers](../../knowledge/qualite.md#tests-dintegration-avec-testcontainers), [State](../../knowledge/design-patterns-comportement.md#state-etat).

## Exercice 8. Conception : un limiteur de débit pour une API

### En clair

**La situation.** Un partenaire a saturé l'API avec un script qui envoyait trop de requêtes. Je limite chaque partenaire à 100 requêtes par minute. Le piège : l'API tourne sur quatre serveurs, et chacun doit connaître le total du partenaire.

**Les mots à connaître.**

- **Limiteur de débit** : le contrôle qui compte les requêtes d'un client et refuse celles qui dépassent la limite.
- **Clé d'API** : le code secret qui identifie chaque partenaire dans ses requêtes.
- **Fenêtre fixe** : un compteur par minute de l'horloge (10:01, 10:02...), qui repart de zéro à chaque nouvelle minute.
- **Seau à jetons** : un seau qui se remplit de jetons à vitesse fixe. Chaque requête prend un jeton ; s'il n'y en a plus, la requête est refusée.
- **Redis** : une base en mémoire très rapide, partagée ici par les quatre serveurs. `INCR` y augmente un compteur d'un seul bloc.
- **429** : le code HTTP « trop de requêtes », accompagné de `Retry-After`, le nombre de secondes à attendre avant de réessayer.

!!! noob "As noob"
    C'est un videur qui compte les entrées d'un groupe. Avec quatre portes et quatre videurs qui comptent chacun de leur côté, le groupe peut entrer quatre fois plus que prévu. Il leur faut un seul carnet commun. **Le compteur doit être partagé entre les serveurs, sinon la limite est multipliée par leur nombre.**

**Ce que le recruteur regarde.** Que je pose les questions (limite stricte ou approximative, que faire si Redis tombe), que je justifie l'algorithme, et que je voie le piège des quatre instances.

### Énoncé

`my-api` est exposée à des partenaires, chacun avec une clé d'API. Un partenaire a saturé le service hier avec un script mal écrit. Le recruteur me demande de limiter chaque clé à 100 requêtes par minute. L'API tourne sur quatre instances derrière un répartiteur de charge.

**Ce qu'on me demande**, en 40 minutes : le choix de l'algorithme et sa justification, un schéma de l'architecture, le code du limiteur en Python avec ses tests, et la réponse envoyée au client bloqué.

### Corrigé attendu

#### 1. Questions à poser

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- La limite est-elle stricte (jamais 101 requêtes dans une minute glissante) ou approximative ? (Approximative : un dépassement ponctuel autour du changement de minute est acceptable.)
- Que faire au-delà : refuser (`429`) ou ralentir ? (Refuser, avec l'heure de la prochaine tentative possible.)
- Si le stockage du compteur tombe, je laisse passer ou je bloque tout ? (Laisser passer, avec une alerte : couper l'API à tous les partenaires serait pire.)
- Faut-il tolérer de petites rafales ? (Pas au début.)
- Existe-t-il déjà un stockage partagé entre les instances ? (Oui, un Redis accessible depuis les quatre instances.)

#### 2. Choisir l'algorithme

| Algorithme | Principe | Avantage | Limite |
|---|---|---|---|
| Fenêtre fixe | Un compteur par clé et par minute calendaire | Très simple, un `INCR` | Jusqu'à 200 requêtes autour du changement de minute |
| Fenêtre glissante (journal) | Garder l'heure de chaque requête | Exact | Mémoire proportionnelle au nombre de requêtes |
| Fenêtre glissante (compteur) | Pondérer la minute précédente et la minute en cours | Bon compromis | Approximatif |
| <span class="term" data-term="token-bucket">Seau à jetons</span> | Un seau se remplit à vitesse fixe, chaque requête prend un jeton | Autorise de petites rafales, lisse le débit | Un peu plus de calcul, état à stocker |

Pour commencer, la fenêtre fixe dans Redis est souvent suffisante. Le seau à jetons est le bon choix si je veux autoriser des rafales courtes.

#### 3. Le seau à jetons, en mémoire, avec une horloge injectée

``` { .python .ex-good title="Recommandé · test_token_bucket.py" }
--8<-- "software-engineer/08-rate-limiter/fr/test_token_bucket.py"
```

L'horloge injectée rend le test déterministe : aucune attente réelle.

#### 4. Partager le compteur entre les quatre instances

Un seau en mémoire ne marche que pour une instance : avec quatre instances, un partenaire aurait droit à 400 requêtes. Le compteur doit être partagé, par exemple dans Redis :

``` { .python .ex-good title="Recommandé · rate_limit.py" }
--8<-- "software-engineer/08-rate-limiter/fr/rate_limit.py"
```

Pourquoi ça marche avec quatre instances :

- `INCR` est atomique dans Redis, qui exécute les commandes une par une. Donc deux instances qui incrémentent en même temps obtiennent deux valeurs différentes (par exemple 57 et 58), jamais deux fois la même.
- L'expiration supprime toute seule le compteur d'une minute passée : pas de nettoyage à écrire.
- Un seau à jetons partagé demande plusieurs lectures et écritures. Je l'écrirais en script Lua exécuté par Redis, qui le joue d'un seul bloc, pour qu'il reste atomique.

```mermaid
flowchart LR
    P["Partenaire (clé d'API)"] --> LB["Répartiteur de charge"]
    LB --> A1["my-api instance 1"]
    LB --> A2["my-api instance 2"]
    LB --> A3["my-api instances 3 et 4"]
    A1 -- "INCR ratelimit:cle:minute" --> R["Redis"]
    A2 --> R
    A3 --> R
```

#### 5. La réponse au client

``` { .http .ex-ref title="Référence · réponse HTTP 429" }
HTTP/1.1 429 Too Many Requests
Retry-After: 23
Content-Type: application/problem+json

{
  "type": "https://my-api.example.com/problems/rate-limited",
  "title": "Too many requests",
  "status": 429,
  "detail": "Limit is 100 requests per minute for this API key."
}
```

`Retry-After` est défini par la RFC 9110 (2022). Des en-têtes `RateLimit` standardisés (limite, restant, remise à zéro) sont en cours de normalisation à l'IETF (brouillon, statut à vérifier).

#### Ce que j'ajoute en plus

- Je décide et j'écris le comportement si Redis tombe : laisser passer (le service reste disponible, sans protection) ou refuser (protection, mais panne visible). Pour une API partenaire, laisser passer avec une alerte est souvent préféré.
- Je mesure le nombre de `429` par clé, pour repérer un partenaire mal configuré avant qu'il ne se plaigne.
- Je vérifie si la passerelle d'API ou le reverse proxy le fait déjà : une <span class="term" data-term="rate-limit">limite de débit</span> configurée devant l'application évite d'écrire du code.

#### Réponse orale possible

> « Je commence par les questions : limite stricte ou approximative, et que faire si le stockage tombe. Avec quatre instances, le compteur doit être partagé : une fenêtre fixe dans Redis avec `INCR` et une expiration suffit pour commencer, c'est atomique et simple. Si on veut tolérer des rafales, je passe au seau à jetons, écrit en Lua côté Redis. Au-delà de la limite, je renvoie `429` avec `Retry-After` et un corps Problem Details. Et je vérifie d'abord si la passerelle d'API ne sait pas déjà le faire. »

<div class="exec-run" data-exercise="software-engineer/08-rate-limiter"></div>

**À relire** : [Limitation de débit](../../knowledge/architecture.md#limitation-de-debit), [Les codes de réponse](../../knowledge/api-rest-async.md#les-codes-de-reponse), [Passerelle d'API](../../knowledge/outils.md#passerelle-dapi-krakend-nginx), [Cache : Redis](../../knowledge/outils.md#cache-redis), [Dégradation contrôlée](../../knowledge/architecture.md#degradation-controlee).

## Exercice 9. Revue de code d'une MR de développeur junior

### En clair

**La situation.** Un développeur arrivé il y a un mois ouvre sa première demande de fusion (MR) : le code d'inscription d'un utilisateur. Elle contient de graves failles de sécurité. Je fais la revue, je classe les problèmes, et je dis comment j'en parle à la personne sans la décourager.

**Les mots à connaître.**

- **MR** (merge request) : la demande d'intégrer une modification au code commun, relue par un collègue avant d'être acceptée.
- **Injection SQL** : un attaquant tape du SQL dans un champ du formulaire ; comme le code colle ce texte dans la requête, la base l'exécute.
- **Requête préparée** : la requête et les valeurs partent séparément vers la base, donc une valeur n'est jamais lue comme du SQL.
- **Hachage de mot de passe** : transformer le mot de passe en une empreinte qu'on ne peut pas inverser. MD5 est trop rapide pour ça : un attaquant essaie énormément de mots de passe par seconde.
- **Contrainte d'unicité** : une règle en base qui refuse deux lignes avec le même e-mail, même si deux inscriptions arrivent en même temps.
- **Énumération des comptes** : deviner qui a un compte en regardant si le site répond « e-mail déjà utilisé ».

!!! noob "As noob"
    C'est relire le premier rapport d'un nouveau collègue : je ne rends pas une copie couverte de rouge. Je sépare ce qui doit être corrigé avant tout (la porte laissée ouverte) de ce qui peut attendre (la décoration), j'explique pourquoi, et j'en parle de vive voix. **Je classe par gravité, j'explique le risque concret, et j'aide la personne à progresser.**

**Ce que le recruteur regarde.** Que je trouve les failles graves, que je les classe, et surtout la façon dont je communique avec un développeur débutant.

### Énoncé

Un développeur arrivé il y a un mois ouvre sa première MR : un endpoint d'inscription. Le recruteur me demande d'en faire la revue, puis d'expliquer comment je la communique.

``` { .php .ex-bad title="À éviter" }
// À éviter : injection SQL, MD5, identifiants en dur, exceptions renvoyées au client
public function register(Request $request)
{
    try {
        $email = $_POST['email'];
        $password = $_POST['password'];
        $db = new PDO('mysql:host=localhost;dbname=shop', 'root', 'root');
        $exists = $db->query("SELECT id FROM users WHERE email = '$email'")->fetch();
        if ($exists) {
            return new Response('Email already used', 200);
        }
        $db->exec("INSERT INTO users (email, password) VALUES ('$email', '" . md5($password) . "')");
        mail($email, 'Welcome', 'Welcome to the shop!');
        return new Response('OK', 200);
    } catch (Exception $e) {
        return new Response($e->getMessage(), 500);
    }
}
```

Dans le reste du projet, les contrôleurs reçoivent la connexion à la base par leur constructeur, configurée par variables d'environnement (comme `OrderController`), et les e-mails de confirmation de commande passent par une file de messages.

**Ce qu'on me demande**, en 30 minutes : les problèmes classés par gravité, les commentaires de revue tels que je les écrirais dans la MR, une version corrigée en exemple, et la façon dont j'annonce la revue à la personne.

### Corrigé attendu

#### 1. Classer les problèmes par gravité

| Gravité | Problème | Pourquoi c'est grave |
|---|---|---|
| Bloquant | <span class="term" data-term="sql-injection">Injection SQL</span> dans les deux requêtes | `email = ' OR '1'='1` lit ou modifie la base |
| Bloquant | Mot de passe haché en MD5 | MD5 se calcule très vite, donc si la base fuit, un attaquant essaie des masses de mots de passe avec du matériel courant et retrouve les plus faibles. Il faut un algorithme lent, prévu pour les mots de passe |
| Bloquant | Identifiants de base écrits en dur (`root` / `root`) | Le secret part dans l'historique Git |
| Important | Aucune validation de l'e-mail ni de la longueur du mot de passe | Données invalides en base |
| Important | Vérifier puis insérer : deux inscriptions simultanées passent | Il faut une contrainte d'unicité en base |
| Important | `200` pour « e-mail déjà utilisé », `500` avec le message d'exception | Le client ne peut pas distinguer les cas ; le message peut révéler des détails internes |
| Suggestion | `mail()` dans la requête | Lent, et si l'envoi échoue après l'insertion, l'utilisateur voit une erreur alors qu'il est inscrit |
| Suggestion | `new PDO` dans le contrôleur | Impossible à tester sans vraie base ; injecter la connexion |
| Question | Dire « e-mail déjà utilisé » permet de savoir qui a un compte | Choix produit à confirmer (<span class="term" data-term="account-enumeration">énumération des comptes</span>) |
| Manquant | Aucun test | Au moins : succès, e-mail invalide, e-mail déjà pris |

#### 2. Les commentaires de revue

``` { .text .ex-illus title="Illustration · commentaires de revue" }
issue (blocking): les deux requêtes concatènent $email.
Avec email = "' OR '1'='1", la première renvoie un utilisateur au hasard.
Proposition : requête préparée, $db->prepare('... WHERE email = :email').
Lien : page Sécurité de notre wiki, section injection.

issue (blocking): md5() n'est pas fait pour les mots de passe, il se
calcule trop vite. password_hash($password, PASSWORD_DEFAULT) fait le
bon choix (et password_verify à la connexion).

issue (blocking): identifiants root/root en dur. Ils seront dans
l'historique Git même si on les retire ensuite. On injecte la connexion
configurée par variables d'environnement, comme dans OrderController.

issue: "vérifier puis insérer" laisse passer deux inscriptions
simultanées. Une contrainte UNIQUE sur users.email règle ça, et
l'erreur de la base devient notre 409.

suggestion (non-blocking): l'envoi d'e-mail pourrait passer par la file
de messages, comme les confirmations de commande. On en parle de vive voix ?

question: répondre "e-mail déjà utilisé" dit à n'importe qui si une
adresse a un compte. Un script peut tester une liste d'e-mails et
garder ceux qui existent (énumération des comptes), puis les viser par
hameçonnage ou par essais de mots de passe. La parade habituelle :
toujours répondre "Vérifiez votre boîte mail" avec le même code et le
même délai, et envoyer à l'adresse déjà inscrite un e-mail "Vous avez
déjà un compte, mot de passe oublié ?". Choix produit : on en parle
avec le PO ?

praise: la vérification de l'e-mail déjà pris est une bonne idée,
beaucoup l'oublient. Il manque juste le filet en base.
```

#### 3. La version corrigée, à proposer en exemple

``` { .php .ex-good title="Recommandé · RegisterController.php" }
--8<-- "software-engineer/09-signup-review/fr/RegisterController.php"
```

La connexion `$this->db` et `$this->mailer` sont <span class="term" data-term="dependency-injection">injectées par le constructeur</span>. Une erreur inattendue remonte au gestionnaire global, qui journalise et renvoie une erreur générique, sans détail interne. `PASSWORD_ARGON2ID` est une alternative à `PASSWORD_DEFAULT` si l'extension est disponible.

#### 4. Communiquer la revue

- **J'appelle ou je passe voir la personne** pour une première MR avec trois bloquants, plutôt que de laisser quinze commentaires écrits sans contexte.
- **Je commence par ce qui est bien**, puis les trois bloquants, en expliquant le pourquoi (le risque concret) et un lien pour apprendre.
- **Je propose de corriger le premier ensemble**, en <span class="term" data-term="pair-programming">pair programming</span>, puis je la laisse faire les autres seule.
- **Je sépare l'essentiel du facultatif** : les suggestions peuvent attendre une autre MR.
- **Je me demande pourquoi c'est arrivé** : si la personne ne connaissait pas les requêtes préparées, il manque peut-être un exemple dans le guide de l'équipe ou un contrôle automatique (<span class="term" data-term="sast">SAST</span>) dans la CI.

#### Ce que j'ajoute en plus

- Je vérifie si l'erreur existe ailleurs dans le code (un `query(` avec une variable entre guillemets) : elle a peut-être été copiée d'un exemple existant.
- Je propose une règle d'analyse automatique qui bloque la concaténation dans les requêtes, pour que la prochaine revue n'ait pas à le repérer à la main.

#### Réponse orale possible

> « Je classe d'abord : trois bloquants de sécurité (injection SQL, MD5, identifiants en dur), puis les problèmes importants (validation, unicité, codes HTTP), puis les suggestions. J'écris chaque commentaire avec le risque concret et une proposition, étiqueté bloquant ou non. Pour une première MR avec autant de points, je passe en parler de vive voix, je commence par ce qui est bien, et je propose de corriger le premier point ensemble. Et je cherche pourquoi c'est arrivé : souvent, il manque un exemple ou un contrôle dans la CI. »

<div class="exec-run" data-exercise="software-engineer/09-signup-review"></div>

**À relire** : [Revue de code](../../knowledge/qualite.md#revue-de-code), [Prouver chaque remarque](../../knowledge/qualite.md#prouver-chaque-remarque), [Injection](../../knowledge/securite.md#injection), [Stocker un mot de passe](../../knowledge/securite.md#stocker-un-mot-de-passe), [Les secrets](../../knowledge/securite.md#les-secrets), [Sécurité : l'injection SQL](../../knowledge/sql.md#securite-linjection-sql), [Injection de dépendances](../../knowledge/design-patterns.md#injection-de-dependances), [Préparer ma MR et recevoir une revue](../../knowledge/qualite.md#preparer-ma-mr-et-recevoir-une-revue), [Les contraintes : la base garde les règles](../../knowledge/sql.md#les-contraintes-la-base-garde-les-regles), [Énumération des comptes](../../knowledge/securite.md#enumeration-des-comptes).

## Exercice 10. Estimer et découper une fonctionnalité

### En clair

**La situation.** Le Product Owner veut que les clients retrouvent leur panier sur tous leurs appareils, et demande combien de temps ça prendra. Aujourd'hui, le panier vit seulement dans le navigateur. Je pose les questions qui changent la taille du travail, je découpe en étapes livrables, et je donne une estimation honnête.

**Les mots à connaître.**

- **Product Owner (PO)** : la personne qui décide quoi construire et dans quel ordre.
- **`localStorage`** : un petit espace de stockage dans le navigateur. Ce qui y est rangé reste sur cet appareil-là.
- **Tranche verticale** : un petit morceau de fonctionnalité complet, de la base à l'écran, que l'utilisateur peut déjà utiliser.
- **Fourchette d'estimation** : une durée « entre 4 et 6 jours » plutôt qu'un chiffre unique, plus large quand il reste des inconnues.
- **Spike** : un court travail d'exploration (une journée) pour lever une inconnue avant d'estimer.
- **Critère d'acceptation** : une phrase qui dit quand une tranche est finie, ici écrite en Gherkin (`Étant donné`, `Quand`, `Alors`).

!!! noob "As noob"
    C'est rénover une maison en y habitant. Je ne fais pas toute la plomberie, puis toute l'électricité, puis toute la peinture, avec aucune pièce habitable avant la fin. Je termine la cuisine entièrement, puis la salle de bain. **Chaque étape livre quelque chose d'utilisable, et l'estimation est une fourchette qui annonce ses inconnues.**

**Ce que le recruteur regarde.** Que je pose les bonnes questions avant de chiffrer, que je découpe en tranches verticales, et que je montre l'incertitude au lieu de la cacher.

### Énoncé

Le Product Owner veut que les clients retrouvent leur panier sur tous leurs appareils (ordinateur, mobile) : « un panier synchronisé ». Il demande une estimation pour planifier le trimestre. Aujourd'hui, le panier est stocké dans le navigateur (`localStorage`) et n'existe pas côté serveur.

**Ce qu'on me demande**, en 30 minutes, à l'oral avec un tableau blanc : les questions que je pose, un découpage en étapes livrables avec une fourchette d'estimation pour chacune, les critères d'acceptation de la première étape, et ce que je dis au PO.

### Corrigé attendu

#### 1. Questions avant d'estimer

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Seulement pour les clients connectés, ou aussi pour les visiteurs anonymes ? (Les deux : un visiteur qui se connecte pour payer doit retrouver son panier. Les règles de fusion ne sont pas encore écrites.)
- Que faire si le même produit est ajouté sur deux appareils en même temps : additionner les quantités, ou garder la dernière modification ? (Pas encore décidé, le PO veut en parler.)
- Combien de temps garde-t-on un panier abandonné ? (Pas encore décidé.)
- Le prix d'un article dans le panier est-il figé ou recalculé ? (Recalculé à l'affichage ; un produit retiré du catalogue reste affiché comme indisponible.)
- Quelles applications sont concernées : web seulement, ou aussi l'application mobile ? (Les deux. L'application mobile sort selon son propre calendrier de publication.)

#### 2. Découper en tranches verticales

Une <span class="term" data-term="vertical-slice">tranche verticale</span> traverse toutes les couches (base, API, écran) pour livrer un petit morceau utilisable. Le découpage horizontal, couche par couche, ne livre rien d'utilisable avant la dernière tâche :

| Découpage horizontal (à éviter) | Découpage vertical (retenu ci-dessous) |
|---|---|
| 1. Tables du panier en base | 1. Panier serveur pour les clients connectés sur le web : table, API et écran |
| 2. Toutes les routes d'API du panier | 2. Application mobile branchée sur ce panier |
| 3. Écrans web et mobile | 3. Fusion du panier anonyme à la connexion |
| Rien à montrer ni à mesurer avant la fin de l'étape 3 | Chaque ligne se livre, se montre et se mesure seule |

| Tranche | Ce que l'utilisateur obtient | Estimation | Risque ou inconnue |
|---|---|---|---|
| 1. Panier serveur pour les clients connectés, sur le web | Le panier survit à un changement de navigateur | 4 à 6 j | Migration du panier `localStorage` existant à la première connexion |
| 2. Application mobile branchée sur le même panier | Retrouver sur mobile ce qu'on a mis sur le web | 3 à 5 j | Calendrier de publication de l'application |
| 3. Fusion du panier anonyme à la connexion | Ne rien perdre en se connectant au moment de payer | 3 à 8 j | Règles de fusion à définir avec le PO : <span class="term" data-term="spike">spike</span> d'une journée |
| 4. Mise à jour en direct entre appareils ouverts | Voir le panier changer sans recharger | 5 à 10 j | Probablement inutile : à valider avec les données d'usage |
| 5. Nettoyage des paniers abandonnés | Base qui ne grossit pas indéfiniment | 1 j | Durée de conservation à décider |

Ces estimations sont des exemples. Les fourchettes larges signalent les inconnues, et chaque tranche peut être livrée et mesurée seule.

#### 3. Critères d'acceptation de la première tranche

<span class="term" data-term="gherkin">Gherkin</span> est un format texte qui décrit un comportement en `Étant donné` (le contexte), `Quand` (l'action) et `Alors` (le résultat attendu) : le PO peut le lire, et des outils comme Cucumber ou pytest-bdd peuvent l'exécuter comme un test.

``` { .gherkin .ex-illus title="Illustration" }
# language: fr
# Exemple : les critères d'acceptation de la tranche 1, lisibles par le PO
Fonctionnalité : panier conservé côté serveur

  Scénario : retrouver son panier sur un autre navigateur
    Étant donné qu'ada est connectée sur son ordinateur
    Et qu'elle ajoute 2 "Clavier mécanique" à son panier
    Quand elle se connecte sur un autre navigateur
    Alors son panier contient 2 "Clavier mécanique"

  Scénario : un produit retiré du catalogue
    Étant donné qu'un produit du panier d'ada n'est plus en vente
    Quand elle ouvre son panier
    Alors le produit est affiché comme indisponible
    Et il n'est pas compté dans le total
```

#### 4. Communiquer l'estimation

- Je donne une **fourchette par tranche**, pas un chiffre unique pour tout : « la tranche 1 en environ une semaine, l'ensemble entre trois et six semaines selon les règles de fusion ».
- Je **nomme ce qui ferait bouger l'estimation** : la fusion des paniers, la publication de l'application mobile.
- Je **propose de livrer la tranche 1 d'abord** et de mesurer combien de clients utilisent vraiment plusieurs appareils avant d'investir dans la tranche 4.
- Je **réestime** après le spike sur la fusion, et je préviens dès qu'une hypothèse tombe.

#### Ce que j'ajoute en plus

- Je pense à ce qui n'est pas dans la demande mais coûte du temps : migration des paniers existants, tests de charge si le panier est lu à chaque page, nettoyage des données, mise à jour de la politique de données personnelles.
- Je pense aux <span class="term" data-term="feature-flag">feature flags</span> : livrer le panier serveur désactivé, puis l'activer progressivement.

#### Réponse orale possible

> « Avant d'estimer, je pose les questions qui changent la taille : visiteurs anonymes ou seulement connectés, règle en cas de modification sur deux appareils, application mobile concernée ou non. Ensuite je découpe en tranches verticales : d'abord le panier serveur pour les clients connectés sur le web, livrable seul en environ une semaine, puis le mobile, puis la fusion du panier anonyme, qui mérite un spike parce que ses règles ne sont pas claires. Je donne une fourchette par tranche, je dis ce qui peut la faire bouger, et je propose de mesurer l'usage avant de construire la synchronisation en direct. »

**À relire** : [Estimer et découper une fonctionnalité](../../knowledge/culture-entreprise.md#estimer-et-decouper-une-fonctionnalite), [Gherkin avec un « Goal »](../../knowledge/conception-tests.md#gherkin-avec-un-goal), [Erreur de planification](../../knowledge/lois-et-principes.md#erreur-de-planification), [Séparer déployer et activer](../../knowledge/architecture.md#separer-deployer-et-activer), [Feature flags : Unleash](../../knowledge/outils.md#feature-flags-unleash).

## Exercice 11. Repérer les défauts de conception d'une classe et la refactorer

### En clair

**La situation.** Un module de commande marche, mais chaque modification casse quelque chose et personne ne peut le tester. Je nomme ses défauts avec deux listes classiques, SOLID et STUPID, je propose un ordre pour le réparer, je montre le résultat, et je dis ce que je ne changerais pas.

**Les mots à connaître.**

- **SOLID** : cinq principes de conception à viser, par exemple « une classe n'a qu'une seule raison de changer ».
- **STUPID** : six défauts à éviter, par exemple le Singleton ou la duplication.
- **Singleton** : une classe qui n'a qu'un seul objet, accessible partout, comme une variable globale déguisée. Impossible de la remplacer par un faux en test.
- **Couplage fort** : le code crée lui-même ses outils (la base, le serveur d'e-mails), donc impossible de les changer sans modifier ce code.
- **Injection de dépendances** : le code reçoit ses outils par son constructeur au lieu de les créer, donc un test peut lui passer des faux.
- **Substitution de Liskov** : toute sous-classe doit pouvoir remplacer sa classe parente sans que l'appelant le remarque.

!!! noob "As noob"
    C'est un cuisinier qui fabrique lui-même son four avant chaque plat. Impossible d'essayer une recette avec un four de test. Si je lui fournis le four, je peux essayer la recette avec un faux four, et changer de four sans toucher à la recette. **Le code métier reçoit ses outils au lieu de les fabriquer, et c'est ce qui le rend testable.**

**Ce que le recruteur regarde.** Que je nomme précisément chaque défaut, que je répare dans un ordre sûr avec des tests, et que je n'ajoute pas d'abstractions inutiles.

### Énoncé

Le recruteur me montre le module de commande d'une petite boutique en ligne. Il marche, mais chaque évolution casse quelque chose et personne n'arrive à le tester. Il me demande de lister les défauts de conception que je vois, en les nommant avec <span class="term" data-term="solid">SOLID</span> et <span class="term" data-term="stupid-code">STUPID</span>, de proposer un ordre de refactoring, puis de montrer le code obtenu, et de dire ce que je ne changerais pas. J'ai 40 minutes, en Python.

``` { .python .ex-bad title="À éviter" }
import smtplib
import sqlite3


# À éviter : un Singleton qui cache une connexion globale partagée par tout le code
class Database:
    _instance = None

    # À éviter : la connexion est créée au premier appel, impossible à remplacer en test
    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = sqlite3.connect("shop.db")
        return cls._instance


# À éviter : une classe de base dont une sous-classe ne respecte pas la signature
class Discount:
    def apply(self, total, order):
        return total


# À éviter : 10 et 0.9 sont des nombres magiques
class LoyaltyDiscount(Discount):
    def apply(self, total, order):
        if order["customer"]["orders_count"] > 10:
            return total * 0.9
        return total


# À éviter : un argument de plus que le parent, l'appelant doit tester le type
class CouponDiscount(Discount):
    def apply(self, total, order, code):
        if code == "ETE10":
            return total * 0.9
        return total


# À éviter : une classe qui vérifie le stock, calcule, enregistre et envoie un e-mail
class OrderManager:
    # À éviter : quatre responsabilités, un isinstance, une base et un serveur SMTP créés ici
    def process(self, order, discount, code=None):
        db = Database.get()
        for item in order["items"]:
            row = db.execute(
                "SELECT stock FROM products WHERE id = ?", (item["id"],)
            ).fetchone()
            if row[0] < item["qty"]:
                raise Exception("stock")
        total = 0
        for item in order["items"]:
            total += item["price"] * item["qty"]
        if isinstance(discount, CouponDiscount):
            total = discount.apply(total, order, code)
        else:
            total = discount.apply(total, order)
        total = round(total * 1.2, 2)
        db.execute(
            "INSERT INTO orders (customer_id, total) VALUES (?, ?)",
            (order["customer"]["id"], total),
        )
        db.commit()
        server = smtplib.SMTP("smtp.example.com")
        server.sendmail("shop@example.com", order["customer"]["email"], f"Total : {total} EUR")
        return total

    # À éviter : le calcul TTC dupliqué depuis process
    def quote(self, order):
        total = 0
        for item in order["items"]:
            total += item["price"] * item["qty"]
        return round(total * 1.2, 2)
```

### Corrigé attendu

#### 1. Questions avant de toucher au code

Les réponses du recruteur sont entre parenthèses : le corrigé s'appuie dessus.

- Existe-t-il des tests, même de bout en bout ? (Ici non : il faudra créer un point d'entrée pour en écrire.)
- Le calcul du devis (`quote`) doit-il vraiment ignorer les remises, ou est-ce un oubli ? (Le recruteur ne sait pas : c'est au métier de trancher, donc je ne change pas ce comportement sans réponse.)
- D'autres modules utilisent-ils `Database.get()` ou `OrderManager` ? (`Database.get()` est appelé dans d'autres modules ; `OrderManager` n'est appelé que par le contrôleur des commandes.)
- Combien de types de remise sont prévus ? (Seulement ces deux-là, aucun autre n'est prévu.)

#### 2. Nommer les défauts

Les deux acronymes, lettre par lettre, avec un exemple tiré de ce code :

| SOLID (à viser) | Exemple | STUPID (à éviter) | Exemple |
|---|---|---|---|
| **S** : <span class="term" data-term="single-responsibility">responsabilité unique</span> | `price_with_vat` calcule, il n'envoie pas d'e-mail | **S** : Singleton | `Database.get()` rend la même connexion à tout le monde |
| **O** : ouvert/fermé | Une nouvelle remise est une nouvelle classe, `process` ne change pas | **T** : <span class="term" data-term="tight-coupling">couplage fort</span> | `process` crée lui-même `smtplib.SMTP(...)` |
| **L** : substitution de Liskov | Toute remise s'appelle avec `apply(subtotal, order)` | **U** : non testable | Aucun test possible sans vrai serveur SMTP |
| **I** : <span class="term" data-term="interface-segregation">ségrégation des interfaces</span> | `Notifier` n'expose que `order_confirmed` | **P** : <span class="term" data-term="premature-optimization">optimisation prématurée</span> | Un cache ajouté sans mesure |
| **D** : inversion des dépendances | `PlaceOrder` reçoit un `OrderStore`, pas `sqlite3` | **I** : noms peu parlants | `OrderManager`, `1.2` |
| | | **D** : duplication | Le calcul TTC écrit dans `process` et dans `quote` |

| Défaut repéré | Principe en cause | Où | Correction |
|---|---|---|---|
| Une connexion globale cachée, partagée par tous les tests | STUPID : Singleton | `Database.get()` | Créer la connexion une fois au démarrage et la passer au constructeur |
| Le code métier fabrique lui-même la base et le serveur SMTP | STUPID : couplage fort ; SOLID : <span class="term" data-term="dependency-inversion">inversion des dépendances</span> | `Database.get()` et `smtplib.SMTP(...)` dans `process` | Recevoir un `OrderStore` et un `Notifier` par le constructeur |
| Impossible de tester sans fichier `shop.db` ni serveur SMTP | STUPID : non testable | toute la méthode `process` | Conséquence des deux lignes précédentes : des faux en test |
| `CouponDiscount.apply` exige un argument de plus que son parent, l'appelant teste le type | SOLID : substitution de <span class="term" data-term="liskov-substitution">Liskov</span> | `isinstance(discount, CouponDiscount)` | Passer le code au constructeur de `CouponDiscount`, même signature pour toutes les remises |
| Ajouter une remise oblige à modifier `process` | SOLID : <span class="term" data-term="open-closed">ouvert/fermé</span> | la branche `isinstance` | Disparaît avec la correction de Liskov |
| Une méthode vérifie le stock, calcule, enregistre et envoie un e-mail | SOLID : responsabilité unique | `OrderManager.process` | Extraire le calcul du prix en fonction pure, garder une orchestration courte |
| Le sous-total et la TVA sont écrits deux fois | STUPID : duplication ; DRY | `process` et `quote` | Une seule fonction `price_with_vat` |
| `OrderManager`, `process`, `Exception("stock")`, `1.2`, `10`, `0.9` | STUPID : noms peu parlants | partout | `PlaceOrder`, `OutOfStockError`, constantes nommées |
| Optimisation prématurée | STUPID : rien à signaler | | Ne pas en ajouter : pas de cache, pas de requête groupée sans mesure |

#### 3. Ordre de refactoring

1. **Extraire `price_with_vat` en fonction pure** et la tester tout de suite : c'est le seul morceau testable sans rien changer d'autre, et il supprime la duplication.
2. **Corriger la remise par coupon** (code dans le constructeur) : supprime le `isinstance` et le bug latent si quelqu'un passe un coupon sans code.
3. **Injecter le stockage et l'envoi d'e-mail** par le constructeur, ce qui supprime le Singleton : `process` devient testable avec des faux.
4. **Renommer et nommer les constantes**, une fois les tests en place.

Chaque étape est une petite MR, les tests restent verts entre deux. Le comportement visible ne change pas : même total, même ligne en base, même e-mail. `OutOfStockError` hérite d'`Exception`, donc un appelant qui attrapait `Exception` continue de fonctionner.

#### 4. Le code après refactoring

Deux mots pour lire ce code :

- Un **<span class="term" data-term="port-adapter">port</span>** est une interface décrite par le code métier, avec ses propres mots (`OrderStore`, `Notifier`). Il dit ce dont le métier a besoin (« enregistrer une commande »), pas comment c'est fait.
- Un **adaptateur** est la classe qui branche ce port sur une vraie technologie : `SqliteOrderStore` sur SQLite en production, `FakeStore` en test.

En Python, un port s'écrit avec un `Protocol` : toute classe qui a les bonnes méthodes convient, sans hériter de lui. L'injection par le constructeur consiste à passer ces adaptateurs à `PlaceOrder(store, notifier)` au lieu de les créer à l'intérieur. Donc en test, je passe les faux, et en production, les vrais. C'est le vocabulaire de l'<span class="term" data-term="hexagonal-architecture">architecture hexagonale</span>.

``` { .text .ex-illus title="Illustration" }
PlaceOrder --appelle--> OrderStore (port) <--implémente-- SqliteOrderStore (prod), FakeStore (test)
PlaceOrder --appelle--> Notifier (port)   <--implémente-- SmtpNotifier (prod), FakeNotifier (test)
```

``` { .python .ex-good title="Recommandé · place_order.py" }
--8<-- "software-engineer/11-place-order/fr/place_order.py"
```

L'ancien `quote(order)` devient `price_with_vat(order, NoDiscount())`, à l'identique. `SmtpNotifier` suit le même modèle que `SqliteOrderStore` : il reçoit l'hôte SMTP par son constructeur. Les objets réels sont assemblés une seule fois, au démarrage de l'application :

``` { .python .ex-good title="Recommandé · composition.py" }
--8<-- "software-engineer/11-place-order/fr/composition.py"
```

Et le test n'a besoin ni de base ni de serveur :

``` { .python .ex-good title="Recommandé · test_place_order.py" }
--8<-- "software-engineer/11-place-order/fr/test_place_order.py"
```

#### 5. Ce que je ne changerais pas

- **Pas d'interface devant les remises au-delà du `Protocol`**, pas de fabrique de remises, pas de registre de plugins : trois classes de dix lignes suffisent tant qu'il n'y a pas de dixième type de remise (<span class="term" data-term="yagni">YAGNI</span>).
- **Pas d'interface devant `price_with_vat`** : c'est une fonction pure, testable directement.
- **Pas de découpage en huit fichiers ni de couches abstraites** (`AbstractRepository`, `BaseService`) : deux ports, `OrderStore` et `Notifier`, justifiés par les tests et par les dépendances externes.
- **Pas de correction des flottants pour l'argent dans ce refactoring** : passer en centimes entiers change les arrondis, donc le comportement. Je le signale et je le propose dans une MR séparée, comme la question métier sur les remises du devis.

#### Ce que j'ajoute en plus

- Je cherche les autres appels à `Database.get()` dans le code : le Singleton ne disparaît vraiment que quand le dernier appel est migré.
- J'envoie l'e-mail après la validation de la transaction, et idéalement par une file, pour qu'un serveur SMTP lent ne bloque pas la commande. C'est une évolution, pas un refactoring : MR séparée.

#### Réponse orale possible

> « Je vois quatre familles de problèmes. Un Singleton et deux `new` cachés dans la méthode : c'est du couplage fort, et c'est pour ça que rien n'est testable. Une remise par coupon qui ne respecte pas le contrat des autres remises, d'où le `isinstance` : c'est une violation de Liskov, et chaque nouvelle remise obligera à modifier `process`. Une méthode qui fait quatre choses. Et le calcul TTC écrit deux fois. Je commence par extraire le calcul du prix en fonction pure, testée tout de suite, puis je corrige la signature de la remise, puis j'injecte le stockage et l'envoi d'e-mail pour pouvoir tester `process` avec des faux. Je n'ajoute pas de fabrique ni d'interface pour chaque classe : deux ports suffisent, parce que ce sont les deux dépendances externes. »

<div class="exec-run" data-exercise="software-engineer/11-place-order"></div>

**À relire** : [SOLID](../../knowledge/principes-conception.md#solid), [STUPID : les six odeurs à éviter](../../knowledge/principes-conception.md#stupid-les-six-odeurs-a-eviter), [L : substitution de Liskov](../../knowledge/principes-conception.md#l-substitution-de-liskov), [YAGNI et règle de trois](../../knowledge/principes-conception.md#yagni-et-regle-de-trois), [Singleton](../../knowledge/design-patterns.md#singleton), [Injection de dépendances](../../knowledge/design-patterns.md#injection-de-dependances), [Strategy](../../knowledge/design-patterns-comportement.md#strategy-strategie), [Architecture hexagonale et clean architecture](../../knowledge/architecture.md#architecture-hexagonale-et-clean-architecture), [Nommer selon l'intention](../../knowledge/principes-conception.md#nommer-selon-lintention).

## Grille de préparation pour un exercice en direct

Avant de conclure une réponse, je vérifie que j'ai abordé :

- [ ] **Clarification** : ai-je posé les questions sur les entrées, les erreurs et le volume ?
- [ ] **Exemple ou test d'abord** : ai-je fixé ce que « juste » veut dire avant de coder ?
- [ ] **Solution simple** : ai-je une version qui marche avant d'optimiser ?
- [ ] **Cas limites** : liste vide, zéro, valeur négative, valeur au bord exact, doublon ?
- [ ] **Erreurs** : que se passe-t-il si une dépendance échoue ou répond lentement ?
- [ ] **Concurrence** : deux requêtes simultanées peuvent-elles casser une règle ?
- [ ] **Sécurité** : entrées validées, requêtes paramétrées, droits vérifiés ?
- [ ] **Lisibilité** : noms, fonctions courtes, constantes nommées ?
- [ ] **Limites et suite** : ai-je dit ce que je ferais avec plus de temps ?

### Si je bloque pendant l'entretien

Je peux verbaliser :

> « Je vais d'abord écrire un exemple simple à la main pour être sûr de comprendre ce qu'on attend, puis une version naïve qui marche. Ensuite je regarderai les cas limites, et seulement après la performance. »

C'est préférable à un silence ou à une réponse précipitée. Revenir à un exemple concret débloque souvent la situation. Demander un indice n'est pas un échec : la plupart des recruteurs évaluent aussi la façon dont j'utilise une aide.

### Priorité de révision si je manque de temps

1. Refactoring sûr et tests de caractérisation (exercice 1).
2. Défauts de conception nommés avec SOLID et STUPID (exercice 11, et le thème [Code lisible et conception](questions.md#code-lisible-et-conception)).
3. Tests et TDD sur une fonction pure (exercices 2 et 3).
4. N+1, index et transactions (exercice 4, et le thème [API et bases de données](questions.md#api-et-bases-de-donnees)).
5. Race condition et double paiement (exercice 7).
6. Conception d'endpoint REST, erreurs et pagination (exercice 5).
7. Revue de code (exercice 9).
8. Structures de données classiques : LRU, seau à jetons (exercices 6 et 8).
9. Découpage et estimation (exercice 10).

Le but n'est pas de réciter ces corrigés mot pour mot. Je les utilise comme structures, je m'entraîne à les refaire à voix haute en temps limité, puis je les relie à mes propres expériences : un refactoring que j'ai mené, un bug que j'ai trouvé, une revue qui m'a fait progresser.

## Mesurer le succès

Mon entraînement marche quand je termine un exercice inconnu, testé, dans le temps imparti, en parlant à voix haute. Avant de commencer, je note une base : sur trois exercices tirés au hasard, combien je termine avec des tests verts en 30 minutes, et combien de questions je pose avant de coder. Je refais la même mesure, sur trois autres exercices, deux semaines plus tard. La métrique garde-fou est le nombre de cas limites oubliés (liste vide, zéro, bord exact, concurrence) : finir plus vite en les oubliant n'est pas un progrès.

| Solution | Indicateur de succès (<span class="term" data-term="sli">SLI</span>) | <span class="term" data-term="slo">SLO</span> probable | <span class="term" data-term="sla">SLA</span> probable |
|---|---|---|---|
| exercices chronométrés | part des exercices terminés avec des tests verts dans le temps imparti | au moins 3 sur 4, entre 20 et 40 minutes selon l'exercice | sans objet : pas de contrat externe |
| questions avant de coder | nombre de questions de clarification posées dans les cinq premières minutes | au moins deux par exercice | sans objet : pas de contrat externe |
| test ou exemple d'abord | part des exercices où le premier code écrit est un test ou un exemple | 100 % des exercices de code | sans objet : pas de contrat externe |
| grille de préparation | nombre de cases de la grille cochées à la fin de l'exercice | au moins 7 sur 9 | sans objet : pas de contrat externe |
| réponse orale répétée | durée de la réponse orale finale | entre 45 secondes et 1 minute 30 | sans objet : pas de contrat externe |

[À prendre avec précaution : ordres de grandeur d'exemple, à adapter au format d'entretien annoncé]

## Pièges à éviter

| Piège | Ce qui se passe | Solution |
|---|---|---|
| **Coder en silence** : j'écris le code sans rien dire. | Le recruteur ne voit pas mon raisonnement et ne peut pas m'aider quand je m'égare. | Je dis ce que je vais faire avant de le faire ([Comment utiliser cette page](#comment-utiliser-cette-page)). |
| **Réécrire d'un bloc** : je refais toute la fonction sans test. | Je change un arrondi ou un cas limite sans le voir. | Je fige le comportement par des tests de caractérisation, puis je refactore en petits pas ([exercice 1](#exercice-1-refactorer-une-fonction-longue-sans-changer-son-comportement)). |
| **Viser l'optimal d'abord** : je cherche la meilleure complexité avant d'avoir une version qui marche. | Le temps s'écoule et je rends une solution inachevée. | Je livre une version simple et testée, puis je l'améliore ([Grille de préparation](#grille-de-preparation-pour-un-exercice-en-direct)). |
| **Oublier la concurrence** : je protège un paiement par un simple `if`. | Deux requêtes simultanées passent et le client est débité deux fois. | Je rends l'opération atomique en base et je le prouve par un test concurrent ([exercice 7](#exercice-7-deboguer-un-double-paiement)). |
| **Mélanger refactoring et changement de comportement** : je passe aux centimes pendant le nettoyage. | Les arrondis bougent dans une MR censée ne rien changer, et la revue ne le voit pas. | Je le signale et je le propose dans une MR séparée ([L'argent en centimes entiers](../../knowledge/qualite.md#largent-en-centimes-entiers)). |
| **Une revue en quinze commentaires écrits** : je laisse tout par écrit sur la première MR d'un junior. | La personne se décourage et ne comprend pas les priorités. | Je classe par gravité, je commence par ce qui est bien et j'en parle de vive voix ([exercice 9](#exercice-9-revue-de-code-dune-mr-de-developpeur-junior)). |
| **Sur-concevoir** : j'ajoute une fabrique et une interface pour chaque classe. | Le code devient plus long à lire, sans deuxième usage. | Je n'ajoute que les ports justifiés par les tests et les dépendances externes ([YAGNI et règle de trois](../../knowledge/principes-conception.md#yagni-et-regle-de-trois)). |
