from typing import Dict, List
from exceptions import (
    ValidationError, InsufficientStockError,
    BinCapacityExceededError, InvalidStockOperationError
)
from models import (
    StockItem, StorageBin, StockBatch,
    StockMovementRecord, MovementType
)

class InventoryValuationCalculator:
    @classmethod
    def calculate_weighted_average_cost(cls, item: StockItem) -> float:
        total_units = item.total_quantity
        if total_units <= 0:
            return 0.0

        total_value = sum(b.quantity * b.unit_cost for b in item.batches)
        return round(total_value / total_units, 2)

    @classmethod
    def calculate_total_inventory_value(cls, items: List[StockItem]) -> float:
        total = sum(
            cls.calculate_weighted_average_cost(it) * it.total_quantity
            for it in items
        )
        return round(total, 2)


class WarehouseMovementManager:
    def __init__(self):
        self.bins: Dict[str, StorageBin] = {}
        self.items: Dict[str, StockItem] = {}
        self.movements: List[StockMovementRecord] = []

    def register_bin(self, storage_bin: StorageBin) -> None:
        self.bins[storage_bin.id] = storage_bin

    def register_item(self, item: StockItem) -> None:
        self.items[item.sku] = item

    def receive_stock_batch(self, sku: str, bin_id: str, batch: StockBatch) -> None:
        item = self.items.get(sku)
        target_bin = self.bins.get(bin_id)
        if not item or not target_bin:
            raise ValidationError("Invalid SKU or target storage bin reference.")

        if batch.quantity <= 0:
            raise ValidationError("Received batch quantity must be strictly positive.")

        added_volume = batch.quantity * item.unit_volume
        if (target_bin.current_stored_volume + added_volume) > target_bin.max_volume_capacity:
            raise BinCapacityExceededError(f"Bin {bin_id} volume capacity exceeded by {added_volume} units.")

        target_bin.current_stored_volume += added_volume
        item.assigned_bin_id = target_bin.id
        item.batches.append(batch)

        record = StockMovementRecord(
            sku=sku,
            movement_type=MovementType.PURCHASE_RECEIPT,
            quantity=batch.quantity,
            destination_bin=target_bin.id
        )
        self.movements.append(record)

    def dispatch_stock(self, sku: str, quantity: int) -> float:
        item = self.items.get(sku)
        if not item:
            raise ValidationError(f"SKU {sku} not found.")

        if quantity <= 0:
            raise ValidationError("Dispatch quantity must be strictly positive.")

        if item.total_quantity < quantity:
            raise InsufficientStockError(
                f"Cannot dispatch {quantity} units. Current stock for '{item.name}' is {item.total_quantity}."
            )

        # Free space in bin
        if item.assigned_bin_id and item.assigned_bin_id in self.bins:
            freed_volume = quantity * item.unit_volume
            bin_obj = self.bins[item.assigned_bin_id]
            bin_obj.current_stored_volume = max(0.0, bin_obj.current_stored_volume - freed_volume)

        # FIFO deduction
        remaining_to_deduct = quantity
        total_cost_of_goods_sold = 0.0

        for batch in sorted(item.batches, key=lambda b: b.received_date):
            if batch.quantity == 0:
                continue

            deduct_qty = min(batch.quantity, remaining_to_deduct)
            batch.quantity -= deduct_qty
            total_cost_of_goods_sold += (deduct_qty * batch.unit_cost)
            remaining_to_deduct -= deduct_qty

            if remaining_to_deduct == 0:
                break

        record = StockMovementRecord(
            sku=sku,
            movement_type=MovementType.SALES_DISPATCH,
            quantity=quantity,
            source_bin=item.assigned_bin_id or ""
        )
        self.movements.append(record)
        return round(total_cost_of_goods_sold, 2)
