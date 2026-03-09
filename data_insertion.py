from sqlalchemy import text
from db_connection import engine
from datetime import datetime


# =====================================================
# CONVERT ISO DATE TO MYSQL DATETIME
# =====================================================
def convert_iso_to_mysql(date_string):

    if not date_string:
        return None

    try:
        dt = datetime.strptime(date_string, "%Y-%m-%dT%H:%M:%SZ")
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return None


# =====================================================
# INSERT OR UPDATE CHANNEL
# =====================================================
def insert_or_update_channel(channel_data):

    channel_data["created_date"] = convert_iso_to_mysql(
        channel_data.get("created_date")
    )

    with engine.begin() as conn:

        conn.execute(text("""
            INSERT INTO channels (
                channel_id,
                channel_name,
                description,
                subscribers,
                total_videos,
                total_views,
                created_date,
                thumbnail_url
            )
            VALUES (
                :channel_id,
                :channel_name,
                :description,
                :subscribers,
                :total_videos,
                :total_views,
                :created_date,
                :thumbnail_url
            )
            ON DUPLICATE KEY UPDATE
                channel_name = VALUES(channel_name),
                description = VALUES(description),
                subscribers = VALUES(subscribers),
                total_videos = VALUES(total_videos),
                total_views = VALUES(total_views),
                created_date = VALUES(created_date),
                last_analyzed = CURRENT_TIMESTAMP,
                thumbnail_url = VALUES(thumbnail_url)
        """), channel_data)


# =====================================================
# INSERT OR UPDATE VIDEO METADATA
# =====================================================
def insert_video(video_data):

    # Convert publish date
    video_data["publish_date"] = convert_iso_to_mysql(
        video_data.get("publish_date")
    )

    with engine.begin() as conn:

        conn.execute(text("""
            INSERT INTO videos (
                video_id,
                channel_id,
                title,
                description,
                publish_date,
                duration,
                thumbnail_url
            )
            VALUES (
                :video_id,
                :channel_id,
                :title,
                :description,
                :publish_date,
                :duration,
                :thumbnail_url
            )
            ON DUPLICATE KEY UPDATE
                title = VALUES(title),
                description = VALUES(description),
                publish_date = VALUES(publish_date),
                duration = VALUES(duration),
                thumbnail_url = VALUES(thumbnail_url)
        """), video_data)


# =====================================================
# INSERT OR UPDATE VIDEO STATISTICS
# =====================================================
def insert_video_statistics(stats_data):

    with engine.begin() as conn:

        conn.execute(text("""
            INSERT INTO video_statistics (
                video_id,
                views,
                likes,
                comments
            )
            VALUES (
                :video_id,
                :view_count,
                :like_count,
                :comment_count
            )
            ON DUPLICATE KEY UPDATE
                views = VALUES(views),
                likes = VALUES(likes),
                comments = VALUES(comments)
        """), stats_data)


# =====================================================
# STORE COMPLETE PIPELINE
# =====================================================
def store_channel_data(channel_data, video_df):

    # Store channel
    insert_or_update_channel(channel_data)

    # Store videos
    for _, row in video_df.iterrows():

        video_dict = row.to_dict()
        video_dict["channel_id"] = channel_data["channel_id"]

        insert_video(video_dict)

        stats_dict = {
            "video_id": row["video_id"],
            "view_count": row["view_count"],
            "like_count": row["like_count"],
            "comment_count": row["comment_count"]
        }

        insert_video_statistics(stats_dict)

    print("✅ Channel and Video Data Stored Successfully")