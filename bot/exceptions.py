class BinanceBotError(Exception):
    """Base exception for the Binance bot."""
    pass

class BinanceAPIError(BinanceBotError):
    """Exception raised for errors returned directly by the Binance API."""
    def __init__(self, response, status_code, message):
        self.response = response
        self.status_code = status_code
        self.message = message
        super().__init__(f"API Error [{status_code}]: {message}")

class OrderValidationError(BinanceBotError):
    """Exception raised when an order's arguments are invalid before sending."""
    pass
