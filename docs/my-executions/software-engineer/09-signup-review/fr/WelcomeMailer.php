<?php

declare(strict_types=1);

// Exemple : le port d'envoi d'e-mails, branché en production sur la file de messages du projet
interface WelcomeMailer
{
    public function queueWelcomeEmail(string $email): void;
}
