import http from 'k6/http';
import { check, group, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL;
const TOKEN = __ENV.TEST_TOKEN;

// Bien : une montée, un plateau, une descente, et des seuils qui font échouer le test
export const options = {
  scenarios: {
    black_friday: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '5m', target: 300 },
        { duration: '20m', target: 300 },
        { duration: '3m', target: 0 },
      ],
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<400'],
    http_req_failed: ['rate<0.01'],
    'http_req_duration{name:add_to_cart}': ['p(95)<600'],
  },
};

// Bien : le vrai parcours, avec des temps de réflexion et des produits variés
export default function () {
  const params = { headers: { Authorization: `Bearer ${TOKEN}` } };

  group('parcourir le catalogue', () => {
    const list = http.get(`${BASE_URL}/products?page=1`, { ...params, tags: { name: 'list' } });
    check(list, { 'liste 200': (r) => r.status === 200 });
    sleep(Math.random() * 2 + 1);

    const productId = Math.floor(Math.random() * 5000) + 1;
    const product = http.get(`${BASE_URL}/products/${productId}`, {
      ...params,
      tags: { name: 'product' },
    });
    check(product, { 'fiche 200': (r) => r.status === 200 });
    sleep(Math.random() * 3 + 2);

    if (Math.random() < 1 / 3) {
      const cart = http.post(
        `${BASE_URL}/cart/items`,
        JSON.stringify({ product_id: productId, quantity: 1 }),
        { headers: { ...params.headers, 'Content-Type': 'application/json' }, tags: { name: 'add_to_cart' } },
      );
      check(cart, { 'panier 201': (r) => r.status === 201 });
    }
  });

  sleep(1);
}
