import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import schedule
import time
import logging
import os

# ----------------------------
# Configuration
# ----------------------------
URL = "https://books.toscrape.com/"
CSV_FILE = "books_data.csv"

# ----------------------------
# Logging Setup
# ----------------------------
logging.basicConfig(
    filename="scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ----------------------------
# Scraping Function
# ----------------------------
def scrape_data():
    try:
        print("Scraping started...")
        logging.info("Scraping started")

        response = requests.get(URL)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        books = soup.find_all("article", class_="product_pod")

        data = []

        for book in books:
            title = book.h3.a["title"]

            raw_price = book.find("p", class_="price_color").text

            # Remove all non-numeric characters safely
            clean_price = ''.join(c for c in raw_price if c.isdigit() or c == '.')
            price = float(clean_price)

            data.append({
                "Title": title,
                "Price": price,
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        df = pd.DataFrame(data)

        # Write header only if file doesn't exist
        if not os.path.exists(CSV_FILE):
            df.to_csv(CSV_FILE, index=False, encoding="utf-8")
        else:
            df.to_csv(CSV_FILE, mode="a", index=False, header=False, encoding="utf-8")

        print("Data Scraped Successfully!")
        print("-----------------------------")
        logging.info("Data scraped successfully")

    except Exception as e:
        print("Error:", e)
        logging.error(f"Error occurred: {e}")


# ----------------------------
# Scheduler Setup
# ----------------------------

# Run once immediately
scrape_data()

# Run every 5 minutes
schedule.every(5).minutes.do(scrape_data)

print("Scheduler started... Press CTRL+C to stop.")
logging.info("Scheduler started")

while True:
    schedule.run_pending()
    time.sleep(1)