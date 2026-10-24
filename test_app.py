import sys
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost"

opts = Options()
for a in ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]:
    opts.add_argument(a)
driver = webdriver.Chrome(options=opts)
wait = WebDriverWait(driver, 10)

def task_texts():
    for _ in range(5):
        try:
            return [li.text for li in driver.find_elements(By.CSS_SELECTOR, "#task-list li")]
        except StaleElementReferenceException:
            continue
    return []

try:
    driver.get(URL)
    title = wait.until(EC.visibility_of_element_located((By.ID, "page-title")))
    assert "DevOps Task Tracker" in title.text, "Title mismatch"
    print("TEST 1 PASS: heading found ->", title.text)

    driver.find_element(By.ID, "task-input").send_keys("Selenium test task")
    driver.find_element(By.ID, "add-btn").click()
    wait.until(lambda d: any("Selenium test task" in t for t in task_texts()))
    print("TEST 2 PASS: new task appears in list")

    for _ in range(5):
        try:
            driver.find_elements(By.CSS_SELECTOR, "#task-list li")[-1].find_element(By.LINK_TEXT, "Edit").click()
            break
        except StaleElementReferenceException:
            continue
    box = wait.until(EC.visibility_of_element_located((By.ID, "edit-input")))
    box.clear()
    box.send_keys("Selenium task UPDATED")
    driver.find_element(By.ID, "save-btn").click()
    wait.until(lambda d: any("Selenium task UPDATED" in t for t in task_texts()))
    print("TEST 3 PASS: task was edited and the update is shown")

    print("Served by instance:", driver.find_element(By.ID, "instance").text)
    driver.save_screenshot("selenium_result.png")
    print("ALL TESTS PASSED")
finally:
    driver.quit()
