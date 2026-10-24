import sys
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost"

opts = Options()
for a in ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]:
    opts.add_argument(a)
driver = webdriver.Chrome(options=opts)

try:
    driver.get(URL)
    title = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "page-title")))
    assert "DevOps Task Tracker" in title.text, "Title mismatch"
    print("TEST 1 PASS: heading found ->", title.text)

    driver.find_element(By.ID, "task-input").send_keys("Selenium test task")
    driver.find_element(By.ID, "add-btn").click()
    items = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#task-list li")))
    assert any("Selenium test task" in i.text for i in items), "Task not found"
    print("TEST 2 PASS: new task appears in list")

    print("Served by instance:", driver.find_element(By.ID, "instance").text)
    driver.save_screenshot("selenium_result.png")
    print("ALL TESTS PASSED")
finally:
    driver.quit()
