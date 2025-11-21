#!/bin/bash
# Setup script for EC2 Ubuntu instance
# Run this script to install all dependencies and configure the scraper

set -e  # Exit on error

echo "======================================================================"
echo "Newcraft Scraper - EC2 Ubuntu Setup"
echo "======================================================================"
echo ""

# Check if running on Ubuntu
if ! [ -f /etc/lsb-release ]; then
    echo "Warning: This script is designed for Ubuntu. Proceeding anyway..."
fi

echo "Step 1: Updating system packages..."
sudo apt-get update -y

echo ""
echo "Step 2: Installing Python 3 and pip..."
sudo apt-get install -y python3 python3-pip python3-venv

echo ""
echo "Step 3: Installing Chrome and ChromeDriver for Selenium..."
# Install Chrome
wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
sudo sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
sudo apt-get update -y
sudo apt-get install -y google-chrome-stable

# Install ChromeDriver
CHROME_VERSION=$(google-chrome --version | awk '{print $3}' | cut -d. -f1)
echo "Installing ChromeDriver for Chrome version $CHROME_VERSION..."
wget -q "https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/$(curl -s https://googlechromelabs.github.io/chrome-for-testing/LATEST_RELEASE_$CHROME_VERSION)/linux64/chromedriver-linux64.zip"
sudo apt-get install -y unzip
unzip -q chromedriver-linux64.zip
sudo mv chromedriver-linux64/chromedriver /usr/local/bin/
sudo chmod +x /usr/local/bin/chromedriver
rm -rf chromedriver-linux64 chromedriver-linux64.zip

echo ""
echo "Step 4: Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo ""
echo "Step 5: Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "Step 6: Setting up environment variables..."
if [ ! -f .env ]; then
    cat > .env << 'EOF'
# Newcraft Login Credentials
newcraft_USERNAME=barryspetfoodandwire
newcraft_PASSWORD=Petfood#123

# Supabase Configuration
SUPABASE_URL=https://odpysbkgdzwcnwkrwrsw.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im9kcHlzYmtnZHp3Y253a3J3cnN3Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2MTI4MTQwMywiZXhwIjoyMDc2ODU3NDAzfQ.fvgtK9ih3y450Avhi9nvkPz9un-k70_u1zN5x8IkB-s
EOF
    echo "✓ Created .env file with credentials"
    echo "  Please review and update .env file if needed"
else
    echo "✓ .env file already exists"
fi

echo ""
echo "Step 7: Setting up systemd service for daily scheduling..."
sudo tee /etc/systemd/system/newcraft-scheduler.service > /dev/null << EOF
[Unit]
Description=Newcraft Daily Scraper Scheduler
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment="PATH=$(pwd)/venv/bin:/usr/local/bin:/usr/bin:/bin"
ExecStart=$(pwd)/venv/bin/python $(pwd)/scheduler_ec2.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

echo ""
echo "Step 8: Making scripts executable..."
chmod +x scheduler.sh
chmod +x daily_scraper_ec2.py
chmod +x scheduler_ec2.py
chmod +x login_and_save_cookies_.py
chmod +x upload_to_supabase.py

echo ""
echo "======================================================================"
echo "✓ Setup Complete!"
echo "======================================================================"
echo ""
echo "Next steps:"
echo "1. Review and update .env file with your credentials (if needed)"
echo "2. Test the scraper manually:"
echo "   source venv/bin/activate"
echo "   python test_daily_scraper_ec2.py"
echo ""
echo "3. Enable the daily scheduler service:"
echo "   sudo systemctl enable newcraft-scheduler"
echo "   sudo systemctl start newcraft-scheduler"
echo ""
echo "4. Check scheduler status:"
echo "   sudo systemctl status newcraft-scheduler"
echo ""
echo "5. View logs:"
echo "   sudo journalctl -u newcraft-scheduler -f"
echo ""
echo "======================================================================"
