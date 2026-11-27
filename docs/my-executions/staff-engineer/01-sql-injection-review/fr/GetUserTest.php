<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;

require_once __DIR__ . '/get_user.php';

// Exemple : une base SQLite jetable par test, avec une colonne sensible que getUser ne doit pas renvoyer
final class GetUserTest extends TestCase
{
    private PDO $pdo;

    // Exemple : erreurs PDO en exceptions, un utilisateur connu
    protected function setUp(): void
    {
        $this->pdo = new PDO('sqlite::memory:');
        $this->pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        $this->pdo->exec(
            'CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, display_name TEXT, password_hash TEXT)'
        );
        $this->pdo->exec("INSERT INTO users VALUES (1, 'ada@example.com', 'Ada', 'hash-of-ada')");
    }

    // Bien : un utilisateur existant donne les trois champs du contrat, jamais password_hash
    public function testReturnsOnlyContractFields(): void
    {
        $user = getUser($this->pdo, 1);

        self::assertSame(['id' => 1, 'email' => 'ada@example.com', 'display_name' => 'Ada'], $user);
    }

    // Bien : un utilisateur absent donne null
    public function testReturnsNullWhenUserDoesNotExist(): void
    {
        $user = getUser($this->pdo, 999999);

        self::assertNull($user);
    }

    // Bien : un identifiant nul ou négatif est refusé
    public function testRejectsNonPositiveId(): void
    {
        $this->expectException(InvalidArgumentException::class);

        getUser($this->pdo, 0);
    }

    // Bien : une chaîne hostile est refusée avant la requête
    public function testRejectsHostileStringId(): void
    {
        $this->expectException(TypeError::class);

        getUser($this->pdo, '1 OR 1=1');
    }

    // Bien : une chaîne décimale n'est pas tronquée en silence, comme PHP le ferait sans strict_types
    public function testRejectsDecimalStringId(): void
    {
        $this->expectException(TypeError::class);

        getUser($this->pdo, '1.5');
    }

    // Bien : une erreur de base remonte en exception, selon la convention du projet
    public function testPropagatesDatabaseError(): void
    {
        $this->pdo->exec('DROP TABLE users');
        $this->expectException(PDOException::class);

        getUser($this->pdo, 1);
    }
}
