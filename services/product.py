from abc import ABC, abstractmethod
from decimal import Decimal


class IProductService(ABC):
    @abstractmethod
    def add_to_cart(self, product_name: str) -> None: ...

    @abstractmethod
    def get_cart_items(self) -> list[str]: ...

    @abstractmethod
    def get_product_price(self, product_name: str) -> Decimal: ...
