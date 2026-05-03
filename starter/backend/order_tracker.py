# This module contains the OrderTracker class, which encapsulates the core
# business logic for managing orders.

class OrderTracker:
    """
    Manages customer orders, providing functionalities to add, update,
    and retrieve order information.
    """
    def __init__(self, storage):
        required_methods = ['save_order', 'get_order', 'get_all_orders']
        for method in required_methods:
            if not hasattr(storage, method) or not callable(getattr(storage, method)):
                raise TypeError(f"Storage object must implement a callable '{method}' method.")
        self.storage = storage

    VALID_STATUSES = {"pending", "processing", "shipped", "delivered", "cancelled"}

    def _validate_required_text(self, value: str, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} is required.")

    def _validate_status(self, status: str):
        if not isinstance(status, str) or not status.strip():
            raise ValueError("Status is required.")
        if status not in self.VALID_STATUSES:
            allowed = ", ".join(sorted(self.VALID_STATUSES))
            raise ValueError(f"Invalid status '{status}'. Must be one of: {allowed}.")

    def add_order(self, order_id: str, item_name: str, quantity: int, customer_id: str, status: str = "pending"):
        self._validate_required_text(order_id, "Order ID")
        self._validate_required_text(item_name, "Item name")
        self._validate_required_text(customer_id, "Customer ID")
        self._validate_status(status)

        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        if self.storage.get_order(order_id):
            raise ValueError(f"Order with ID '{order_id}' already exists.")

        order = {
            "order_id": order_id,
            "item_name": item_name,
            "quantity": quantity,
            "customer_id": customer_id,
            "status": status,
        }
        self.storage.save_order(order_id, order)
        return order

    def get_order_by_id(self, order_id: str):
        self._validate_required_text(order_id, "Order ID")
        return self.storage.get_order(order_id)

    def update_order_status(self, order_id: str, new_status: str):
        self._validate_required_text(order_id, "Order ID")
        self._validate_status(new_status)

        order = self.storage.get_order(order_id)
        if order is None:
            raise LookupError(f"Order with ID '{order_id}' was not found.")

        updated_order = order.copy()
        updated_order["status"] = new_status
        self.storage.save_order(order_id, updated_order)
        return updated_order

    def list_all_orders(self):
        return list(self.storage.get_all_orders().values())

    def list_orders_by_status(self, status: str):
        self._validate_status(status)
        return [
            order
            for order in self.storage.get_all_orders().values()
            if order.get("status") == status
        ]
