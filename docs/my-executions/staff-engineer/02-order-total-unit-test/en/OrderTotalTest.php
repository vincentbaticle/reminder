<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;

require_once __DIR__ . '/OrderTotal.php';

// Example: pure unit tests, no database or network
final class OrderTotalTest extends TestCase
{
    // Good: a fast test, no database or network, on the calculation rule
    public function testCalculatesTotalInCents(): void
    {
        $total = OrderTotal::calculate([
            ['quantity' => 2, 'unit_price_cents' => 1250],
            ['quantity' => 1, 'unit_price_cents' => 500],
        ]);

        self::assertSame(3000, $total);
    }

    // Good: integer cents lose nothing, where floats would give 0.30000000000000004
    public function testCentsAvoidFloatRounding(): void
    {
        $total = OrderTotal::calculate([
            ['quantity' => 1, 'unit_price_cents' => 10],
            ['quantity' => 1, 'unit_price_cents' => 20],
        ]);

        self::assertSame(30, $total);
        self::assertNotSame(0.3, 0.1 + 0.2);
    }

    // Good: an empty cart costs nothing
    public function testEmptyCartCostsNothing(): void
    {
        self::assertSame(0, OrderTotal::calculate([]));
    }

    // Good: a zero quantity is refused
    public function testRejectsZeroQuantity(): void
    {
        $this->expectException(InvalidArgumentException::class);

        OrderTotal::calculate([['quantity' => 0, 'unit_price_cents' => 1250]]);
    }

    // Good: a negative price is refused
    public function testRejectsNegativePrice(): void
    {
        $this->expectException(InvalidArgumentException::class);

        OrderTotal::calculate([['quantity' => 1, 'unit_price_cents' => -1]]);
    }
}
