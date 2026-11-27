<?php

declare(strict_types=1);

// Exemple : charge les dépendances installées dans l'image Docker, puis les classes de l'exercice
require '/deps/vendor/autoload.php';
require __DIR__ . '/WelcomeMailer.php';
require __DIR__ . '/RegisterController.php';
