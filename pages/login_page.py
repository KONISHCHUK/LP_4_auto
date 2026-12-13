from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.factory import FindBy


class LoginPage(BasePage):
    username = FindBy(By.ID, "user-name")
    password = FindBy(By.NAME, "password")
    submit = FindBy(By.CSS_SELECTOR, ".submit-button")
    error = FindBy(By.CSS_SELECTOR, '[data-test="error"]')

    def is_page_loaded(self):
        return self.visible(self.username)

    def login(self, username, password):
        self.type_text(self.username, username)
        self.type_text(self.password, password)
        self.click_element(self.submit)
        inventory = self.manager.get_inventory_page()
        self.wait.until(
            EC.any_of(
                EC.visibility_of_element_located(self.error.locator),
                EC.visibility_of_element_located(inventory.cards.locator),
            )
        )
        return self if self.is_error_displayed() else inventory.wait_loaded()

    def is_error_displayed(self):
        try:
            return self.error.is_displayed()
        except NoSuchElementException:
            return False

    def get_error_message(self):
        return self.wait_for_element_visible(self.error.locator).text
