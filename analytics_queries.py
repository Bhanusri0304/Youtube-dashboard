from sqlalchemy import text
import pandas as pd
from db_connection import engine
import streamlit as st


# =========================================================
# 1️⃣ TOP 10 MOST VIEWED VIDEOS
# =========================================================
@st.cache_data(ttl=300)
def top_10_most_viewed():

    query = """
        SELECT 
            v.title,
            vs.views
        FROM videos v
        JOIN video_statistics vs 
            ON v.video_id = vs.video_id
        ORDER BY vs.views DESC
        LIMIT 10;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df


# =========================================================
# 2️⃣ VIDEOS WITH HIGHEST ENGAGEMENT
# =========================================================
@st.cache_data(ttl=300)
def highest_engagement_videos():

    query = """
        SELECT 
            v.title,
            vs.views,
            vs.likes,
            vs.comments,
            ROUND(((vs.likes + vs.comments) / NULLIF(vs.views,0)) * 100, 2) 
                AS engagement_rate
        FROM videos v
        JOIN video_statistics vs 
            ON v.video_id = vs.video_id
        WHERE vs.views > 0
        ORDER BY engagement_rate DESC
        LIMIT 10;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df


# =========================================================
# 3️⃣ AVERAGE VIEWS PER CHANNEL
# =========================================================
@st.cache_data(ttl=300)
def average_views_per_channel():

    query = """
        SELECT 
            c.channel_name,
            ROUND(AVG(vs.views), 2) AS avg_views
        FROM channels c
        JOIN videos v 
            ON c.channel_id = v.channel_id
        JOIN video_statistics vs 
            ON v.video_id = vs.video_id
        GROUP BY c.channel_name;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df


# =========================================================
# 4️⃣ POSTING FREQUENCY (VIDEOS PER MONTH)
# =========================================================
@st.cache_data(ttl=300)
def posting_frequency():

    query = """
        SELECT 
            c.channel_name,
            COUNT(v.video_id) AS total_videos
        FROM channels c
        JOIN videos v 
            ON c.channel_id = v.channel_id
        GROUP BY c.channel_name;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df


# =========================================================
# 5️⃣ MONTHLY UPLOAD TREND
# =========================================================
@st.cache_data(ttl=300)
def monthly_upload_trend():

    query = """
        SELECT 
            DATE_FORMAT(publish_date, '%Y-%m') AS month,
            COUNT(*) AS total_videos
        FROM videos
        GROUP BY month
        ORDER BY month;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df


# =========================================================
# 6️⃣ CHANNEL LEVEL ENGAGEMENT RATE
# =========================================================
@st.cache_data(ttl=300)
def channel_engagement_summary():

    query = """
        SELECT 
            c.channel_name,
            SUM(vs.views) AS total_views,
            SUM(vs.likes) AS total_likes,
            SUM(vs.comments) AS total_comments,
            ROUND(
                (SUM(vs.likes) + SUM(vs.comments)) 
                / NULLIF(SUM(vs.views),0) * 100, 
                2
            ) AS engagement_rate
        FROM channels c
        JOIN videos v 
            ON c.channel_id = v.channel_id
        JOIN video_statistics vs 
            ON v.video_id = vs.video_id
        GROUP BY c.channel_name;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df