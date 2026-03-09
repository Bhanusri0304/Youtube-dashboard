import pandas as pd
from youtube_api import get_youtube_service


def get_channel_data(channel_id):
    """
    Fetch full channel details from YouTube API
    """

    youtube = get_youtube_service()

    request = youtube.channels().list(
        part="snippet,statistics,contentDetails",
        id=channel_id
    )

    response = request.execute()

    if "items" not in response or len(response["items"]) == 0:
        raise ValueError("❌ Invalid Channel ID or Channel not found!")

    item = response["items"][0]

    snippet = item["snippet"]
    stats = item["statistics"]

    data = {
        "channel_id": channel_id,
        "channel_name": snippet.get("title", "N/A"),
        "description": snippet.get("description", "N/A"),
        "subscribers": int(stats.get("subscriberCount", 0)),
        "total_videos": int(stats.get("videoCount", 0)),
        "total_views": int(stats.get("viewCount", 0)),
        "created_date": snippet.get("publishedAt", "N/A"),
        "thumbnail_url": snippet["thumbnails"]["high"]["url"]
    }

    return data
