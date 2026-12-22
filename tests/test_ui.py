"""Selenium tests: a real Chrome browser uses the application like a user would."""
from uuid import uuid4

import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def wait(driver):
    return WebDriverWait(driver, 10)


def row_xpath(title):
    return f"//ul[@id='task-list']/li[span[@class='title' and text()='{title}']]"


def add_task(driver, title):
    driver.find_element(By.ID, "task-input").send_keys(title)
    driver.find_element(By.ID, "add-btn").click()
    wait(driver).until(EC.visibility_of_element_located((By.XPATH, row_xpath(title))))


def click_action(driver, title, label):
    driver.find_element(By.XPATH, f"{row_xpath(title)}//button[text()='{label}']").click()


@pytest.fixture
def title(base_url):
    """A unique task title. Tasks that use it are removed after the test."""
    value = f"Selenium {uuid4().hex[:8]}"
    yield value
    for task in requests.get(f"{base_url}/api/tasks", timeout=10).json()["tasks"]:
        if task["title"].startswith(value):
            requests.delete(f"{base_url}/api/tasks/{task['id']}", timeout=10)


def test_homepage_loads(driver, base_url):
    driver.get(base_url)
    assert driver.title == "DevOps Task Tracker"
    assert driver.find_element(By.ID, "page-title").text == "DevOps Task Tracker"
    # The backend instance name only appears after the API has answered.
    wait(driver).until(lambda d: d.find_element(By.ID, "instance").text not in ("", "..."))


def test_add_task_is_saved_in_database(driver, base_url, title):
    driver.get(base_url)
    add_task(driver, title)
    driver.refresh()
    wait(driver).until(EC.visibility_of_element_located((By.XPATH, row_xpath(title))))


def test_empty_task_is_not_accepted(driver, base_url):
    driver.get(base_url)
    driver.find_element(By.ID, "add-btn").click()
    box = driver.find_element(By.ID, "task-input")
    assert driver.execute_script("return arguments[0].validity.valueMissing", box)


def test_edit_complete_and_delete_task(driver, base_url, title):
    driver.get(base_url)
    add_task(driver, title)

    click_action(driver, title, "Edit")
    driver.find_element(By.ID, "task-input").send_keys(" updated")
    driver.find_element(By.ID, "add-btn").click()
    updated = f"{title} updated"
    wait(driver).until(EC.visibility_of_element_located((By.XPATH, row_xpath(updated))))

    click_action(driver, updated, "Done")
    wait(driver).until(EC.visibility_of_element_located((By.XPATH, f"{row_xpath(updated)}//button[text()='Undo']")))

    click_action(driver, updated, "Delete")
    wait(driver).until(EC.alert_is_present()).accept()
    wait(driver).until(EC.invisibility_of_element_located((By.XPATH, row_xpath(updated))))


def test_navigation_to_status_page(driver, base_url):
    driver.get(base_url)
    driver.find_element(By.ID, "nav-status").click()
    wait(driver).until(EC.visibility_of_element_located((By.ID, "status-title")))
    wait(driver).until(EC.text_to_be_present_in_element((By.ID, "backend-state"), "Connected"))
    wait(driver).until(EC.text_to_be_present_in_element((By.ID, "database-state"), "Connected"))
