from bs4 import BeautifulSoup
from datetime import date,timedelta
import requests
import textwrap
import json
import sys
import time
import os
from urllib.parse import urljoin, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Upgrade-Insecure-Requests": "1",
    "Connection": "keep-alive",
    "Referer": "https://www.animenewsnetwork.com/",
}

def get_with_retry(url, retries=5):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=headers, timeout=20)
            if response.status_code < 500 and response.status_code != 429:
                return response
            print(f"request failed ({attempt}/{retries}): {url} -> HTTP {response.status_code}")
        except requests.RequestException as e:
            print(f"request failed ({attempt}/{retries}): {url} -> {type(e).__name__}")
        if attempt < retries:
            time.sleep(2 * attempt)
    return None

def fetch_link_and_time():
    dict = {}
    response = get_with_retry("https://www.animenewsnetwork.com/")
    if response is None:
        sys.exit("ANN requests failed after retries")
    if response.status_code >= 300:
        print("ANN requests failed, status code:", response.status_code)
        try:
            check_IP = requests.get("http://ip-api.com/json/?fields=query,country,isp,hosting",timeout=10)
            data_IP = check_IP.json()
            if data_IP["country"] == "China":
                print("failure is caused by visit from restricted area probably")
            if data_IP["hosting"] == True:
                print("failure is caused by using data center IP probably")
        except Exception as e:
            print("ip check failed:", e)
        sys.exit("Program exits")
    elif 200 <= response.status_code < 300:
        content = response.text
        print("connection of article fetching succeeded, status_code:", response.status_code)

        soup = BeautifulSoup(content, "html.parser")
        all_link_wraps = soup.find_all("div", class_="wrap") 
        for link_wrap in all_link_wraps:
            a_tag = link_wrap.select_one("h3 a[href]")
            time_tag = link_wrap.select_one(".byline time[datetime]")
            if a_tag is None or time_tag is None:
                print("article link or date missing, skip")
                continue
            link = a_tag.get("href", "").strip()
            times = time_tag.get("datetime", "").strip()
            if not link or not times:
                print("empty article link or date, skip")
                continue
            original_link = urljoin(response.url, link)
            parsed_link = urlparse(original_link)
            if parsed_link.scheme != "https" or parsed_link.hostname != "www.animenewsnetwork.com":
                continue
            try:
                original_times = date.fromisoformat(times.split("T", 1)[0]).isoformat()
            except ValueError:
                print("invalid article date, skip:", original_link)
                continue
            dict[original_link] = original_times
    return dict

def fetch_news_article(link):
    headline_and_article = []
    response = get_with_retry(link)
    if response is None or response.status_code >= 300:
        if response is not None:
            print("connection of article fetching failed, status_code:", response.status_code)
        return []
    elif 200 <= response.status_code < 300:
        content = response.text
        soup = BeautifulSoup(content,"html.parser")
        article_blocks = soup.select("div.meat")
        h1 = soup.find("h1", id="page_header")
        if not article_blocks or h1 is None:
            print("article title or content missing:", link)
            return []
        article = " ".join(block.get_text(separator=" ", strip=True) for block in article_blocks).strip()
        title = h1.get_text(" ", strip=True).removeprefix("News ").strip()
        if not article or not title:
            print("empty article title or content:", link)
            return []
        return [article, title]


if __name__ == "__main__":
    today = date.today()
    three_days_ago = today - timedelta(days=3)

    dict = fetch_link_and_time()
    my_json = []

    lst_link = list(dict.keys())
    lst_time = list(dict.values())

    for i in range (len(lst_link)):
        if urlparse(lst_link[i]).path.startswith("/news/"):
            article_date = date.fromisoformat(lst_time[i])
            if three_days_ago <= article_date <= today:
                headline_and_article = fetch_news_article(lst_link[i])
                if len(headline_and_article) < 2:
                    print("article content missing, skip:", lst_link[i])
                    continue
                my_dict = {"URL": lst_link[i], "Date": lst_time[i], "Title": headline_and_article[1], "Content": headline_and_article[0]}
                my_json.append(my_dict)

    if len(my_json) < 1:
        sys.exit("program failed: no valid news fetched")

    with open(os.path.join(BASE_DIR, 'ANN_news_data.json'), 'w', encoding='utf-8') as myFile:
        json.dump( my_json , myFile, ensure_ascii = False, indent=2)
    print("install", len(my_json) ,"pieces of news to ANN_news_data.json")
