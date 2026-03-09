import pandas as pd
from youtube_api import get_youtube_service
import time


def get_all_video_data(channel_id, max_videos=None, progress_callback=None):
    """
    Fetch all video data for a channel with progress tracking and error handling.
    
    Args:
        channel_id: YouTube channel ID
        max_videos: Maximum number of videos to fetch (None = all)
        progress_callback: Function to call with progress updates
    """
    youtube = get_youtube_service()

    video_ids = []
    next_page_token = None
    page_count = 0
    
    # Phase 1: Collect video IDs
    while True:
        try:
            page_count += 1
            if progress_callback:
                progress_callback(f"Fetching video IDs... (Page {page_count}, {len(video_ids)} videos found)")
            
            request = youtube.search().list(
                part="id",
                channelId=channel_id,
                maxResults=50,
                order="date",
                type="video",
                pageToken=next_page_token
            )

            response = request.execute()

            for item in response.get("items", []):
                video_ids.append(item["id"]["videoId"])
                
                # Stop if we've reached max_videos
                if max_videos and len(video_ids) >= max_videos:
                    break

            next_page_token = response.get("nextPageToken")

            # Stop conditions
            if not next_page_token or (max_videos and len(video_ids) >= max_videos):
                break
                
            # Small delay to avoid rate limiting
            time.sleep(0.1)
            
        except Exception as e:
            if progress_callback:
                progress_callback(f"Warning: Error on page {page_count}: {str(e)}")
            # Continue with what we have
            break

    if not video_ids:
        return pd.DataFrame(columns=[
            "video_id", "title", "description", "publish_date",
            "duration", "view_count", "like_count",
            "comment_count", "thumbnail_url"
        ])

    # Phase 2: Fetch video details in batches
    all_videos = []
    total_batches = (len(video_ids) + 49) // 50  # Round up

    for batch_num, i in enumerate(range(0, len(video_ids), 50), 1):
        try:
            batch_ids = video_ids[i:i + 50]
            
            if progress_callback:
                progress_callback(f"Fetching video details... (Batch {batch_num}/{total_batches}, {len(all_videos)}/{len(video_ids)} videos)")

            request = youtube.videos().list(
                part="snippet,statistics,contentDetails",
                id=",".join(batch_ids)
            )

            response = request.execute()

            for video in response.get("items", []):
                snippet = video.get("snippet", {})
                stats = video.get("statistics", {})
                content = video.get("contentDetails", {})

                all_videos.append({
                    "video_id": video.get("id", ""),
                    "title": snippet.get("title", ""),
                    "description": snippet.get("description", ""),
                    "publish_date": snippet.get("publishedAt", ""),
                    "duration": content.get("duration", ""),
                    "view_count": int(stats.get("viewCount", 0)),
                    "like_count": int(stats.get("likeCount", 0)),
                    "comment_count": int(stats.get("commentCount", 0)),
                    "thumbnail_url": snippet.get("thumbnails", {}).get("high", {}).get("url", "")
                })
            
            # Small delay between batches
            time.sleep(0.1)
            
        except Exception as e:
            if progress_callback:
                progress_callback(f"Warning: Error in batch {batch_num}: {str(e)}")
            # Continue with remaining batches
            continue

    df = pd.DataFrame(all_videos)

    if df.empty:
        return pd.DataFrame(columns=[
            "video_id", "title", "description", "publish_date",
            "duration", "view_count", "like_count",
            "comment_count", "thumbnail_url"
        ])

    df.fillna(0, inplace=True)

    return df

