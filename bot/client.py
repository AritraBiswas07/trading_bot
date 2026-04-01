import hmac
import hashlib
import time
import requests
from urllib.parse import urlencode
from typing import Optional, Dict, Any

from .logger import log
from .exceptions import BinanceAPIError

class BinanceFuturesClient:
    """
    A lightweight client for the Binance Futures REST API (USDT-M Testnet).
    Handles base configurations, HMAC SHA256 signatures, and requests.
    """
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        log.info("Initialized BinanceFuturesClient (Testnet URL).")

    def _generate_signature(self, query_string: str) -> str:
        """Generates the required HMAC SHA256 signature."""
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _dispatch_request(self, method: str, endpoint: str, signed: bool = False, **kwargs) -> Dict[str, Any]:
        """
        Sends an HTTP request to the Binance API.
        Automatically appends timestamp and signature if required.
        """
        url = f"{self.BASE_URL}{endpoint}"
        params = kwargs.get("params", {})
        data = kwargs.get("data", {})

        if signed:
            # We always add a server timestamp for signed requests
            timestamp = int(time.time() * 1000)
            
            # According to Binance docs, parameters must be in a query string 
            # for the signature, even for POST. Often POST data is also signed.
            # We merge params and data into data_or_params based on method.
            payload = params if method == "GET" else data
            payload['timestamp'] = timestamp
            
            # Drop purely None values for clean URL encoding
            clean_payload = {k: v for k, v in payload.items() if v is not None}
            
            query_string = urlencode(clean_payload, doseq=True)
            signature = self._generate_signature(query_string)
            clean_payload['signature'] = signature

            if method == "GET":
                kwargs["params"] = clean_payload
            else:
                kwargs["data"] = clean_payload

        log.debug(f"Sending {method} req to {endpoint} params: {kwargs.get('params')} data: {kwargs.get('data')}")

        try:
            response = self.session.request(method, url, **kwargs)
        except requests.exceptions.RequestException as e:
            log.error(f"Network error during {method} {endpoint}: {str(e)}")
            raise

        log.debug(f"Response ({response.status_code}): {response.text}")

        # Parse JSON and handle custom Binance errors
        try:
            response_json = response.json()
        except ValueError:
            log.error(f"Failed to parse JSON response. Extracted text: {response.text}")
            raise BinanceAPIError(response.text, response.status_code, "Invalid JSON from server.")

        if response.status_code not in range(200, 300):
            # Known Binance Error format uses 'code' and 'msg'
            error_msg = response_json.get("msg", "Unknown API error")
            log.error(f"Binance API returned error {response.status_code}: {error_msg}")
            raise BinanceAPIError(response_json, response.status_code, error_msg)

        return response_json

    def ping(self) -> Dict[str, Any]:
        """Test connectivity to the Rest API. Returns {} if successful."""
        return self._dispatch_request("GET", "/fapi/v1/ping", signed=False)

    def get_server_time(self) -> Dict[str, Any]:
        """Test connectivity to the Rest API and get the current server time."""
        return self._dispatch_request("GET", "/fapi/v1/time", signed=False)

    def new_order(self, symbol: str, side: str, type: str, quantity: float, **kwargs) -> Dict[str, Any]:
        """
        Send in a new order.
        All required fields (symbol, side, type, quantity) + optional payload.
        """
        data = {
            "symbol": symbol,
            "side": side,
            "type": type,
            "quantity": quantity
        }
        data.update(kwargs)
        
        log.info(f"Placing new {side} {type} order for {quantity} {symbol}.")
        
        return self._dispatch_request("POST", "/fapi/v1/order", signed=True, data=data)
