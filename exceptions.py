class WarehouseException(Exception):
    """Base domain exception for warehouse operations."""
    pass

class ValidationError(WarehouseException):
    pass

class InsufficientStockError(WarehouseException):
    pass

class BinCapacityExceededError(WarehouseException):
    pass

class InvalidStockOperationError(WarehouseException):
    pass
