<?php

declare(strict_types=1);

use Symfony\Component\HttpFoundation\JsonResponse;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;

// Bien : la connexion et l'envoi d'e-mails sont injectés par le constructeur, comme dans OrderController
final class RegisterController
{
    public function __construct(
        private readonly PDO $db,
        private readonly WelcomeMailer $mailer,
    ) {
    }

    // Bien : validation, requête préparée, hachage adapté, unicité portée par la base, e-mail en file
    public function register(Request $request): Response
    {
        $email = filter_var($request->request->get('email'), FILTER_VALIDATE_EMAIL);
        $password = (string) $request->request->get('password', '');
        if ($email === false || strlen($password) < 12) {
            return $this->problem(422, 'Invalid email or password shorter than 12 characters.');
        }

        try {
            $statement = $this->db->prepare(
                'INSERT INTO users (email, password_hash) VALUES (:email, :hash)'
            );
            $statement->execute([
                'email' => $email,
                'hash' => password_hash($password, PASSWORD_DEFAULT),
            ]);
        } catch (PDOException $e) {
            if ($e->getCode() === '23000') {
                return $this->problem(409, 'Email already used.');
            }
            throw $e;
        }

        $this->mailer->queueWelcomeEmail($email);

        return new Response('', 201);
    }

    // Bien : une réponse d'erreur au format Problem Details, sans détail interne
    private function problem(int $status, string $detail): Response
    {
        return new JsonResponse(
            ['title' => Response::$statusTexts[$status], 'status' => $status, 'detail' => $detail],
            $status,
            ['Content-Type' => 'application/problem+json'],
        );
    }
}
