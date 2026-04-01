from typing import Dict, Any, Optional
from .client import BinanceFuturesClient
from .exceptions import OrderValidationError
from .logger import log

def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,         # "BUY" or "SELL"
    order_type: str,   # "MARKET", "LIMIT", "STOP_MARKET"
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
) -> Dict[str, Any]:
    """
    Validates input and places an order on Binance Futures Testnet.
    """
    symbol = symbol.upper()
    side = side.upper()
    order_type = order_type.upper()

    # Basic validations
    if quantity <= 0:
        raise OrderValidationError("Quantity must be greater than 0.")
    if side not in ["BUY", "SELL"]:
        raise OrderValidationError(f"Invalid side '{side}'. Must be BUY or SELL.")
    if order_type not in ["MARKET", "LIMIT", "STOP_MARKET", "STOP"]:
        raise OrderValidationError(f"Invalid order type '{order_type}'. Supported: MARKET, LIMIT, STOP_MARKET, STOP.")

    # Contextual validation for specific order types
    extra_params = {}

    if order_type == "LIMIT":
        if price is None or price <= 0:
            raise OrderValidationError("A valid 'price' is strictly required for LIMIT orders.")
        extra_params["price"] = price
        extra_params["timeInForce"] = "GTC" # Good Till Cancel

    elif order_type == "STOP_MARKET":
        if stop_price is None or stop_price <= 0:
             raise OrderValidationError("A valid 'stop_price' is strictly required for STOP_MARKET orders.")
        extra_params["stopPrice"] = stop_price

    elif order_type == "STOP":
        if stop_price is None or stop_price <= 0:
            raise OrderValidationError("A valid 'stop_price' is required for STOP orders.")
        if price is None or price <= 0:
            raise OrderValidationError("A valid 'price' is required for STOP (Stop-Limit) orders.")
        extra_params["stopPrice"] = stop_price
        extra_params["price"] = price
        extra_params["timeInForce"] = "GTC"
        
    log.info(f"Order input validated: {order_type} {side} {quantity} {symbol}")

    try:
        response = client.new_order(
            symbol=symbol,
            side=side,
            type=order_type,
            quantity=quantity,
            **extra_params
        )
        log.info(f"Order placed successfully. OrderID: {response.get('orderId')}")
        return response
    except Exception as e:
        log.error(f"Failed to place order: {str(e)}")
        raise
