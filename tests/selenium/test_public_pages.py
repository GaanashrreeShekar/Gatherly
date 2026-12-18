"""Browser smoke tests for Gatherly's public React routes."""
import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as expected
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = os.getenv("GATHERLY_BASE_URL", "http://localhost:8081").rstrip("/")


@pytest.fixture
def browser():
    """Start a fresh headless Chrome session for each test."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1440,1000")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    yield driver
    driver.quit()


def visible_heading(driver, expected_text):
    """Wait for a page heading instead of relying on fixed sleeps."""
    heading = WebDriverWait(driver, 15).until(
        expected.visibility_of_element_located((By.TAG_NAME, "h1"))
    )
    assert expected_text in heading.text
    return heading


def test_homepage_loads(browser):
    browser.get(f"{BASE_URL}/")
    WebDriverWait(browser, 15).until(
        expected.title_contains("Gatherly")
    )
    assert visible_heading(browser, "Make room for")


def test_login_page_displays_form(browser):
    browser.get(f"{BASE_URL}/login")
    visible_heading(browser, "Good to see you.")
    assert browser.find_element(By.CSS_SELECTOR, 'input[type="email"]').is_displayed()
    assert browser.find_element(By.CSS_SELECTOR, 'input[type="password"]').is_displayed()
    assert browser.find_element(By.CSS_SELECTOR, "form button[type='submit'], form button").is_displayed()


def test_signup_page_displays_form(browser):
    browser.get(f"{BASE_URL}/signup")
    visible_heading(browser, "Let’s make plans.")
    assert browser.find_element(By.CSS_SELECTOR, 'input[type="text"]').is_displayed()
    assert browser.find_element(By.CSS_SELECTOR, 'input[type="email"]').is_displayed()
    assert browser.find_element(By.CSS_SELECTOR, 'input[type="password"]').is_displayed()
    assert browser.find_element(By.CSS_SELECTOR, "form button[type='submit'], form button").is_displayed()


def test_event_discovery_page_loads(browser):
    browser.get(f"{BASE_URL}/events")
    visible_heading(browser, "Find your")
    assert browser.find_element(By.CSS_SELECTOR, 'input[placeholder^="Try"]').is_displayed()
    assert browser.find_element(By.CSS_SELECTOR, "select").is_displayed()
