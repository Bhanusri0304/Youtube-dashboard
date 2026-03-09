import streamlit as st
import pandas as pd
import os
import base64
from ui_helpers import apply_global_styles, get_recent_channels, format_large_number, add_sidebar_logo, add_hamburger_menu


# -------- IMAGE LOADER --------
def load_image_base64(path):
    with open(path, "rb") as img:
        return base64.b64encode(img.read()).decode()


# -------- LOAD ASSETS --------
hero_image = load_image_base64("assets/hero_dashboard.png")

benchmark_icon = load_image_base64("assets/icon_benchmark.png")
trend_icon = load_image_base64("assets/icon_trends.png")
engage_icon = load_image_base64("assets/icon_engagement.png")
analytics_icon = load_image_base64("assets/icon_analytics.png")
ai_icon = load_image_base64("assets/icon_ai.png")
export_icon = load_image_base64("assets/icon_export.png")


# -------- PAGE CONFIG --------
st.set_page_config(
    page_title="YouTube Analytics Intelligence",
    page_icon="▶️",
    layout="wide"
)

apply_global_styles()
add_sidebar_logo()
add_hamburger_menu()


# -------- CSS --------
st.markdown("""
<style>

.main .block-container{
padding-top:1rem;
max-width:1400px;
}

/* HERO */

.hero-wrapper{
background:linear-gradient(135deg,#FFF5F5,#FFE8E8);
padding:60px;
border-radius:24px;
margin-bottom:60px;
}

.hero-container{
display:grid;
grid-template-columns:1fr 1fr;
gap:60px;
align-items:center;
}

.hero-badge{
background:#FFE5E5;
color:#FF0000;
padding:8px 16px;
border-radius:20px;
font-size:12px;
font-weight:700;
margin-bottom:20px;
display:inline-block;
}

.hero-title{
font-size:52px;
font-weight:900;
line-height:1.1;
margin-bottom:20px;
}

.hero-highlight{
color:#FF0000;
}

.hero-subtitle{
color:#525252;
font-size:16px;
line-height:1.7;
margin-bottom:30px;
}

.hero-buttons{
display:flex;
gap:16px;
margin-bottom:30px;
}

.btn-start{
background:#FF0000;
color:white !important;
padding:14px 28px;
border-radius:10px;
font-weight:700;
text-decoration:none;
}

.btn-how{
border:2px solid #E5E5E5;
padding:14px 28px;
border-radius:10px;
text-decoration:none;
color:black;
}

.hero-stats{
display:flex;
gap:40px;
}

.stat-label{
font-size:12px;
text-transform:uppercase;
color:#737373;
}

.stat-number{
font-size:26px;
font-weight:900;
}

.hero-image{
width:100%;
max-width:520px;
}

/* PULSE */

.pulse-title{
font-size:36px;
font-weight:900;
text-align:center;
}

.pulse-subtitle{
text-align:center;
color:#737373;
margin-bottom:40px;
}

.pulse-grid{
display:grid;
grid-template-columns:repeat(4,1fr);
gap:20px;
margin-bottom:80px;
}

.pulse-card{
border:1px solid #E5E5E5;
border-radius:16px;
padding:28px;
background:white;
transition:0.25s;
}

.pulse-card:hover{
transform:translateY(-6px);
box-shadow:0 8px 25px rgba(0,0,0,0.08);
}

.pulse-value{
font-size:32px;
font-weight:900;
margin-bottom:8px;
}

.pulse-label{
font-size:12px;
text-transform:uppercase;
color:#737373;
}

/* FEATURES */

.cap-title{
font-size:36px;
font-weight:900;
text-align:center;
}

.cap-subtitle{
text-align:center;
color:#737373;
margin-bottom:40px;
}

.cap-grid{
display:grid;
grid-template-columns:repeat(3,1fr);
gap:24px;
}

.cap-card{
border:1px solid #E8E8E8;
border-radius:16px;
padding:28px;
background:white;
transition:all .25s ease;
box-shadow:0 4px 12px rgba(0,0,0,0.04);
}

.cap-card:hover{
transform:translateY(-6px);
box-shadow:0 12px 30px rgba(0,0,0,0.08);
border-color:#FF0000;
}

.cap-icon{
width:36px;
margin-bottom:14px;
}

.cap-card h3{
font-size:18px;
margin-bottom:8px;
}

.cap-card p{
color:#737373;
font-size:14px;
}

/* FOOTER */

.footer{
margin-top:100px;
border-top:1px solid #E5E5E5;
padding-top:40px;
text-align:center;
color:#737373;
font-size:14px;
}

</style>
""", unsafe_allow_html=True)


