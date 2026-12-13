from decimal import Decimal

import allure
import pytest
import requests

from data.products import BACKPACK, LIGHT
from services.api import ProductAPIService
from services.product import IProductService
from stand.price_override import catalog_price
from stand.server import shop_server

pytestmark = [pytest.mark.api, pytest.mark.regression]


@pytest.fixture
def shop(request, settings):
    with shop_server() as server:
        yield server
    log = "\n".join(server.history) + "\n"
    path = settings.screenshots_dir.parent / (request.node.name + ".log")
    path.write_text(log, encoding="utf-8")
    allure.attach(log, name="HTTP", attachment_type=allure.attachment_type.TEXT)


@pytest.fixture
def api(shop) -> IProductService:
    return ProductAPIService(shop.url)


@pytest.fixture
def ui(pm, shop) -> IProductService:
    return pm.get_inventory_page().open(shop.url)


def test_add_via_ui_read_both(ui: IProductService, api: IProductService, capture):
    price = api.get_product_price(BACKPACK)
    assert price == Decimal("29.99")
    assert ui.get_product_price(BACKPACK) == price
    assert api.get_cart_items() == ui.get_cart_items() == []
    ui.add_to_cart(BACKPACK)
    assert api.get_cart_items() == [BACKPACK]
    assert ui.get_cart_items() == [BACKPACK]
    capture("shared_cart")


def test_add_via_api_read_both(ui: IProductService, api: IProductService):
    assert api.get_cart_items() == []
    api.add_to_cart(LIGHT)
    assert ui.get_cart_items() == api.get_cart_items() == [LIGHT]
    ui.add_to_cart(BACKPACK)
    assert api.get_cart_items() == ui.get_cart_items() == [LIGHT, BACKPACK]


@pytest.mark.parametrize(
    "bad_name, status", [("Unknown product", 404), (BACKPACK, 409)], ids=["unknown", "duplicate"]
)
def test_rejected_add_preserves_cart(api, bad_name, status):
    api.add_to_cart(BACKPACK)
    with pytest.raises(requests.HTTPError) as error:
        api.add_to_cart(bad_name)
    assert error.value.response.status_code == status
    assert api.get_cart_items() == [BACKPACK]


def test_invalid_body(shop, api):
    response = requests.post(shop.url + "api/cart", json={}, timeout=5)
    assert response.status_code == 400
    assert api.get_cart_items() == []


def test_fake_price_via_devtools(driver, pm, shop, api, capture):
    with catalog_price(driver, shop.url, BACKPACK, Decimal("1.99")):
        page = pm.get_inventory_page().open(shop.url)
        assert page.get_product_price(BACKPACK) == Decimal("1.99")
        capture("fake_price")
    assert api.get_product_price(BACKPACK) == Decimal("29.99")
    assert page.open(shop.url).get_product_price(BACKPACK) == Decimal("29.99")


def test_cart_read_failure_restores_tab(ui, pm, driver, monkeypatch):
    def unavailable():
        raise RuntimeError("Не удалось прочитать список товаров")

    original = driver.current_window_handle
    tabs = driver.window_handles
    monkeypatch.setattr(pm.get_cart_page(), "get_cart_item_names", unavailable)
    with pytest.raises(RuntimeError, match="список товаров"):
        ui.get_cart_items()
    assert driver.current_window_handle == original
    assert driver.window_handles == tabs
    assert pm.get_inventory_page().is_page_loaded()
