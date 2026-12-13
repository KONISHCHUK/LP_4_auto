from components.footer import FooterComponent
from components.header import HeaderComponent
from pages.base_page import BasePage


class ShopPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)
        self.header = HeaderComponent(driver)
        self.footer = FooterComponent(driver)
