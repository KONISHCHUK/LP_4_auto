from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import UIActions
from pages.factory import FindBy


class FooterComponent(UIActions):
    social = FindBy(By.CSS_SELECTOR, '[data-test="social-x"]')

    def visit_social_link(self):
        driver = self.driver
        original = driver.current_window_handle
        before = set(driver.window_handles)
        self.click_element(self.social)
        self.wait.until(EC.new_window_is_opened(before))
        tab = (set(driver.window_handles) - before).pop()
        try:
            driver.switch_to.window(tab)
            return self.wait.until(lambda d: urlparse(d.current_url).hostname)
        finally:
            if tab in driver.window_handles:
                driver.close()
            driver.switch_to.window(original)
