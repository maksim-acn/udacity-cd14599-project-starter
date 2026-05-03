import pytest
from unittest.mock import Mock
from ..order_tracker import OrderTracker

# --- Fixtures for Unit Tests ---

@pytest.fixture
def mock_storage():
    """
    Provides a mock storage object for tests.
    This mock will be configured to simulate various storage behaviors.
    """
    mock = Mock()
    # By default, mock get_order to return None (no order found)
    mock.get_order.return_value = None
    # By default, mock get_all_orders to return an empty dict
    mock.get_all_orders.return_value = {}
    return mock

@pytest.fixture
def order_tracker(mock_storage):
    """
    Provides an OrderTracker instance initialized with the mock_storage.
    """
    return OrderTracker(mock_storage)

#
# --- TODO: add test functions below this line ---
#

def test_add_order_successfully(order_tracker, mock_storage):
    """Tests adding a new order with default 'pending' status."""
    order = order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")

    assert order == {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
        "status": "pending",
    }
    mock_storage.save_order.assert_called_once_with("ORD001", order)


def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
    """Tests that adding an order with a duplicate ID raises a ValueError."""
    mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}

    with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
        order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")


def test_add_order_accepts_explicit_valid_status(order_tracker, mock_storage):
    order = order_tracker.add_order("ORD002", "Monitor", 2, "CUST002", "processing")

    assert order["status"] == "processing"
    mock_storage.save_order.assert_called_once_with("ORD002", order)


def test_add_order_rejects_invalid_quantity(order_tracker, mock_storage):
    with pytest.raises(ValueError, match="Quantity must be a positive integer."):
        order_tracker.add_order("ORD003", "Mouse", 0, "CUST003")

    mock_storage.save_order.assert_not_called()


def test_add_order_rejects_missing_required_field(order_tracker, mock_storage):
    with pytest.raises(ValueError, match="Item name is required."):
        order_tracker.add_order("ORD004", "", 1, "CUST004")

    mock_storage.save_order.assert_not_called()


def test_add_order_rejects_invalid_status(order_tracker, mock_storage):
    with pytest.raises(ValueError, match="Invalid status 'returned'."):
        order_tracker.add_order("ORD005", "Keyboard", 1, "CUST005", "returned")

    mock_storage.save_order.assert_not_called()


def test_get_order_by_id_returns_existing_order(order_tracker, mock_storage):
    stored_order = {"order_id": "ORD006", "status": "pending"}
    mock_storage.get_order.return_value = stored_order

    assert order_tracker.get_order_by_id("ORD006") == stored_order


def test_get_order_by_id_returns_none_when_missing(order_tracker):
    assert order_tracker.get_order_by_id("MISSING") is None


def test_get_order_by_id_rejects_empty_id(order_tracker):
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.get_order_by_id("")


def test_update_order_status_success(order_tracker, mock_storage):
    mock_storage.get_order.return_value = {
        "order_id": "ORD007",
        "item_name": "Desk",
        "quantity": 1,
        "customer_id": "CUST007",
        "status": "pending",
    }

    updated_order = order_tracker.update_order_status("ORD007", "shipped")

    assert updated_order["status"] == "shipped"
    mock_storage.save_order.assert_called_once_with("ORD007", updated_order)


def test_update_order_status_rejects_invalid_status_without_storage_read(order_tracker, mock_storage):
    with pytest.raises(ValueError, match="Invalid status 'lost'."):
        order_tracker.update_order_status("ORD008", "lost")

    mock_storage.get_order.assert_not_called()
    mock_storage.save_order.assert_not_called()


def test_update_order_status_rejects_missing_order(order_tracker, mock_storage):
    mock_storage.get_order.return_value = None

    with pytest.raises(LookupError, match="Order with ID 'ORD009' was not found."):
        order_tracker.update_order_status("ORD009", "cancelled")

    mock_storage.save_order.assert_not_called()


def test_update_order_status_rejects_empty_id(order_tracker):
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.update_order_status("", "shipped")


def test_list_all_orders_returns_empty_list(order_tracker):
    assert order_tracker.list_all_orders() == []


def test_list_all_orders_returns_multiple_orders(order_tracker, mock_storage):
    orders = {
        "ORD010": {"order_id": "ORD010", "status": "pending"},
        "ORD011": {"order_id": "ORD011", "status": "shipped"},
    }
    mock_storage.get_all_orders.return_value = orders

    assert order_tracker.list_all_orders() == list(orders.values())


def test_list_orders_by_status_returns_matching_orders(order_tracker, mock_storage):
    mock_storage.get_all_orders.return_value = {
        "ORD012": {"order_id": "ORD012", "status": "pending"},
        "ORD013": {"order_id": "ORD013", "status": "shipped"},
        "ORD014": {"order_id": "ORD014", "status": "pending"},
    }

    matching_orders = order_tracker.list_orders_by_status("pending")

    assert matching_orders == [
        {"order_id": "ORD012", "status": "pending"},
        {"order_id": "ORD014", "status": "pending"},
    ]


def test_list_orders_by_status_returns_empty_list_when_none_match(order_tracker, mock_storage):
    mock_storage.get_all_orders.return_value = {
        "ORD015": {"order_id": "ORD015", "status": "pending"},
    }

    assert order_tracker.list_orders_by_status("delivered") == []


def test_list_orders_by_status_rejects_invalid_status(order_tracker):
    with pytest.raises(ValueError, match="Invalid status 'unknown'."):
        order_tracker.list_orders_by_status("unknown")
