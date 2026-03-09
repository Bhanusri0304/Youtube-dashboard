import pandas as pd
import numpy as np


# =====================================================
# 1️⃣ Engagement Rate Per Video
# =====================================================
def calculate_engagement_rate(df):

    df["engagement_rate"] = np.where(
        df["view_count"] > 0,
        ((df["like_count"] + df["comment_count"]) / df["view_count"]) * 100,
        0
    )

    df["engagement_rate"] = df["engagement_rate"].round(2)

    return df


# =====================================================
# 2️⃣ Average Views Per Video
# =====================================================
def average_views(df):
    return round(df["view_count"].mean(), 2)


# =====================================================
# 3️⃣ Subscriber To View Ratio
# =====================================================
def subscriber_view_ratio(total_views, subscribers):

    if subscribers == 0:
        return 0

    return round(total_views / subscribers, 2)


# =====================================================
# 4️⃣ Content Performance Score
# Simple Weighted Score
# =====================================================
def calculate_content_score(df):

    df["performance_score"] = (
        df["view_count"] * 0.5 +
        df["like_count"] * 0.3 +
        df["comment_count"] * 0.2
    )

    df["performance_score"] = df["performance_score"].round(2)

    return df


# =====================================================
# 5️⃣ Optimal Posting Hour
# =====================================================
def optimal_posting_hour(df):

    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df["publish_hour"] = df["publish_date"].dt.hour

    hourly_avg = df.groupby("publish_hour")["view_count"].mean().reset_index()

    best_hour = hourly_avg.sort_values("view_count", ascending=False).head(1)

    return best_hour


# =====================================================
# 6️⃣ Monthly Trend
# =====================================================
def monthly_trend(df):

    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df["month"] = df["publish_date"].dt.to_period("M")

    trend = df.groupby("month")["view_count"].sum().reset_index()

    return trend


# =====================================================
# 7️⃣ Benchmark Videos vs Channel Average
# =====================================================
def benchmark_videos(df):

    avg_views = df["view_count"].mean()

    df["above_channel_avg"] = df["view_count"] > avg_views

    return df


# =====================================================
# 8️⃣ ADVANCED: Viral Score (0-100)
# =====================================================
def calculate_viral_score(df):
    """
    Calculates a viral score for each video based on:
    - View velocity (how quickly views accumulate)
    - Engagement rate
    - Comment sentiment proxy (comment-to-like ratio)
    """
    if df.empty or len(df) < 2:
        return df
    
    df = df.copy()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    
    # View velocity: views per day since publish
    # Remove timezone info to avoid tz-aware/tz-naive mismatch
    now = pd.Timestamp.now().tz_localize(None)
    # Ensure publish_date is also timezone-naive
    if df["publish_date"].dt.tz is not None:
        df["publish_date"] = df["publish_date"].dt.tz_localize(None)
    
    df["days_since"] = (now - df["publish_date"]).dt.days + 1
    df["view_velocity"] = df["view_count"] / df["days_since"].clip(lower=1)
    
    # Normalize view velocity (0-40 points)
    max_velocity = df["view_velocity"].max() or 1
    velocity_score = (df["view_velocity"] / max_velocity * 40).clip(0, 40)
    
    # Engagement: higher engagement = higher viral potential (0-35 points)
    engagement = df.get("engagement_rate", 0)
    if isinstance(engagement, pd.Series):
        engagement_score = (engagement / 100 * 35).clip(0, 35)
    else:
        engagement_score = 0
    
    # Comment impact: comments indicate strong engagement (0-25 points)
    max_comments = df["comment_count"].max() or 1
    comment_score = (df["comment_count"] / max_comments * 25).clip(0, 25)
    
    df["viral_score"] = (velocity_score + engagement_score + comment_score).round(2)
    df = df.drop(columns=["view_velocity", "days_since"], errors="ignore")
    
    return df


# =====================================================
# 9️⃣ ADVANCED: Growth Metrics (Month-over-Month)
# =====================================================
def calculate_growth_rate(df):
    """
    Calculate month-over-month growth rates
    """
    if df.empty or len(df) < 2:
        return df
    
    df = df.copy()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df["month"] = df["publish_date"].dt.to_period("M")
    
    monthly = df.groupby("month").agg({
        "view_count": "sum",
        "like_count": "sum",
        "comment_count": "sum"
    }).reset_index()
    
    monthly["view_growth"] = monthly["view_count"].pct_change() * 100
    monthly["engagement_growth"] = ((monthly["like_count"] + monthly["comment_count"]).pct_change()) * 100
    
    return monthly


# =====================================================
# 🔟 ADVANCED: Audience Loyalty Index
# =====================================================
def calculate_loyalty_index(df):
    """
    Measures audience loyalty based on:
    - Like-to-view ratio (higher = more loyal)
    - Comment-to-view ratio (indicates discussion/engagement)
    - Consistency of engagement across videos
    """
    if df.empty:
        return 0
    
    df = df.copy()
    
    # Like loyalty: percentage of viewers who like (high = loyal)
    df["like_loyalty"] = np.where(
        df["view_count"] > 0,
        (df["like_count"] / df["view_count"]) * 100,
        0
    )
    
    # Comment loyalty: percentage of viewers who comment
    df["comment_loyalty"] = np.where(
        df["view_count"] > 0,
        (df["comment_count"] / df["view_count"]) * 100,
        0
    )
    
    # Overall loyalty: weighted average
    loyalty_score = (
        df["like_loyalty"].mean() * 0.6 +  # likes are more common
        df["comment_loyalty"].mean() * 0.4   # comments are more personal
    )
    
    return round(loyalty_score, 2)


