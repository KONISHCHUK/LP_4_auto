from decimal import Decimal

from selenium.webdriver.common.by import By

from pages.factory import FindBy, PageFactory


class ProductCard:
    name = FindBy(By.CSS_SELECTOR, '[data-test="inventory-item-name"]')
    price = FindBy(By.CSS_SELECTOR, '[data-test="inventory-item-price"]')
    image = FindBy(By.CSS_SELECTOR, "img.inventory_item_img")
    button = FindBy(By.TAG_NAME, "button")

    def __init__(self, root):
        self.root = root
        PageFactory.init_elements(root, self)

    def amount(self):
        return Decimal(self.price.text.removeprefix("$"))


def named_card(roots, name):
    for root in roots:
        card = ProductCard(root)
        if card.name.text == name:
            return card
    raise LookupError(f"Товар не найден: {name}")
