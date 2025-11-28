import requests
import feedparser
from bs4 import BeautifulSoup
import json
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE_OUTPUT = "temp_scraped_data.json"

def save_json(data):
    with open(BASE_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------
# YOUTUBE TRENDING (NO API – YT-DLP SIMPLIFIED SCRAPER)
# ---------------------------------------------------------------

def scrape_youtube():
    print("▶ Scraping YouTube trending…")
    url = "https://www.youtube.com/feed/trending"

    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "lxml")

    results = []

    for video in soup.select("a.yt-simple-endpoint.style-scope.ytd-video-renderer"):
        title = video.get("title")
        link = "https://www.youtube.com" + video.get("href")

        if not title or "shorts" in link:
            continue

        results.append({
            "title": title,
            "link": link,
            "platform": "youtube",
            "views": 0,
            "likes": 0,
            "comments": 0,
            "category": "entertainment"
        })

        if len(results) >= 10:
            break

    return results


# ---------------------------------------------------------------
# REDDIT TOP POSTS (FREE RSS)
# ---------------------------------------------------------------

def scrape_reddit():
    print("▶ Scraping Reddit Top (day)…")
    feed = feedparser.parse("https://www.reddit.com/r/all/top/.rss?sort=top&t=day")

    results = []
    for entry in feed.entries[:10]:
        results.append({
            "title": entry.title,
            "link": entry.link,
            "platform": "reddit",
            "views": 0,
            "likes": 0,
            "comments": 0,
            "category": "viral"
        })
    return results


# ---------------------------------------------------------------
# TWITTER TRENDING (USING NITTER)
# ---------------------------------------------------------------

def scrape_twitter():
    print("▶ Scraping Twitter (Nitter)…")
    url = "https://nitter.net/i/trends"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})

    soup = BeautifulSoup(r.text, "lxml")
    results = []

    for item in soup.select("ol.trend-item li a")[:10]:
        results.append({
            "title": item.text.strip(),
            "link": "https://twitter.com/search?q=" + item.text.strip(),
            "platform": "twitter",
            "views": 0,
            "likes": 0,
            "comments": 0,
            "category": "viral"
        })
    return results


# ---------------------------------------------------------------
# SELENIUM SETUP (FOR INSTAGRAM, FACEBOOK, SNAPCHAT)
# ---------------------------------------------------------------

def start_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--window-size=1366,768")
    driver = webdriver.Chrome(options=chrome_options)
    return driver


# ---------------------------------------------------------------
# INSTAGRAM TRENDING (PUBLIC EXPLORE)
# ---------------------------------------------------------------

def scrape_instagram():
    print("▶ Scraping Instagram Explore…")

    driver = start_driver()
    driver.get("https://www.instagram.com/explore/")
    time.sleep(4)

    results = []
    posts = driver.find_elements(By.CSS_SELECTOR, "a[href*='/reel/']")

    for p in posts[:10]:
        link = p.get_attribute("href")
        results.append({
            "title": "Instagram Reel",
            "link": link,
            "platform": "instagram",
            "views": 0,
            "likes": 0,
            "comments": 0,
            "category": "entertainment"
        })

    driver.quit()
    return results


# ---------------------------------------------------------------
# SNAPCHAT SPOTLIGHT
# ---------------------------------------------------------------

def scrape_snapchat():
    print("▶ Scraping Snapchat Spotlight…")
    driver = start_driver()
    driver.get("https://spotlight.snapchat.com/")
    time.sleep(5)

    results = []

    cards = driver.find_elements(By.CSS_SELECTOR, ".SpotlightTile")
    for c in cards[:10]:
        try:
            link = c.get_attribute("href") or ""
            results.append({
                "title": "Snap Spotlight Video",
                "link": link,
                "platform": "snapchat",
                "views": 0,
                "likes": 0,
                "comments": 0,
                "category": "viral"
            })
        except:
            continue

    driver.quit()
    return results


# ---------------------------------------------------------------
# FACEBOOK TRENDING REELS (MOBILE SITE)
# ---------------------------------------------------------------

def scrape_facebook():
    print("▶ Scraping Facebook Reels Trending…")
    driver = start_driver()
    driver.get("https://m.facebook.com/reels/trending/")
    time.sleep(5)

    results = []
    reels = driver.find_elements(By.CSS_SELECTOR, "a[href*='/reel/']")

    for r in reels[:10]:
        link = r.get_attribute("href")
        results.append({
            "title": "Facebook Reel",
            "link": link,
            "platform": "facebook",
            "views": 0,
            "likes": 0,
            "comments": 0,
            "category": "entertainment"
        })

    driver.quit()
    return results


# ---------------------------------------------------------------
# RUN ALL SCRAPERS
# ---------------------------------------------------------------

def run_all_scrapers():
    all_results = []

    try:
        all_results += scrape_youtube()
    except:
        print("⚠ YouTube failed")

    try:
        all_results += scrape_reddit()
    except:
        print("⚠ Reddit failed")

    try:
        all_results += scrape_twitter()
    except:
        print("⚠ Twitter failed")

    try:
        all_results += scrape_instagram()
    except:
        print("⚠ Instagram failed")

    try:
        all_results += scrape_snapchat()
    except:
        print("⚠ Snapchat failed")

    try:
        all_results += scrape_facebook()
    except:
        print("⚠ Facebook failed")

    save_json(all_results)
    print("\n✔ SCRAPING COMPLETE → Saved:", BASE_OUTPUT)


if __name__ == "__main__":
    run_all_scrapers()
