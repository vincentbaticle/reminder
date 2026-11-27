<?php

declare(strict_types=1);

// Bien : montants en centimes entiers, entrées invalides refusées
final class OrderTotal
{
    public static function calculate(array $items): int
    {
        $total = 0;

        foreach ($items as $item) {
            if ($item['quantity'] <= 0 || $item['unit_price_cents'] < 0) {
                throw new InvalidArgumentException('Invalid order item.');
            }

            $total += $item['quantity'] * $item['unit_price_cents'];
        }

        return $total;
    }
}
