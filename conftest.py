import configparser
import os
import platform
from dataclasses import dataclass
from pathlib import Path

import allure
import pytest
import selenium

from browser import create_driver
from pages.manager import PageManager

ROOT = Path(__file__).parent
CONFIG_FILE = ROOT / "config.ini"


@dataclass(frozen=True)
class Settings:
    base_url: str
    password: str
    headless: bool
    window_size: str
    timeout: int
    screenshots_dir: Path


def load_settings(path=CONFIG_FILE):
    parser = configparser.ConfigParser()
    if not parser.read(path, encoding="utf-8"):
        raise FileNotFoundError(f"Не найден файл настроек: {path}")
    headless = os.environ.get("HEADLESS", parser.get("browser", "headless"))
    return Settings(
        base_url=parser.get("app", "base_url"),
        password=parser.get("app", "password"),
        headless=headless.lower() in ("1", "true", "yes"),
        window_size=parser.get("browser", "window_size"),
        timeout=parser.getint("browser", "timeout"),
        screenshots_dir=ROOT / parser.get("reports", "screenshots_dir"),
    )


def write_allure_environment(allure_dir, settings):
    allure_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"Base.URL={settings.base_url}",
        f"Headless={settings.headless}",
        f"Python={platform.python_version()}",
        f"Selenium={selenium.__version__}",
        f"OS={platform.system()}",
    ]
    (allure_dir / "environment.properties").write_text("\n".join(lines) + "\n", encoding="utf-8")


@pytest.fixture(scope="session", autouse=True)
def settings(request):
    """Аналог @BeforeSuite: читает настройки и создаёт папки для отчётов."""
    suite_settings = load_settings()
    suite_settings.screenshots_dir.mkdir(parents=True, exist_ok=True)
    allure_dir = request.config.getoption("--alluredir")
    if allure_dir and os.getenv("PYTEST_XDIST_WORKER", "gw0") == "gw0":
        write_allure_environment(ROOT / allure_dir, suite_settings)
    return suite_settings


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item):
    """Запоминает результат каждого этапа, чтобы teardown знал, упал ли тест."""
    report = yield
    setattr(item, f"rep_{report.when}", report)
    return report


@pytest.fixture
def driver(request, settings):
    mobile = request.node.get_closest_marker("mobile") is not None
    browser = create_driver(settings, mobile)
    try:
        yield browser
    finally:
        try:
            if any(
                getattr(request.node, "rep_" + phase, None)
                and getattr(request.node, "rep_" + phase).failed
                for phase in ("setup", "call")
            ):
                save_image(browser, settings, "failed_" + request.node.name)
        finally:
            PageManager.release()
            browser.quit()


def save_image(browser, settings, name):
    path = settings.screenshots_dir / f"{name}.png"
    path.write_bytes(browser.get_screenshot_as_png())
    allure.attach.file(str(path), name=name, attachment_type=allure.attachment_type.PNG)
    return path


@pytest.fixture
def capture(driver, settings):
    return lambda name: save_image(driver, settings, name)


@pytest.fixture
def pm(driver, request, settings):
    mobile = request.node.get_closest_marker("mobile") is not None
    case = getattr(getattr(request.node, "callspec", None), "params", {}).get("case")
    timeout = getattr(case, "timeout", None) or settings.timeout
    return PageManager.get_instance(driver, timeout, mobile)


@pytest.fixture
def login(pm, settings):
    return pm.get_login_page().open(settings.base_url)


@pytest.fixture
def inventory(login, settings):
    return login.login("standard_user", settings.password)
