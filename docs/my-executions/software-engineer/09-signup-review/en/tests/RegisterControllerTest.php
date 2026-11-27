<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;
use Symfony\Component\HttpFoundation\Request;

// Example: a fake e-mail sender that records the addresses instead of queuing them
final class FakeWelcomeMailer implements WelcomeMailer
{
    public array $queued = [];

    public function queueWelcomeEmail(string $email): void
    {
        $this->queued[] = $email;
    }
}

// Good: the tests the MR was missing, on an in-memory SQLite database with the UNIQUE constraint
final class RegisterControllerTest extends TestCase
{
    private PDO $db;
    private FakeWelcomeMailer $mailer;
    private RegisterController $controller;

    // Example: a fresh database and a fake mailer for each test
    protected function setUp(): void
    {
        $this->db = new PDO('sqlite::memory:');
        $this->db->exec('CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL)');
        $this->mailer = new FakeWelcomeMailer();
        $this->controller = new RegisterController($this->db, $this->mailer);
    }

    // Example: a form POST request, like the browser's
    private function post(string $email, string $password): Request
    {
        return Request::create('/register', 'POST', ['email' => $email, 'password' => $password]);
    }

    // Good: the success case, with a slow verifiable hash and not an MD5
    public function testRegistersAUserWithASlowPasswordHash(): void
    {
        $response = $this->controller->register($this->post('ada@example.com', 'correct horse battery'));

        self::assertSame(201, $response->getStatusCode());
        $hash = $this->db->query('SELECT password_hash FROM users')->fetchColumn();
        self::assertTrue(password_verify('correct horse battery', $hash));
        self::assertNotSame(md5('correct horse battery'), $hash);
        self::assertSame(['ada@example.com'], $this->mailer->queued);
    }

    // Good: the MR's injection payload is rejected by validation, nothing is written
    public function testRejectsTheInjectionPayloadAsAnInvalidEmail(): void
    {
        $response = $this->controller->register($this->post("' OR '1'='1", 'correct horse battery'));

        self::assertSame(422, $response->getStatusCode());
        self::assertSame('application/problem+json', $response->headers->get('Content-Type'));
        self::assertSame(0, (int) $this->db->query('SELECT COUNT(*) FROM users')->fetchColumn());
        self::assertSame([], $this->mailer->queued);
    }

    // Good: a password that is too short is rejected
    public function testRejectsAShortPassword(): void
    {
        $response = $this->controller->register($this->post('ada@example.com', 'short'));

        self::assertSame(422, $response->getStatusCode());
    }

    // Good: a valid apostrophe in the address is stored as is thanks to the prepared statement
    public function testStoresAnApostropheSafely(): void
    {
        $response = $this->controller->register($this->post("o'hara@example.com", 'correct horse battery'));

        self::assertSame(201, $response->getStatusCode());
        self::assertSame("o'hara@example.com", $this->db->query('SELECT email FROM users')->fetchColumn());
    }

    // Good: the database UNIQUE constraint becomes a 409, a single row and a single e-mail
    public function testADuplicateEmailGives409(): void
    {
        $this->controller->register($this->post('grace@example.com', 'correct horse battery'));
        $response = $this->controller->register($this->post('grace@example.com', 'another long password'));

        self::assertSame(409, $response->getStatusCode());
        self::assertSame('Email already used.', json_decode((string) $response->getContent(), true)['detail']);
        self::assertSame(1, (int) $this->db->query('SELECT COUNT(*) FROM users')->fetchColumn());
        self::assertSame(['grace@example.com'], $this->mailer->queued);
    }

    // Good: an unexpected error bubbles up to the global handler instead of being sent to the client
    public function testAnUnexpectedDatabaseErrorBubblesUp(): void
    {
        $this->db->exec('DROP TABLE users');

        $this->expectException(PDOException::class);
        $this->controller->register($this->post('ada@example.com', 'correct horse battery'));
    }
}
