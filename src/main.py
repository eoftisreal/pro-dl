import argparse
import logging
import sys
from src.browser import get_driver
from src.scanner import find_download_candidates
from src.bypass import ProtectionBypasser

def main():
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    parser = argparse.ArgumentParser(description="Universal Download Link Extractor")
    parser.add_argument("url", help="The target URL to scan")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--no-headless", action="store_false", dest="headless", help="Run in headed mode")
    parser.set_defaults(headless=True)

    args = parser.parse_args()

    logging.info(f"Starting scan for: {args.url}")

    driver = get_driver(headless=args.headless)

    try:
        driver.get(args.url)

        # 1. Scan for candidates
        candidates = find_download_candidates(driver)

        if not candidates:
            logging.warning("No download candidates found.")
            # If the URL itself IS the protection link (e.g. user pasted the intermediate link)
            # we should try to bypass it directly.
            logging.info("Trying to treat the input URL as a direct protection link...")
            bypasser = ProtectionBypasser(driver)
            final_link = bypasser.bypass(args.url)
            if final_link:
                print(f"🎯 FINAL LINK: {final_link}")
            return

        logging.info(f"Found {len(candidates)} candidates. Processing top results...")

        # 2. Process candidates
        bypasser = ProtectionBypasser(driver)
        results = []

        # Limit to top 3 to avoid infinite loops on junk links
        for url, score in candidates[:3]:
            logging.info(f"Processing candidate (Score: {score}): {url}")
            try:
                final_link = bypasser.bypass(url)
                if final_link:
                    results.append(final_link)
                    print(f"🎯 FINAL LINK: {final_link}")
                else:
                    logging.warning(f"Failed to resolve: {url}")
            except Exception as e:
                logging.error(f"Error processing candidate {url}: {e}")

    except Exception as e:
        logging.error(f"An error occurred: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
