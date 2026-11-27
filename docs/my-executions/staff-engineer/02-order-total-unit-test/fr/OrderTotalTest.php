<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;

require_once __DIR__ . '/OrderTotal.php';

// Exemple : des tests unitaires purs, sans base ni réseau
final class OrderTotalTest extends TestCase
{
    // Bien : un test rapide, sans base ni réseau, sur la règle de calcul
    public function testCalculatesTotalInCents(): void
    {
        $total = OrderTotal::calculate([
            ['quantity' => 2, 'unit_price_cents' => 1250],
            ['quantity' => 1, 'unit_price_cents' => 500],
        ]);

        self::assertSame(3000, $total);
    }

    // Bien : des centimes entiers ne perdent rien, là où des flottants donneraient 0.30000000000000004
    public function testCentsAvoidFloatRounding(): void
    {
        $total = OrderTotal::calculate([
            ['quantity' => 1, 'unit_price_cents' => 10],
            ['quantity' => 1, 'unit_price_cents' => 20],
        ]);

        self::assertSame(30, $total);
        self::assertNotSame(0.3, 0.1 + 0.2);
    }

    // Bien : un panier vide coûte zéro
    public function testEmptyCartCostsNothing(): void
    {
        self::assertSame(0, OrderTotal::calculate([]));
    }

    // Bien : une quantité nulle est refusée
    public function testRejectsZeroQuantity(): void
    {
        $this->expectException(InvalidArgumentException::class);

        OrderTotal::calculate([['quantity' => 0, 'unit_price_cents' => 1250]]);
    }

    // Bien : un prix négatif est refusé
    public function testRejectsNegativePrice(): void
    {
        $this->expectException(InvalidArgumentException::class);

        OrderTotal::calculate([['quantity' => 1, 'unit_price_cents' => -1]]);
    }
}
