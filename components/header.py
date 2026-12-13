from selenium.webdriver.common.by import By

from pages.base_page import UIActions
from pages.factory import FindAll, FindBy


class HeaderComponent(UIActions):
    logo = FindBy(By.CLASS_NAME, "app_logo")
    cart = FindBy(By.CSS_SELECTOR, '[data-test="shopping-cart-link"]')
    badges = FindAll(By.CSS_SELECTOR, '[data-test="shopping-cart-badge"]')
    menu = FindBy(By.ID, "react-burger-menu-btn")
    sign_out = FindBy(By.ID, "logout_sidebar_link")

    def go_to_cart(self):
        self.click_element(self.cart)
        return self.manager.get_cart_page().wait_loaded()

    def is_logo_displayed(self):
        return self.visible(self.logo)

    def cart_count(self):
        return next((int(b.text) for b in self.badges), 0)

    def open_menu(self):
        self.click_element(self.menu)
        self.wait_for_element_visible(self.sign_out.locator)

    def logout(self):
        self.open_menu()
        self.click_element(self.sign_out)
        return self.manager.get_login_page().wait_loaded()
