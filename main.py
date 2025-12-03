import os
import random
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

IMAGES_FOLDER = "./images"
ROTATION_INTERVAL_HOURS = 6
TARGET_SIZE = 512
MAX_FILE_SIZE_MB = 1
SLACK_USER_TOKEN = os.environ["SLACK_USER_TOKEN"]

def get_random_image(folder_path):
    supported_extensions = {".jpg", ".jpeg", ".png"}

    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Image not found at {folder_path}")

    images = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in supported_extensions]

    if not images:
        raise FileNotFoundError(f"No supported images found in {folder_path}")

    return random.choice(images)

def main():
    pass

if __name__ == "__main__":
    main()
