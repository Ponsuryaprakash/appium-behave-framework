# Appium Behave Framework

Mobile UI automation for the Sauce Labs sample app, built with Appium, Behave, and Selenium. Tests are written as Gherkin feature files, implemented with Python step definitions, and organized with the Page Object pattern. A Streamlit app is also included to select scenarios and device profiles from a browser UI.

## Requirements

- Python 3.10 or later
- Node.js and npm, for the Appium server
- Android SDK / platform tools for Android tests
- An Android emulator or a USB-connected device with USB debugging enabled
- For iOS tests: macOS, Xcode, and the Appium XCUITest driver

Appium itself and its platform drivers are installed separately from the Python dependencies.

## Installation

From the project root, create and activate a virtual environment, then install the Python packages:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In a POSIX shell, activate the environment with:

```sh
source .venv/bin/activate
```

Install Appium 2 and its driver for the platform under test. For Android:

```sh
npm install --global appium
appium driver install uiautomator2
```

For iOS, install the XCUITest driver and complete its Xcode prerequisites:

```sh
appium driver install xcuitest
```

Start the Appium server at the address configured in `config/capabilities.json`:

```sh
appium
```

The configured server URL is `http://127.0.0.1:4723`.

## Device configuration

Device profiles are defined in `config/capabilities.json`. The profile name is passed to Behave as user data; if omitted, the framework uses `Android - Pixel 8 (Emulator)`.

Available profiles:

- `Android - Pixel 8 (Emulator)` — Android emulator `emulator-5554`
- `Android - Pixel 8 Pro (Emulator)` — Android emulator profile using `test/android/sauce-labs.apk`
- `Android - Real Device (USB)` — connected Android device
- `iOS - iPhone 15 Pro (Simulator)` — iOS simulator

Make sure the device or simulator is running and accessible to Appium. The Pixel 8 Pro profile's APK is expected at `test/android/sauce-labs.apk`. Update the profile capabilities and app path as needed for your local devices or app build.

## Running tests

Run all Behave scenarios using the default device profile:

```sh
behave
```

Run only scenarios tagged `@smoke`:

```sh
behave --tags=@smoke
```

Select another configured profile:

```sh
behave -D "device=Android - Pixel 8 Pro (Emulator)"
```

Combine a profile and tag filter:

```sh
behave -D "device=Android - Pixel 8 Pro (Emulator)" --tags=@smoke
```

## Web runner

Launch the Streamlit runner from the project root:

```sh
streamlit run runner_app.py
```

Choose one or more scenarios and device profiles, then select **Run Selected Tests**. The runner invokes Behave for the selected scenarios on each selected profile and displays execution output and the latest HTML report.

## Reports and logs

- HTML reports are written to `reports/html/`, including `latest_report.html` and a timestamped report.
- Execution logs are written to `reports/logs/`, with a daily log file.
- Failed steps include available screenshots and page source in the custom report.

Generated reports and logs are excluded from version control by `.gitignore`.

## Project layout

```text
config/capabilities.json   Appium server URL and device profiles
features/                  Gherkin feature files and Behave hooks
features/steps/            Python step definitions
page_objects/              Screen/page objects and shared interactions
utils/                     Driver factory, logging, and HTML report generator
test/android/              Android app binary used by the Pixel 8 Pro profile
runner_app.py              Streamlit test runner
behave.ini                 Behave defaults
requirements.txt           Python dependencies
```

To add coverage, create or update a `.feature` file under `features/` and implement its steps in `features/steps/`. Keep platform-specific locators and screen interactions in the relevant page objects.
