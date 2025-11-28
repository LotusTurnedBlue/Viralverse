import json
import subprocess
import os
from datetime import datetime
from slugify import slugify

INPUT_FILE = "temp_categorized_data.json"

# Output folders for AI-generated markdown content
OUT_DAILY = "temp_generated/daily/"
OUT_EXPLAINERS = "temp_generated/explainers/"
OUT_PLATFORM = "temp_generated/platforms/"
OUT_CATEGORIES = "temp_generated/categories/"

os.makedirs(OUT_DAILY, exist_ok=True)
os.makedirs(OUT_EXPLAINERS, exist_ok=True)
os.makedirs(OUT_PLATFORM, exist_ok=True)
os.makedirs(OUT_CATEGORIES, exist_ok=True)

# ----------------------------------------------------
# Helper to talk to OLLAMA (local LLM)
# ----------------------------------------------------

def ask_ollama(prompt, model="llama3.1"):
    print("🤖 Running AI model…")

    process = subprocess.Popen(
        ["ollama", "run", model],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    out, err = process.communicate(prompt)
    return out.strip()


# ----------------------------------------------------
# Load categorized scraped data
# ----------------------------------------------------

def load_data():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------
# AI Prompt Templates
# ----------------------------------------------------

def prompt_daily(trends):
    text = "\n\n".join(
        [f"{i+1}. {item['title']} ({item['platform']}) — {item['link']}" for i, item in enumerate(trends)]
    )

    return f"""
You are ViralVerse AI.

Write the **Daily Viral Highlights** for yesterday.

LANGUAGE STYLE:
- English main
- Slight Hinglish flavor for reactions
- Very readable
- Google Discover friendly

CONTENT REQUIREMENTS:
- Title
- 60-word intro
- Top 10 Viral Moments section
- For each:
  • bold title  
  • platform  
  • why it went viral (Hinglish reactions)  
  • unique rewrite (150 words each)  
- Ending “What may trend tomorrow?”

RAW TRENDS:
{text}

Write in clean MARKDOWN format.
"""


def prompt_explainer(item):
    return f"""
You are ViralVerse AI.

Write a full **Explainer Article**.

Article: "{item['title']}"
Platform: {item['platform']}
Link: {item['link']}

STYLE:
- English main
- Hinglish friendly tone
- Youthful
- Discover-optimized

SECTIONS REQUIRED:
1. Hook headline
2. What happened?
3. Why it went viral?
4. Emotional reactions in Hindi+English
5. Summary (50–70 words)

Write 300–350 words in MARKDOWN.
"""


def prompt_category(cat, items):
    t = "\n".join([f"- {it['title']} ({it['platform']})" for it in items])

    return f"""
Write a **Category Viral Summary** for category: {cat}

Language: English + light Hinglish
Length: 400–500 words
Add:
- Category intro
- Key viral moments
- Why each trended
- Social reactions summary
- Closing note

Here are yesterday's {cat} items:
{t}

Write in MARKDOWN.
"""


def prompt_platform(platform, items):
    t = "\n".join([f"- {it['title']}" for it in items])

    return f"""
Write a **Platform Viral Summary** for: {platform.upper()}

Language: English + Hinglish
Length: 350–450 words
Include:
- Platform intro
- Top moments
- Why they trended
- Social reactions

Items:
{t}

Write in MARKDOWN.
"""


# ----------------------------------------------------
# GENERATE DAILY HIGHLIGHTS
# ----------------------------------------------------

def generate_daily(trends):
    print("▶ Generating Daily Viral Highlights...")

    prompt = prompt_daily(trends)
    md = ask_ollama(prompt)

    today = datetime.now().strftime("%Y-%m-%d")
    slug = f"{today}-daily-viral-highlights"
    out_file = f"{OUT_DAILY}{slug}.md"

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(md)

    print("✔ Daily Highlights saved:", out_file)


# ----------------------------------------------------
# GENERATE EXPLAINERS (Top 3)
# ----------------------------------------------------

def generate_explainers(trends):
    print("▶ Generating Explainers...")

    for item in trends[:3]:
        prompt = prompt_explainer(item)
        md = ask_ollama(prompt)

        slug = slugify(item["title"])[:60]
        out_file = f"{OUT_EXPLAINERS}{slug}.md"

        with open(out_file, "w", encoding="utf-8") as f:
            f.write(md)

        print("✔ Explainer created:", out_file)


# ----------------------------------------------------
# GENERATE CATEGORY PAGES
# ----------------------------------------------------

def generate_categories(data):
    print("▶ Generating Category Pages...")

    categories = {}

    for item in data:
        cat = item["category"]
        categories.setdefault(cat, []).append(item)

    for cat, items in categories.items():
        prompt = prompt_category(cat, items)
        md = ask_ollama(prompt)

        out_file = f"{OUT_CATEGORIES}{cat}.md"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(md)

        print("✔ Category page:", out_file)


# ----------------------------------------------------
# GENERATE PLATFORM PAGES
# ----------------------------------------------------

def generate_platforms(data):
    print("▶ Generating Platform Pages...")

    platforms = {}

    for item in data:
        p = item["platform"]
        platforms.setdefault(p, []).append(item)

    for p, items in platforms.items():
        prompt = prompt_platform(p, items)
        md = ask_ollama(prompt)

        out_file = f"{OUT_PLATFORM}{p}.md"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(md)

        print("✔ Platform page:", out_file)


# ----------------------------------------------------
# MAIN PIPELINE
# ----------------------------------------------------

def run_generation():
    print("📌 Loading categorized data...")
    data = load_data()

    # pick top 10 for daily highlights
    top10 = data[:10]

    generate_daily(top10)
    generate_explainers(top10)
    generate_categories(data)
    generate_platforms(data)

    print("\n🎉 AI content generation DONE!\n")


if __name__ == "__main__":
    run_generation()
