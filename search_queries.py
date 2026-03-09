"""SQL-based search and filter queries for video data."""

import pandas as pd
from sqlalchemy import text
from db_connection import engine
import streamlit as st


@st.cache_data(ttl=300)
def search_videos_sql(
    channel_id: str,
    search_term: str = None,
    min_views: int = 0,
    max_views: int = None,
    min_engagement: float = 0.0,
    start_date: str = None,
    end_date: str = None,
    min_duration: int = None,
    max_duration: int = None
) -> pd.DataFrame:
    """
    Search and filter videos using SQL queries.
    
    Args:
        channel_id: YouTube channel ID
        search_term: Search term for title/description (uses SQL LIKE)
        min_views: Minimum view count
        max_views: Maximum view count
        min_engagement: Minimum engagement rate
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        min_duration: Minimum duration in seconds
        max_duration: Maximum duration in seconds
    
    Returns:
        DataFrame with filtered video results
    """
    
    # Base query
    query = """
        SELECT 
            v.video_id,
            v.title,
            v.description,
            v.publish_date,
            v.thumbnail_url,
            vs.views as view_count,
            vs.likes as like_count,
            vs.comments as comment_count,
            ROUND(
                (CAST(vs.likes AS FLOAT) + CAST(vs.comments AS FLOAT)) / 
                NULLIF(CAST(vs.views AS FLOAT), 0) * 100, 
                2
            ) as engagement_rate
        FROM videos v
        LEFT JOIN video_statistics vs ON v.video_id = vs.video_id
        WHERE v.channel_id = :channel_id
    """
    
    params = {"channel_id": channel_id}
    
    # Add search filter using SQL LIKE
    if search_term:
        query += """
            AND (
                v.title LIKE :search_term 
                OR v.description LIKE :search_term
            )
        """
        params["search_term"] = f"%{search_term}%"
    
    # Add view count filters
    if min_views > 0:
        query += " AND vs.views >= :min_views"
        params["min_views"] = min_views
    
    if max_views:
        query += " AND vs.views <= :max_views"
        params["max_views"] = max_views
    
    # Add engagement filter
    if min_engagement > 0:
        query += """
            AND (
                (CAST(vs.likes AS FLOAT) + CAST(vs.comments AS FLOAT)) / 
                NULLIF(CAST(vs.views AS FLOAT), 0) * 100
            ) >= :min_engagement
        """
        params["min_engagement"] = min_engagement
    
    # Add date filters
    if start_date:
        query += " AND v.publish_date >= :start_date"
        params["start_date"] = start_date
    
    if end_date:
        query += " AND v.publish_date <= :end_date"
        params["end_date"] = end_date
    
    # Note: Duration filters removed as duration_seconds column doesn't exist in schema
    
    # Order by publish date (most recent first)
    query += " ORDER BY v.publish_date DESC"
    
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn, params=params)
        
        # Convert publish_date to datetime
        if not df.empty:
            df["publish_date"] = pd.to_datetime(df["publish_date"])
            df.fillna(0, inplace=True)
        
        return df
    
    except Exception as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()


def get_video_count_by_filters(
    channel_id: str,
    search_term: str = None,
    min_views: int = 0,
    max_views: int = None,
    min_engagement: float = 0.0
) -> int:
    """
    Get count of videos matching filters (for pagination).
    
    Args:
        channel_id: YouTube channel ID
        search_term: Search term
        min_views: Minimum views
        max_views: Maximum views
        min_engagement: Minimum engagement rate
    
    Returns:
        Count of matching videos
    """
    
    query = """
        SELECT COUNT(*) as count
        FROM videos v
        LEFT JOIN video_statistics vs ON v.video_id = vs.video_id
        WHERE v.channel_id = :channel_id
    """
    
    params = {"channel_id": channel_id}
    
    if search_term:
        query += " AND (v.title LIKE :search_term OR v.description LIKE :search_term)"
        params["search_term"] = f"%{search_term}%"
    
    if min_views > 0:
        query += " AND vs.views >= :min_views"
        params["min_views"] = min_views
    
    if max_views:
        query += " AND vs.views <= :max_views"
        params["max_views"] = max_views
    
    if min_engagement > 0:
        query += """
            AND (
                (CAST(vs.likes AS FLOAT) + CAST(vs.comments AS FLOAT)) / 
                NULLIF(CAST(vs.views AS FLOAT), 0) * 100
            ) >= :min_engagement
        """
        params["min_engagement"] = min_engagement
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text(query), params)
            count = result.fetchone()[0]
        return count
    except:
        return 0


def search_videos_paginated(
    channel_id: str,
    page: int = 0,
    items_per_page: int = 20,
    search_term: str = None,
    min_views: int = 0,
    max_views: int = None,
    min_engagement: float = 0.0,
    sort_by: str = "publish_date",
    sort_order: str = "DESC"
) -> pd.DataFrame:
    """
    Search videos with pagination using SQL LIMIT and OFFSET.
    
    Args:
        channel_id: YouTube channel ID
        page: Page number (0-indexed)
        items_per_page: Items per page
        search_term: Search term
        min_views: Minimum views
        max_views: Maximum views
        min_engagement: Minimum engagement rate
        sort_by: Column to sort by
        sort_order: ASC or DESC
    
    Returns:
        DataFrame with paginated results
    """
    
    offset = page * items_per_page
    
    # Build query with pagination
    query = """
        SELECT 
            v.video_id,
            v.title,
            v.description,
            v.publish_date,
            v.thumbnail_url,
            vs.views as view_count,
            vs.likes as like_count,
            vs.comments as comment_count,
            ROUND(
                (CAST(vs.likes AS FLOAT) + CAST(vs.comments AS FLOAT)) / 
                NULLIF(CAST(vs.views AS FLOAT), 0) * 100, 
                2
            ) as engagement_rate
        FROM videos v
        LEFT JOIN video_statistics vs ON v.video_id = vs.video_id
        WHERE v.channel_id = :channel_id
    """
    
    params = {
        "channel_id": channel_id,
        "limit": items_per_page,
        "offset": offset
    }
    
    # Add filters
    if search_term:
        query += " AND (v.title LIKE :search_term OR v.description LIKE :search_term)"
        params["search_term"] = f"%{search_term}%"
    
    if min_views > 0:
        query += " AND vs.views >= :min_views"
        params["min_views"] = min_views
    
    if max_views:
        query += " AND vs.views <= :max_views"
        params["max_views"] = max_views
    
    if min_engagement > 0:
        query += """
            AND (
                (CAST(vs.likes AS FLOAT) + CAST(vs.comments AS FLOAT)) / 
                NULLIF(CAST(vs.views AS FLOAT), 0) * 100
            ) >= :min_engagement
        """
        params["min_engagement"] = min_engagement
    
    # Add sorting
    valid_sort_columns = {
        "publish_date": "v.publish_date",
        "view_count": "vs.views",
        "like_count": "vs.likes",
        "engagement_rate": "engagement_rate"
    }
    
    sort_column = valid_sort_columns.get(sort_by, "v.publish_date")
    query += f" ORDER BY {sort_column} {sort_order}"
    
    # Add pagination
    query += " LIMIT :limit OFFSET :offset"
    
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn, params=params)
        
        if not df.empty:
            df["publish_date"] = pd.to_datetime(df["publish_date"])
            df.fillna(0, inplace=True)
        
        return df
    
    except Exception as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()
