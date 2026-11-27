<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;

require_once __DIR__ . '/get_user.php';

// Example: a throwaway SQLite database per test, with a sensitive column getUser must not return
final class GetUserTest extends TestCase
{
    private PDO $pdo;

    // Example: PDO errors as exceptions, one known user
    protected function setUp(): void
    {
        $this->pdo = new PDO('sqlite::memory:');
        $this->pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        $this->pdo->exec(
            'CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, display_name TEXT, password_hash TEXT)'
        );
        $this->pdo->exec("INSERT INTO users VALUES (1, 'ada@example.com', 'Ada', 'hash-of-ada')");
    }

    // Good: an existing user gives the three fields of the contract, never password_hash
    public function testReturnsOnlyContractFields(): void
    {
        $user = getUser($this->pdo, 1);

        self::assertSame(['id' => 1, 'email' => 'ada@example.com', 'display_name' => 'Ada'], $user);
    }

    // Good: a missing user gives null
    public function testReturnsNullWhenUserDoesNotExist(): void
    {
        $user = getUser($this->pdo, 999999);

        self::assertNull($user);
    }

    // Good: a zero or negative identifier is refused
    public function testRejectsNonPositiveId(): void
    {
        $this->expectException(InvalidArgumentException::class);

        getUser($this->pdo, 0);
    }

    // Good: a hostile string is refused before the query
    public function testRejectsHostileStringId(): void
    {
        $this->expectException(TypeError::class);

        getUser($this->pdo, '1 OR 1=1');
    }

    // Good: a decimal string is not silently truncated, as PHP would do without strict_types
    public function testRejectsDecimalStringId(): void
    {
        $this->expectException(TypeError::class);

        getUser($this->pdo, '1.5');
    }

    // Good: a database error is raised as an exception, following the project's convention
    public function testPropagatesDatabaseError(): void
    {
        $this->pdo->exec('DROP TABLE users');
        $this->expectException(PDOException::class);

        getUser($this->pdo, 1);
    }
}
