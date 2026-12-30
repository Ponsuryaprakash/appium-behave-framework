from typing import Protocol, Dict, TYPE_CHECKING
from appium.webdriver.webdriver import WebDriver
from page_objects.page_manager import PageManager
from utils.custom_report import CustomReportGenerator

class CustomContext(Protocol):
    """
    CustomContext is a protocol that defines the structure for a custom context
    used in the Appium framework. It includes the following attributes:

    - cfg (Dict[str, str]): A dictionary containing configuration settings.
    - driver (WebDriver): An instance of the Appium WebDriver class, which is
      used to control mobile app interactions.
    - log (object): An object for logging purposes, which can be used to capture
      and store log messages.
    - page_manager (PageManager): An instance of the PageManager class, which
      handles the creation and reuse of page objects within the context.

    This protocol is essential for ensuring that any class implementing it adheres
    to the expected structure and provides the necessary attributes for seamless
    integration with the Appium framework.
    """
    cfg: Dict[str, str]
    driver: WebDriver
    log: object
    page_manager: PageManager
    report: CustomReportGenerator