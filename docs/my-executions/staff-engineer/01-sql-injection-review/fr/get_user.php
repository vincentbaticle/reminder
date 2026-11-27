<?php

declare(strict_types=1);

// Bien : requête préparée, typage strict, contrat de retour explicite
function getUser(PDO $db, int $id): ?array
{
    if ($id <= 0) {
        throw new InvalidArgumentException('User ID must be positive.');
    }

    $statement = $db->prepare(
        'SELECT id, email, display_name FROM users WHERE id = :id'
    );
    $statement->execute(['id' => $id]);

    $user = $statement->fetch(PDO::FETCH_ASSOC);

    return $user === false ? null : $user;
}
