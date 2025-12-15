import os
import time
import requests
import winreg

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc

# --- Configuration ---
# The target URL from the instructions
TARGET_URL = "https://www.bny.com/investments/lu/en/intermediary/fund/bny-mellon-emerging-markets-debt-local-currency-fund-usd-w-IE00B7RFHJ47/"

# Directory to save the downloaded PDF
DOWNLOAD_DIR = "bn_downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# --- Headless Mode Configuration ---
# Set to True to run the browser in the background (no visible window).
# Set to False to see the browser actions (useful for debugging).
HEADLESS_MODE = True

def get_chrome_version():
    """Get the installed Chrome version from Windows registry."""
    try:
        # Try to read Chrome version from registry
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
        version, _ = winreg.QueryValueEx(key, "version")
        winreg.CloseKey(key)
        major_version = version.split('.')[0]
        print(f"Detected Chrome version: {version} (major: {major_version})")
        return int(major_version)
    except Exception as e:
        print(f"Could not read Chrome version from registry: {e}")
        # Fallback to version 142 based on the error message
        return 142

def setup_driver():
    """Sets up the undetected Chrome driver with download and headless preferences."""
    print("Setting up Chrome driver...")

    # Get the Chrome version from registry
    chrome_version = get_chrome_version()

    chrome_options = uc.ChromeOptions()

    # Configure Chrome to download files automatically to our specified directory
    prefs = {
        "download.default_directory": os.path.abspath(DOWNLOAD_DIR),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "profile.default_content_setting_values.automatic_downloads": 1,
        "profile.content_settings.exceptions.automatic_downloads.*.setting": 1
    }
    chrome_options.add_experimental_option("prefs", prefs)

    # Disable popup blocking to allow PDF to open in new tab
    chrome_options.add_argument('--disable-popup-blocking')

    # Apply Headless Mode Setting
    if HEADLESS_MODE:
        print("Running in headless mode.")
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--window-size=1920,1080")
    else:
        print("Running in headful mode (browser will be visible).")

    # Initialize the driver with explicit Chrome version
    print(f"Initializing ChromeDriver for Chrome version {chrome_version}...")
    driver = uc.Chrome(options=chrome_options, version_main=chrome_version, use_subprocess=True)
    return driver

def handle_popup(driver):
    """Handles the location/intermediary pop-up if it appears."""
    try:
        print("Waiting for pop-up...")

        # Step 1: Wait for and click the Luxembourg option if needed
        try:
            luxembourg_locator = (By.ID, "j-lu")
            luxembourg_option = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable(luxembourg_locator)
            )
            luxembourg_option.click()
            print("Selected Luxembourg from dropdown.")
            time.sleep(1)
        except Exception:
            print("Luxembourg already selected or dropdown not found.")

        # Step 2: Wait for and click the Intermediary option if needed
        try:
            intermediary_locator = (By.ID, "u-intermediary")
            intermediary_option = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable(intermediary_locator)
            )
            intermediary_option.click()
            print("Selected Intermediary Investor.")
            time.sleep(1)
        except Exception:
            print("Intermediary already selected or option not found.")

        # Step 3: Check the "I am an Intermediary Investor" checkbox
        checkbox_locator = (By.ID, "selector-form-confirm")
        checkbox = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(checkbox_locator)
        )
        if not checkbox.is_selected():
            checkbox.click()
            print("Checked 'I am an Intermediary Investor' checkbox.")
        time.sleep(1)

        # Step 4: Click the Proceed button
        proceed_button_locator = (By.XPATH, "//button[@type='submit' and contains(text(), 'Proceed')]")
        proceed_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(proceed_button_locator)
        )
        proceed_button.click()
        print("Clicked 'Proceed' button.")
        time.sleep(3)

    except Exception as e:
        print(f"Error handling pop-up: {e}")
        print("Pop-up may not have appeared or elements could not be found.")

