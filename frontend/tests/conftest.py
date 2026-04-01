"""
Selenium E2E test configuration and fixtures.

These tests run against the live Docker Compose stack.
Ensure all containers are running before executing:
    docker-compose up -d
    cd frontend && pytest tests/
"""

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


@pytest.fixture(scope="module")
def driver():
    """Create a headless Chrome WebDriver instance."""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,720")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    yield driver
    driver.quit()


@pytest.fixture(scope="module")
def base_url():
    """Base URL for the frontend application."""
    return "http://localhost:5173"


@pytest.fixture(scope="module")
def test_user():
    """Test user credentials — created during test_register_new_user."""
    return {
        "username": "seleniumuser",
        "email": "selenium@example.com",
        "password": "Sel3nium!Pass",
    }
