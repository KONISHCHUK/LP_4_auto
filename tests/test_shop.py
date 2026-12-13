from decimal import Decimal

import pytest

from data.login_data import LOCKED_OUT_ERROR
from data.products import BACKPACK, FIRST_THREE, JACKET, LIGHT, PRODUCTS_COUNT

pytestmark = [pytest.mark.live, pytest.mark.regression]


@pytest.mark.smoke
def test_login(inventory, pm):
    assert inventory is pm.get_inventory_page()
    assert inventory.current_url().endswith("/inventory.html")
    assert inventory.get_page_title() == "Swag Labs"
    assert inventory.header.is_logo_displayed()


@pytest.mark.smoke
def test_collect_products_and_add_to_cart(inventory, pm):
    items = list(zip(inventory.names(), inventory.get_item_prices(), strict=True))
    assert len(items) == PRODUCTS_COUNT
    for name, price in items[:3]:
        print(f"{name}: ${price:.2f}")
    assert items[:3] == FIRST_THREE
    inventory.add_item_to_cart(BACKPACK)
    assert inventory.header.cart_count() == 1
    cart = inventory.header.go_to_cart()
    assert cart is pm.get_cart_page()
    assert cart.header.is_logo_displayed()
    assert cart.get_cart_item_names() == [BACKPACK]


def test_remove_from_catalog(inventory):
    inventory.add_to_cart(BACKPACK)
    assert inventory.header.cart_count() == 1
    inventory.remove_from_cart(BACKPACK)
    assert inventory.header.cart_count() == 0
    assert inventory.get_cart_items() == []


def test_remove_by_name_in_cart(inventory, capture):
    inventory.add_to_cart(BACKPACK)
    inventory.add_to_cart(LIGHT)
    cart = inventory.header.go_to_cart()
    assert cart.get_cart_item_names() == [BACKPACK, LIGHT]
    cart.remove_item(BACKPACK)
    assert cart.get_cart_item_names() == [LIGHT]
    assert cart.header.cart_count() == 1
    capture("only_light")
    cart.remove_item(LIGHT)
    assert cart.get_cart_item_names() == []
    assert cart.header.cart_count() == 0


def test_sort_by_price_high_to_low(inventory):
    original = inventory.get_item_prices()
    inventory.sort_by_price_high_to_low()
    prices = inventory.get_item_prices()
    assert len(prices) == PRODUCTS_COUNT
    assert prices == sorted(original, reverse=True)
    assert prices[0] == max(original) == Decimal("49.99")
    assert inventory.get_first_item_name() == JACKET


def test_filter_by_name_z_to_a(inventory):
    names = inventory.names()
    inventory.sort_by("za")
    assert len(names) == PRODUCTS_COUNT
    assert inventory.names() == sorted(names, reverse=True)


def test_checkout(inventory, pm, capture):
    inventory.add_to_cart(BACKPACK)
    checkout = inventory.header.go_to_cart().proceed_to_checkout()
    assert checkout is pm.get_checkout_page()
    assert checkout.header.is_logo_displayed()
    checkout.fill_checkout_info("Ilya", "Konishchuk", "101000")
    subtotal, tax, total = checkout.amounts()
    assert subtotal == Decimal("29.99")
    assert tax == Decimal("2.40")
    assert total == subtotal + tax == Decimal("32.39")
    capture("order_summary")
    checkout.submit_order()
    assert checkout.get_order_confirmation_message() == "Thank you for your order!"
    assert checkout.header.cart_count() == 0


def test_logout(inventory, login, settings):
    assert inventory.header.logout() is login
    assert login.is_page_loaded()
    assert login.current_url() == settings.base_url


def test_locked_after_logout(inventory, settings, capture):
    page = inventory.header.logout()
    result = page.login("locked_out_user", settings.password)
    assert result is page
    assert page.is_error_displayed()
    assert page.get_error_message() == LOCKED_OUT_ERROR
    assert capture("locked_user_error").stat().st_size > 0


def test_hover_and_context_click(inventory):
    assert inventory.hover_first_image()
    assert inventory.context_click_first_button() == "Add to cart"
    assert inventory.header.cart_count() == 0


def test_social_link_opens_in_new_tab(inventory):
    url = inventory.current_url()
    assert inventory.footer.visit_social_link() in {"x.com", "twitter.com"}
    assert inventory.current_url() == url
    assert inventory.is_page_loaded()


def test_cart_keeps_order_and_catalog_state(inventory, driver):
    inventory.add_to_cart(LIGHT)
    inventory.add_to_cart(BACKPACK)
    inventory.sort_by_price_high_to_low()
    expected_order = inventory.names()
    assert expected_order.index(BACKPACK) < expected_order.index(LIGHT)
    driver.set_window_size(1100, 630)
    driver.execute_script("window.scrollTo(0, 200)")
    scroll = driver.execute_script("return window.scrollY")
    assert scroll > 0
    original = driver.current_window_handle
    tabs = driver.window_handles

    assert inventory.sort_order() == "hilo"
    items = inventory.get_cart_items()
    assert items == [LIGHT, BACKPACK]
    assert driver.current_window_handle == original
    assert driver.window_handles == tabs
    assert inventory.names() == expected_order
    assert inventory.sort_order() == "hilo"
    restored = driver.execute_script("return window.scrollY")
    assert restored == scroll
    print(f"Корзина: {items}")
    print(f"Сортировка: {inventory.sort_order()}, прокрутка: {scroll} -> {restored} px")
