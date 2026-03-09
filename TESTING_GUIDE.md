# Testing Guide - YouTube Analytics Dashboard

## Prerequisites
- Python 3.8+
- MySQL database running
- YouTube API key configured in .env
- All dependencies installed from requirements.txt

## Installation

```bash
# Install/update requirements
pip install -r requirements.txt

# Ensure Plotly is installed for interactive charts
pip install plotly>=5.0.0
```

## Running the Dashboard

```bash
# Start the Streamlit app
streamlit run app.py

# The app will open at http://localhost:8501
```

## Testing Checklist

### 1. Main App (app.py)
- [ ] Page loads without errors
- [ ] Gradient background visible
- [ ] Section headers styled correctly
- [ ] Navigation instructions clear
- [ ] Welcome content displays properly

### 2. Channel Overview Page (1_Channel.py)
- [ ] Recent channels load from database
- [ ] Channel cards display with thumbnails
- [ ] "Load Channel" buttons work
- [ ] Valid Channel ID input accepted
- [ ] "Fetch & Analyze" button triggers data fetch
- [ ] Loading spinners display during fetch
- [ ] Success message and balloons show
- [ ] Channel summary displays metrics
- [ ] Error handling for invalid Channel IDs
- [ ] All cards have proper styling

### 3. Analytics Dashboard (2_Dashboard.py)
- [ ] Page loads active channel correctly
- [ ] Warns if no channel selected
- [ ] KPI metrics display (Subscribers, Views, Videos)
- [ ] Views Over Time chart renders
- [ ] Top 10 Videos bar chart displays
- [ ] Engagement Trends chart shows
- [ ] Posting Pattern chart renders
- [ ] All charts are interactive (hover, zoom)
- [ ] Video details table formats numbers correctly
- [ ] Date formatting works
- [ ] Tab switching works smoothly

### 4. Video Explorer (3_Videos.py)
- [ ] Warns if no channel selected
- [ ] Search filter works for video titles
- [ ] Engagement rate slider filters correctly
- [ ] Views slider filters properly
- [ ] All sorting options work:
  - [ ] Views (High to Low)
  - [ ] Engagement Rate (High to Low)
  - [ ] Recent First
  - [ ] Oldest First
  - [ ] Most Liked
- [ ] Table view displays correctly
- [ ] Card view shows thumbnails and metrics
- [ ] Engagement distribution histogram renders
- [ ] Results counter updates
- [ ] Number formatting (K, M, B) works
- [ ] Empty state message if no results

### 5. Channel Comparison (4_Comparision.py)
- [ ] Warns if no channels available
- [ ] Channel selector dropdowns work
- [ ] Same channel warning displays
- [ ] Comparison cards display correctly
- [ ] Styled metric boxes show values
- [ ] Bar chart renders (Plotly)
- [ ] Metrics table displays
- [ ] Radar chart shows normalized values
- [ ] Engagement rate calculated
- [ ] Quick insights generate dynamically
- [ ] All metrics formatted properly

### 6. Helper Module (ui_helpers.py)
- [ ] No import errors
- [ ] format_large_number() works (1000 → 1.0K)
- [ ] Database functions return DataFrames
- [ ] Session state functions work
- [ ] Error handling for DB failures

## Performance Testing

```bash
# Test with multiple channels
1. Fetch 2-3 different YouTube channels
2. Check dashboard load time (should be <5s)
3. Verify chart rendering is smooth
4. Test filtering with large video counts
5. Compare memory usage with multiple tabs open

# Database query performance
- Verify queries complete in <2s
- Check for n+1 query problems
- Monitor database connection pooling
```

## Visual Testing

### Color Scheme
- [ ] Gradient purple-blue visible on buttons
- [ ] Sidebar has dark theme
- [ ] Card shadows present
- [ ] Hover effects work on buttons
- [ ] Chart colors contrast well

### Typography
- [ ] Page titles are prominent
- [ ] KPI numbers are large and readable
- [ ] Labels are visible
- [ ] No text overflow
- [ ] Mobile-friendly layout

### Interactive Elements
- [ ] Buttons have hover states
- [ ] Charts show tooltips on hover
- [ ] Loading spinners animate
- [ ] Success balloons appear
- [ ] Error messages are highlighted

## Data Validation Tests

```python
# Test engagement rate calculation
# Formula: (likes + comments) / views * 100
Example: 100 likes + 50 comments / 5000 views = 3.0%

# Test number formatting
1 → 1
1000 → 1.0K
1000000 → 1.0M
1000000000 → 1.0B

# Test date formatting
YYYY-MM-DDTHH:MM:SSZ → YYYY-MM-DD
```

## Error Handling Tests

```bash
# Test with invalid inputs
1. Invalid Channel ID → should show error
2. Channel with no videos → graceful handling
3. API quota exceeded → helpful error message
4. Database connection fail → error message
5. Missing .env file → alert user

# Test missing data
- Null thumbnails → show placeholder
- Missing engagement data → display "N/A"
- Empty video lists → show info message
```

## Browser Compatibility

Test in:
- [ ] Chrome/Edge (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Mobile browsers

## API & Database Checks

```sql
-- Verify schema is correct
SHOW TABLES;
SELECT COUNT(*) FROM channels;
SELECT COUNT(*) FROM videos;
SELECT COUNT(*) FROM video_statistics;

-- Check data integrity
SELECT * FROM channels LIMIT 1;
SELECT * FROM videos LIMIT 1 WHERE channel_id = 'YOUR_CHANNEL_ID';
```

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "No channels found" | Ensure database is populated via Channel Overview page |
| Charts not rendering | Verify Plotly is installed: `pip install plotly` |
| Styling looks wrong | Clear Streamlit cache: `streamlit cache clear` |
| Session state errors | Refresh browser and reload page |
| Database connection fails | Check .env file and MySQL is running |
| API errors | Verify YouTube API key and quota in Google Console |

## Performance Benchmarks (Target)

- App load time: < 3 seconds
- Page navigation: < 1 second
- Chart rendering: < 2 seconds
- Database queries: < 1 second
- Filter operations: < 500ms

## Accessibility Testing

- [ ] All text readable (font size >= 12pt)
- [ ] Color contrast meets WCAG standards
- [ ] Keyboard navigation works
- [ ] Screen reader friendly (alt text for images)
- [ ] Error messages clear and specific

## Rollback Instructions

If issues occur, rollback to previous version:

```bash
# Revert specific file
git checkout HEAD -- pages/1_Channel.py

# Or restore from backup
cp pages/1_Channel.py.backup pages/1_Channel.py
```

---

**Testing Status**: Ready for QA ✅
**Expected Test Duration**: 30-45 minutes
**Last Updated**: February 26, 2026
