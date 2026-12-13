from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.by import By

from pages.factory import FindAll
from pages.inventory_page import InventoryPage


class MobileInventoryPage(InventoryPage):
    cards = FindAll(By.CSS_SELECTOR, '[data-test="inventory-list"] [data-test="inventory-item"]')

    def _press_button(self, card):
        button = card.button.resolve()
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", card.root)
        actions = ActionBuilder(self.driver, mouse=PointerInput("touch", "finger"))
        actions.pointer_action.move_to(button)
        actions.pointer_action.pointer_down()
        actions.pointer_action.pointer_up()
        actions.perform()

    def layout(self):
        return self.driver.execute_script("""
            return {width: innerWidth, height: innerHeight,
                    content: document.documentElement.scrollWidth,
                    scale: devicePixelRatio, touch: navigator.maxTouchPoints};
        """)
