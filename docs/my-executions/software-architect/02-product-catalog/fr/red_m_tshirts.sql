-- Exemple : les t-shirts rouges en taille M
SELECT id, name
FROM products
WHERE category = 'tshirt'
  AND attributes @> '{"color": "red", "size": "M"}';
