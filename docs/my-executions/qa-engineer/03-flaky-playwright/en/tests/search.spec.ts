import { test, expect } from '@playwright/test';

// Good: test-owned data, role-based selectors and assertions that retry
test('search for a product and add it to the cart', async ({ page, request }) => {
  await request.post('/api/test/products', {
    data: { sku: 'MUG-QA-001', name: 'QA test mug' },
  });

  await page.goto('/');
  await page.getByRole('searchbox', { name: 'Search' }).fill('QA test mug');
  await page.getByRole('searchbox', { name: 'Search' }).press('Enter');

  const card = page.getByRole('article').filter({ hasText: 'QA test mug' });
  await expect(card).toHaveCount(1);

  await card.getByRole('button', { name: 'Add to cart' }).click();

  await expect(page.getByTestId('cart-count')).toHaveText('1');
});
