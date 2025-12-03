import os
import random
import logging
import schedule
import time
from dotenv import load_dotenv
from pathlib import Path
from io import BytesIO
from PIL import Image
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from datetime import datetime, timedelta

load_dotenv()

logging.basicConfig(
    format="{asctime} - {levelname} - {message}",
    style = "{",
    datefmt = "%Y-%m-%d %H:%M",
    level=logging.INFO
)

logger = logging.getLogger(__name__)

file_handler = logging.FileHandler("latest.log", encoding="utf-8", mode="a")
file_handler.setFormatter(logging.Formatter("{asctime} - {levelname} - {message}", style="{", datefmt="%Y-%m-%d %H:%M"))
logger.addHandler(file_handler)

IMAGES_FOLDER = "./images"
ROTATION_INTERVAL_HOURS = 1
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

def transform_image(image_path, target_size=512):
    with Image.open(image_path) as img:
        if img.mode != "RGB":
            img = img.convert("RGB")

        width, height = img.size

        if width > height:
            left = (width - height) // 2
            img = img.crop((left, 0, left + height, height))
        elif height > width:
            top = (height - width) // 2
            img = img.crop((0, top, width, top + width))

        img = img.resize((target_size, target_size), Image.Resampling.LANCZOS)

        output = BytesIO()
        img.save(output, format="JPEG", quality=100)
        img_bytes = output.getvalue()

        return img_bytes

def update_slack_profile_picture(token, image_bytes):
    client = WebClient(token=token)

    try:
        response = client.users_setPhoto(
            image=image_bytes
        )
        logger.info("Success!")
        return response
    except SlackApiError as e:
        logger.error(e)
        raise

def rotate_pfp():
    try:
        image_path = get_random_image(IMAGES_FOLDER)
        logger.info(f"Selected: {image_path.name}")

        image_bytes = transform_image(image_path, TARGET_SIZE)
        size_kb = len(image_bytes) / 1024
        logger.info(f"Processed image: {size_kb:.1f}KB")

        update_slack_profile_picture(SLACK_USER_TOKEN, image_bytes)

    except Exception as e:
        logger.error(e)

    next_run = datetime.now() + timedelta(hours=ROTATION_INTERVAL_HOURS)
    logger.info(f"Next rotation scheduled at {next_run.strftime("%Y-%m-%d %H:%M")}")

def main():
    rotate_pfp()

    schedule.every(ROTATION_INTERVAL_HOURS).hours.do(rotate_pfp)

    try:
        while True:
            schedule.run_pending()
            time.sleep(6)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
