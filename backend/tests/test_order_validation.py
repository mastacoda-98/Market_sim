import pytest
from pydantic import ValidationError

from order_book.order_book import OrderSide
from pydantic_schemas.orders import OrderRequest


def test_valid_order_request_is_parsed():
    request = OrderRequest(
        symbol="TECHNO",
        side="BUY",
        price=50.25,
        quantity=3,
    )

    assert request.symbol == "TECHNO"
    assert request.side is OrderSide.BUY
    assert request.price == 50.25
    assert request.quantity == 3


def test_sell_side_is_parsed_to_order_side_enum():
    request = OrderRequest(
        symbol="BITM",
        side="SELL",
        price=2000,
        quantity=1,
    )

    assert request.side is OrderSide.SELL


@pytest.mark.parametrize(
    "payload",
    [
        {"symbol": "TECHNO", "side": "HOLD", "price": 50, "quantity": 1},
        {"symbol": "TECHNO", "side": "BUY", "price": 50},
        {"symbol": "TECHNO", "price": 50, "quantity": 1},
    ],
)
def test_invalid_enum_or_missing_order_fields_are_rejected(payload):
    with pytest.raises(ValidationError):
        OrderRequest.model_validate(payload)


def test_numeric_order_values_are_serialized_as_numbers():
    request = OrderRequest(
        symbol="TECHNO",
        side=OrderSide.BUY,
        price="50.25",
        quantity="2",
    )

    assert isinstance(request.price, float)
    assert isinstance(request.quantity, float)
    assert request.model_dump() == {
        "symbol": "TECHNO",
        "side": OrderSide.BUY,
        "price": 50.25,
        "quantity": 2.0,
    }
