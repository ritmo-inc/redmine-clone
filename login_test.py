"""
Script to test login functionality and access the task list page.
"""
import os
import sys
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

chrome_options = Options()
chrome_options.add_argument("--headless")  # Run in headless mode
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=chrome_options)

try:
    print("Navigating to login page...")
    driver.get("http://localhost:5000/login")
    
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "email"))
    )
    
    print("Filling login form...")
    email_field = driver.find_element(By.NAME, "email")
    password_field = driver.find_element(By.NAME, "password")
    remember_checkbox = driver.find_element(By.NAME, "remember")
    login_button = driver.find_element(By.XPATH, "//button[text()='ログイン']")
    
    email_field.send_keys("user1@example.com")
    password_field.send_keys("password")
    remember_checkbox.click()
    
    print("Submitting login form...")
    login_button.click()
    
    time.sleep(2)
    
    print(f"Current URL after login: {driver.current_url}")
    
    if "/home" in driver.current_url:
        print("Login successful! Redirected to home page.")
        
        print("Navigating to task list...")
        driver.get("http://localhost:5000/task")
        
        time.sleep(2)
        print(f"Current URL after navigation: {driver.current_url}")
        
        if "/task" in driver.current_url:
            print("Successfully accessed task list!")
            page_source = driver.page_source
            print(f"Page title: {driver.title}")
            print("Task list page loaded successfully.")
        else:
            print("Failed to access task list. Redirected to another page.")
    else:
        print("Login failed. Not redirected to home page.")
        print(f"Page source: {driver.page_source[:500]}...")  # Print first 500 chars of page source
    
except Exception as e:
    print(f"An error occurred: {e}")
    
finally:
    driver.quit()
    print("Test completed.")
