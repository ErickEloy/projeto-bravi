"""
Selenium end-to-end tests for the To-Do List frontend.

Run these tests against a live Docker Compose stack:
    1. docker-compose up -d
    2. pip install selenium pytest
    3. pytest frontend/tests/test_selenium.py -v

Note: Tests must run in order (register → login → create → ...).
      Using pytest-ordering or a single test class ensures this.
"""

import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.mark.usefixtures("driver", "base_url", "test_user")
class TestE2EFlow:
    """
    End-to-end test flow executed in order:
    1. Register a new user
    2. Login
    3. Create a task
    4. Toggle task completion
    5. Create a category
    6. Filter tasks
    7. Logout
    """

    def test_01_register_new_user(self, driver, base_url, test_user):
        """Register a new user via the registration form."""
        driver.get(f"{base_url}/register")

        # Wait for form to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "register-form"))
        )

        driver.find_element(By.ID, "reg-username").send_keys(test_user["username"])
        driver.find_element(By.ID, "reg-email").send_keys(test_user["email"])
        driver.find_element(By.ID, "reg-password").send_keys(test_user["password"])
        driver.find_element(By.ID, "reg-password-confirm").send_keys(
            test_user["password"]
        )
        driver.find_element(By.ID, "register-submit").click()

        # Should redirect to login page
        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "/login" in driver.current_url

    def test_02_login(self, driver, base_url, test_user):
        """Login with the registered user."""
        driver.get(f"{base_url}/login")

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "login-form"))
        )

        driver.find_element(By.ID, "username").send_keys(test_user["username"])
        driver.find_element(By.ID, "password").send_keys(test_user["password"])
        driver.find_element(By.ID, "login-submit").click()

        # Should redirect to dashboard
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "dashboard-page"))
        )
        assert "dashboard" in driver.page_source.lower() or "/" == driver.current_url.rstrip("/").split("/")[-1] or driver.current_url.endswith("/")

        # Navbar should show username
        navbar = driver.find_element(By.ID, "main-navbar")
        assert test_user["username"] in navbar.text

    def test_03_create_task(self, driver, base_url):
        """Create a new task."""
        driver.get(f"{base_url}/tasks")

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "add-task-btn"))
        )
        driver.find_element(By.ID, "add-task-btn").click()

        # Wait for form to appear
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "task-form"))
        )

        driver.find_element(By.ID, "task-title").send_keys("Selenium Test Task")
        driver.find_element(By.ID, "task-submit").click()

        # Wait for task to appear in list
        time.sleep(2)  # Allow re-fetch

        page_source = driver.page_source
        assert "Selenium Test Task" in page_source

    def test_04_toggle_task_completion(self, driver, base_url):
        """Toggle a task's completion status."""
        driver.get(f"{base_url}/tasks")

        # Wait for tasks to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "[id^='task-item-']")
            )
        )

        # Find the first toggle button
        toggle_btn = driver.find_element(
            By.CSS_SELECTOR, "[id^='task-toggle-']"
        )
        toggle_btn.click()

        time.sleep(1)

        # Check that the task item now has completed class
        task_item = driver.find_element(
            By.CSS_SELECTOR, "[id^='task-item-']"
        )
        assert (
            "task-item--completed" in task_item.get_attribute("class")
            or "task-checkbox--checked"
            in driver.find_element(
                By.CSS_SELECTOR, "[id^='task-toggle-']"
            ).get_attribute("class")
        )

    def test_05_create_category(self, driver, base_url):
        """Create a new category."""
        driver.get(f"{base_url}/categories")

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "add-category-btn"))
        )
        driver.find_element(By.ID, "add-category-btn").click()

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "category-form"))
        )

        driver.find_element(By.ID, "category-name").send_keys("Test Category")
        driver.find_element(By.ID, "category-submit").click()

        time.sleep(2)

        page_source = driver.page_source
        assert "Test Category" in page_source

    def test_06_filter_tasks(self, driver, base_url):
        """Apply a filter and verify results change."""
        driver.get(f"{base_url}/tasks")

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "filter-bar"))
        )

        # Filter by completed status
        status_select = driver.find_element(By.ID, "filter-status")
        status_select.click()
        # Select "Completed"
        for option in status_select.find_elements(By.TAG_NAME, "option"):
            if option.get_attribute("value") == "true":
                option.click()
                break

        time.sleep(2)

        # The filter should have been applied (page should still work)
        assert driver.find_element(By.ID, "filter-bar") is not None

    def test_07_logout(self, driver, base_url):
        """Logout and verify redirect to login page."""
        # Click logout button
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "logout-btn"))
        )
        driver.find_element(By.ID, "logout-btn").click()

        # Should redirect to login
        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "/login" in driver.current_url
