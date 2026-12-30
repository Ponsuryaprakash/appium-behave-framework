from typing import TYPE_CHECKING

from appium.webdriver.common.appiumby import AppiumBy
from page_objects.base_page import BasePage
from appium.webdriver.webdriver import WebDriver

if TYPE_CHECKING:
    from features.custom_context import CustomContext


class LoginPage(BasePage):
    """Provide platform-specific locators and actions for the login screen."""

    def __init__(self, driver: WebDriver, context: "CustomContext") -> None:
        """Initialize the login page with the scenario's driver and context."""
        super().__init__(driver, context)
       

    USERNAME_INPUT = {
        "android": (AppiumBy.ACCESSIBILITY_ID, "test-Username"),
        "ios": (AppiumBy.ACCESSIBILITY_ID, "test-Username"),
    }
    PASSWORD_INPUT = {
        "android": (AppiumBy.ACCESSIBILITY_ID, "test-Password"),
        "ios": (AppiumBy.ACCESSIBILITY_ID, "test-Password"),
    }
    LOGIN_BUTTON = {
        "android": (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"),
        "ios": (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"),
    }
    PRODUCTS_HEADER = {
        "android": (AppiumBy.XPATH, "//android.widget.TextView[@text='PRODUCTS']"),
        "ios": (AppiumBy.IOS_PREDICATE, "label == 'PRODUCTS'"),
    }
    ERROR_BANNER = {
        "android": (AppiumBy.XPATH, "//android.view.ViewGroup[@content-desc='test-Error message']/android.widget.TextView"),
        "ios": (AppiumBy.ACCESSIBILITY_ID, "test-Error message"),
    }

    def login(self, username: str, password: str) -> None:
        """Enter credentials and submit the login form."""
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password, screenshot=True)
        self.click(self.LOGIN_BUTTON)

    def is_products_screen_displayed(self) -> bool:
        """Return whether the products catalog header is visible."""
        return self.is_displayed(self.PRODUCTS_HEADER)

    def get_error_message(self) -> str:
        """Return the visible login error message."""
        return self.get_text(self.ERROR_BANNER)

