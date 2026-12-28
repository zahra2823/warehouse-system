import pytest
from datetime import date
from models import StorageBin, StockItem, StockBatch, ItemCategory

@pytest.fixture
def pallet_bin():
    return StorageBin(aisle="A", shelf_level=2, max_volume_capacity=100.0, current_stored_volume=0.0)

@pytest.fixture
def power_drill():
    item = StockItem(
        sku="TOOL-DRL-01",
        name="Cordless Power Drill",
        category=ItemCategory.HARDWARE,
        unit_volume=5.0,
        minimum_safety_stock=5
    )
    return item

@pytest.fixture
def sample_batches():
    return [
        StockBatch(batch_code="B1", unit_cost=50.0, quantity=10, received_date=date(2025, 1, 1)),
        StockBatch(batch_code="B2", unit_cost=60.0, quantity=10, received_date=date(2025, 2, 1))
    ]
