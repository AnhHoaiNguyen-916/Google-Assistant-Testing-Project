"""
home_client.py - Appium Client for Google Home/Assistant Android App
Senior QA Automation Engineer - Test Automation Framework
"""

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time


class HomeClient:
    """
    Appium client class for automating Google Home/Google Assistant app.
    Provides methods to send voice commands via text and verify results.
    """

    def __init__(self, appium_server_url="http://127.0.0.1:4723"):
        """
        Initialize the HomeClient with Appium capabilities.
        
        Args:
            appium_server_url (str): URL of the Appium server (default: http://127.0.0.1:4723)
        """
        self.appium_server_url = appium_server_url
        self.driver = None
        self._setup_driver()

    def _setup_driver(self):
        """
        Configure and initialize the Appium WebDriver with UiAutomator2Options.
        """
        options = UiAutomator2Options()
        
        # Set capabilities as per requirements
        options.platform_name = "Android"
        options.device_name = "Android Emulator"
        options.app_package = "com.google.android.googlequicksearchbox"
        options.app_activity = "com.google.android.googlequicksearchbox.SearchActivity"
        options.automation_name = "UiAutomator2"
        options.no_reset = True
        
        # Additional recommended options for stability
        options.new_command_timeout = 300
        options.auto_grant_permissions = True

        try:
            self.driver = webdriver.Remote(
                command_executor=self.appium_server_url,
                options=options
            )
            self.driver.implicitly_wait(10)
            print("[INFO] Appium driver initialized successfully.")
        except Exception as e:
            print(f"[ERROR] Failed to initialize Appium driver: {e}")
            raise

    def execute_command_text(self, command, timeout=15):
        """
        Execute a voice command simulation via the Native Google Assistant Overlay.
        
        Updated logic: Now explicitly clicks the 'Send' button icon if available,
        which is more reliable than KeyCode 66 (Enter) for phone numbers.
        
        Args:
            command (str): The text command to execute.
            timeout (int): Max wait time for UI elements.
            
        Returns:
            bool: True if the command was submitted successfully, False otherwise.
        """
        try:
            print(f"[ACTION] Triggering Native Google Assistant (KeyCode 219)...")
            self.driver.press_keycode(219)
            time.sleep(1) 

            print(f"[ACTION] Switching to Keyboard Mode...")
            
            # Click the Keyboard Switch Icon
            keyboard_switch = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((
                    AppiumBy.ID, 
                    "com.google.android.googlequicksearchbox:id/assistant_right_icon"
                ))
            )
            keyboard_switch.click()
            time.sleep(1)

            print(f"[ACTION] Inputting Command...")

            # Type into the Assistant Input Field
            input_field = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((
                    AppiumBy.ID, 
                    "com.google.android.googlequicksearchbox:id/assistant_keyboard_input_text"
                ))
            )
            
            input_field.clear()
            input_field.send_keys(command)
            print(f"[INFO] Typed: '{command}'")
            time.sleep(1)
            
            # --- FIX: SUBMIT STRATEGY (Send Button > Enter Key) ---
            print("[ACTION] Attempting to submit command...")
            
            try:
                # Priority 1: Try to click the specific "Send" arrow button
                # This appears next to the text box when text is entered
                send_button = self.driver.find_element(
                    AppiumBy.ID, 
                    "com.google.android.googlequicksearchbox:id/assistant_keyboard_send_button"
                )
                send_button.click()
                print("[INFO] Clicked 'Send' button icon.")
            except NoSuchElementException:
                # Priority 2: Fallback to physical Enter key if button not found
                print("[WARNING] Send button not found. Fallback to Enter Key (66).")
                self.driver.press_keycode(66)
            
            print(f"[INFO] Command Submitted. Waiting for AI response...")
            
            # Give Google time to process and speak/show result
            time.sleep(5)
            
            return True

        except Exception as e:
            print(f"[ERROR] Failed to execute Assistant command: {e}")
            return False

    def check_result(self, expected_keyword, timeout=10):
        """
        Check if the expected keyword exists in the screen response.
        Scrapes all TextView elements and performs case-insensitive search.
        
        Args:
            expected_keyword (str): The keyword to search for in the response
            timeout (int): Maximum wait time for elements (default: 10 seconds)
            
        Returns:
            bool: True if expected_keyword is found (case-insensitive), False otherwise
        """
        try:
            # Wait a moment for the response to fully load
            time.sleep(2)
            
            # Find all TextView elements on the screen
            text_views = self.driver.find_elements(
                AppiumBy.CLASS_NAME, 
                "android.widget.TextView"
            )
            
            # Collect all text from TextViews
            screen_text = ""
            for text_view in text_views:
                try:
                    text = text_view.text
                    if text:
                        screen_text += text + " "
                except Exception:
                    # Skip elements that can't be read
                    continue
            
            print(f"[DEBUG] Screen text collected: {screen_text[:200]}...")
            
            # Perform case-insensitive search for the expected keyword
            if expected_keyword.lower() in screen_text.lower():
                print(f"[INFO] Found expected keyword: '{expected_keyword}'")
                return True
            else:
                print(f"[WARNING] Expected keyword '{expected_keyword}' NOT found in screen text.")
                return False
                
        except Exception as e:
            print(f"[ERROR] Failed to check result: {e}")
            return False

    def go_back(self):
        """
        Press the back button to return to the previous screen.
        """
        try:
            self.driver.press_keycode(4)  # Android KEYCODE_BACK
            time.sleep(1)
            print("[INFO] Pressed back button.")
        except Exception as e:
            print(f"[ERROR] Failed to go back: {e}")

    def take_screenshot(self, filename):
        """
        Take a screenshot and save it to the specified file.
        
        Args:
            filename (str): Path to save the screenshot
        """
        try:
            self.driver.save_screenshot(filename)
            print(f"[INFO] Screenshot saved: {filename}")
        except Exception as e:
            print(f"[ERROR] Failed to take screenshot: {e}")

    def quit(self):
        """
        Close the Appium driver and end the session.
        """
        try:
            if self.driver:
                self.driver.quit()
                print("[INFO] Appium driver closed successfully.")
        except Exception as e:
            print(f"[ERROR] Failed to quit driver: {e}")


# For standalone testing
if __name__ == "__main__":
    print("=" * 60)
    print("HomeClient - Google Home/Assistant Automation Client")
    print("=" * 60)
    
    # Example usage
    client = HomeClient()
    
    try:
        # Test a simple command
        if client.execute_command_text("What time is it"):
            result = client.check_result("time")
            print(f"Test Result: {'PASS' if result else 'FAIL'}")
    finally:
        client.quit()
