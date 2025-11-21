# EC2 Ubuntu Deployment Guide

## Overview
This guide explains how to deploy the Newcraft scraper on an EC2 Ubuntu instance with automatic daily scheduling.

## Prerequisites
- EC2 Ubuntu instance (t2.micro or larger recommended)
- SSH access to your EC2 instance
- Security group allowing outbound HTTPS traffic

## Installation Steps

### 1. Connect to Your EC2 Instance
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

### 2. Upload Project Files
Transfer all project files to your EC2 instance:

```bash
# From your local machine:
scp -i your-key.pem -r * ubuntu@your-ec2-ip:~/newcraft-scraper/
```

Or clone from a Git repository:
```bash
git clone your-repo-url newcraft-scraper
cd newcraft-scraper
```

### 3. Run the Setup Script
```bash
cd newcraft-scraper
chmod +x setup_ec2.sh
./setup_ec2.sh
```

This script will:
- Update system packages
- Install Python 3 and pip
- Install Google Chrome and ChromeDriver
- Create a Python virtual environment
- Install all Python dependencies
- Create a `.env` file with your credentials
- Set up a systemd service for scheduling

### 4. Review Environment Variables
```bash
nano .env
```

Verify these credentials are correct:
```
newcraft_USERNAME=barryspetfoodandwire
newcraft_PASSWORD=Petfood#123
SUPABASE_URL=https://odpysbkgdzwcnwkrwrsw.supabase.co
SUPABASE_KEY=your-supabase-key
```

### 5. Test the Scraper Manually
```bash
source venv/bin/activate
python test_daily_scraper_ec2.py
```

This will run the complete workflow:
1. Login and save cookies
2. Scrape all 714 products
3. Save to CSV
4. Upload to Supabase

Expected runtime: 10-15 minutes

### 6. Enable Daily Automation

#### Start the scheduler service:
```bash
sudo systemctl enable newcraft-scheduler
sudo systemctl start newcraft-scheduler
```

#### Check service status:
```bash
sudo systemctl status newcraft-scheduler
```

You should see:
```
● newcraft-scheduler.service - Newcraft Daily Scraper Scheduler
   Loaded: loaded
   Active: active (running)
```

### 7. Monitor the Scheduler

#### View live logs:
```bash
sudo journalctl -u newcraft-scheduler -f
```

#### View recent logs:
```bash
sudo journalctl -u newcraft-scheduler -n 100
```

#### Stop the scheduler:
```bash
sudo systemctl stop newcraft-scheduler
```

#### Restart the scheduler:
```bash
sudo systemctl restart newcraft-scheduler
```

## File Structure on EC2

```
~/newcraft-scraper/
├── venv/                          # Python virtual environment
├── .env                           # Environment variables (credentials)
├── requirements.txt               # Python dependencies
├── setup_ec2.sh                   # Setup script
├── daily_scraper_ec2.py          # Main workflow orchestrator
├── scheduler_ec2.py              # Scheduler daemon
├── login_and_save_cookies_.py    # Login script
├── scrape_products_with_cookies.py  # Scraper script
├── upload_to_supabase.py         # Supabase upload script
├── test_daily_scraper_ec2.py     # Manual test script
├── newcraft_cookies.json         # Session cookies (auto-generated)
├── newcraft_product_data.csv     # Daily output (auto-generated)
└── attached_assets/
    └── newcraft_sku_rows_1762764628083.csv  # Product URLs
```

## Systemd Service Details

The scheduler runs as a systemd service:
- **Service name:** `newcraft-scheduler`
- **User:** Your Ubuntu user
- **Working directory:** `/home/ubuntu/newcraft-scraper`
- **Python:** Uses virtual environment Python
- **Auto-restart:** Yes (if it crashes)
- **Start on boot:** Yes (after enabling)

## Schedule

- **Time:** 17:00 AEST (5:00 PM Australian Eastern Standard Time)
- **Frequency:** Daily
- **Output:** Fresh data saved to CSV and Supabase

## Manual Operations

### Run scraper immediately:
```bash
cd ~/newcraft-scraper
source venv/bin/activate
python test_daily_scraper_ec2.py
```

### Test only the login:
```bash
python login_and_save_cookies_.py
```

### Test only the scraper:
```bash
python scrape_products_with_cookies.py
```

### Test only Supabase upload:
```bash
python test_supabase_upload.py
```

## Cron Alternative

If you prefer using cron instead of systemd:

```bash
crontab -e
```