def download_factsheet(driver):
    """Finds the factsheet link in the Adviser literature section and downloads the PDF."""
    pdf_path = None
    try:
        print("Waiting for page content to load...")
        time.sleep(5)

        # Check if content is in an iframe and switch to it if needed
        iframe_found = False
        try:
            print("Looking for iframe...")
            iframe_locator = (By.TAG_NAME, "iframe")
            iframes = driver.find_elements(*iframe_locator)
            print(f"Found {len(iframes)} iframe(s) on the page.")

            # Try each iframe until we find the one with the Documents tab
            for idx, iframe in enumerate(iframes):
                try:
                    driver.switch_to.default_content()
                    driver.switch_to.frame(iframe)
                    print(f"Switched to iframe {idx + 1}/{len(iframes)}")
                    time.sleep(1)

                    # Check if Documents tab exists in this iframe
                    try:
                        documents_check = driver.find_elements(By.XPATH, "//a[contains(text(), 'Documents')]")
                        if len(documents_check) > 0:
                            print(f"Found Documents tab in iframe {idx + 1}!")
                            iframe_found = True
                            break
                        else:
                            print(f"Documents tab not in iframe {idx + 1}, trying next...")
                    except:
                        pass
                except Exception as e:
                    print(f"Could not switch to iframe {idx + 1}: {e}")

        except Exception as e:
            print(f"Error looking for iframes: {e}")

        if not iframe_found:
            print("Documents tab not found in any iframe, checking main page...")
            driver.switch_to.default_content()

        # Step 1: Click on the "Documents" tab
        try:
            print("Looking for Documents tab...")
            documents_tab_locator = (By.XPATH, "//a[contains(text(), 'Documents')]")
            documents_tab = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(documents_tab_locator)
            )
            documents_tab.click()
            print("Clicked 'Documents' tab.")
            time.sleep(3)
        except Exception as e:
            print(f"Could not find or click Documents tab: {e}")

        print("Looking for Factsheet link...")
        time.sleep(2)

        # Step 2: Find the Factsheet link - try multiple approaches
        factsheet_element = None

        # Approach 1: Look for any link with LoadOriginalDoc onclick
        try:
            print("Approach 1: Looking for LoadOriginalDoc link...")
            factsheet_link_locator = (By.XPATH, "//a[contains(@onclick, 'LoadOriginalDoc')]")
            factsheet_element = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located(factsheet_link_locator)
            )
            print("Found Factsheet link using LoadOriginalDoc (Approach 1).")
        except Exception as e:
            print(f"Approach 1 failed: {e}")

        # Approach 2: Look in the Adviser literature section
        if not factsheet_element:
            try:
                print("Approach 2: Looking in Adviser literature section...")
                factsheet_link_locator = (By.XPATH, "//h5[contains(text(), 'Adviser literature')]/following::a[1]")
                factsheet_element = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located(factsheet_link_locator)
                )
                print("Found Factsheet link in Adviser literature (Approach 2).")
            except Exception as e:
                print(f"Approach 2 failed: {e}")

        # Approach 3: Look for any document icon near "Factsheet" text
        if not factsheet_element:
            try:
                print("Approach 3: Looking near Factsheet text...")
                factsheet_link_locator = (By.XPATH, "//span[contains(text(), 'Factsheet')]/following-sibling::span//a")
                factsheet_element = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located(factsheet_link_locator)
                )
                print("Found Factsheet link near Factsheet text (Approach 3).")
            except Exception as e:
                print(f"Approach 3 failed: {e}")

        if not factsheet_element:
            print("Could not find Factsheet link with any approach.")
            raise Exception("Could not find Factsheet link.")

        # Step 3: Get current window handle before clicking
        main_window = driver.current_window_handle
        print(f"Main window handle: {main_window}")

        # Step 4: Click the Factsheet link to open PDF in new tab
        print("Clicking Factsheet link to open PDF in new tab...")
        driver.execute_script("arguments[0].click();", factsheet_element)

        # Wait for new tab to open
        print("Waiting for new tab to open...")
        time.sleep(5)

        # Step 5: Check for new window/tab
        all_windows = driver.window_handles
        print(f"Number of windows after click: {len(all_windows)}")

        pdf_url = None
        pdf_path = None

        if len(all_windows) > 1:
            # Switch to the new tab/window where PDF is loading
            print("New tab detected! Switching to PDF tab...")
            for window in all_windows:
                if window != main_window:
                    driver.switch_to.window(window)
                    break

            # Wait for PDF to fully load in the new tab
            print("Waiting for PDF to load in new tab...")
            time.sleep(8)

            pdf_url = driver.current_url
            print(f"PDF URL in new tab: {pdf_url}")

            # Now download the PDF from this URL
            if pdf_url:
                pdf_filename = os.path.join(DOWNLOAD_DIR, "factsheet.pdf")

                # Get cookies from selenium session to maintain authentication
                cookies = driver.get_cookies()
                session = requests.Session()
                for cookie in cookies:
                    session.cookies.set(cookie['name'], cookie['value'])

                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'application/pdf,*/*',
                    'Referer': TARGET_URL
                }

                print("Downloading PDF from new tab URL...")
                try:
                    response = session.get(pdf_url, stream=True, headers=headers, timeout=30)
                    response.raise_for_status()

                    with open(pdf_filename, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)

                    print(f"Successfully downloaded PDF to: {pdf_filename}")
                    pdf_path = pdf_filename

                except Exception as download_error:
                    print(f"Error downloading PDF: {download_error}")

            # Keep the PDF tab open for a moment
            print("PDF tab will remain open for 3 seconds...")
            time.sleep(3)

            # Close the PDF tab and return to main window
            try:
                driver.close()
                driver.switch_to.window(main_window)
                print("Closed PDF tab and returned to main window.")
            except:
                print("Could not close PDF tab or switch back to main window.")

        else:
            print("WARNING: No new tab opened after clicking Factsheet link!")
            print("The link may require additional handling or may be blocked by popup blocker.")

    except Exception as e:
        print(f"An error occurred during PDF download: {e}")
        import traceback
        traceback.print_exc()

    return pdf_path


def main():
    """Main function to run the automation script."""
    driver = None
    try:
        driver = setup_driver()
        driver.get(TARGET_URL)
        print(f"Navigated to: {TARGET_URL}")

        handle_popup(driver)

        pdf_file_path = download_factsheet(driver)

        if pdf_file_path:
            print(f"\n{'='*60}")
            print("SUCCESS! Factsheet downloaded successfully.")
            print(f"Location: {pdf_file_path}")
            print(f"{'='*60}")

    except Exception as e:
        print(f"An unexpected error occurred in the main process: {e}")
    finally:
        if driver:
            print("\nClosing the browser.")
            driver.quit()

if __name__ == "__main__":
    main()
