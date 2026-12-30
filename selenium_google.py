from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import time

driver = webdriver.Chrome()
time.sleep(5)

driver.get("https://www.google.com/")

print('Nazwa strony', driver.title)
time.sleep(5)

button_accept = driver.find_element('id', 'L2AGLb')

print(button_accept)

button_accept.click()

time.sleep(5)

search_field = driver.find_element('name', 'q')

search_field.send_keys("kot w butach")

time.sleep(10)

search_field.send_keys(Keys.ENTER)

input("Po obejrzeniu wyników naciśnij tutaj Enter, aby zamknąć przeglądarkę.")

driver.quit()