from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def read_element(element, element_id):

    driver = webdriver.Chrome()
    driver.maximize_window()

    try:
        driver.get("https://illustrious-starburst-854e19.netlify.app/")

        wait = WebDriverWait(driver, 10)

        get_elements = driver.find_elements(By.TAG_NAME, "li")

        for li in get_elements:

            if li.text.strip() == element:
                li.click()

                section = wait.until(
                    EC.visibility_of_element_located(
                        (By.ID, element_id)
                    )
                )

                print(f"{element} content:")
                print(section.text)
                break

    finally:
        driver.quit()


# Test 1
read_element("About", "about")

# Test 2
read_element("Menu", "menu")