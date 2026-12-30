import json
import os
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from appium.webdriver.webdriver import WebDriver
from utils.logger import get_logger

logger = get_logger(__name__)


class DriverFactory:
    @staticmethod
    def create_driver(device_profile_name: str) -> WebDriver:
        """Create an Appium driver from a named profile in capabilities.json."""
        config_path = os.path.join(os.getcwd(), "config", "capabilities.json")
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        devices = config["devices"]
        if device_profile_name not in devices:
            raise ValueError(f"Unknown device profile: {device_profile_name}")

        caps = devices[device_profile_name]
        platform = caps.get("platformName", "").lower()
        server_url = config["appium_server"]

        logger.info(f"Initializing {platform.upper()} driver for profile: '{device_profile_name}'")

        if platform == "android":
            options = UiAutomator2Options().load_capabilities(caps)
        elif platform == "ios":
            options = XCUITestOptions().load_capabilities(caps)
        else:
            raise ValueError(f"Unsupported platform: {platform}")

        driver = webdriver.Remote(command_executor=server_url, options=options)
        driver.implicitly_wait(0)  # Rely on explicit waits in BasePage
        return driver