# =====================================================
# 1️⃣1️⃣ ADVANCED: Content Consistency Score
# =====================================================
def calculate_consistency_score(df):
    """
    Measures how consistently video performance remains stable
    Higher = more stable/consistent performance
    """
    if df.empty or len(df) < 3:
        return 100
    
    df = df.copy()
    df = df.sort_values("publish_date")
    
    # Calculate coefficient of variation (std dev / mean)
    cv = (df["view_count"].std() / df["view_count"].mean()) if df["view_count"].mean() > 0 else 0
    
    # Convert to 0-100 scale (lower cv = higher consistency)
    consistency = max(0, 100 - (cv * 100))
    
    return round(consistency, 2)


# =====================================================
# 1️⃣2️⃣ ADVANCED: Estimated Revenue
# =====================================================
def estimate_revenue(total_views, engagement_rate=None):
    """
    Rough estimate of YouTube AdSense revenue
    Based on CPM (Cost Per Mille) typically $0.25-$4 for YouTube
    Using conservative $2/1000 views
    """
    cpm = 2.0  # dollars per 1000 views
    estimated_revenue = (total_views / 1000) * cpm
    return round(estimated_revenue, 2)


# =====================================================
# 1️⃣3️⃣ ADVANCED: Best Performing Content Type
# =====================================================
def analyze_content_trends(df):
    """
    Identifies trends in video performance over time
    Returns recent vs older performance comparison
    """
    if df.empty or len(df) < 5:
        return {"trend": "neutral", "details": "Not enough data"}
    
    df = df.copy()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    
    # Split into recent (top 30%) and older (bottom 30%)
    n = len(df)
    recent = df.nlargest(max(1, n//3), "publish_date")
    older = df.nsmallest(max(1, n//3), "publish_date")
    
    recent_avg = recent["view_count"].mean()
    older_avg = older["view_count"].mean()
    
    if recent_avg > older_avg * 1.15:
        trend = "📈 Uptrend"
        growth_pct = round(((recent_avg - older_avg) / older_avg * 100), 1)
    elif older_avg > recent_avg * 1.15:
        trend = "📉 Downtrend"
        growth_pct = round(((recent_avg - older_avg) / older_avg * 100), 1)
    else:
        trend = "➡️ Stable"
        growth_pct = 0
    
    return {
        "trend": trend,
        "growth_pct": growth_pct,
        "recent_avg": round(recent_avg, 0),
        "older_avg": round(older_avg, 0)
    }


# =====================================================
# 1️⃣4️⃣ ADVANCED: Best Performing Time/Day
# =====================================================
def best_posting_day(df):
    """
    Analyzes which day of week gets best average views
    """
    if df.empty:
        return None
    
    df = df.copy()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df["day_of_week"] = df["publish_date"].dt.day_name()
    
    day_performance = df.groupby("day_of_week")["view_count"].agg(["mean", "count"]).reset_index()
    day_performance = day_performance[day_performance["count"] >= 1]  # at least 1 video
    
    if day_performance.empty:
        return None
    
    best = day_performance.nlargest(1, "mean").iloc[0]
    return {
        "day": best["day_of_week"],
        "avg_views": round(best["mean"], 0),
        "videos": int(best["count"])
    }


# =====================================================
# 1️⃣5️⃣ ADVANCED: Audience Engagement Heatmap Data
# =====================================================
def generate_heatmap_data(df):
    """
    Generates data for engagement heatmap (day of week vs hour of publish)
    """
    if df.empty:
        return pd.DataFrame()
    
    df = df.copy()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df["day"] = df["publish_date"].dt.day_name()
    df["hour"] = df["publish_date"].dt.hour
    
    heatmap = df.groupby(["day", "hour"])["view_count"].mean().reset_index()
    heatmap = heatmap.pivot(index="day", columns="hour", values="view_count")
    
    return heatmap


# =====================================================
# 1️⃣6️⃣ VIDEO QUALITY SCORE (comprehensive)
# =====================================================
def calculate_quality_score(df):
    """
    Overall quality/performance score per video (0-100)
    Based on: relative performance, engagement, consistency
    """
    if df.empty:
        return df
    
    df = df.copy()
    df = calculate_engagement_rate(df)
    
    # Normalize metrics to 0-100 scale
    max_views = df["view_count"].max() or 1
    max_engagement = df["engagement_rate"].max() or 1
    max_likes = df["like_count"].max() or 1
    
    view_score = (df["view_count"] / max_views) * 60
    engagement_score = (df["engagement_rate"] / max_engagement) * 25
    like_score = (df["like_count"] / max_likes) * 15
    
    df["quality_score"] = (view_score + engagement_score + like_score).round(2)
    
    return df