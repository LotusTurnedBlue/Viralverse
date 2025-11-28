import json
import re

INPUT_FILE = "temp_scraped_data.json"
OUTPUT_FILE = "temp_categorized_data.json"

# ------------------------------------------------------------
# CATEGORY KEYWORDS
# ------------------------------------------------------------

CATEGORY_KEYWORDS = {
    "tech": [
        "tech", "technology", "iphone", "apple", "samsung", "android",
        "ai", "robot", "gadget", "review", "unboxing", "launch"
    ],
    "bollywood": [
        "bollywood", "actor", "actress", "movie", "film", "song",
        "salman", "shahrukh", "alia", "ranbir", "deepika", "trailer"
    ],
    "gaming": [
        "game", "gaming", "pubg", "bgmi", "fortnite", "minecraft",
        "valorant", "gta", "esports"
    ],
    "memes": [
        "meme", "funny", "lol", "haha", "comedy", "humor", "roast"
    ],
    "sports": [
        "sports", "match", "highlights", "player", "tournament",
        "goal", "football", "basketball"
    ],
    "cricket": [
        "cricket", "ipl", "cricketer", "virat", "rohit", "ms dhoni",
        "wickets", "india vs", "t20", "odi", "ashes"
    ],
    "fashion": [
        "fashion", "style", "makeup", "dress", "outfit", "beauty",
        "hair", "model"
    ],
    "entertainment": [
        "entertainment", "reel", "tiktok", "dance", "music", "viral video",
        "trend", "fun", "celebrity", "song"
    ],
    "viral": [
        "viral", "trending", "popular", "breaking", "hot", "exploding"
    ]
}

# ------------------------------------------------------------
# CATEGORY DETECTION LOGIC
# ------------------------------------------------------------

def detect_category(text):
    text = text.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return category

    # Fallback
    return "viral"


# ------------------------------------------------------------
# PROCESS SCRAPED DATA
# ------------------------------------------------------------

def categorize_all():
    print("▶ Categorizing scraped data...")

    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("✖ temp_scraped_data.json not found! Run scraper.py first.")
        return

    categorized = []

    for item in data:
        title = item.get("title", "")

        # Detect category based on title
        detected = detect_category(title)

        # Assign category
        item["category"] = detected
        categorized.append(item)

    # Save
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(categorized, f, indent=2, ensure_ascii=False)

    print("✔ Categorization complete →", OUTPUT_FILE)


if __name__ == "__main__":
    categorize_all()
