"""
TradeBot - Trading Bot
Automated trading strategies with market data analysis and order execution.
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="TradeBot", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderStatus(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class Order(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    symbol: str
    order_type: OrderType
    side: OrderSide
    quantity: float
    price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    filled_at: Optional[str] = None


class Position(BaseModel):
    symbol: str
    quantity: float
    average_price: float
    current_price: float
    unrealized_pnl: float
    realized_pnl: float = 0.0


class MarketData(BaseModel):
    symbol: str
    price: float
    change_24h: float
    volume: float
    timestamp: str


class Strategy(str, Enum):
    MOVING_AVERAGE_CROSSOVER = "ma_crossover"
    MEAN_REVERSION = "mean_reversion"
    MOMENTUM = "momentum"
    BREAKOUT = "breakout"


class TradeBot:
    """Trading bot with portfolio management and strategy execution."""
    
    def __init__(self, initial_balance: float = 10000.0):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.orders: dict[str, Order] = {}
        self.positions: dict[str, Position] = {}
        self.trade_history: list[dict] = []
    
    def get_portfolio_value(self) -> float:
        position_value = sum(p.quantity * p.current_price for p in self.positions.values())
        return self.balance + position_value
    
    def get_total_pnl(self) -> float:
        return self.get_portfolio_value() - self.initial_balance
    
    def create_order(self, symbol: str, order_type: OrderType, side: OrderSide,
                     quantity: float, price: Optional[float] = None) -> Order:
        order = Order(
            symbol=symbol.upper(),
            order_type=order_type,
            side=side,
            quantity=quantity,
            price=price
        )
        self.orders[order.id] = order
        return order
    
    def execute_order(self, order_id: str, current_price: float) -> Order:
        order = self.orders.get(order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        
        if order.status != OrderStatus.PENDING:
            raise ValueError(f"Order {order_id} is not pending")
        
        execution_price = order.price if order.price else current_price
        total_cost = execution_price * order.quantity
        
        if order.side == OrderSide.BUY:
            if total_cost > self.balance:
                order.status = OrderStatus.REJECTED
                raise ValueError("Insufficient balance")
            
            self.balance -= total_cost
            
            if order.symbol in self.positions:
                pos = self.positions[order.symbol]
                new_qty = pos.quantity + order.quantity
                pos.average_price = (pos.average_price * pos.quantity + execution_price * order.quantity) / new_qty
                pos.quantity = new_qty
                pos.current_price = current_price
                pos.unrealized_pnl = (current_price - pos.average_price) * pos.quantity
            else:
                self.positions[order.symbol] = Position(
                    symbol=order.symbol,
                    quantity=order.quantity,
                    average_price=execution_price,
                    current_price=current_price,
                    unrealized_pnl=(current_price - execution_price) * order.quantity
                )
        else:  # SELL
            if order.symbol not in self.positions:
                order.status = OrderStatus.REJECTED
                raise ValueError(f"No position in {order.symbol}")
            
            pos = self.positions[order.symbol]
            if pos.quantity < order.quantity:
                order.status = OrderStatus.REJECTED
                raise ValueError(f"Insufficient shares. Have {pos.quantity}, need {order.quantity}")
            
            pos.quantity -= order.quantity
            realized = (execution_price - pos.average_price) * order.quantity
            pos.realized_pnl += realized
            pos.current_price = current_price
            
            if pos.quantity == 0:
                del self.positions[order.symbol]
            
            self.balance += total_cost
        
        order.status = OrderStatus.FILLED
        order.filled_at = datetime.utcnow().isoformat()
        
        self.trade_history.append({
            "order_id": order.id,
            "symbol": order.symbol,
            "side": order.side,
            "quantity": order.quantity,
            "price": execution_price,
            "timestamp": order.filled_at
        })
        
        return order
    
    def cancel_order(self, order_id: str) -> Order:
        order = self.orders.get(order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        if order.status != OrderStatus.PENDING:
            raise ValueError(f"Order {order_id} cannot be cancelled")
        order.status = OrderStatus.CANCELLED
        return order
    
    def update_market_prices(self, prices: dict[str, float]):
        for symbol, price in prices.items():
            if symbol in self.positions:
                pos = self.positions[symbol]
                pos.current_price = price
                pos.unrealized_pnl = (price - pos.average_price) * pos.quantity


# Global bot instance
bot = TradeBot(initial_balance=10000.0)


# Initialize with sample positions
def init_sample_data():
    bot.positions["AAPL"] = Position(
        symbol="AAPL",
        quantity=10,
        average_price=175.0,
        current_price=180.0,
        unrealized_pnl=50.0
    )
    bot.positions["GOOGL"] = Position(
        symbol="GOOGL",
        quantity=5,
        average_price=140.0,
        current_price=142.0,
        unrealized_pnl=10.0
    )

init_sample_data()


@app.get("/")
async def root():
    return {"message": "TradeBot API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "balance": bot.balance,
        "portfolio_value": bot.get_portfolio_value(),
        "total_pnl": bot.get_total_pnl(),
        "open_positions": len(bot.positions),
        "pending_orders": len([o for o in bot.orders.values() if o.status == OrderStatus.PENDING])
    }


@app.get("/portfolio")
async def get_portfolio():
    return {
        "balance": bot.balance,
        "positions": list(bot.positions.values()),
        "total_value": bot.get_portfolio_value(),
        "total_pnl": bot.get_total_pnl(),
        "initial_balance": bot.initial_balance
    }


@app.post("/orders")
async def create_order(
    symbol: str,
    order_type: OrderType,
    side: OrderSide,
    quantity: float,
    price: Optional[float] = None
):
    order = bot.create_order(symbol, order_type, side, quantity, price)
    return order


@app.get("/orders")
async def list_orders(status: Optional[OrderStatus] = None):
    orders = list(bot.orders.values())
    if status:
        orders = [o for o in orders if o.status == status]
    return sorted(orders, key=lambda x: x.created_at, reverse=True)


@app.post("/orders/{order_id}/execute")
async def execute_order(order_id: str, current_price: float):
    try:
        order = bot.execute_order(order_id, current_price)
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/orders/{order_id}/cancel")
async def cancel_order(order_id: str):
    try:
        order = bot.cancel_order(order_id)
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/market/prices")
async def update_prices(prices: dict[str, float]):
    bot.update_market_prices(prices)
    return {"updated": len(prices), "symbols": list(prices.keys())}


@app.get("/history")
async def get_trade_history(limit: int = 50):
    return bot.trade_history[-limit:]


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8002))
    uvicorn.run(app, host="0.0.0.0", port=port)
