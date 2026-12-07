from datetime import datetime, timedelta

from order_book.order_book import Order, OrderBook, OrderSide


def make_order(
    order_id: str,
    side: OrderSide,
    price: float,
    *,
    quantity: float = 1,
    timestamp: datetime | None = None,
    expires_at: datetime | None = None,
) -> Order:
    now = datetime.now()
    return Order(
        order_id=order_id,
        symbol="TEST",
        side=side,
        price=price,
        quantity=quantity,
        order_by="user-1",
        timestamp=timestamp or now,
        expires_at=expires_at or now + timedelta(hours=1),
    )


def test_empty_book_has_no_best_orders_and_cannot_match():
    book = OrderBook()

    assert book.peek_best_buy() is None
    assert book.peek_best_sell() is None
    assert not book.can_match()


def test_best_orders_follow_price_then_time_priority():
    book = OrderBook()
    earlier = datetime(2025, 1, 1, 12, 0)
    later = earlier + timedelta(seconds=1)
    buy_best = make_order("buy-best", OrderSide.BUY, 101, timestamp=later)
    sell_best = make_order("sell-best", OrderSide.SELL, 99, timestamp=later)

    book.add_buy_order(make_order("buy-low", OrderSide.BUY, 100, timestamp=earlier))
    book.add_buy_order(make_order("buy-later", OrderSide.BUY, 101, timestamp=later))
    book.add_buy_order(buy_best)
    book.add_sell_order(make_order("sell-high", OrderSide.SELL, 100, timestamp=earlier))
    book.add_sell_order(make_order("sell-later", OrderSide.SELL, 99, timestamp=later))
    book.add_sell_order(sell_best)

    assert book.peek_best_buy() is buy_best
    assert book.peek_best_sell() is sell_best


def test_can_match_when_best_bid_crosses_best_ask():
    book = OrderBook()
    book.add_buy_order(make_order("buy", OrderSide.BUY, 100))
    book.add_sell_order(make_order("sell", OrderSide.SELL, 100))

    assert book.can_match()


def test_cannot_match_when_best_bid_is_below_best_ask():
    book = OrderBook()
    book.add_buy_order(make_order("buy", OrderSide.BUY, 99))
    book.add_sell_order(make_order("sell", OrderSide.SELL, 100))

    assert not book.can_match()


def test_remove_order_updates_book_and_lookup():
    book = OrderBook()
    order = make_order("buy", OrderSide.BUY, 100)
    book.add_buy_order(order)

    book.remove_order(order.order_id)
    book.remove_order("missing")

    assert book.get_order(order.order_id) is None
    assert book.peek_best_buy() is None


def test_bid_and_ask_snapshots_are_sorted_and_respect_limit():
    book = OrderBook()
    book.add_buy_order(make_order("buy-low", OrderSide.BUY, 98, quantity=2))
    book.add_buy_order(make_order("buy-high", OrderSide.BUY, 101, quantity=3))
    book.add_buy_order(make_order("buy-mid", OrderSide.BUY, 100, quantity=4))
    book.add_sell_order(make_order("sell-high", OrderSide.SELL, 103, quantity=5))
    book.add_sell_order(make_order("sell-low", OrderSide.SELL, 99, quantity=6))
    book.add_sell_order(make_order("sell-mid", OrderSide.SELL, 101, quantity=7))

    assert book.get_bids(limit=2) == [
        {"price": 101, "quantity": 3},
        {"price": 100, "quantity": 4},
    ]
    assert book.get_asks(limit=2) == [
        {"price": 99, "quantity": 6},
        {"price": 101, "quantity": 7},
    ]


def test_expired_orders_are_reported_without_removing_them():
    book = OrderBook()
    expired = make_order(
        "expired",
        OrderSide.SELL,
        100,
        expires_at=datetime.now() - timedelta(seconds=1),
    )
    active = make_order("active", OrderSide.SELL, 101)
    book.add_sell_order(expired)
    book.add_sell_order(active)

    assert book.get_expired_orders() == [expired]
    assert book.get_order("expired") is expired
