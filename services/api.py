from decimal import Decimal
from urllib.parse import quote

import requests
import simplejson

from services.product import IProductService


class ProductAPIService(IProductService):
    def __init__(self, base_url):
        self.url = base_url.rstrip("/") + "/api"

    def _request(self, method, path, **kwargs):
        response = requests.request(method, self.url + path, timeout=5, **kwargs)
        response.raise_for_status()
        return simplejson.loads(response.content, use_decimal=True)

    def add_to_cart(self, product_name: str) -> None:
        self._request("POST", "/cart", json={"name": product_name})

    def get_cart_items(self) -> list[str]:
        return self._request("GET", "/cart")["items"]

    def get_product_price(self, product_name: str) -> Decimal:
        name = quote(product_name, safe="")
        return self._request("GET", f"/products/{name}")["price"]
