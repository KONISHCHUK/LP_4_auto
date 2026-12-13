import pytest

from data.products import JACKET
from pages.mobile_inventory_page import MobileInventoryPage


@pytest.mark.live
@pytest.mark.mobile
@pytest.mark.regression
def test_mobile_catalog_and_cart(inventory, capture):
    assert isinstance(inventory, MobileInventoryPage)
    layout = inventory.layout()
    print(layout)
    assert (layout["width"], layout["height"], layout["scale"]) == (390, 844, 3)
    assert layout["touch"] > 0
    assert layout["content"] <= layout["width"]
    inventory.add_item_to_cart(JACKET)
    assert inventory.header.cart_count() == 1
    capture("mobile_catalog")
    cart = inventory.header.go_to_cart()
    assert cart.get_cart_item_names() == [JACKET]
    capture("mobile_cart")
