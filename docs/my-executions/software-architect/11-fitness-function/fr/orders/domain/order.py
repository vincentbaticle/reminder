from dataclasses import dataclass


# Exemple : l'entité du domaine, sans aucune dépendance technique
@dataclass
class Order:
    order_id: str
    status: str = "pending"

    # Exemple : la règle métier, testable sans base
    def confirm(self) -> None:
        if self.status != "pending":
            raise ValueError(f"commande {self.order_id} déjà {self.status}")
        self.status = "confirmed"
