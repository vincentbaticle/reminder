<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;
use Symfony\Component\HttpFoundation\Request;

// Exemple : un faux envoi d'e-mails qui note les adresses au lieu de les mettre en file
final class FakeWelcomeMailer implements WelcomeMailer
{
    public array $queued = [];

    public function queueWelcomeEmail(string $email): void
    {
        $this->queued[] = $email;
    }
}

// Bien : les tests qui manquaient dans la MR, sur une base SQLite en mémoire avec la contrainte UNIQUE
final class RegisterControllerTest extends TestCase
{
    private PDO $db;
    private FakeWelcomeMailer $mailer;
    private RegisterController $controller;

    // Exemple : une base neuve et un faux mailer pour chaque test
    protected function setUp(): void
    {
        $this->db = new PDO('sqlite::memory:');
        $this->db->exec('CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL)');
        $this->mailer = new FakeWelcomeMailer();
        $this->controller = new RegisterController($this->db, $this->mailer);
    }

    // Exemple : une requête POST de formulaire, comme celle du navigateur
    private function post(string $email, string $password): Request
    {
        return Request::create('/register', 'POST', ['email' => $email, 'password' => $password]);
    }

    // Bien : le succès, avec un hachage lent vérifiable et pas un MD5
    public function testRegistersAUserWithASlowPasswordHash(): void
    {
        $response = $this->controller->register($this->post('ada@example.com', 'correct horse battery'));

        self::assertSame(201, $response->getStatusCode());
        $hash = $this->db->query('SELECT password_hash FROM users')->fetchColumn();
        self::assertTrue(password_verify('correct horse battery', $hash));
        self::assertNotSame(md5('correct horse battery'), $hash);
        self::assertSame(['ada@example.com'], $this->mailer->queued);
    }

    // Bien : la charge d'injection de la MR est refusée par la validation, rien n'est écrit
    public function testRejectsTheInjectionPayloadAsAnInvalidEmail(): void
    {
        $response = $this->controller->register($this->post("' OR '1'='1", 'correct horse battery'));

        self::assertSame(422, $response->getStatusCode());
        self::assertSame('application/problem+json', $response->headers->get('Content-Type'));
        self::assertSame(0, (int) $this->db->query('SELECT COUNT(*) FROM users')->fetchColumn());
        self::assertSame([], $this->mailer->queued);
    }

    // Bien : un mot de passe trop court est refusé
    public function testRejectsAShortPassword(): void
    {
        $response = $this->controller->register($this->post('ada@example.com', 'short'));

        self::assertSame(422, $response->getStatusCode());
    }

    // Bien : une apostrophe valide dans l'adresse est enregistrée telle quelle grâce à la requête préparée
    public function testStoresAnApostropheSafely(): void
    {
        $response = $this->controller->register($this->post("o'hara@example.com", 'correct horse battery'));

        self::assertSame(201, $response->getStatusCode());
        self::assertSame("o'hara@example.com", $this->db->query('SELECT email FROM users')->fetchColumn());
    }

    // Bien : la contrainte UNIQUE de la base devient un 409, une seule ligne et un seul e-mail
    public function testADuplicateEmailGives409(): void
    {
        $this->controller->register($this->post('grace@example.com', 'correct horse battery'));
        $response = $this->controller->register($this->post('grace@example.com', 'another long password'));

        self::assertSame(409, $response->getStatusCode());
        self::assertSame('Email already used.', json_decode((string) $response->getContent(), true)['detail']);
        self::assertSame(1, (int) $this->db->query('SELECT COUNT(*) FROM users')->fetchColumn());
        self::assertSame(['grace@example.com'], $this->mailer->queued);
    }

    // Bien : une erreur inattendue remonte au gestionnaire global au lieu d'être renvoyée au client
    public function testAnUnexpectedDatabaseErrorBubblesUp(): void
    {
        $this->db->exec('DROP TABLE users');

        $this->expectException(PDOException::class);
        $this->controller->register($this->post('ada@example.com', 'correct horse battery'));
    }
}
