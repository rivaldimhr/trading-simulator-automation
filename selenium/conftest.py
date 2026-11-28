import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_URL = "https://trading-simulator-qa-test.netlify.app"


@pytest.fixture
def driver(request):
    options = Options()
    if os.getenv("HEADLESS", "1") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,900")
    drv = webdriver.Chrome(options=options)  # Selenium Manager mengunduh driver otomatis
    yield drv
    # mode lambat: tahan browser sebentar agar hasil akhir terlihat
    slow_mo = float(os.getenv("SLOW_MO", "0"))
    if slow_mo:
        time.sleep(slow_mo * 3)
    # simpan screenshot jika test gagal
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        os.makedirs("screenshots", exist_ok=True)
        drv.save_screenshot(f"screenshots/{request.node.name}.png")
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
