from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import Mock

import pytest
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

from components.header import HeaderComponent
from pages.base_page import BasePage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.manager import PageManager
from pages.mobile_inventory_page import MobileInventoryPage
from stand.server import shop_server

pytestmark = pytest.mark.architecture


@pytest.fixture(autouse=True)
def clear_pages():
    yield
    PageManager.release()


def test_base_page_is_abstract():
    with pytest.raises(TypeError, match="is_page_loaded"):
        BasePage(object())


def test_manager_cache_and_release():
    driver = object()
    pm = PageManager.get_instance(driver)
    assert pm is PageManager.get_instance(driver)
    assert type(pm.get_inventory_page()) is InventoryPage
    for get_page in (
        pm.get_login_page,
        pm.get_inventory_page,
        pm.get_cart_page,
        pm.get_checkout_page,
    ):
        assert get_page() is get_page()
    with pytest.raises(RuntimeError):
        PageManager.get_instance(object())
    old = pm.get_inventory_page()
    PageManager.release()
    new = PageManager.get_instance(object(), mobile=True)
    assert new is not pm
    assert isinstance(new.get_inventory_page(), MobileInventoryPage)
    assert new.get_inventory_page() is not old


def test_thread_local_managers():
    barrier = Barrier(2, timeout=5)

    def worker(driver):
        try:
            manager = PageManager.get_instance(driver)
            barrier.wait()
            assert manager is PageManager.get_instance(driver)
            assert manager.get_login_page().driver is driver
            return manager
        finally:
            PageManager.release()

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = pool.map(worker, [object(), object()])
    assert first is not second


def test_lazy_element_search():
    context = Mock()
    login = PageManager.get_instance(context).get_login_page()
    field = login.username
    context.find_element.assert_not_called()
    context.find_element.side_effect = [Mock(text="one"), Mock(text="two")]
    assert field.text == "one"
    assert field.text == "two"
    assert context.find_element.call_count == 2


def test_missing_element_at_first_use():
    context = Mock()
    context.find_element.side_effect = NoSuchElementException()
    error = PageManager.get_instance(context).get_login_page().error
    context.find_element.assert_not_called()
    with pytest.raises(NoSuchElementException):
        error.is_displayed()


def test_proxy_after_reload(pm):
    with shop_server() as shop:
        page = pm.get_inventory_page().open(shop.url)
        proxy = page.header.logo
        element = page.wait_for_element_visible(proxy.locator)
        assert proxy.text == element.text == "Учебный магазин"
        page.open(shop.url)
        with pytest.raises(StaleElementReferenceException):
            _ = element.text
        assert proxy.text == "Учебный магазин"


def test_driver_only_constructors():
    driver = Mock()
    login = LoginPage(driver)
    inventory = InventoryPage(driver)
    header = HeaderComponent(driver)
    assert login.driver is inventory.header.driver is header.driver is driver
    assert login.manager is inventory.manager is header.manager
    driver.find_element.assert_not_called()


def test_timeout_changes_for_existing_pages():
    driver = object()
    manager = PageManager.get_instance(driver, timeout=8)
    inventory = manager.get_inventory_page()
    previous = inventory.wait
    assert PageManager.get_instance(driver, timeout=15) is manager
    assert manager.timeout == 15
    assert manager.get_inventory_page() is inventory
    assert inventory.wait is not previous
    assert inventory.header.wait is inventory.wait
    assert PageManager.get_instance(driver).timeout == 15
    with pytest.raises(ValueError):
        PageManager.get_instance(driver, timeout=0)
    assert manager.timeout == 15


def test_device_cannot_change_mid_session():
    driver = object()
    mobile = PageManager.get_instance(driver, mobile=True)
    assert PageManager.get_instance(driver) is mobile
    with pytest.raises(RuntimeError):
        PageManager.get_instance(driver, mobile=False)


def test_lazy_collection():
    driver = Mock()
    cards = PageManager.get_instance(driver).get_inventory_page().cards
    driver.find_elements.assert_not_called()
    driver.find_elements.side_effect = [["A"], ["B", "C"], ["C", "B"], ["D"], []]
    assert len(cards) == 1
    assert cards[1] == "C"
    assert cards[:2] == ["C", "B"]
    assert cards[-1] == "D"
    with pytest.raises(IndexError):
        _ = cards[0]


@pytest.mark.parametrize("raw", [True, False], ids=["WebElement", "ElementProxy"])
def test_input_and_click(pm, raw):
    page = pm.get_login_page()
    page.open(
        "data:text/html,<input id='user-name' value='old'>"
        "<button class='submit-button' onclick='this.textContent="
        'document.querySelector("input").value\'>OK</button>'
    )
    field, button = page.username, page.submit
    if raw:
        field = page.wait_for_element_visible(field.locator)
        button = page.wait_for_element_visible(button.locator)
    page.type_text(field, "Ilya")
    page.click_element(button)
    assert page.submit.text == "Ilya"
