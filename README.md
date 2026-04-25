# TradeBot

Automated trading bot with portfolio management, order execution, and position tracking.

## About

TradeBot provides a REST API for automated trading operations. Manage orders, track positions, monitor portfolio value, and analyze trading performance with real-time P&L calculations.

## Features

- **Order Management**: Create market, limit, stop, and stop-limit orders
- **Portfolio Tracking**: Real-time portfolio value and P&L calculation
- **Position Management**: Track open positions with average cost basis
- **Trade History**: Complete audit trail of all executions
- **Balance Management**: Cash balance tracking with order validation
- **Market Price Updates**: Update positions with latest market prices

## Install

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Start the server

```bash
python -m uvicorn src.main:app --reload --port 8002
```

### API Examples

#### Check Portfolio
```bash
curl http://localhost:8002/portfolio
```

#### Create Buy Order
```bash
curl -X POST "http://localhost:8002/orders?symbol=AAPL&order_type=market&side=buy&quantity=10"
```

#### Create Sell Order
```bash
curl -X POST "http://localhost:8002/orders?symbol=AAPL&order_type=limit&side=sell&quantity=5&price=185.00"
```

#### Execute Pending Order
```bash
curl -X POST "http://localhost:8002/orders/<order_id>/execute?current_price=180.50"
```

#### Cancel Order
```bash
curl -X POST "http://localhost:8002/orders/<order_id>/cancel"
```

#### Update Market Prices
```bash
curl -X POST http://localhost:8002/market/prices \
  -H "Content-Type: application/json" \
  -d '{"AAPL": 182.50, "GOOGL": 145.00}'
```

#### View Trade History
```bash
curl "http://localhost:8002/history?limit=20"
```

### API Documentation

Visit http://localhost:8002/docs for Swagger UI.

## Project Structure

```
tradebot/
├── src/
│   └── main.py          # Trading bot logic
├── requirements.txt
├── README.md
└── CLAUDE.md
```
