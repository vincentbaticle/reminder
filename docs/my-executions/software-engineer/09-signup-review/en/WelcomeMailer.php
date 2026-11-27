<?php

declare(strict_types=1);

// Example: the e-mail port, plugged in production into the project's message queue
interface WelcomeMailer
{
    public function queueWelcomeEmail(string $email): void;
}
