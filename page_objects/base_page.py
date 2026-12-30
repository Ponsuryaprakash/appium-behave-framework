from typing import TYPE_CHECKING

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils.logger import get_logger
from appium.webdriver.webdriver import WebDriver

if TYPE_CHECKING:
    from features.custom_context import CustomContext


class BasePage:
    def __init__(self, driver: WebDriver, context: "CustomContext", timeout: int = 15):
        self.driver = driver
        self.context = context
        self.wait = WebDriverWait(driver, timeout)
        self.platform = driver.capabilities.get("platformName", "").lower()
        self.logger = get_logger(self.__class__.__name__)


    def _log_info(self, message: str):
        self.logger.info(message)
        self.context.report.record_event(message)


    def _log_error(self, message: str):
        self.logger.error(message)
        self.context.report.record_event(f"ERROR: {message}")


    def _take_screenshot(self):
        png_bytes = self.driver.get_screenshot_as_png()
        self.context.report.record_event("Screenshot captured", screenshot=png_bytes)


    def _resolve_locator(self, locator: dict | tuple) -> tuple:
        if isinstance(locator, dict):
            if self.platform not in locator:
                raise KeyError(
                    f"No locator defined for platform '{self.platform}' in {locator}")
            return locator[self.platform]
        return locator
    

    def find_visible(self, locator: dict | tuple):
        try:
            resolved = self._resolve_locator(locator)
            self._log_info(f"Waiting for element visible: {resolved}")
            return self.wait.until(EC.visibility_of_element_located(resolved))
        except Exception as error:
            self._log_error(f"Failed to find visible element {locator}: {error}")
            self._take_screenshot()
            raise


    def click(self, locator: dict | tuple, screenshot=False):
        try:
            resolved = self._resolve_locator(locator)
            self._log_info(f"Clicking element: {resolved}")
            element = self.wait.until(EC.element_to_be_clickable(resolved))
            element.click()
            if screenshot:
                self._take_screenshot()
        except Exception as error:
            self._log_error(f"Failed to click element {locator}: {error}")
            self._take_screenshot()
            raise

    def type_text(self, locator: dict | tuple, text: str, clear_first: bool = True, screenshot=False):
        try:
            resolved = self._resolve_locator(locator)
            self._log_info(f"Typing text into element: {resolved}")
            element = self.wait.until(EC.visibility_of_element_located(resolved))
            if clear_first:
                element.clear()
            element.send_keys(text)
            if screenshot:
                self._take_screenshot()
        except Exception as error:
            self._log_error(f"Failed to type into element {locator}: {error}")
            self._take_screenshot()
            raise


    def get_text(self, locator: dict | tuple, screenshot=False) -> str:
        try:
            resolved = self._resolve_locator(locator)
            text = self.wait.until(EC.visibility_of_element_located(resolved)).text
            self._log_info(f"Retrieved text: '{text}'")
            if screenshot:
                self._take_screenshot()
            return text
        except Exception as error:
            self._log_error(f"Failed to get text from element {locator}: {error}")
            self._take_screenshot()
            raise


    def is_displayed(self, locator: dict | tuple, timeout: int = 5, screenshot=False) -> bool:
        try:
            resolved = self._resolve_locator(locator)
            self._log_info(f"Waiting for element visible: {resolved}")
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(resolved))
            if screenshot:
                self._take_screenshot()
            return True
        except Exception as error:
            self._log_error(f"Failed to confirm element is displayed {locator}: {error}")
            self._take_screenshot()
            raise


    def scroll_to_element(self, locator: dict | tuple, screenshot=False):
        try:
            resolved = self._resolve_locator(locator)
            self._log_info(f"Scrolling to element: {resolved}")
            element = self.wait.until(EC.presence_of_element_located(resolved))
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            if screenshot:
                self._take_screenshot()
        except Exception as error:
            self._log_error(f"Failed to scroll to element {locator}: {error}")
            self._take_screenshot()
            raise


    
    

    def swipe_up(self, duration_ms: int = 600, screenshot=False):
        try:
            size = self.driver.get_window_size()
            start_x = size["width"] // 2
            start_y = int(size["height"] * 0.8)
            end_y = int(size["height"] * 0.2)
            self._log_info(f"Swiping up from y={start_y} to y={end_y}")
            self.driver.swipe(start_x, start_y, start_x, end_y, duration_ms)
            if screenshot:
                self._take_screenshot()
        except Exception as error:
            self._log_error(f"Failed to swipe up: {error}")
            self._take_screenshot()
            raise
