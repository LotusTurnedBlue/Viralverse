import os
import json
from slugify import slugify
from datetime import datetime
import shutil

# Input folders
DAILY_SRC = "temp_generated/daily/"
EXPLAIN_SRC = "temp_generated/explainers/"
CAT_SRC = "temp_generated/categories/"
PLAT_SRC = "temp_generated/platforms/"

# Image map
IMAGE_MAP_FILE = "temp_images_map.json"

# Output folders
OUT_DAILY = "content/daily/"
OUT_EXPLAIN = "content/explainers/"
OUT_CATEGORIES = "content/categories/"
OUT_PLATFORMS = "content/platforms/"

# Ensure directory structure exists
os.makedirs(OUT_DAILY, exist_ok=True)
os.makedirs(OUT_EXPLAIN, exist_ok=True)
os.makedirs(OUT_CATEGORIES, exist_ok=True)
os.makedirs(OUT_PLATFORMS, exist_ok=True)

# -----------------------------------------------------------
# UTIL: Load image map
# -----------------------------------------------------------

def load_image_map():
    try:
        with open(IMAGE_MAP_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        print("⚠ No image map found.")
        return {}

IMAGE_MAP = load_image_map()


# -----------------------------------------------------------
# HELPER: Create Markdown frontmatter
# -----------------------------------------------------------

def make_frontmatter(title, desc, image, category):
    today = datetime.now().strftime("%Y-%m-%d")

    return f"""---
title: "{title}"
description: "{desc}"
pubDate: "{today}"
image: "{image}"
category: "{category}"
---
"""


# -----------------------------------------------------------
# PROCESS DAILY HIGHLIGHTS
# -----------------------------------------------------------

def build_daily_posts():
    print("▶ Building Daily Posts…")

    for filename in os.listdir(DAILY_SRC):
        if not filename.endswith(".md"):
            continue

        with open(DAILY_SRC + filename, "r", encoding="utf-8") as f:
            content = f.read()

        title = "Daily Viral Highlights"
        desc = "Top viral moments across all platforms."
        image = list(IMAGE_MAP.values())[0] if IMAGE_MAP else "/images/default.jpg"

        new_file = OUT_DAILY + filename

        front = make_frontmatter(title, desc, image, "daily")
        with open(new_file, "w", encoding="utf-8") as f:
            f.write(front + "\n" + content)

        print("✔ Daily Post:", new_file)


# -----------------------------------------------------------
# PROCESS EXPLAINERS
# -----------------------------------------------------------

def build_explainers():
    print("▶ Building Explainer Posts…")

    for filename in os.listdir(EXPLAIN_SRC):
        if not filename.endswith(".md"):
            continue

        slug = filename.replace(".md", "")

        # Try to find matching image
        image = "/images/default.jpg"
        for title, img in IMAGE_MAP.items():
            if slugify(title)[:50] in slug:
                image = img
                break

        with open(EXPLAIN_SRC + filename, "r", encoding="utf-8") as f:
            content = f.read()

        title_line = content.split("\n")[0].replace("#", "").strip()
        desc = f"Explainer: {title_line}"

        new_path = OUT_EXPLAIN + filename

        front = make_frontmatter(title_line, desc, image, "explainer")

        with open(new_path, "w", encoding="utf-8") as f:
            f.write(front + "\n" + content)

        print("✔ Explainer:", new_path)


# -----------------------------------------------------------
# PROCESS CATEGORY PAGES
# -----------------------------------------------------------

def build_category_posts():
    print("▶ Building Category Pages…")

    for filename in os.listdir(CAT_SRC):
        if not filename.endswith(".md"):
            continue

        cat = filename.replace(".md", "")
        out_dir = OUT_CATEGORIES + cat + "/"
        os.makedirs(out_dir, exist_ok=True)

        # Load AI page
        with open(CAT_SRC + filename, "r", encoding="utf-8") as f:
            content = f.read()

        # Pick any image from category
        image = "/images/default.jpg"
        for title, img in IMAGE_MAP.items():
            if cat in title.lower():
                image = img
                break

        title = f"{cat.capitalize()} Trending"
        desc = f"Latest viral trends in {cat}, updated daily."

        out_file = out_dir + "index.md"

        front = make_frontmatter(title, desc, image, cat)

        with open(out_file, "w", encoding="utf-8") as f:
            f.write(front + "\n" + content)

        print("✔ Category Page:", out_file)


# -----------------------------------------------------------
# PROCESS PLATFORM PAGES
# -----------------------------------------------------------

def build_platform_posts():
    print("▶ Building Platform Pages…")

    for filename in os.listdir(PLAT_SRC):
        if not filename.endswith(".md"):
            continue

        platform = filename.replace(".md", "")
        out_dir = OUT_PLATFORMS + platform + "/"
        os.makedirs(out_dir, exist_ok=True)

        with open(PLAT_SRC + filename, "r", encoding="utf-8") as f:
            content = f.read()

        image = "/images/default.jpg"
        for title, img in IMAGE_MAP.items():
            if platform in title.lower():
                image = img
                break

        title = f"{platform.capitalize()} Trending"
        desc = f"Trending viral content from {platform}, refreshed daily."

        out_file = out_dir + "index.md"
        front = make_frontmatter(title, desc, image, platform)

        with open(out_file, "w", encoding="utf-8") as f:
            f.write(front + "\n" + content)

        print("✔ Platform Page:", out_file)


# -----------------------------------------------------------
# MAIN BUILD FUNCTIONS
# -----------------------------------------------------------

def run_builder():
    print("\n📌 Building Markdown posts for Astro…\n")

    build_daily_posts()
    build_explainers()
    build_category_posts()
    build_platform_posts()

    print("\n🎉 BUILD COMPLETE — Markdown files ready in /content/")
    print("👉 Next step: publish.py to clean temp files.\n")


if __name__ == "__main__":
    run_builder()
