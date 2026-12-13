from abc import ABC, abstractmethod
from contextlib import contextmanager

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC

from pages.factory import ElementProxy, PageFactory


class UIActions:
    """Действия, доступные и странице, и её компонентам."""

    def __init__(self, driver):
        from pages.manager import PageManager

        self.driver = driver
        self.manager = PageManager.get_instance(driver)
        PageFactory.init_elements(driver, self)

    @property
    def wait(self):
        return self.manager.wait

    def _ready(self, element: WebElement | ElementProxy) -> WebElement:
        def interactable(_):
            node = element.resolve() if isinstance(element, ElementProxy) else element
            return node if node.is_displayed() and node.is_enabled() else False

        return self.wait.until(interactable)

    def click_element(self, element: WebElement | ElementProxy):
        self._ready(element).click()

    def type_text(self, element: WebElement | ElementProxy, text: str):
        field = self._ready(element)
        field.clear()
        field.send_keys(text)

    def wait_for_element_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def visible(self, element):
        try:
            self.wait_for_element_visible(element.locator)
            return True
        except TimeoutException:
            return False


class BasePage(UIActions, ABC):
    def get_page_title(self):
        return self.driver.title

    @abstractmethod
    def is_page_loaded(self) -> bool:
        """Дождаться характерного элемента текущей страницы."""

    def wait_loaded(self):
        if not self.is_page_loaded():
            raise TimeoutException(f"{type(self).__name__}: {self.driver.current_url}")
        return self

    def open(self, url):
        self.driver.get(url)
        return self.wait_loaded()

    def current_url(self):
        return self.driver.current_url

    @contextmanager
    def temporary_tab(self):
        original = self.driver.current_window_handle
        self.driver.switch_to.new_window("tab")
        temporary = self.driver.current_window_handle
        try:
            yield
        finally:
            try:
                if temporary in self.driver.window_handles:
                    self.driver.switch_to.window(temporary)
                    self.driver.close()
            finally:
                self.driver.switch_to.window(original)
