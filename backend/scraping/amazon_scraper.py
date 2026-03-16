import os
import time
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


def scrape_amazon_reviews(product, max_reviews=5):
    print("Starting Amazon scraper...")

    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")

    # ✅ Force webdriver-manager to use local project folder
    os.environ["WDM_LOCAL"] = "1"
    os.environ["WDM_CACHE_DIR"] = os.path.join(os.getcwd(), "drivers")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    try:
        search_url = f"https://www.amazon.in/s?k={product.replace(' ', '+')}"
        driver.get(search_url)
        time.sleep(5)

        first_product = driver.find_element(By.CSS_SELECTOR, "h2 a")
        first_product.click()
        time.sleep(5)

        product_url = driver.current_url
        asin_match = re.search(r"/dp/([A-Z0-9]{10})", product_url)
        if not asin_match:
            print("ASIN not found")
            driver.quit()
            return []

        asin = asin_match.group(1)

        reviews_url = f"https://www.amazon.in/product-reviews/{asin}"
        driver.get(reviews_url)
        time.sleep(5)

        soup = BeautifulSoup(driver.page_source, "html.parser")

        reviews = []
        for r in soup.select("span[data-hook='review-body']"):
            reviews.append(r.get_text(strip=True))
            if len(reviews) >= max_reviews:
                break

        print("Reviews scraped:", reviews)
        driver.quit()
        return reviews

    except Exception as e:
        print("Amazon scraping failed:", e)
        driver.quit()
        return []
