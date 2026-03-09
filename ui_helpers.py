"""UI helper functions and utilities for Streamlit pages.

This module now also exposes a centralized color palette so the
UI can be easily themed from one location. Charts and inline styles
should import these constants instead of hardcoding hex codes.
"""

import streamlit as st
import pandas as pd
from sqlalchemy import text
from db_connection import engine
from metrics_calculator import calculate_engagement_rate
from datetime import datetime
import io


# =====================================================
# DATABASE RETRIEVAL HELPERS WITH CACHING
# =====================================================


# =====================================================
# COLOR PALETTE CONSTANTS (Red & White Modern Theme)
# =====================================================
PRIMARY_COLOR = "#FF0000"      # Vibrant Red
SECONDARY_COLOR = "#DC143C"    # Crimson
ACCENT_COLOR = "#FF6B6B"       # Coral Red
SUCCESS_COLOR = "#10b981"      # Emerald
WARNING_COLOR = "#FFA500"      # Orange
DANGER_COLOR = "#8B0000"       # Dark Red
DARK_BG = "#FFFFFF"            # Pure White
CARD_BG = "#FFFFFF"            # White
LIGHT_TEXT = "#1a1a1a"         # Dark Gray for text
BORDER_COLOR = "#FFE5E5"       # Light Pink Border


@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_recent_channels(limit: int = 5) -> pd.DataFrame:
    """Return most recently analyzed channels for display in UI."""
    query = """
        SELECT channel_id,
               channel_name,
               subscribers,
               total_views,
               total_videos,
               created_date,
               last_analyzed,
               thumbnail_url
        FROM channels
        ORDER BY last_analyzed DESC
        LIMIT :lim
    """
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn, params={"lim": limit})
        return df
    except Exception as e:
        st.error(f"Error fetching recent channels: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_all_channels() -> pd.DataFrame:
    """Return all channels in database."""
    query = "SELECT channel_id, channel_name, subscribers, total_views, total_videos FROM channels ORDER BY channel_name"
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)
        return df
    except Exception as e:
        st.error(f"Error fetching channels: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_channel_by_id(channel_id: str) -> pd.DataFrame:
    """Fetch a channel's complete record from database."""
    query = "SELECT * FROM channels WHERE channel_id = :cid"
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn, params={"cid": channel_id})
        return df
    except Exception as e:
        st.error(f"Error fetching channel: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_videos_by_channel(channel_id: str) -> pd.DataFrame:
    """Return all videos (with stats) for a given channel."""
    query = """
        SELECT v.video_id, v.title, v.description, v.publish_date, 
               v.duration_seconds, v.thumbnail_url,
               vs.views, vs.likes, vs.comments
        FROM videos v
        LEFT JOIN video_statistics vs ON v.video_id = vs.video_id
        WHERE v.channel_id = :cid
        ORDER BY v.publish_date DESC
    """
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn, params={"cid": channel_id})
        
        # Calculate engagement rate
        if not df.empty and "views" in df.columns:
            df = calculate_engagement_rate(df.rename(columns={"views": "view_count", "likes": "like_count", "comments": "comment_count"}))
        
        return df
    except Exception as e:
        st.error(f"Error fetching videos: {e}")
        return pd.DataFrame()


def format_large_number(num) -> str:
    """Format large numbers with K, M, B suffixes."""
    try:
        num = float(num)
        if num >= 1_000_000_000:
            return f"{num / 1_000_000_000:.1f}B"
        elif num >= 1_000_000:
            return f"{num / 1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num / 1_000:.1f}K"
        else:
            return f"{num:.0f}"
    except:
        return str(num)


# =====================================================
# UI STYLING & DISPLAY HELPERS
# =====================================================

def display_channel_card(channel_data: dict, key_suffix: str = ""):
    """Display a channel info card."""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if pd.notna(channel_data.get("thumbnail_url")):
            st.image(channel_data["thumbnail_url"], width=100)
    
    with col2:
        st.markdown(f"#### {channel_data['channel_name']}")
        st.write(f"📊 Subscribers: **{format_large_number(channel_data.get('subscribers', 0))}**")
        st.write(f"👁️ Total Views: **{format_large_number(channel_data.get('total_views', 0))}**")
        st.write(f"🎬 Total Videos: **{channel_data.get('total_videos', 0)}**")
    
    with col3:
        if st.button("📌 Load", key=f"load_{channel_data.get('channel_id', '')}_{key_suffix}"):
            st.session_state["channel_id"] = channel_data.get("channel_id")
            st.session_state["active_channel"] = channel_data
            st.rerun()


