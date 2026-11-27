"""Settings of orders-service, still read through legacy_config."""

# Exemple : un import avec alias, que grep "legacy_config\." ne voit pas
import legacy_config as cfg

# Exemple : legacy_config.reload() n'est plus appelé, ce commentaire ne compte pas
DATABASE_URL = cfg.load("DATABASE_URL")
API_TOKEN = cfg.get_secret("API_TOKEN")
