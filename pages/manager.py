from threading import local

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.mobile_inventory_page import MobileInventoryPage


class PageManager:
    """Один менеджер на поток до окончания теста."""

    _state = local()

    def __new__(cls, driver, timeout=None, mobile=None):
        current = getattr(cls._state, "instance", None)
        if current is not None:
            if current.driver is not driver or (mobile is not None and mobile != current.mobile):
                raise RuntimeError("Сначала освободите текущий PageManager")
            if timeout is not None and timeout != current.timeout:
                current.set_timeout(timeout)
            return current

        manager_type = MobilePageManager if mobile else cls
        obj = super().__new__(manager_type)
        obj.driver = driver
        obj.mobile = isinstance(obj, MobilePageManager)
        obj._pages = {}
        obj.set_timeout(8 if timeout is None else timeout)
        cls._state.instance = obj
        return obj

    def set_timeout(self, seconds):
        if seconds <= 0:
            raise ValueError("Тайм-аут должен быть положительным")
        self.timeout = seconds
        self.wait = WebDriverWait(
            self.driver,
            seconds,
            poll_frequency=0.15,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    @classmethod
    def get_instance(cls, driver, timeout=None, mobile=None):
        return cls(driver, timeout, mobile)

    @classmethod
    def release(cls):
        if hasattr(cls._state, "instance"):
            cls._state.instance._pages.clear()
            del cls._state.instance

    def _get(self, page_class):
        if page_class not in self._pages:
            self._pages[page_class] = page_class(self.driver)
        return self._pages[page_class]

    def get_login_page(self):
        return self._get(LoginPage)

    def get_inventory_page(self):
        return self._get(InventoryPage)

    def get_cart_page(self):
        return self._get(CartPage)

    def get_checkout_page(self):
        return self._get(CheckoutPage)


class MobilePageManager(PageManager):
    def get_inventory_page(self):
        return self._get(MobileInventoryPage)