def display_kpi_metrics(channel_data: dict):
    """Display key KPI metrics in a row."""
    cols = st.columns(4)
    
    with cols[0]:
        st.metric("📊 Subscribers", format_large_number(channel_data.get("subscribers", 0)))
    
    with cols[1]:
        st.metric("👁️ Total Views", format_large_number(channel_data.get("total_views", 0)))
    
    with cols[2]:
        st.metric("🎬 Total Videos", channel_data.get("total_videos", 0))
    
    with cols[3]:
        if channel_data.get("subscribers", 0) > 0:
            ratio = channel_data.get("total_views", 0) / channel_data.get("subscribers", 0)
            st.metric("📈 Views/Subscriber", f"{ratio:.1f}")


def display_video_table(df: pd.DataFrame):
    """Display a formatted video table."""
    if df.empty:
        st.warning("No videos found.")
        return
    
    # Prepare display columns
    display_df = df[["title", "publish_date", "view_count", "like_count", "comment_count"]].copy() if "view_count" in df.columns else df
    
    # Format numbers
    if "view_count" in display_df.columns:
        display_df["Views"] = display_df["view_count"].apply(lambda x: format_large_number(x))
        display_df["Likes"] = display_df["like_count"].apply(lambda x: format_large_number(x))
        display_df["Comments"] = display_df["comment_count"].apply(lambda x: format_large_number(x))
        display_df = display_df[["title", "publish_date", "Views", "Likes", "Comments"]]
    
    display_df = display_df.rename(columns={"title": "Title", "publish_date": "Published"})
    
    st.dataframe(display_df, use_container_width=True)


# =====================================================
# SESSION STATE HELPERS
# =====================================================

