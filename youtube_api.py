from googleapiclient.discovery import build
import os
from dotenv import load_dotenv

# Load API key
load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")


def get_youtube_service():
    """
    Creates YouTube API client
    """
    youtube = build(
        "youtube",
        "v3",
        developerKey=API_KEY
    )

    return youtube