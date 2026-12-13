from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select

from components.product import ProductCard, named_card
from pages.factory import FindAll, FindBy
from pages.shop_page import ShopPage
from services.product import IProductService


class InventoryPage(ShopPage, IProductService):
    cards = FindAll(By.CLASS_NAME, "inventory_item")
    sorting = FindBy(By.CSS_SELECTOR, '[data-test="product-sort-container"]')

    def is_page_loaded(self):
        return self.visible(self.cards)

    def products(self):
        return [ProductCard(root) for root in self.cards]

    def names(self):
        return [item.name.text for item in self.products()]

    def get_first_item_name(self):
        return ProductCard(self.cards[0]).name.text

    def get_item_prices(self):
        return [item.amount() for item in self.products()]

    def get_product_price(self, product_name):
        return named_card(self.cards, product_name).amount()

    def image_sources(self):
        return [item.image.get_attribute("src") for item in self.products()]

    def sort_order(self):
        return self.sorting.get_attribute("value")

    def sort_by(self, value):
        dropdown = self.wait_for_element_visible(self.sorting.locator)
        Select(dropdown).select_by_value(value)
        self.wait.until(lambda _: self.sort_order() == value)

    def sort_by_price_high_to_low(self):
        self.sort_by("hilo")

    def _press_button(self, card):
        self.click_element(card.button)

    def _change_item(self, name, required_action):
        card = named_card(self.cards, name)
        if card.button.text != required_action:
            raise ValueError(f"{name}: действие «{required_action}» недоступно")
        self._press_button(card)
        self.wait.until(lambda _: named_card(self.cards, name).button.text != required_action)

    def add_item_to_cart(self, item_name):
        self._change_item(item_name, "Add to cart")

    def add_to_cart(self, product_name):
        self.add_item_to_cart(product_name)

    def remove_from_cart(self, name):
        self._change_item(name, "Remove")

    def get_cart_items(self):
        catalog_url = self.current_url()
        with self.temporary_tab():
            self.open(catalog_url)
            return self.header.go_to_cart().get_cart_item_names()

    def hover_first_image(self):
        first = self.products()[0]
        image = first.image.resolve()
        ActionChains(self.driver).move_to_element(image).perform()
        return self.driver.execute_script("return arguments[0].matches(':hover')", image)

    def context_click_first_button(self):
        card = self.products()[0]
        ActionChains(self.driver).context_click(card.button.resolve()).perform()
        return card.button.text
