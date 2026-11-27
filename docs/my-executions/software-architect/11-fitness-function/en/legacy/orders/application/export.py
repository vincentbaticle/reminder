import sqlalchemy


# Avoid: existing violation, frozen in ignore_imports
def export_orders(url: str):
    return sqlalchemy.create_engine(url)
