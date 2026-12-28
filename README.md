# Warehouse & Retail Inventory Management System

A standalone enterprise inventory platform managing stock-keeping units (SKUs), storage bin capacities, batch expiration audits, and stock movement shrinkage logs.

## Architecture
* `models.py`: Stock items, storage bins, batch logs, and stock movement transaction records.
* `exceptions.py`: Capacity overflows, stockouts, and bin placement violation exceptions.
* `services.py`: Weighted average inventory valuation and stock transfer coordinator.
* `tests/`: Automated unit, inventory integrity, and parameterized test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest
