from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

driver = webdriver.Chrome()
driver.get("https://illustrious-starburst-854e19.netlify.app/")

wait = WebDriverWait(driver, 10)


def getElement(element, expected_id):

    items = driver.find_elements(By.TAG_NAME, "li")

    for item in items:
        if item.text.strip() == element:

            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});",
                item
            )

            wait.until(EC.element_to_be_clickable(item))

            item.click()
            print("Clicked:", element)
            break

    success = wait.until(
        EC.visibility_of_element_located(
            (By.ID, expected_id)
        )
    )

    assert success.is_displayed()
    print("PASS:", element)


try:
    getElement("About", "about")
    getElement("Menu", "menu")
    getElement("Hours & Location", "hours")
    getElement("Contact", "contact")

finally:
    driver.quit()