import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class ProtectionBypasser:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def is_final_destination(self, url):
        # Add more hosts as needed
        hosts = ["drive.google.com", "mega.nz", "mediafire.com", "1fichier.com", "gofile.io", "dropbox.com"]
        return any(h in url for h in hosts)

    def handle_tabs(self):
        """
        Switches to the newest tab.
        """
        if len(self.driver.window_handles) > 1:
            self.driver.switch_to.window(self.driver.window_handles[-1])

    def find_and_click_next_step(self):
        """
        Looks for common 'next step' buttons: Verify, Continue, Get Link.
        """
        # Keywords sorted roughly by priority/likelihood
        keywords = [
            "fast server", "all episodes batch", # Specific from user example
            "verify", "click here to continue", "continue", "go to download",
            "get link", "i am not a robot", "click here", "download"
        ]

        # 1. Try to find buttons by text
        for kw in keywords:
            # Case insensitive search
            xpath = f"//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{kw}')]"
            try:
                elements = self.driver.find_elements(By.XPATH, xpath)
                for el in elements:
                    if el.is_displayed() and el.is_enabled():
                        # Highlight for debugging (optional)
                        # self.driver.execute_script("arguments[0].style.border='3px solid red'", el)

                        try:
                            # Scroll to it
                            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
                            time.sleep(1)

                            # Attempt click
                            # We use JS click often because these buttons are overlaid with ads
                            self.driver.execute_script("arguments[0].click();", el)
                            logging.info(f"Clicked button/link with text: '{kw}'")
                            return True
                        except Exception as e:
                            logging.warning(f"Failed to click '{kw}': {e}")
            except:
                continue

        return False

    def resolve_specific_patterns(self):
        """
        Handles specific known patterns like the 'pepe' link from the user's example.
        """
        try:
            # Look for links containing specific redirection patterns
            # The user mentioned 'tech.unblockedgames.world/?go=pepe-'
            links = self.driver.find_elements(By.TAG_NAME, 'a')
            for link in links:
                href = link.get_attribute('href')
                if href and ("?go=pepe-" in href or "unblockedgames" in href):
                    logging.info(f"Found specific pattern link: {href}")
                    self.driver.get(href)
                    return True
        except:
            pass
        return False

    def bypass(self, start_url):
        logging.info(f"Starting bypass for: {start_url}")
        try:
            self.driver.get(start_url)
        except Exception as e:
            logging.error(f"Failed to load start URL: {e}")
            return None

        # Limit the depth of the chain
        max_steps = 15

        for step in range(max_steps):
            time.sleep(3) # Wait for load/redirects
            self.handle_tabs()

            current_url = self.driver.current_url
            logging.info(f"[Step {step+1}] Current URL: {current_url}")

            if self.is_final_destination(current_url):
                logging.info(f"✅ Reached final destination: {current_url}")
                return current_url

            # Check for specific patterns (resolving hidden links)
            if self.resolve_specific_patterns():
                continue

            # Check for generic "Next" buttons
            clicked = self.find_and_click_next_step()

            if not clicked:
                logging.info("No obvious button found. Waiting 5s in case of timer...")
                time.sleep(5)
                # Check again after wait
                if not self.find_and_click_next_step():
                    logging.info("Still nothing found. Checking if we are stuck.")

        logging.warning("❌ Max steps reached without finding final link.")
        return None
