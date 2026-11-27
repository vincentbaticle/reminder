"""Configuration of billing-service."""

# Exemple : un import nommé, dont une fonction privée que personne n'aurait pensé à remplacer
from legacy_config import _parse_env, load

SETTINGS = load("billing")
RAW_ENV = _parse_env()
