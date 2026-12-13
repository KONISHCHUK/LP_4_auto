from decimal import Decimal

from selenium.webdriver.common.by import By

from pages.factory import FindBy
from pages.shop_page import ShopPage


class CheckoutPage(ShopPage):
    first_name = FindBy(By.ID, "first-name")
    last_name = FindBy(By.ID, "last-name")
    postal_code = FindBy(By.ID, "postal-code")
    next_step = FindBy(By.ID, "continue")
    subtotal = FindBy(By.CLASS_NAME, "summary_subtotal_label")
    tax = FindBy(By.CLASS_NAME, "summary_tax_label")
    total = FindBy(By.CLASS_NAME, "summary_total_label")
    finish = FindBy(By.ID, "finish")
    confirmation = FindBy(By.CLASS_NAME, "complete-header")

    def is_page_loaded(self):
        return self.visible(self.first_name)

    def fill_checkout_info(self, first_name, last_name, zip_code):
        self.type_text(self.first_name, first_name)
        self.type_text(self.last_name, last_name)
        self.type_text(self.postal_code, zip_code)
        self.click_element(self.next_step)
        self.wait_for_element_visible(self.total.locator)

    def amounts(self):
        return tuple(
            Decimal(field.text.split("$")[-1]) for field in (self.subtotal, self.tax, self.total)
        )

    def submit_order(self):
        self.click_element(self.finish)

    def get_order_confirmation_message(self):
        return self.wait_for_element_visible(self.confirmation.locator).text
