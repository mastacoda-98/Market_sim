from order_book.order_book import OrderBook, OrderSide
from typing import Optional, List
from datetime import datetime
import asyncio
from collections import deque


class Stock:
    def __init__(
        self,
        stock_id: str,
        stock_name: str,
        symbol: str,
        price: float = 50,
        about: Optional[str] = None,
    ):
        self.stock_id = stock_id
        self.stock_name = stock_name
        self.symbol = symbol
        self.order_book = OrderBook()
        self.price = price
        self.vwap_price = price

        self.about = about
        self.trades = deque(maxlen=100)
        
        self.current_1m_open = price
        self.current_1m_high = price
        self.current_1m_low = price
        self.current_1m_volume = 0.0
        self.current_1m_timestamp = None

        self.candles_1m = deque(maxlen=500)

    def calculate_vwap(self, last_n: int = 20):
        recent_trades = list(self.trades)[-last_n:]

        if not recent_trades:
            return self.price

        total_volume = sum(trade.quantity for trade in recent_trades)

        if total_volume == 0:
            return self.price

        weighted_sum = sum(
            trade.price * trade.quantity for trade in recent_trades
        )

        return weighted_sum / total_volume


stocks = {
    "BITM": Stock("1", "Birla Institute of Technology", "BITM", 2000),
    "TECHNO": Stock("2", "Techno Store", "TECHNO", 50),
    "DWNS": Stock("3", "Down South Cafe", "DWNS", 100),
    "TURC": Stock("4", "Turchi Point", "TURC", 300),
    "CHN": Stock("5", "Chunnu Store", "CHN", 200),
}


class Trade:
    def __init__(
        self,
        symbol: str,
        price: float,
        quantity: float,
        buy_order_id: str,
        sell_order_id: str,
        buyer_user_id: str,
        seller_user_id: str,
        timestamp,
    ):
        self.symbol = symbol
        self.price = price
        self.quantity = quantity
        self.buy_order_id = buy_order_id
        self.sell_order_id = sell_order_id
        self.buyer_user_id = buyer_user_id
        self.seller_user_id = seller_user_id
        self.timestamp = timestamp


class MatchingEngine:
    def __init__(self):
        self.stocks = stocks
        self.lock = asyncio.Lock()

    async def process_order(self, order) -> Optional[List[Trade]]:
        async with self.lock:
            stock = self.stocks[order.symbol]

            if order.side == OrderSide.BUY:
                stock.order_book.add_buy_order(order)
            else:
                stock.order_book.add_sell_order(order)

            trades = []

            while stock.order_book.can_match():
                best_buy = stock.order_book.peek_best_buy()
                best_sell = stock.order_book.peek_best_sell()

                if best_buy is None or best_sell is None:
                    break

                trade_price = best_sell.price

                trade_quantity = min(
                    best_buy.quantity,
                    best_sell.quantity,
                )

                buyer_user_id = best_buy.order_by
                seller_user_id = best_sell.order_by

                best_buy.quantity -= trade_quantity
                best_sell.quantity -= trade_quantity

                if best_buy.quantity == 0:
                    stock.order_book.remove_order(best_buy.order_id)

                if best_sell.quantity == 0:
                    stock.order_book.remove_order(best_sell.order_id)

                stock.price = trade_price

                trade = Trade(
                    order.symbol,
                    trade_price,
                    trade_quantity,
                    best_buy.order_id,
                    best_sell.order_id,
                    buyer_user_id,
                    seller_user_id,
                    datetime.now(),
                )

                trades.append(trade)

                stock.trades.append(trade)

                stock.vwap_price = stock.calculate_vwap()
                
                minute = trade.timestamp.replace(second=0, microsecond=0)
                if stock.current_1m_timestamp is None or stock.current_1m_timestamp != minute:
                    stock.current_1m_timestamp = minute
                    stock.current_1m_open = trade.price
                    stock.current_1m_high = trade.price
                    stock.current_1m_low = trade.price
                    stock.current_1m_volume = 0.0
                    
                stock.current_1m_high = max(stock.current_1m_high, trade.price)
                stock.current_1m_low = min(stock.current_1m_low, trade.price)
                stock.current_1m_volume += trade.quantity

            return trades


engine = MatchingEngine()