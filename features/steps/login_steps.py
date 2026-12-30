from behave import given, when, then
from page_objects.login_page import LoginPage
from features.custom_context import CustomContext

@given("the user launches the mobile application")
def step_launch_app(context: CustomContext) -> None:
    """Set up the application launch step for a login scenario."""
    pass


@when('the user logs in with username "{username}" and password "{password}"')
def step_login(context: CustomContext, username: str, password: str) -> None:
    """Submit the supplied credentials through the login page object."""
    context.page_manager.get_login_page().login(username, password)


@then("the Products catalog screen should be displayed")
def step_verify_products(context: CustomContext) -> None:
    """Assert that a successful login displays the products catalog."""
    assert context.page_manager.get_login_page().is_products_screen_displayed(), "Products header was not visible."


@then('an authentication error message containing "{expected_text}" should be displayed')
def step_verify_error(context: CustomContext, expected_text: str) -> None:
    """Assert that the login error contains the expected text."""
    actual_error = context.page_manager.get_login_page().get_error_message()
    assert expected_text.lower() in actual_error.lower(), (
        f"Expected '{expected_text}' in '{actual_error}'")
