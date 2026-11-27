-- Exemple : la commande o-42 est payée, il reste l'expédition
INSERT INTO sagas VALUES ('o-42', 'paid', ['reserve_stock', 'charge_payment']);
