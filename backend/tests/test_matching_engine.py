import asyncio

import pytest

from matching_engine.matching_engine import MatchingEngine, Stock
from order_book.order_book import Order, OrderSide


@pytest.fixture
def engine():
    matching_engine = MatchingEngine()
    stock = Stock("test-id", "Test Stock", "TEST", price=50)
    matching_engine.stocks = {"TEST": stock}
    return matching_engine, stock


def make_order(order_id: str, side: OrderSide, price: float, quantity: float, user: str):
    return Order(
        order_id=order_id,
        symbol="TEST",
        side=side,
        price=price,
        quantity=quantity,
        order_by=user,
    )


def test_unmatched_order_remains_in_order_book(engine):
    matching_engine, stock = engine
    buy = make_order("buy-1", OrderSide.BUY, 99, 3, "buyer")

    trades = asyncio.run(matching_engine.process_order(buy))

    assert trades == []
    assert stock.order_book.get_order("buy-1") is buy
    assert stock.order_book.peek_best_buy() is buy
    assert list(stock.trades) == []


def test_crossing_orders_fill_at_resting_ask_price(engine):
    matching_engine, stock = engine
    sell = make_order("sell-1", OrderSide.SELL, 95, 2, "seller")
    buy = make_order("buy-1", OrderSide.BUY, 100, 2, "buyer")

    assert asyncio.run(matching_engine.process_order(sell)) == []
    trades = asyncio.run(matching_engine.process_order(buy))

    assert len(trades) == 1
    trade = trades[0]
    assert (trade.symbol, trade.price, trade.quantity) == ("TEST", 95, 2)
    assert (trade.buy_order_id, trade.sell_order_id) == ("buy-1", "sell-1")
    assert (trade.buyer_user_id, trade.seller_user_id) == ("buyer", "seller")
    assert stock.order_book.get_order("buy-1") is None
    assert stock.order_book.get_order("sell-1") is None
    assert list(stock.trades) == [trade]


def test_partial_fill_leaves_unfilled_quantity_in_book(engine):
    matching_engine, stock = engine
    sell = make_order("sell-1", OrderSide.SELL, 95, 2, "seller")
    buy = make_order("buy-1", OrderSide.BUY, 100, 5, "buyer")
    asyncio.run(matching_engine.process_order(sell))

    trades = asyncio.run(matching_engine.process_order(buy))

    assert len(trades) == 1
    assert trades[0].quantity == 2
    assert stock.order_book.get_order("sell-1") is None
    assert stock.order_book.get_order("buy-1") is buy
    assert buy.quantity == 3
    assert stock.order_book.peek_best_buy() is buy


def test_order_matches_multiple_resting_price_levels(engine):
    matching_engine, stock = engine
    first_sell = make_order("sell-1", OrderSide.SELL, 95, 2, "seller-1")
    second_sell = make_order("sell-2", OrderSide.SELL, 98, 3, "seller-2")
    buy = make_order("buy-1", OrderSide.BUY, 100, 4, "buyer")
    asyncio.run(matching_engine.process_order(first_sell))
    asyncio.run(matching_engine.process_order(second_sell))

    trades = asyncio.run(matching_engine.process_order(buy))

    assert [(trade.price, trade.quantity) for trade in trades] == [(95, 2), (98, 2)]
    assert stock.order_book.get_order("sell-1") is None
    assert second_sell.quantity == 1
    assert stock.order_book.get_order("sell-2") is second_sell
    assert stock.order_book.get_order("buy-1") is None


def test_trade_updates_stock_price_vwap_and_current_candle(engine):
    matching_engine, stock = engine
    asyncio.run(
        matching_engine.process_order(
            make_order("sell-1", OrderSide.SELL, 95, 2, "seller")
        )
    )

    asyncio.run(
        matching_engine.process_order(
            make_order("buy-1", OrderSide.BUY, 100, 2, "buyer")
        )
    )

    assert stock.price == 95
    assert stock.vwap_price == 95
    assert stock.current_1m_open == 95
    assert stock.current_1m_high == 95
    assert stock.current_1m_low == 95
    assert stock.current_1m_volume == 2
    assert stock.current_1m_timestamp is not None
