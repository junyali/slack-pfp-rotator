import os
from dotenv import load_dotenv

load_dotenv()

IMAGES_FOLDER = "./images"
ROTATION_INTERVAL_HOURS = 6
TARGET_SIZE = 512
MAX_FILE_SIZE_MB = 1
SLACK_USER_TOKEN = os.environ["SLACK_USER_TOKEN"]

def main():
    pass

if __name__ == "__main__":
    main()
