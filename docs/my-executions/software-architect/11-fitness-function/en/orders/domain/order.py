from dataclasses import dataclass


# Example: the domain entity, with no technical dependency
@dataclass
class Order:
    order_id: str
    status: str = "pending"

    # Example: the business rule, testable without a database
    def confirm(self) -> None:
        if self.status != "pending":
            raise ValueError(f"order {self.order_id} already {self.status}")
        self.status = "confirmed"
