"""Create and reuse page objects for a scenario's Appium driver."""

from typing import TYPE_CHECKING, Any, Dict, Type

from appium.webdriver.webdriver import WebDriver
from page_objects.login_page import LoginPage
from utils.logger import get_logger

if TYPE_CHECKING:
    from features.custom_context import CustomContext


class PageManager:
    """Create and reuse page objects bound to a scenario's driver and context."""

    def __init__(self, driver: WebDriver, context: "CustomContext") -> None:
        """Initialize the per-scenario page-object cache."""
        self._driver = driver
        self._context = context
        self._page_objects: Dict[Type[Any], Any] = {}
        self._logger = get_logger(self.__class__.__name__)

    def get_page(self, page_object_class: Type[Any]) -> Any:
        """Return the cached instance of a page class, creating it if needed."""
        if page_object_class not in self._page_objects:
            self._page_objects[page_object_class] = page_object_class(
                self._driver, self._context
            )
            self._logger.info(f"{page_object_class.__name__} object created")

        return self._page_objects[page_object_class]


    def get_login_page(self) -> LoginPage:
        """Return the scenario's cached login page object."""
        return self.get_page(LoginPage)


    def reset_pages(self) -> None:
        """Clear all cached page objects."""
        self._page_objects.clear()
        self._logger.info("All page objects have been reset")
