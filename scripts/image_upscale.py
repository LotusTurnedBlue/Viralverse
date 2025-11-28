import os
import json
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from slugify import slugify
from datetime import datetime

INPUT_FILE = "temp_categorized_data.json"
OUT_DIR = "public/images/"

# Ensure base directory exists
os.makedirs(OUT_DIR, exist_ok=True)


# ---------------------------------------------------------
# DOWNLOAD IMAGE OR CREATE FALLBACK 1200px IMAGE
# ---------------------------------------------------------

def download_or_fallback(title, link):
    # Try to download a real thumbnail from YouTube, FB, IG etc.
    img_data = None

    # Try YouTube thumbnail
    if "youtube.com" in link or "youtu.be" in link:
        # Extract YouTube ID
        if "v=" in link:
            video_id = link.split("v=")[-1].split("&")[0]
        else:
            video_id = link.split("/")[-1]

        yt_thumb = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
        try:
            r = requests.get(yt_thumb)
            if r.status_code == 200:
                img_data = r.content
        except:
            pass

    # If still no image → create fallback
    if img_data is None:
        print("⚠ No thumbnail found → Creating fallback image.")

        # Create 1200 x 675 fallback image
        img = Image.new("RGB", (1200, 675), color=(30, 30, 30))
        draw = ImageDraw.Draw(img)

        # Load font
        try:
            font = ImageFont.truetype("arial.ttf", 48)
        except:
            font = ImageFont.load_default()

        txt = title[:40] + "..."

        # Use textbbox (correct for new Pillow)
        bbox = draw.textbbox((0, 0), txt, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]

        draw.text(
            ((1200 - w) / 2, (675 - h) / 2),
            txt,
            fill=(255, 255, 255),
            font=font
        )

        # Save to BytesIO
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return buf.getvalue()

    return img_data


# ---------------------------------------------------------
# PROCESS EVERY TREND ITEM & MAKE 1200px IMAGES
# ---------------------------------------------------------

def process_images():
    print("▶ Generating 1200px images…")

    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("✖ temp_categorized_data.json missing")
        return

    today = datetime.now().strftime("%Y-%m-%d")
    day_folder = OUT_DIR + today + "/"

    os.makedirs(day_folder, exist_ok=True)

    images_map = {}

    for item in data:
        title = item["title"]
        link = item["link"]
        slug = slugify(title)[:50]

        out_path = f"{day_folder}{slug}.jpg"

        # Download or create fallback
        raw = download_or_fallback(title, link)

        # Process with Pillow → upscale to 1200px width
        try:
            img = Image.open(BytesIO(raw)).convert("RGB")

            # Resize upscale (maintain aspect ratio)
            width = 1200
            w_percent = (width / float(img.size[0]))
            h_size = int((float(img.size[1]) * float(w_percent)))
            img = img.resize((width, h_size), Image.LANCZOS)

            # Save optimized JPEG
            img.save(out_path, format="JPEG", quality=85)

            images_map[title] = out_path.replace("public", "")
            print("✔ Image saved:", out_path)

        except Exception as e:
            print("✖ Image failed for:", title, "\nError:", e)

    # Store final map
    with open("temp_images_map.json", "w", encoding="utf-8") as f:
        json.dump(images_map, f, indent=2, ensure_ascii=False)

    print("\n🎉 1200px image generation complete.")
    print("Saved:", "temp_images_map.json")


if __name__ == "__main__":
    process_images()
