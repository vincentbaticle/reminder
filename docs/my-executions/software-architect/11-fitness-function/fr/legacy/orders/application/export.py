import sqlalchemy


# À éviter : violation existante, figée dans ignore_imports
def export_orders(url: str):
    return sqlalchemy.create_engine(url)
