
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL = "https://illustrious-starburst-854e19.netlify.app/"


def setup():
    driver = webdriver.Chrome()
    driver.get(URL)

    wait = WebDriverWait(driver, 10)

    contact = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//li[normalize-space()='Contact']")
        )
    )
    contact.click()

    return driver, wait


# TEST 1: All fields completed
def test_all_date_complete():
    driver, wait = setup()

    try:
        name = wait.until(
            EC.visibility_of_element_located((By.ID, "name"))
        )
        email = driver.find_element(By.ID, "email")
        message = driver.find_element(By.ID, "message")

        name.send_keys("John")
        email.send_keys("john@example.com")
        message.send_keys("Hello, testing the contact form.")

        button = wait.until(
            EC.element_to_be_clickable((By.ID, "btnSubmite"))
        )
        button.click()

        success = wait.until(
            EC.visibility_of_element_located(
                (By.ID, "successMessage")
            )
        )

        assert success.is_displayed()
        print("PASS: Contact form submitted successfully")

    finally:
        driver.quit()


# TEST 2: Empty name
def test_empty_name():
    driver, wait = setup()

    try:
        driver.find_element(By.ID, "email").send_keys(
            "john@example.com"
        )
        driver.find_element(By.ID, "message").send_keys("Hello!")

        driver.find_element(By.ID, "btnSubmite").click()

        error_list = wait.until(
            EC.visibility_of_element_located((By.ID, "errorList"))
        )

        assert error_list.is_displayed()
        print("PASS:", error_list.text)

    finally:
        driver.quit()


# TEST 3: Empty email
def test_empty_email():
    driver, wait = setup()

    try:
        driver.find_element(By.ID, "name").send_keys("John")
        driver.find_element(By.ID, "message").send_keys("Hello!")

        driver.find_element(By.ID, "btnSubmite").click()

        error_list = wait.until(
            EC.visibility_of_element_located((By.ID, "errorList"))
        )

        assert error_list.is_displayed()
        print("PASS:", error_list.text)

    finally:
        driver.quit()


# TEST 4: Empty message
def test_empty_message():
    driver, wait = setup()

    try:
        driver.find_element(By.ID, "name").send_keys("John")
        driver.find_element(By.ID, "email").send_keys(
            "john@example.com"
        )

        driver.find_element(By.ID, "btnSubmite").click()

        error_list = wait.until(
            EC.visibility_of_element_located((By.ID, "errorList"))
        )

        assert error_list.is_displayed()
        print("PASS:", error_list.text)

    finally:
        driver.quit()


# TEST 5: Invalid email
def test_invalid_email():
    driver, wait = setup()

    try:
        driver.find_element(By.ID, "name").send_keys("John")
        email = driver.find_element(By.ID, "email")
        email.send_keys("invalid-email")

        driver.find_element(By.ID, "message").send_keys("Hello!")

        # Check browser's HTML email validation
        valid = driver.execute_script(
            "return arguments[0].validity.valid;", email
        )

        assert not valid, "Invalid email should not be accepted"

    finally:
        driver.quit()
