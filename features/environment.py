from utils.custom_report import CustomReportGenerator
from utils.driver_factory import DriverFactory
from utils.logger import get_logger
from page_objects.page_manager import PageManager
from features.custom_context import CustomContext
from behave.model import Scenario,Step,Feature

logger = get_logger("BehaveHooks")


def before_all(context: CustomContext) -> None:
    """Initialize run-wide device and report state before Behave scenarios."""
    context.device_profile = context.config.userdata.get(
        "device", "Android - Pixel 8 (Emulator)"
    )
    context.report = CustomReportGenerator(context.device_profile)
    logger.info(f"=== Test Run Started | Target Device: {context.device_profile} ===")

 
def before_scenario(context: CustomContext, scenario: Scenario) -> None:
    """Start scenario reporting and create its Appium driver and page manager."""
    logger.info(f"Starting Scenario: {scenario.name}")
    context.report.start_scenario(
        name=scenario.name,
        feature=scenario.feature.name,
        tags=list(scenario.effective_tags),
    )
    context.driver = DriverFactory.create_driver(context.device_profile)
    context.page_manager = PageManager(context.driver, context)


def before_step(context: CustomContext, step: Step) -> None:
    """Begin recording the current step in the custom report."""
    context.report.begin_step(step.keyword, step.name)


def after_step(context: CustomContext, step: Step) -> None:
    """Record step results and capture artifacts when a step fails."""
    error_msg = str(step.exception) if step.exception else None
    context.report.record_step(
        keyword=step.keyword,
        name=step.name,
        status=step.status.name,
        duration=step.duration,
        error_msg=error_msg,
    )
    if step.status == "failed":
        logger.error(f"Step Failed: {step.name} | Error: {error_msg}")
        context.report.attach_failure_artifacts(getattr(context, "driver", None))


def after_scenario(context: CustomContext, scenario: Scenario) -> None:
    """Finalize scenario reporting and close its Appium driver."""
    logger.info(f"Finished Scenario: {scenario.name} | Status: {scenario.status.name}")
    context.report.end_scenario(status=scenario.status.name, duration=scenario.duration)
    if getattr(context, "driver", None):
        context.driver.quit()


def after_all(context: CustomContext) -> None:
    """Generate the HTML report after all scenarios have finished."""
    report_path = context.report.generate_html()
    logger.info(f"=== Custom HTML Report generated: {report_path} ===")
