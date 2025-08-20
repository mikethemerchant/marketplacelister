import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- SETTINGS ---
CSV_FILE = "inventory.csv"  # Exported from Google Sheets
IMAGE_FOLDER = "images/"    # Local folder containing item images
FACEBOOK_EMAIL = "your_email"
FACEBOOK_PASSWORD = "your_password"

# --- LOAD INVENTORY ---
df = pd.read_csv(CSV_FILE)
draft_items = df[df['Status'] == 'Draft']

# --- SETUP CHROME DRIVER ---
driver_path = "chromedriver.exe"  # Path to your ChromeDriver
service = Service(driver_path)
driver = webdriver.Chrome(service=service)

# --- FACEBOOK LOGIN ---
driver.get("https://www.facebook.com/")
wait = WebDriverWait(driver, 15)

email_input = wait.until(EC.presence_of_element_located((By.ID, "email")))
email_input.send_keys(FACEBOOK_EMAIL)

pass_input = driver.find_element(By.ID, "pass")
pass_input.send_keys(FACEBOOK_PASSWORD)
pass_input.send_keys(Keys.RETURN)

# --- WAIT FOR LOGIN ---
time.sleep(10)  # Adjust if 2FA is required; you can manually approve login

# --- LOOP THROUGH DRAFT ITEMS ---
for index, row in draft_items.iterrows():
    # Open Marketplace Create Listing
    driver.get("https://www.facebook.com/marketplace/create/item")
    time.sleep(5)

    # Upload Image
    image_path = IMAGE_FOLDER + f"{row['ID']}.jpg"  # Make sure your images are named by ID
    image_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@type="file"]')))
    image_input.send_keys(image_path)
    time.sleep(3)

    # Fill Title
    title_input = driver.find_element(By.XPATH, '//input[@aria-label="Title"]')
    title_input.send_keys(row['Title'])

    # Fill Price
    price_input = driver.find_element(By.XPATH, '//input[@aria-label="Price"]')
    price_input.send_keys(str(row['Price']))

    # Fill Category
    # Note: Marketplace often has dropdowns; may need additional steps to select properly
    # Skipping for now; can add custom mapping if needed

    # Fill Description
    desc_input = driver.find_element(By.XPATH, '//textarea[@aria-label="Description"]')
    desc_input.send_keys(row['Description'])

    # Fill ZIP / Location
    location_input = driver.find_element(By.XPATH, '//input[@aria-label="City, zip or address"]')
    location_input.send_keys(str(row['Zip_Code']))
    time.sleep(2)

    # Submit Listing
    submit_btn = driver.find_element(By.XPATH, '//div[@aria-label="Next"]')  # Adjust button label
    submit_btn.click()
    time.sleep(5)

    # OPTIONAL: Capture Marketplace URL after listing
    # This part may require manual extraction or additional code

    # Update Status in DataFrame
    df.at[index, 'Status'] = 'Listed'

# --- SAVE UPDATED CSV ---
df.to_csv(CSV_FILE, index=False)
print("All draft items processed!")

driver.quit()
