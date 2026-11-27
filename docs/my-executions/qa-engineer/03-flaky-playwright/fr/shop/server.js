// Exemple : une boutique locale aussi capricieuse que le staging de l'énoncé (catalogue partagé, ordre et délais variables)
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const PORT = 3000;
const INDEX = fs.readFileSync(path.join(__dirname, 'index.html'));
const catalog = new Map([
  ['MUG-001', { sku: 'MUG-001', name: 'Mug blanc' }],
  ['MUG-002', { sku: 'MUG-002', name: 'Mug noir' }],
  ['MUG-003', { sku: 'MUG-003', name: 'Mug isotherme' }],
  ['TEE-001', { sku: 'TEE-001', name: 'T-shirt vélo' }],
]);

// Exemple : un délai aléatoire, comme une API de staging chargée
function randomDelay(minMs, maxMs) {
  return new Promise((resolve) => setTimeout(resolve, minMs + Math.random() * (maxMs - minMs)));
}

// Exemple : une réponse JSON
function sendJson(res, status, payload) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(payload));
}

// Exemple : lit le corps JSON d'une requête
function readJson(req) {
  return new Promise((resolve) => {
    let body = '';
    req.on('data', (chunk) => { body += chunk; });
    req.on('end', () => resolve(body ? JSON.parse(body) : {}));
  });
}

// Exemple : les routes de la boutique, dont la route de données de test de l'énoncé
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  if (req.method === 'GET' && url.pathname === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(INDEX);
  } else if (req.method === 'GET' && url.pathname === '/api/search') {
    const query = (url.searchParams.get('q') || '').toLowerCase();
    const found = [...catalog.values()].filter((p) => p.name.toLowerCase().includes(query));
    found.sort(() => Math.random() - 0.5);
    await randomDelay(100, 800);
    sendJson(res, 200, found);
  } else if (req.method === 'POST' && url.pathname === '/api/test/products') {
    const product = await readJson(req);
    catalog.set(product.sku, { sku: product.sku, name: product.name });
    sendJson(res, 201, catalog.get(product.sku));
  } else if (req.method === 'POST' && url.pathname === '/api/cart') {
    await randomDelay(100, 500);
    sendJson(res, 201, { added: (await readJson(req)).sku });
  } else {
    sendJson(res, 404, { detail: 'introuvable' });
  }
});

server.listen(PORT, () => console.log(`shop on ${PORT}`));
