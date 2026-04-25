# TradeBot - Claude Code Instructions

## Project Overview
TradeBot is an automated trading system with portfolio management, order execution, and position tracking.

## Architecture
- FastAPI application with TradeBot class managing all operations
- In-memory storage for orders, positions, and trade history
- Pydantic models for all trading entities
- Order validation and execution logic

## Key Files
- `src/main.py` - Trading bot implementation
- `requirements.txt` - Dependencies

## Commands
```bash
# Run server on port 8002
python -m uvicorn src.main:app --reload --port 8002
```

## Data Model
- **Order**: id, symbol, type, side, quantity, price, status, timestamps
- **Position**: symbol, quantity, avg_price, current_price, unrealized_pnl, realized_pnl
- **MarketData**: symbol, price, change_24h, volume, timestamp

## Order Types
market, limit, stop, stop_limit

## Order Sides
buy, sell

## Order Statuses
pending, filled, cancelled, rejected

## Portfolio
- Initial balance: $10,000
- Real-time P&L calculation
- Position tracking with average cost basis