# -------- DATA --------
try:
    recent_channels = get_recent_channels(limit=10)

    total_channels = len(recent_channels)
    total_subscribers = recent_channels["subscribers"].sum()
    total_videos = recent_channels["total_videos"].sum()
    total_views = recent_channels["total_views"].sum()

except:
    total_channels = 10
    total_subscribers = 1200000
    total_videos = 2418
    total_views = 18700000


# -------- HERO --------
st.markdown(f"""
<div class="hero-wrapper">

<div class="hero-container">

<div>

<div class="hero-badge">📊 YOUTUBE ANALYTICS MADE SIMPLE</div>

<div class="hero-title">
Build Smarter Channels<br>
<span class="hero-highlight">With Visual Intelligence</span>
</div>

<div class="hero-subtitle">
Track performance, compare competitors, and detect growth patterns from one workspace.
</div>

<div class="hero-buttons">
<a class="btn-start" href="/Channel">Start Analysis →</a>
<a class="btn-how" href="/Help">How it works</a>
</div>

<div class="hero-stats">

<div>
<div class="stat-label">Channels</div>
<div class="stat-number">{total_channels}</div>
</div>

<div>
<div class="stat-label">Videos</div>
<div class="stat-number">{format_large_number(total_videos)}</div>
</div>

<div>
<div class="stat-label">Views</div>
<div class="stat-number">{format_large_number(total_views)}</div>
</div>

</div>

</div>

<div style="text-align:center;">
<img src="data:image/png;base64,{hero_image}" class="hero-image">
</div>

</div>

</div>
""", unsafe_allow_html=True)


# -------- PULSE --------
st.markdown(f"""
<h2 class="pulse-title">📡 Live Platform Pulse</h2>
<p class="pulse-subtitle">Current footprint of channels tracked in your analytics database.</p>

<div class="pulse-grid">

<div class="pulse-card">
<div class="pulse-label">👁 TOTAL VIEWS</div>
<div class="pulse-value">{format_large_number(total_views)}</div>
Performance volume captured for monitored videos.
</div>

<div class="pulse-card">
<div class="pulse-label">🎬 VIDEOS INDEXED</div>
<div class="pulse-value">{format_large_number(total_videos)}</div>
Video records available for trend analysis.
</div>

<div class="pulse-card">
<div class="pulse-label">👥 SUBSCRIBERS</div>
<div class="pulse-value">{format_large_number(total_subscribers)}</div>
Audience base represented across tracked channels.
</div>

<div class="pulse-card">
<div class="pulse-label">📺 CHANNELS ACTIVE</div>
<div class="pulse-value">{total_channels}</div>
Current channel coverage in workspace.
</div>

</div>
""", unsafe_allow_html=True)


# -------- FEATURES --------
st.markdown(f"""
<h2 class="cap-title">🧰 What You Can Do Here</h2>
<p class="cap-subtitle">Focused tools designed for creators, analysts, and growth teams.</p>

<div class="cap-grid">

<div class="cap-card">
<img src="data:image/png+xml;base64,{benchmark_icon}" class="cap-icon">
<h3>📊 Channel Benchmarking</h3>
<p>Compare creator performance side by side and identify the gap.</p>
</div>

<div class="cap-card">
<img src="data:image/png+xml;base64,{trend_icon}" class="cap-icon">
<h3>📈 Video Trend Signals</h3>
<p>Find winning themes by analyzing engagement velocity.</p>
</div>

<div class="cap-card">
<img src="data:image/png+xml;base64,{engage_icon}" class="cap-icon">
<h3>💬 Engagement Quality</h3>
<p>Understand likes, comments and audience depth.</p>
</div>

<div class="cap-card">
<img src="data:image/png+xml;base64,{analytics_icon}" class="cap-icon">
<h3>📊 Advanced Analytics</h3>
<p>Use deeper reports and filters to uncover opportunities.</p>
</div>

<div class="cap-card">
<img src="data:image/png+xml;base64,{ai_icon}" class="cap-icon">
<h3>🧠 AI Insight Layer</h3>
<p>Get smart recommendations based on performance.</p>
</div>

<div class="cap-card">
<img src="data:image/png+xml;base64,{export_icon}" class="cap-icon">
<h3>📄 Export Ready Reports</h3>
<p>Create stakeholder friendly analytics summaries.</p>
</div>

</div>
""", unsafe_allow_html=True)


# -------- FOOTER --------
st.markdown("""
<div class="footer">
YT Analytics • Built with Streamlit • Powered by YouTube Data API
</div>
""", unsafe_allow_html=True)