import pytest
from datetime import date
from exceptions import ValidationError, BinCapacityExceededError, InsufficientStockError
from models import StockBatch, MovementType
from services import InventoryValuationCalculator, WarehouseMovementManager

@pytest.mark.parametrize("b1_qty,b1_cost,b2_qty,b2_cost,expected_wac", [
    (10, 40.0, 10, 60.0, 50.0),    # (400 + 600) / 20 = 50.0
    (20, 10.0, 5, 25.0, 13.0),     # (200 + 125) / 25 = 13.0
    (10, 100.0, 0, 0.0, 100.0),    # 1000 / 10 = 100.0
])
def test_inventory_wac_valuation(b1_qty, b1_cost, b2_qty, b2_cost, expected_wac, power_drill):
    batches = [
        StockBatch(batch_code="B1", unit_cost=b1_cost, quantity=b1_qty),
        StockBatch(batch_code="B2", unit_cost=b2_cost, quantity=b2_qty)
    ]
    power_drill.batches = batches
    wac = InventoryValuationCalculator.calculate_weighted_average_cost(power_drill)
    assert wac == expected_wac

def test_receive_stock_exceeding_bin_capacity(pallet_bin, power_drill):
    manager = WarehouseMovementManager()
    manager.register_bin(pallet_bin)
    manager.register_item(power_drill)

    # Unit volume is 5.0, 30 units = 150 volume (exceeds bin capacity of 100.0)
    huge_batch = StockBatch(batch_code="HUGE", unit_cost=45.0, quantity=30)
    with pytest.raises(BinCapacityExceededError):
        manager.receive_stock_batch(power_drill.sku, pallet_bin.id, huge_batch)

def test_fifo_dispatch_cost_of_goods(pallet_bin, power_drill, sample_batches):
    manager = WarehouseMovementManager()
    manager.register_bin(pallet_bin)
    manager.register_item(power_drill)

    for b in sample_batches:
        manager.receive_stock_batch(power_drill.sku, pallet_bin.id, b)

    # Dispatch 15 units: 10 units from B1 (@$50 = $500) + 5 units from B2 (@$60 = $300) = $800 total
    cogs = manager.dispatch_stock(power_drill.sku, 15)
    assert cogs == 800.0
    assert power_drill.total_quantity == 5

def test_dispatch_insufficient_stock_raises(pallet_bin, power_drill):
    manager = WarehouseMovementManager()
    manager.register_bin(pallet_bin)
    manager.register_item(power_drill)

    small_batch = StockBatch(batch_code="S1", unit_cost=30.0, quantity=3)
    manager.receive_stock_batch(power_drill.sku, pallet_bin.id, small_batch)

    with pytest.raises(InsufficientStockError):
        manager.dispatch_stock(power_drill.sku, 10)
