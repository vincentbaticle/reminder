"""Configuration of billing-service."""

# Example: a named import, including a private function nobody would have thought of replacing
from legacy_config import _parse_env, load

SETTINGS = load("billing")
RAW_ENV = _parse_env()
