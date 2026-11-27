import { test, expect } from '@playwright/test';

// Bien : données propres au test, sélecteurs par rôle et assertions qui réessaient
test('rechercher un produit et l\'ajouter au panier', async ({ page, request }) => {
  await request.post('/api/test/products', {
    data: { sku: 'MUG-QA-001', name: 'Mug test QA' },
  });

  await page.goto('/');
  await page.getByRole('searchbox', { name: 'Rechercher' }).fill('Mug test QA');
  await page.getByRole('searchbox', { name: 'Rechercher' }).press('Enter');

  const card = page.getByRole('article').filter({ hasText: 'Mug test QA' });
  await expect(card).toHaveCount(1);

  await card.getByRole('button', { name: 'Ajouter au panier' }).click();

  await expect(page.getByTestId('cart-count')).toHaveText('1');
});
