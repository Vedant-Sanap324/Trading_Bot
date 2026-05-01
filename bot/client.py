"""Binance Futures Testnet client wrapper using direct REST calls."""

import time
import hashlib
import hmac
from urllib.parse import urlencode
from typing import Optional, Dict, Any

import requests

from .logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error."""
    pass


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _get(self, endpoint: str, params: Optional[Dict] = None, signed: bool = False) -> Any:
        url = BASE_URL + endpoint
        params = params or {}
        if signed:
            params = self._sign(params)
        logger.debug(f"GET {url} | params={params}")
        try:
            resp = self.session.get(url, params=params, timeout=10)
            return self._handle_response(resp)
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error on GET {endpoint}: {e}")
            raise BinanceClientError(f"Network error: {e}")

    def _post(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        url = BASE_URL + endpoint
        params = params or {}
        params = self._sign(params)
        logger.debug(f"POST {url} | params={params}")
        try:
            resp = self.session.post(url, data=params, timeout=10)
            return self._handle_response(resp)
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error on POST {endpoint}: {e}")
            raise BinanceClientError(f"Network error: {e}")

    def _handle_response(self, resp: requests.Response) -> Any:
        logger.debug(f"Response [{resp.status_code}]: {resp.text[:500]}")
        try:
            data = resp.json()
        except Exception:
            raise BinanceClientError(f"Non-JSON response: {resp.text}")

        if resp.status_code != 200:
            code = data.get("code", resp.status_code)
            msg = data.get("msg", resp.text)
            logger.error(f"API error {code}: {msg}")
            raise BinanceClientError(f"API error {code}: {msg}")

        return data

    def get_account(self) -> Dict:
        """Fetch account information."""
        return self._get("/fapi/v2/account", signed=True)

    def place_order(self, **kwargs) -> Dict:
        """Place a futures order. kwargs are passed directly to the API."""
        return self._post("/fapi/v1/order", params=kwargs)

    def get_order(self, symbol: str, order_id: int) -> Dict:
        """Fetch a specific order by ID."""
        return self._get("/fapi/v1/order", params={"symbol": symbol, "orderId": order_id}, signed=True)

    def ping(self) -> bool:
        """Test connectivity to Binance testnet."""
        try:
            self._get("/fapi/v1/ping")
            return True
        except BinanceClientError:
            return False
