"""Settings of orders-service, still read through legacy_config."""

# Example: an aliased import, which grep "legacy_config\." does not see
import legacy_config as cfg

# Example: legacy_config.reload() is no longer called, this comment does not count
DATABASE_URL = cfg.load("DATABASE_URL")
API_TOKEN = cfg.get_secret("API_TOKEN")
