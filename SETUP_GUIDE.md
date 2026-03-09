# Setup Guide - YouTube Analytics Dashboard

## Quick Start

### 1. Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```env
# YouTube API Configuration
YOUTUBE_API_KEY=your_youtube_api_key_here

# Database Configuration
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_NAME=youtube_analytics
```

### 3. Setup Database

```bash
# Run database setup script
python db_setup.py
```

### 4. Run Application

```bash
# Start the Streamlit application
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

---

## Detailed Setup Instructions

### Prerequisites

- Python 3.8 or higher
- MySQL database server
- YouTube Data API v3 key
- Internet connection

### Step-by-Step Installation

#### 1. Clone or Download Project

```bash
git clone <repository-url>
cd youtube-analytics-dashboard
```

#### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Core Dependencies**:
- streamlit>=1.54.0
- pandas>=2.3.0
- plotly>=5.0.0
- sqlalchemy>=2.0.46
- google-api-python-client>=2.189.0

**Optional Dependencies**:
- openpyxl (for Excel export)
- reportlab (for PDF reports)
- pytest (for testing)

#### 4. Get YouTube API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable "YouTube Data API v3"
4. Create credentials → API Key
5. Copy the API key

#### 5. Setup Database

**Option A: MySQL**
```sql
CREATE DATABASE youtube_analytics;
USE youtube_analytics;
SOURCE schema.sql;
```

**Option B: Using Python Script**
```bash
python db_setup.py
```

#### 6. Configure Environment Variables

Create `.env` file:
```env
YOUTUBE_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_NAME=youtube_analytics
```

#### 7. Verify Installation

```bash
# Test imports
python -c "import streamlit; import pandas; import plotly; print('✅ All dependencies installed')"

# Test database connection
python -c "from db_connection import engine; print('✅ Database connected')"
```

#### 8. Run Application

```bash
streamlit run app.py
```

---

## Testing

### Run Unit Tests

```bash
# Run all tests
pytest test_analytics.py -v

# Run with coverage report
pytest test_analytics.py --cov=. --cov-report=html

# View coverage report
# Open htmlcov/index.html in browser
```

### Run Code Quality Checks

```bash
# Linting
pylint *.py pages/*.py

# Style checking
flake8 . --max-line-length=120

# Auto-formatting
black . --line-length=120
```

---

## Troubleshooting

### Common Issues

#### "Module Not Found" Error
```bash
# Solution: Install missing package
pip install <package-name>

# Or reinstall all
pip install -r requirements.txt --force-reinstall
```

#### "Database Connection Error"
```bash
# Check MySQL is running
# Windows: services.msc → MySQL
# Linux: sudo systemctl status mysql

# Verify credentials in .env file
# Test connection
python -c "from db_connection import engine; engine.connect()"
```

#### "API Quota Exceeded"
```bash
# Solution: Wait 24 hours for quota reset
# Or: Request quota increase in Google Cloud Console
# Temporary: Use cached data
```

#### "Port Already in Use"
```bash
# Change Streamlit port
streamlit run app.py --server.port 8502
```

#### "Import Error: reportlab"
```bash
# PDF export requires reportlab
pip install reportlab

# Or skip PDF features
# Excel export requires openpyxl
pip install openpyxl
```

---

## Configuration Options

### Streamlit Configuration

Create `.streamlit/config.toml`:

```toml
[server]
port = 8501
headless = true

[theme]
primaryColor = "#FF0000"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#FFF5F5"
textColor = "#1a1a1a"

[browser]
gatherUsageStats = false
```

### Database Configuration

Edit `db_connection.py` for custom settings:

```python
# Connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

### Cache Configuration

Adjust cache TTL in functions:

```python
@st.cache_data(ttl=300)  # 5 minutes
# Change to:
@st.cache_data(ttl=600)  # 10 minutes
```

---

## Performance Optimization

### For Large Datasets

1. **Increase Cache Duration**
```python
@st.cache_data(ttl=600)  # 10 minutes instead of 5
```

2. **Reduce Pagination Size**
```python
items_per_page = 10  # Instead of 20
```

3. **Add Database Indexes**
```sql
CREATE INDEX idx_channel_id ON videos(channel_id);
CREATE INDEX idx_publish_date ON videos(publish_date);
CREATE INDEX idx_views ON video_statistics(views);
```

4. **Enable Connection Pooling**
```python
from sqlalchemy.pool import QueuePool
engine = create_engine(DATABASE_URL, poolclass=QueuePool)
```

---

## Deployment

### Local Deployment

```bash
streamlit run app.py
```

### Production Deployment

#### Using Streamlit Cloud

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repository
4. Add secrets in dashboard
5. Deploy

#### Using Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py"]
```

```bash
docker build -t youtube-analytics .
docker run -p 8501:8501 youtube-analytics
```

---

## Usage Guide

### First Time Setup

1. **Start Application**
   ```bash
   streamlit run app.py
   ```

2. **Navigate to Channel Page**
   - Click "📌 Channel" in sidebar

3. **Fetch Channel Data**
   - Enter YouTube Channel ID
   - Click "Fetch Channel Data"
   - Wait for processing

4. **Explore Analytics**
   - Dashboard: Overview metrics
   - Videos: Detailed analysis
   - Comparison: Compare channels
   - Help: Documentation

### Daily Usage

1. **View Recent Channels**
   - Recent channels shown on Channel page
   - Click "Load" to analyze

2. **Search Videos**
   - Go to Videos page
   - Use search and filters
   - Export results

3. **Compare Channels**
   - Go to Comparison page
   - Select 2 channels
   - View metrics and export

---

## Maintenance

### Regular Tasks

#### Clear Cache
```python
# In Streamlit app
st.cache_data.clear()
```

#### Update Data
```bash
# Re-fetch channel data
# Navigate to Channel page
# Click "Fetch Channel Data"
```

#### Backup Database
```bash
mysqldump -u root -p youtube_analytics > backup.sql
```

#### Check Logs
```bash
# View application logs
cat app.log

# View recent errors
tail -f app.log | grep ERROR
```

### Updates

#### Update Dependencies
```bash
pip install --upgrade -r requirements.txt
```

#### Update Application
```bash
git pull origin main
pip install -r requirements.txt
streamlit run app.py
```

---

## Security Best Practices

1. **Never commit .env file**
   - Add to .gitignore
   - Use environment variables

2. **Secure API Keys**
   - Restrict API key usage
   - Set application restrictions
   - Monitor quota usage

3. **Database Security**
   - Use strong passwords
   - Limit user permissions
   - Enable SSL connections

4. **Input Validation**
   - All inputs validated
   - SQL injection prevention
   - XSS protection

---

## Support Resources

### Documentation
- `README.md` - Project overview
- `QUICK_REFERENCE.md` - Quick reference guide
- `ADVANCED_FEATURES.md` - Feature documentation
- `MILESTONE_3_COMPLETION.md` - Completion report

### In-App Help
- Navigate to Help page (❓ in sidebar)
- FAQs and troubleshooting
- Usage instructions
- Keyboard shortcuts

### Code Examples
- `test_analytics.py` - Test examples
- Function docstrings - Usage examples
- Comments in code - Implementation details

---

## Next Steps

After setup:

1. ✅ Fetch your first channel
2. ✅ Explore the dashboard
3. ✅ Try search and filters
4. ✅ Compare channels
5. ✅ Export reports
6. ✅ Read advanced features docs

---

**Version**: 3.0.0  
**Last Updated**: March 2026  
**Support**: Check Help page in application
