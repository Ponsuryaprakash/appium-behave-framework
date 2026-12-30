from behave import given, when, then
from page_objects.login_page import LoginPage
from features.custom_context import CustomContext

@given("the user launches the mobile application")
def step_launch_app(context: CustomContext):
    pass


@when('the user logs in with username "{username}" and password "{password}"')
def step_login(context: CustomContext, username, password):
    context.page_manager.get_login_page().login(username,password)


@then("the Products catalog screen should be displayed")
def step_verify_products(context: CustomContext):
    assert context.page_manager.get_login_page().is_products_screen_displayed(), "Products header was not visible."


@then('an authentication error message containing "{expected_text}" should be displayed')
def step_verify_error(context: CustomContext, expected_text):
    actual_error = context.page_manager.get_login_page().get_error_message()
    assert expected_text.lower() in actual_error.lower(), (
        f"Expected '{expected_text}' in '{actual_error}'")
