import os
import shutil

# Temp folders created by other scripts
TEMP_FOLDERS = [
    "temp_generated",
    "temp_categorized_data.json",
    "temp_images_map.json",
    "temp_scraped_data.json"
]

CONTENT_FOLDERS = [
    "content/daily/",
    "content/explainers/",
    "content/categories/",
    "content/platforms/"
]

# -------------------------------------------------------
# Ensure content folders are clean + valid
# -------------------------------------------------------

def ensure_structure():
    print("▶ Ensuring final folder structure…")

    for folder in CONTENT_FOLDERS:
        os.makedirs(folder, exist_ok=True)

    print("✔ Folder structure OK.")


# -------------------------------------------------------
# Clean ALL temporary files
# -------------------------------------------------------

def clean_temp():
    print("▶ Cleaning temporary files…")

    for path in TEMP_FOLDERS:

        # Delete folders
        if os.path.isdir(path):
            try:
                shutil.rmtree(path)
                print(f"✔ Removed folder: {path}")
            except:
                print(f"⚠ Failed to remove folder: {path}")

        # Delete files
        elif os.path.isfile(path):
            try:
                os.remove(path)
                print(f"✔ Removed file: {path}")
            except:
                print(f"⚠ Failed to remove file: {path}")

    print("✔ All temp cleaned.")


# -------------------------------------------------------
# RUN PUBLISH LOGIC
# -------------------------------------------------------

def run_publish():
    print("\n📦 Finalizing publish step…\n")

    ensure_structure()
    clean_temp()

    print("\n🎉 PUBLISH COMPLETE!")
    print("Your ViralVerse content is now production-ready.\n")


if __name__ == "__main__":
    run_publish()
