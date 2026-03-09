# Quick Reference Card - YouTube Analytics Dashboard

## 🚀 Quick Start

```bash
# Setup (Windows)
setup.bat

# Setup (Mac/Linux) 
bash setup.sh

# Run
streamlit run app.py
```

Opens at: **http://localhost:8501**

## 📋 File Structure at a Glance

```
youtube_dashboard/
├── app.py                    ← Start here
├── ui_helpers.py             ← Helper utilities (new)
├── requirements.txt          ← Dependencies
├── setup.bat / setup.sh      ← Installation scripts (new)
└── pages/
    ├── 1_Channel.py         ← Manage channels
    ├── 2_Dashboard.py       ← View analytics
    ├── 3_Videos.py          ← Explore videos
    └── 4_Comparision.py     ← Compare channels
```

## 🎨 Design System

| Element | Color | Notes |
|---------|-------|-------|
| Primary | #667eea | Purple-blue gradient |
| Secondary | #764ba2 | Deep purple |
| Accent | #4dd0e1 | Cyan highlights |
| Dark | #27293d | Sidebar background |
| Light | #f5f7fa | General background |

## 📊 Pages Overview

| Page | Icon | Purpose |
|------|------|---------|
| Channel | 📌 | Manage channels |
| Dashboard | 📈 | Analytics charts |
| Videos | 🎥 | Search & filter videos |
| Comparison | ⚖️ | Compare 2 channels |

## 🔑 Key Functions

### ui_helpers.py
```python
get_recent_channels(limit=5)     # Fetch recent channels
get_all_channels()               # Get all channels
format_large_number(num)         # 1000000 → 1.0M
init_session_state()             # Initialize state
has_active_channel()             # Check if channel loaded
```

### Channel Operations
```python
get_channel_data(channel_id)     # Fetch channel from API
get_all_video_data(channel_id)   # Fetch media from API
store_channel_data(...)          # Save to database
```

## 📈 Chart Types

| Name | Location | Type |
|------|----------|------|
| Views Over Time | Dashboard | Line + Area |
| Top 10 Videos | Dashboard | Bar (horizontal) |
| Engagement Trends | Dashboard | Area |
| Posting Pattern | Dashboard | Bar (vertical) |
| Metrics Comparison | Comparison | Bar (grouped) |
| Radar Chart | Comparison | Radar |
| Distribution | Videos | Histogram |

## 🔍 Filtering Options

### Video Explorer
- Title search
- Engagement rate (0-max%)
- Minimum views filter
- 5 sort options
- Table or card view

### Channel Comparison
- Select 2 channels
- 3 comparison visualizations
- Auto-generated insights

## 💾 Database Schema Quick View

```sql
channels (channel_id PK)
├── subscribers
├── total_views
├── total_videos
└── created_date

videos (video_id PK)
├── channel_id (FK)
├── title
├── publish_date
└── duration_seconds

video_statistics (id PK)
├── video_id (FK)
├── views
├── likes
└── comments
```

## 🛠️ Common Tasks

### Add a Channel
1. Go to 📌 Channel page
2. Paste Channel ID
3. Click "Fetch & Analyze"
4. View results

### View Analytics
1. Go to 📈 Dashboard
2. Choose channel (if not loaded)
3. Review metrics and charts
4. Hover charts for details

### Find Top Videos
1. Go to 🎥 Videos
2. Sort "Views (High to Low)"
3. Or use engagement filter
4. Switch to table view

### Compare Channels
1. Go to ⚖️ Comparison
2. Select 2 channels
3. View charts and insights
4. Check performance metrics

## ⚙️ Configuration

### .env File Template
```env
YOUTUBE_API_KEY=your_key_here
DB_USER=root
DB_PASSWORD=password
DB_HOST=localhost
DB_NAME=youtube_analytics
```

### Get Channel ID
1. YouTube Studio → Settings
2. Find "Channel ID" section
3. Copy ID

### Get API Key
1. Google Cloud Console
2. Enable YouTube Data API v3
3. Create API Key
4. Add to .env

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "No channels" | Fetch one from Channel page |
| Charts missing | Run: `pip install plotly` |
| DB connection error | Check .env credentials |
| API quota exceeded | Wait 24 hours or upgrade |
| Cache issues | `streamlit cache clear` |

## 📊 Metrics Explained

| Metric | Formula |
|--------|---------|
| Engagement % | (likes + comments) / views × 100 |
| Avg Views | total_views / total_videos |
| View/Sub Ratio | total_views / subscribers |

## 🎯 Best Practices

1. **Fresh Data**: Fetch channels weekly
2. **Backups**: Regular MySQL backups
3. **Monitor**: Check API quotas
4. **Clean**: Remove test channels
5. **Secure**: Keep .env private

## 📱 Responsive Design

- Desktop: Full width, all charts visible
- Tablet: Stacked columns, responsive
- Mobile: Single column, scrollable

## ⌨️ Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Refresh | F5 |
| Clear Cache | Ctrl+Shift+C (Streamlit) |
| Search | Ctrl+F |

## 📞 Support Resources

- 📖 README.md - Full documentation
- 🧪 TESTING_GUIDE.md - QA procedures
- 🎨 UI_MODERNIZATION.md - Design details
- 📋 REFACTORING_SUMMARY.md - Changes overview

## 🚀 Performance Tips

### Fast Loading
- Clear cache: `streamlit cache clear`
- Limit videos displayed (oldest first by default)
- Pin large dataframes with `@st.cache_data`

### Smooth Charts
- Zoom to date range if many videos
- Use sampling for 1000+ videos
- Check MySQL indexing

## 🔐 Security Checklist

- [ ] .env file added to .gitignore
- [ ] API key never committed
- [ ] Database credentials secured
- [ ] Passwords strong
- [ ] Regular backups scheduled

## 📈 upgrade Path

Phase 2 ✅ Complete:
- [x] UI modernization
- [x] Interactive charts
- [x] Advanced analytics

Phase 3 Coming:
- [ ] Sentiment analysis
- [ ] Forecasting
- [ ] Export reports
- [ ] Real-time sync

## 🎓 Learning Resources

1. **Streamlit Docs**: https://docs.streamlit.io
2. **Plotly Charts**: https://plotly.com/python/
3. **YouTube API**: https://developers.google.com/youtube/
4. **SQLAlchemy**: https://docs.sqlalchemy.org/

---

**Version**: 2.0.0
**Status**: Production Ready ✅
**Last Updated**: February 26, 2026
**Bookmark this page for quick reference!**
