#!/bin/bash
# Setup script for YouTube Analytics Dashboard

echo "=========================================="
echo "YouTube Analytics Dashboard - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # Mac/Linux
    source venv/bin/activate
fi

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Configure .env file with your credentials:"
echo "   - YOUTUBE_API_KEY=your_key_here"
echo "   - DB_USER=your_user"
echo "   - DB_PASSWORD=your_password"
echo "   - DB_HOST=localhost"
echo "   - DB_NAME=youtube_analytics"
echo ""
echo "2. Initialize the database:"
echo "   python db_setup.py"
echo ""
echo "3. Run the application:"
echo "   streamlit run app.py"
echo ""
echo "The app will open at http://localhost:8501"
