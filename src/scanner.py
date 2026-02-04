import logging
from selenium.webdriver.common.by import By

# Keywords that suggest a download button/link
POSITIVE_KEYWORDS = [
    "download", "1080p", "720p", "480p", "get link", "go to", "continue",
    "verify", "drive", "mega", "cloud", "fast server", "batch"
]

# Keywords that suggest it's NOT what we want (navigation, login, etc)
NEGATIVE_KEYWORDS = [
    "login", "register", "sign up", "home", "contact", "about", "dmca",
    "facebook", "twitter", "telegram", "whatsapp"
]

def score_element(element):
    score = 0
    try:
        text = element.text.lower()
        href = element.get_attribute("href")
        class_name = element.get_attribute("class").lower()

        # If no href, it might be a JS button, but let's prioritize direct links for now
        if not href or href == "#" or href.startswith("javascript"):
            return -1

        href_lower = href.lower()

        # Check text
        for kw in POSITIVE_KEYWORDS:
            if kw in text:
                score += 10

        # Check class
        if "btn" in class_name or "button" in class_name or "download" in class_name:
            score += 5

        # Check href content
        if "drive.google" in href_lower or "mega.nz" in href_lower:
            score += 20 # High value target

        # Check negative keywords
        for kw in NEGATIVE_KEYWORDS:
            if kw in text or kw in href_lower:
                score -= 20

    except Exception:
        return -1

    return score

def find_download_candidates(driver):
    """
    Scans the current page for potential download links.
    Returns a list of (url, score) tuples, sorted by score descending.
    """
    candidates = []

    # Find all <a> tags
    try:
        elements = driver.find_elements(By.TAG_NAME, "a")
        logging.info(f"Found {len(elements)} links on the page.")

        for el in elements:
            score = score_element(el)
            if score > 0:
                try:
                    url = el.get_attribute("href")
                    if url:
                        # Normalize URL/Text for logging if needed
                        candidates.append((url, score))
                except:
                    continue
    except Exception as e:
        logging.error(f"Error finding elements: {e}")

    # Sort by score
    candidates.sort(key=lambda x: x[1], reverse=True)

    # Deduplicate while preserving order
    seen = set()
    unique_candidates = []
    for url, score in candidates:
        if url not in seen:
            seen.add(url)
            unique_candidates.append((url, score))

    return unique_candidates
