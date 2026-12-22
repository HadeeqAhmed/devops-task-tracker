import os
from pathlib import Path

import pytest
from selenium import webdriver

# The same tests run against Docker Compose (8080), Kubernetes (8081) or the pipeline.
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8080").rstrip("/")
REPORTS = Path(__file__).parent.parent / "reports"


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture
def driver(request):
    options = webdriver.ChromeOptions()
    if not os.getenv("SHOW_BROWSER"):
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1100,900")
    browser = webdriver.Chrome(options=options)
    yield browser
    REPORTS.mkdir(exist_ok=True)
    browser.save_screenshot(str(REPORTS / f"{request.node.name}.png"))
    browser.quit()
