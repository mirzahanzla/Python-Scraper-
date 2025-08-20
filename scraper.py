import time
import json
import random
import pandas as pd
from curl_cffi import requests
from bs4 import BeautifulSoup

#Required headers (Walmart block na kare)
HEADERS = {
    "sec-ch-ua-platform": '"Windows"',
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0",
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,/;q=0.8,application/signed-exchange;v=b3;q=0.7",
}

# Walmart URLs & SKUs
URLS = [
    "https://www.walmart.com/search?q=10450893",
    "https://www.walmart.com/search?q=15754233",
    "https://www.walmart.com/search?q=15570903",
    "https://www.walmart.com/search?q=10450909",
    "https://www.walmart.com/search?q=10450904",
    "https://www.walmart.com/search?q=317759802",
    "https://www.walmart.com/search?q=10450894",
    "https://www.walmart.com/search?q=10450899",
]

SKUS = ["10450893", "15754233", "15570903", "10450909", "10450904", "317759802", "10450894", "10450899"]

# Agar proxy file hai to load karlo

# Like link for use to proxy  //Yah free aproxy mil ja aa gi is ma different IP ko use kr ky set kr lo
# https://spys.one/en/free-proxy-list/
# https://www.proxy-list.download/
# https://free-proxy-list.net/en/
def load_proxies(file_path="proxies.txt"):
    try:
        with open(file_path, "r") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []

PROXIES = load_proxies()

# Walmart scraper
def scrape_walmart(url, sku):
    proxy = random.choice(PROXIES) if PROXIES else None
    try:
        print(f"Scraping {url} | SKU: {sku}")

        resp = requests.get(
            url,
            headers=HEADERS,
            impersonate="chrome",
            proxies={"http": proxy, "https": proxy} if proxy else None,
            timeout=60,
        )

        if resp.status_code != 200:
            print(f"Failed {url} | Status: {resp.status_code}")
            return []

        soup = BeautifulSoup(resp.text, "lxml")

        # Title
        title_tag = soup.select_one('span[data-automation-id="product-title"]')
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        # Product Link
        link_tag = soup.select_one(f'a[link-identifier="{sku}"]')
        link = "https://www.walmart.com" + link_tag["href"] if link_tag else "N/A"

        # Price
        results = []
        price_divs = soup.select('div[data-automation-id="product-price"]')

        for div in price_divs:
            price_span = div.select_one(".w_iUH7")
            raw_price = price_span.get_text(strip=True) if price_span else "N/A"

            # Price clean
            import re
            cleaned = re.search(r"\$?\d+(\.\d{1,2})?", raw_price)
            final_price = cleaned.group(0) if cleaned else "N/A"

            results.append({
                "Date": pd.Timestamp.now().isoformat(),
                "Title": title,
                "Price": final_price,
                "Link": link
            })

        return results

    except Exception as e:
        print(f" Error: {e}")
        return []

# Main scraper
def run_scraper():
    all_data = []
    for i, url in enumerate(URLS):
        sku = SKUS[i]
        data = scrape_walmart(url, sku)
        all_data.extend(data)
        time.sleep(5)  # delay to avoid blocking

    # Save JSON
    with open("walmart-data.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
    print("Data saved to walmart-data.json")

    # Save CSV
    df = pd.DataFrame(all_data)
    df.to_csv("walmart-data.csv", index=False)
    print("Data saved to walmart-data.csv")

# Run
if __name__ == "__main__":
    run_scraper()