Add this line:
```
0 17 * * * cd /home/ubuntu/newcraft-scraper && /home/ubuntu/newcraft-scraper/venv/bin/python daily_scraper_ec2.py >> /home/ubuntu/scraper.log 2>&1
```

This runs at 17:00 UTC. Adjust for your timezone if needed.

## Security Best Practices

### 1. Protect .env file
```bash
chmod 600 .env
```

### 2. Use IAM roles (if on AWS)
Instead of storing credentials in `.env`, use EC2 IAM roles to access Supabase or other AWS services.

### 3. Regular updates
```bash
sudo apt-get update
sudo apt-get upgrade -y
```

### 4. Firewall configuration
```bash
sudo ufw allow ssh
sudo ufw allow out 443/tcp  # HTTPS
sudo ufw enable
```

## Troubleshooting

### Selenium/Chrome issues
```bash
# Verify Chrome is installed
google-chrome --version

# Verify ChromeDriver is installed
chromedriver --version

# Reinstall if needed
./setup_ec2.sh
```

### Permission denied errors
```bash
chmod +x *.py
chmod +x *.sh
```

### Service won't start
```bash
# Check logs
sudo journalctl -u newcraft-scheduler -n 50

# Check service file
sudo systemctl cat newcraft-scheduler

# Reload systemd
sudo systemctl daemon-reload
sudo systemctl restart newcraft-scheduler
```

### Python import errors
```bash
# Activate venv and reinstall
source venv/bin/activate
pip install -r requirements.txt
```

### CSV file not created
```bash
# Check disk space
df -h

# Check permissions
ls -la newcraft_product_data.csv

# Run manually to see errors
source venv/bin/activate
python scrape_products_with_cookies.py
```

## Resource Requirements

### Minimum EC2 Instance
- **Type:** t2.small or larger
- **RAM:** 2 GB minimum (for Chrome)
- **Storage:** 8 GB minimum
- **OS:** Ubuntu 20.04 LTS or newer

### Network Requirements
- Outbound HTTPS (443) to:
  - newcraft.com.au
  - odpysbkgdzwcnwkrwrsw.supabase.co
  - Chrome/ChromeDriver downloads

## Monitoring & Maintenance

### Check daily runs:
```bash
sudo journalctl -u newcraft-scheduler --since "1 day ago" | grep "DAILY WORKFLOW"
```

### View CSV output:
```bash
head -20 newcraft_product_data.csv
wc -l newcraft_product_data.csv  # Should show 715 (714 + header)
```

### Check Supabase uploads:
```bash
sudo journalctl -u newcraft-scheduler --since "1 day ago" | grep "Supabase"
```

## Stopping the Scraper

### Temporary stop:
```bash
sudo systemctl stop newcraft-scheduler
```

### Permanent stop:
```bash
sudo systemctl stop newcraft-scheduler
sudo systemctl disable newcraft-scheduler
```

### Remove completely:
```bash
sudo systemctl stop newcraft-scheduler
sudo systemctl disable newcraft-scheduler
sudo rm /etc/systemd/system/newcraft-scheduler.service
sudo systemctl daemon-reload
```

## Cost Considerations

### EC2 Costs (approximate)
- **t2.micro:** ~$8/month (free tier eligible)
- **t2.small:** ~$17/month
- **Data transfer:** Minimal (< $1/month)

### Supabase Costs
- Free tier: Up to 500 MB database
- Your daily data: ~1 MB per day
- Monthly storage: ~30 MB

## Backup Strategy

### Backup CSV files:
```bash
# Create backup directory
mkdir -p ~/backups

# Backup script (add to cron)
cp newcraft_product_data.csv ~/backups/newcraft_$(date +%Y%m%d).csv

# Keep only last 30 days
find ~/backups -name "newcraft_*.csv" -mtime +30 -delete
```

### Automate backups:
```bash
crontab -e
# Add this line to backup after daily run
30 17 * * * cp /home/ubuntu/newcraft-scraper/newcraft_product_data.csv /home/ubuntu/backups/newcraft_$(date +\%Y\%m\%d).csv
```

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `sudo systemctl status newcraft-scheduler` | Check service status |
| `sudo systemctl restart newcraft-scheduler` | Restart service |
| `sudo journalctl -u newcraft-scheduler -f` | View live logs |
| `source venv/bin/activate` | Activate virtual environment |
| `python test_daily_scraper_ec2.py` | Test scraper manually |
| `nano .env` | Edit credentials |

---

**Setup Date:** November 11, 2025  
**Platform:** EC2 Ubuntu  
**Status:** Production Ready
