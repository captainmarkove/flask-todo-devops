import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE_URL = os.environ.get("BASE_URL", "http://todo-app:5000")


@pytest.fixture
def driver():
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(5)
    yield browser
    browser.quit()


def add_task(driver, title):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "task").send_keys(title)
    driver.find_element(By.ID, "add-btn").click()


def task_titles(driver):
    items = driver.find_elements(By.CSS_SELECTOR, "#task-list .task-title")
    return [item.text for item in items]


def test_home_page_loads(driver):
    driver.get(BASE_URL)
    assert driver.title == "Todo App FAIL"
    assert driver.find_element(By.ID, "heading").text == "Todo App"


def test_add_task_is_stored(driver):
    title = "Learn Jenkins " + uuid.uuid4().hex[:6]
    add_task(driver, title)
    assert title in task_titles(driver)


def test_task_persists_after_reload(driver):
    title = "Persist check " + uuid.uuid4().hex[:6]
    add_task(driver, title)
    driver.refresh()
    assert title in task_titles(driver)


def test_delete_task(driver):
    title = "Delete me " + uuid.uuid4().hex[:6]
    add_task(driver, title)
    for item in driver.find_elements(By.CSS_SELECTOR, "#task-list .task-item"):
        if item.find_element(By.CLASS_NAME, "task-title").text == title:
            item.find_element(By.CLASS_NAME, "delete-btn").click()
            break
    assert title not in task_titles(driver)


def test_health_endpoint_reports_database(driver):
    driver.get(BASE_URL + "/health")
    assert "connected" in driver.find_element(By.TAG_NAME, "body").text