def apply_global_styles():
    """Inject ultra-premium executive command center theme."""
    st.markdown(r"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
        
        * {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }
        
        /* Pure white background */
        .stApp {
            background: #FFFFFF;
        }
        
        /* Content container - Executive spacing */
        .block-container {
            padding: 0.5rem 2rem 2rem 2rem !important;
            max-width: 100%%;
        }
        
        /* Remove top padding from main content */
        .main .block-container {
            padding-top: 0.5rem !important;
        }
        
        /* Sidebar - Minimalist Thin-line */
        [data-testid="stSidebar"] {
            background: #FAFAFA;
            border-right: 1px solid rgba(0, 0, 0, 0.06);
            padding: 0 !important;
        }
        
        [data-testid="stSidebar"] > div:first-child {
            padding: 0 !important;
        }
        
        /* Sidebar Navigation - Thin Icons */
        [data-testid="stSidebarNav"] {
            padding-top: 16px !important;
            margin-top: 0;
        }
        
        [data-testid="stSidebarNav"] ul {
            padding: 0 8px !important;
        }
        
        [data-testid="stSidebarNav"] li {
            margin: 2px 0 !important;
        }
        
        [data-testid="stSidebarNav"] a {
            display: flex !important;
            align-items: center !important;
            padding: 8px 12px !important;
            border-radius: 6px !important;
            color: #525252 !important;
            text-decoration: none !important;
            font-weight: 500 !important;
            font-size: 0.8125em !important;
            transition: all 0.15s ease !important;
            background: transparent !important;
            border: 1px solid transparent !important;
            letter-spacing: -0.1px;
        }
        
        [data-testid="stSidebarNav"] a:hover {
            background: rgba(255, 255, 255, 0.8) !important;
            color: #0A0A0A !important;
            border-color: rgba(0, 0, 0, 0.06) !important;
        }
        
        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: #FFFFFF !important;
            color: #FF0000 !important;
            font-weight: 600 !important;
            border-color: rgba(255, 0, 0, 0.15) !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
            border-left: 3px solid #FF0000 !important;
            padding-left: 9px !important;
        }
        
        /* Hamburger Menu Button - Minimal */
        .hamburger-btn {
            position: fixed;
            top: 12px;
            left: 12px;
            z-index: 999999;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(0, 0, 0, 0.06);
            border-radius: 6px;
            padding: 8px;
            cursor: pointer;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
            transition: all 0.2s ease;
            display: flex;
            flex-direction: column;
            gap: 3px;
            width: 32px;
            height: 32px;
            justify-content: center;
            align-items: center;
        }
        
        .hamburger-btn:hover {
            background: #FFFFFF;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        
        .hamburger-line {
            width: 16px;
            height: 1.5px;
            background: #0A0A0A;
            transition: all 0.2s ease;
            border-radius: 1px;
        }
        
        /* Page Headers - Executive */
        h1 {
            color: #0A0A0A !important;
            font-weight: 700 !important;
            font-size: 1.75em !important;
            margin-bottom: 0.5em !important;
            letter-spacing: -0.6px !important;
        }
        
        h2 {
            color: #0A0A0A !important;
            font-weight: 600 !important;
            font-size: 1.25em !important;
            letter-spacing: -0.4px !important;
        }
        
        h3 {
            color: #0A0A0A !important;
            font-weight: 600 !important;
            font-size: 1em !important;
            letter-spacing: -0.2px !important;
        }
        
        /* Bento-box Cards - Ultra Premium with Hover Glow */
        .card {
            background: #FFFFFF;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.02);
            border: 1px solid rgba(0, 0, 0, 0.06);
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .card:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.08), 0 2px 4px rgba(0,0,0,0.04), 0 0 0 1px rgba(255, 0, 0, 0.08);
            transform: translateY(-1px);
        }
        
        /* Buttons - Minimal Red */
        .stButton > button {
            background: #FF0000 !important;
            color: white !important;
            border: none !important;
            padding: 8px 20px !important;
            font-weight: 600 !important;
            border-radius: 6px !important;
            font-size: 0.8125em !important;
            transition: all 0.2s ease !important;
            box-shadow: 0 1px 3px rgba(255, 0, 0, 0.15) !important;
            letter-spacing: -0.1px;
        }
        
        .stButton > button:hover {
            background: #CC0000 !important;
            box-shadow: 0 2px 8px rgba(255, 0, 0, 0.25) !important;
            transform: translateY(-1px) !important;
        }
        
        /* Primary Button */
        .stButton > button[kind="primary"] {
            background: #FF0000 !important;
        }
        
        .stButton > button[kind="primary"]:hover {
            background: #CC0000 !important;
        }
        
        /* Input Fields - Clean */
        .stTextInput > div > div > input {
            background: rgba(250, 250, 250, 0.8) !important;
            border: 1px solid rgba(0, 0, 0, 0.08) !important;
            border-radius: 6px !important;
            padding: 10px 14px !important;
            font-size: 0.875em !important;
            color: #0A0A0A !important;
            transition: all 0.2s ease !important;
            letter-spacing: -0.1px;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #FF0000 !important;
            box-shadow: 0 0 0 3px rgba(255, 0, 0, 0.08) !important;
            background: #FFFFFF !important;
        }
        
        .stTextInput > div > div > input::placeholder {
            color: #A3A3A3 !important;
        }
        
        /* Select boxes */
        .stSelectbox > div > div {
            background: rgba(250, 250, 250, 0.8) !important;
            border: 1px solid rgba(0, 0, 0, 0.08) !important;
            border-radius: 6px !important;
            color: #0A0A0A !important;
        }
        
        /* Metric containers - Executive Insight Cards with Glassmorphism */
        [data-testid="metric-container"] {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px) saturate(180%);
            padding: 20px 24px !important;
            border-radius: 12px !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.02) !important;
            border: 1px solid rgba(0, 0, 0, 0.06) !important;
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
            position: relative;
        }
        
        [data-testid="metric-container"]::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: linear-gradient(90deg, #FF0000 0%, transparent 100%);
            opacity: 0;
            transition: opacity 0.2s ease;
        }
        
        [data-testid="metric-container"]:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.08), 0 2px 4px rgba(0,0,0,0.04), 0 0 0 1px rgba(255, 0, 0, 0.1) !important;
            transform: translateY(-2px);
            border-color: rgba(255, 0, 0, 0.2) !important;
        }
        
        [data-testid="metric-container"]:hover::after {
            opacity: 1;
        }
        
        [data-testid="stMetricValue"] {
            color: #0A0A0A !important;
            font-weight: 700 !important;
            font-size: 2.25em !important;
            letter-spacing: -1.2px !important;
            font-variant-numeric: tabular-nums;
        }
        
        [data-testid="stMetricLabel"] {
            color: #737373 !important;
            font-weight: 600 !important;
            font-size: 0.6875em !important;
            text-transform: uppercase !important;
            letter-spacing: 1.5px !important;
        }
        
        [data-testid="stMetricDelta"] {
            font-weight: 600 !important;
            font-size: 0.75em !important;
            font-variant-numeric: tabular-nums;
        }
        
        /* Dataframes - High Density */
        [data-testid="stDataFrame"] {
            border-radius: 8px !important;
            overflow: hidden;
            border: 1px solid rgba(0, 0, 0, 0.06);
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }
        
        /* Tabs - Minimal */
        .stTabs [data-baseweb="tab-list"] {
            gap: 4px;
            background: transparent;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: transparent !important;
            border: none !important;
            border-bottom: 2px solid transparent !important;
            border-radius: 0 !important;
            color: #737373 !important;
            padding: 8px 16px !important;
            font-weight: 500 !important;
            font-size: 0.875em !important;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            color: #0A0A0A !important;
            border-bottom-color: rgba(0, 0, 0, 0.1) !important;
        }
        
        .stTabs [data-baseweb="tab"][aria-selected="true"] {
            color: #FF0000 !important;
            border-bottom-color: #FF0000 !important;
            font-weight: 600 !important;
        }
        
        /* Info/Warning/Error boxes */
        .stAlert {
            border-radius: 8px !important;
            border: 1px solid !important;
            background: #FFFFFF !important;
        }
        
        /* Expander */
        .streamlit-expanderHeader {
            background: rgba(250, 250, 250, 0.6) !important;
            border: 1px solid rgba(0, 0, 0, 0.06) !important;
            border-radius: 6px !important;
            font-weight: 500 !important;
            color: #0A0A0A !important;
            font-size: 0.875em !important;
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Hide Streamlit toolbar */
        .stDeployButton {display: none;}
        [data-testid="stToolbar"] {display: none;}
        [data-testid="stDecoration"] {display: none;}
        [data-testid="stStatusWidget"] {display: none;}
        
        /* Remove top padding */
        .appview-container .main .block-container {
            padding-top: 0.5rem;
        }
        
        /* Text colors - High Contrast */
        p, span, div, label {
            color: #0A0A0A !important;
        }
        
        /* Links - Minimal */
        a {
            color: #FF0000 !important;
            text-decoration: none !important;
            font-weight: 500;
        }
        
        a:hover {
            color: #CC0000 !important;
        }
        
        /* Scrollbar - Minimal */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #FAFAFA;
        }
        
        ::-webkit-scrollbar-thumb {
            background: rgba(0, 0, 0, 0.1);
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: rgba(0, 0, 0, 0.15);
        }
    </style>
    """, unsafe_allow_html=True)


def add_sidebar_logo():
    """Add sidebar styling (logo removed per user request)."""
    pass


def add_hamburger_menu():
    """Add hamburger menu button to toggle sidebar."""
    st.markdown("""
    <div class="hamburger-btn" onclick="toggleSidebar()">
        <div class="hamburger-line"></div>
        <div class="hamburger-line"></div>
        <div class="hamburger-line"></div>
    </div>
    
    <script>
        function toggleSidebar() {
            const sidebar = window.parent.document.querySelector('[data-testid="stSidebar"]');
            if (sidebar) {
                const currentState = sidebar.getAttribute('aria-expanded');
                if (currentState === 'true' || !currentState) {
                    sidebar.style.marginLeft = '-21rem';
                    sidebar.setAttribute('aria-expanded', 'false');
                } else {
                    sidebar.style.marginLeft = '0';
                    sidebar.setAttribute('aria-expanded', 'true');
                }
            }
        }
        
        // Ensure sidebar is visible on load
        window.addEventListener('load', function() {
            const sidebar = window.parent.document.querySelector('[data-testid="stSidebar"]');
            if (sidebar) {
                sidebar.style.transition = 'margin-left 0.3s ease';
            }
        });
    </script>
    """, unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "channel_id" not in st.session_state:
        st.session_state["channel_id"] = None
    if "active_channel" not in st.session_state:
        st.session_state["active_channel"] = None
    if "video_df" not in st.session_state:
        st.session_state["video_df"] = pd.DataFrame()


def has_active_channel() -> bool:
    """Check if a channel is currently active."""
    return st.session_state.get("active_channel") is not None

# =====================================================
# EXPORT UTILITIES
# =====================================================

def export_to_csv(df: pd.DataFrame, filename: str = "export") -> bytes:
    """Convert DataFrame to CSV bytes for download."""
    return df.to_csv(index=False).encode('utf-8')


def export_to_excel(df: pd.DataFrame, filename: str = "export") -> bytes:
    """Convert DataFrame to Excel bytes for download."""
    buffer = io.BytesIO()
    try:
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Data', index=False)
        return buffer.getvalue()
    except ImportError:
        st.warning("Excel export requires openpyxl. Install with: pip install openpyxl")
        return b""


def generate_pdf_report(channel_data: dict, video_df: pd.DataFrame) -> bytes:
    """Generate a PDF report with channel analytics."""
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#FF0000'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph(f"YouTube Analytics Report", title_style))
        story.append(Paragraph(f"{channel_data.get('channel_name', 'Channel')}", styles['Heading2']))
        story.append(Spacer(1, 0.2*inch))
        
        # Report metadata
        report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        story.append(Paragraph(f"<b>Generated:</b> {report_date}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Channel metrics
        story.append(Paragraph("Channel Overview", styles['Heading2']))
        metrics_data = [
            ['Metric', 'Value'],
            ['Subscribers', format_large_number(channel_data.get('subscribers', 0))],
            ['Total Views', format_large_number(channel_data.get('total_views', 0))],
            ['Total Videos', str(channel_data.get('total_videos', 0))],
            ['Avg Views/Video', format_large_number(channel_data.get('total_views', 0) / max(1, channel_data.get('total_videos', 1)))]
        ]
        
        metrics_table = Table(metrics_data, colWidths=[3*inch, 3*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF0000')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(metrics_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Top videos
        if not video_df.empty:
            story.append(Paragraph("Top 10 Videos by Views", styles['Heading2']))
            top_videos = video_df.nlargest(10, 'view_count')[['title', 'view_count', 'engagement_rate']]
            
            video_data = [['Title', 'Views', 'Engagement %']]
            for _, row in top_videos.iterrows():
                video_data.append([
                    row['title'][:50] + '...' if len(row['title']) > 50 else row['title'],
                    format_large_number(row['view_count']),
                    f"{row['engagement_rate']:.2f}%"
                ])
            
            video_table = Table(video_data, colWidths=[3.5*inch, 1.5*inch, 1.5*inch])
            video_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#DC143C')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8)
            ]))
            
            story.append(video_table)
        
        # Build PDF
        doc.build(story)
        return buffer.getvalue()
        
    except ImportError:
        st.warning("PDF export requires reportlab. Install with: pip install reportlab")
        return b""
    except Exception as e:
        st.error(f"Error generating PDF: {e}")
        return b""


def create_export_widget(video_df: pd.DataFrame, channel_name: str = ""):
    """Create export buttons for video data."""
    exp_col1, exp_col2, exp_col3 = st.columns(3)
    
    with exp_col1:
        csv_data = export_to_csv(video_df, f"videos_{channel_name}")
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name=f"videos_{channel_name}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            key=f"csv_export_{channel_name}",
            use_container_width=True
        )
    
    with exp_col2:
        excel_data = export_to_excel(video_df, f"videos_{channel_name}")
        if excel_data:
            st.download_button(
                label="📊 Download Excel",
                data=excel_data,
                file_name=f"videos_{channel_name}_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"excel_export_{channel_name}",
                use_container_width=True
            )
    
    with exp_col3:
        json_data = video_df.to_json(orient='records', indent=2).encode('utf-8')
        st.download_button(
            label="📋 Download JSON",
            data=json_data,
            file_name=f"videos_{channel_name}_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            key=f"json_export_{channel_name}",
            use_container_width=True
        )


def create_advanced_export_widget(channel_data: dict, video_df: pd.DataFrame):
    """Create advanced export options including PDF reports."""
    st.markdown("### 📥 Export Options")
    
    export_tabs = st.tabs(["📊 Data Export", "📄 PDF Report", "🎨 Custom Report"])
    
    with export_tabs[0]:
        st.markdown("Download raw data in various formats")
        create_export_widget(video_df, channel_data.get('channel_name', 'channel'))
    
    with export_tabs[1]:
        st.markdown("Generate a comprehensive PDF report with charts and insights")
        if st.button("📄 Generate PDF Report", use_container_width=True):
            with st.spinner("Generating PDF report..."):
                pdf_data = generate_pdf_report(channel_data, video_df)
                if pdf_data:
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_data,
                        file_name=f"report_{channel_data.get('channel_name', 'channel')}_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    st.success("✅ PDF report generated successfully!")
    
    with export_tabs[2]:
        st.markdown("Customize your report with selected metrics")
        
        metrics_to_include = st.multiselect(
            "Select metrics to include",
            ["Subscribers", "Total Views", "Total Videos", "Engagement Rate", "Top Videos", "Video Statistics"],
            default=["Subscribers", "Total Views", "Top Videos"]
        )
        
        if st.button("📊 Generate Custom Report", use_container_width=True):
            # Create custom filtered dataframe
            custom_df = video_df.copy()
            
            if "Top Videos" in metrics_to_include:
                custom_df = custom_df.nlargest(20, 'view_count')
            
            csv_data = export_to_csv(custom_df, f"custom_report_{channel_data.get('channel_name', 'channel')}")
            st.download_button(
                label="📥 Download Custom Report (CSV)",
                data=csv_data,
                file_name=f"custom_report_{channel_data.get('channel_name', 'channel')}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
