#!/bin/bash

# Manual Scraper Trigger Script for EC2
# Usage: ssh user@server 'bash /path/to/run_scraper.sh'
# Or: ./run_scraper.sh (when logged into EC2)

set -e

echo "========================================================================"
echo "  Newcraft Web Scraper - Manual Trigger"
echo "========================================================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Working directory: $SCRIPT_DIR"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Error: Virtual environment not found!"
    echo "Please run setup_ec2.sh first to set up the environment."
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Verify Python and packages
echo "🐍 Python version: $(python --version)"
echo ""

# Check for required environment variables
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create .env file with required credentials:"
    echo "  - newcraft_USERNAME"
    echo "  - newcraft_PASSWORD"
    echo "  - SUPABASE_URL"
    echo "  - SUPABASE_KEY"
    exit 1
fi

# Load environment variables
echo "🔑 Loading environment variables from .env..."
export $(grep -v '^#' .env | xargs)
echo ""

# Verify credentials are loaded
if [ -z "$newcraft_USERNAME" ] || [ -z "$newcraft_PASSWORD" ]; then
    echo "❌ Error: Missing newcraft credentials in .env file"
    exit 1
fi

if [ -z "$SUPABASE_URL" ] || [ -z "$SUPABASE_KEY" ]; then
    echo "⚠️  Warning: Missing Supabase credentials. Upload will be disabled."
fi

# Run the daily scraper
echo "========================================================================"
echo "  Starting Scraper Workflow"
echo "========================================================================"
echo ""
echo "📅 Timestamp: $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo ""

# Run the daily scraper (EC2 version)
python daily_scraper_ec2.py

# Check exit status
if [ $? -eq 0 ]; then
    echo ""
    echo "========================================================================"
    echo "  ✅ SCRAPER COMPLETED SUCCESSFULLY"
    echo "========================================================================"
    echo "📊 Output: newcraft_product_data.csv"
    if [ -f "newcraft_product_data.csv" ]; then
        LINES=$(wc -l < newcraft_product_data.csv)
        SIZE=$(du -h newcraft_product_data.csv | cut -f1)
        echo "📈 CSV Stats: $LINES rows, $SIZE"
    fi
    echo "🕐 Finished: $(date '+%Y-%m-%d %H:%M:%S %Z')"
    echo "========================================================================"
else
    echo ""
    echo "========================================================================"
    echo "  ❌ SCRAPER FAILED"
    echo "========================================================================"
    echo "Check the logs above for error details."
    exit 1
fi
