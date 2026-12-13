from selenium.webdriver.common.by import By

from components.product import ProductCard, named_card
from pages.factory import FindAll, FindBy
from pages.shop_page import ShopPage


class CartPage(ShopPage):
    container = FindBy(By.CSS_SELECTOR, '[data-test="cart-list"]')
    rows = FindAll(By.CLASS_NAME, "cart_item")
    checkout = FindBy(By.ID, "checkout")
    back = FindBy(By.ID, "continue-shopping")

    def is_page_loaded(self):
        return self.visible(self.container)

    def get_cart_item_names(self):
        self.wait_loaded()
        return [ProductCard(row).name.text for row in self.rows]

    def remove_item(self, item_name):
        card = named_card(self.rows, item_name)
        self.click_element(card.button)
        self.wait.until(lambda _: item_name not in self.get_cart_item_names())

    def proceed_to_checkout(self):
        self.click_element(self.checkout)
        return self.manager.get_checkout_page().wait_loaded()

    def continue_shopping(self):
        self.click_element(self.back)
        return self.manager.get_inventory_page().wait_loaded()
