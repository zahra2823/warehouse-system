from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, date
from typing import List, Dict, Optional
import uuid

class MovementType(Enum):
    PURCHASE_RECEIPT = "purchase_receipt"
    SALES_DISPATCH = "sales_dispatch"
    INTERNAL_TRANSFER = "internal_transfer"
    DAMAGED_WRITE_OFF = "damaged_write_off"

class ItemCategory(Enum):
    PERISHABLE = "perishable"
    ELECTRONICS = "electronics"
    APPAREL = "apparel"
    HARDWARE = "hardware"
    FURNITURE = "furniture"
    DECORATION = "decoration"

@dataclass
class StockBatch:
    batch_code: str
    unit_cost: float
    quantity: int
    received_date: date = field(default_factory=date.today)

@dataclass
class StorageBin:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    aisle: str = "A"
    shelf_level: int = 1
    max_volume_capacity: float = 500.0  # Cubic units
    current_stored_volume: float = 0.0

@dataclass
class StockItem:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    sku: str = ""
    name: str = ""
    category: ItemCategory = ItemCategory.HARDWARE
    unit_volume: float = 2.0
    minimum_safety_stock: int = 10
    assigned_bin_id: Optional[str] = None
    batches: List[StockBatch] = field(default_factory=list)

    @property
    def total_quantity(self) -> int:
        return sum(b.quantity for b in self.batches)

    @property
    def is_under_safety_threshold(self) -> bool:
        return self.total_quantity < self.minimum_safety_stock

@dataclass
class StockMovementRecord:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    sku: str = ""
    movement_type: MovementType = MovementType.PURCHASE_RECEIPT
    quantity: int = 1
    source_bin: str = ""
    destination_bin: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
