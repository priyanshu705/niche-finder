"""One full interview in the browser, from the start page to the report, plus input checks."""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

COACH = (By.CSS_SELECTOR, "#log .m.ai")
MINE = (By.CSS_SELECTOR, "#log .m.me")


def wait(driver):
    return WebDriverWait(driver, 10)


def start(driver, base_url):
    driver.get(base_url)
    driver.find_element(By.ID, "start").click()
    wait_for_question(driver, 1)


def wait_for_question(driver, number):
    wait(driver).until(lambda d: len(d.find_elements(*COACH)) == number and d.find_element(By.ID, "send").is_enabled())


def test_full_interview_gives_a_report(driver, base_url):
    start(driver, base_url)
    box = driver.find_element(By.ID, "inp")
    for number in range(1, 6):
        wait_for_question(driver, number)
        box.send_keys(f"My answer {number}", Keys.ENTER)
    report = wait(driver).until(ec.visibility_of_element_located((By.ID, "report")))
    assert "YOUR RECOMMENDED NICHE" in report.text
    assert "Admissions and retention coach" in report.find_element(By.TAG_NAME, "h2").text
    assert not driver.find_element(By.ID, "chat").is_displayed()
    errors = [entry["message"] for entry in driver.get_log("browser") if entry["level"] == "SEVERE"]
    assert [e for e in errors if "favicon" not in e] == []


def test_empty_answer_is_not_sent(driver, base_url):
    start(driver, base_url)
    driver.find_element(By.ID, "inp").send_keys("   ")
    driver.find_element(By.ID, "send").click()
    assert driver.find_elements(*MINE) == []


def test_html_in_an_answer_is_shown_as_text(driver, base_url):
    start(driver, base_url)
    text = "<img src=x onerror=document.title='hacked'>"
    driver.find_element(By.ID, "inp").send_keys(text, Keys.ENTER)
    wait_for_question(driver, 2)
    assert driver.find_element(*MINE).text == text
    assert driver.title != "hacked"
