Feature: Mobile Authentication

  @smoke @login_valid
  Scenario: Successful login with standard credentials
    Given the user launches the mobile application
    When the user logs in with username "standard_user" and password "secret_sauce"
    Then the Products catalog screen should be displayed

  @regression @login_locked
  Scenario: Locked out user receives validation error
    Given the user launches the mobile application
    When the user logs in with username "locked_out_user" and password "secret_sauce"
    Then an authentication error message containing "locked out" should be displayed