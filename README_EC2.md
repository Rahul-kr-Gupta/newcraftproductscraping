# Newcraft Scraper - EC2 Deployment Package

## 🚀 Quick Start for EC2 Ubuntu

### Step 1: Upload Files to EC2
```bash
# From your local machine, upload all files to EC2
scp -i your-key.pem -r * ubuntu@your-ec2-ip:~/newcraft-scraper/
```

### Step 2: Run Setup
```bash
# SSH into your EC2 instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Navigate to the project directory
cd newcraft-scraper

# Run the automated setup
chmod +x setup_ec2.sh
./setup_ec2.sh
```

This will install everything automatically:
- Python 3 and dependencies
- Google Chrome and ChromeDriver
- Python virtual environment
- All required packages
- Systemd service for scheduling

### Step 3: Test the Scraper
```bash
source venv/bin/activate
python test_daily_scraper_ec2.py
```

### Step 4: Enable Daily Automation
```bash
sudo systemctl enable newcraft-scheduler
sudo systemctl start newcraft-scheduler
```

### Step 5: Monitor
```bash
# Check status
sudo systemctl status newcraft-scheduler

# View live logs
sudo journalctl -u newcraft-scheduler -f
```

## ✅ What You Get

### Automated Daily Workflow
Every day at **5:00 PM AEST**, the system automatically:
1. Logs into newcraft.com.au
2. Scrapes 714 products
3. Saves data to CSV
4. Uploads to Supabase database

### Dual Data Storage
- **Local CSV:** `newcraft_product_data.csv`
- **Supabase Database:** `newcraft_daily_data` table

## 📁 Files Included

### EC2-Specific Files
- `setup_ec2.sh` - Automated installation script
- `daily_scraper_ec2.py` - Main workflow orchestrator
- `scheduler_ec2.py` - Daily scheduler daemon
- `test_daily_scraper_ec2.py` - Manual testing tool
- `requirements.txt` - Python dependencies
- `.env` - Environment variables (auto-created)

### Core Scraper Files
- `login_and_save_cookies_.py` - Authentication
- `scrape_products_with_cookies.py` - Product scraper
- `upload_to_supabase.py` - Database upload
- `attached_assets/newcraft_sku_rows_1762764628083.csv` - Product URLs

### Documentation
- `EC2_DEPLOYMENT.md` - Complete deployment guide
- `AUTOMATION_GUIDE.md` - Automation overview
- `SUPABASE_SETUP.md` - Supabase integration details

## 🔧 Configuration

### Environment Variables (.env)
```
newcraft_USERNAME=barryspetfoodandwire
newcraft_PASSWORD=Petfood#123
SUPABASE_URL=https://odpysbkgdzwcnwkrwrsw.supabase.co
SUPABASE_KEY=your-key-here
```

### Schedule Time
Edit `scheduler_ec2.py` to change the schedule:
```python
SCHEDULE_HOUR = 17    # 5 PM
SCHEDULE_MINUTE = 0   # On the hour
```

## 🧪 Manual Testing

```bash
# Activate virtual environment
source venv/bin/activate

# Test full workflow
python test_daily_scraper_ec2.py

# Test individual components
python login_and_save_cookies_.py       # Login only
python scrape_products_with_cookies.py  # Scrape only
python upload_to_supabase.py           # Upload only
```

## 📊 Monitoring Commands

```bash
# Check service status
sudo systemctl status newcraft-scheduler

# View live logs
sudo journalctl -u newcraft-scheduler -f

# View recent logs
sudo journalctl -u newcraft-scheduler -n 100

# Restart service
sudo systemctl restart newcraft-scheduler

# Stop service
sudo systemctl stop newcraft-scheduler
```

## 💾 System Requirements

### Minimum EC2 Instance
- **Type:** t2.small or larger (t2.micro works but is tight on RAM)
- **RAM:** 2 GB minimum (Chrome needs memory)
- **Storage:** 8 GB minimum
- **OS:** Ubuntu 20.04 LTS or Ubuntu 22.04 LTS

### Network
- Outbound HTTPS (port 443) access required for:
  - newcraft.com.au
  - supabase.co
  - Chrome/ChromeDriver downloads

## 🔒 Security

### Protect Your Credentials
```bash
chmod 600 .env
```

### Keep System Updated
```bash
sudo apt-get update
sudo apt-get upgrade -y
```

## 📈 Expected Performance

- **Daily runtime:** 10-15 minutes
- **CPU usage:** Low (except during scraping)
- **Memory usage:** ~500 MB - 1 GB during scraping
- **Network:** Minimal (~10 MB per run)
- **Storage:** ~1 MB CSV per day

## 🆘 Troubleshooting

### Service won't start
```bash
sudo journalctl -u newcraft-scheduler -n 50
sudo systemctl daemon-reload
sudo systemctl restart newcraft-scheduler
```

### Chrome/Selenium errors
```bash
google-chrome --version
chromedriver --version
./setup_ec2.sh  # Re-run setup if needed
```

### CSV not created
```bash
# Run manually to see errors
source venv/bin/activate
python scrape_products_with_cookies.py
```

### Import errors
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## 📞 Support

For detailed information, see:
- `EC2_DEPLOYMENT.md` - Complete deployment guide
- `AUTOMATION_GUIDE.md` - Automation details
- `SUPABASE_SETUP.md` - Database configuration

## 🎯 Quick Reference

| Task | Command |
|------|---------|
| Install everything | `./setup_ec2.sh` |
| Test manually | `python test_daily_scraper_ec2.py` |
| Start scheduler | `sudo systemctl start newcraft-scheduler` |
| Stop scheduler | `sudo systemctl stop newcraft-scheduler` |
| View logs | `sudo journalctl -u newcraft-scheduler -f` |
| Edit credentials | `nano .env` |
| Change schedule | `nano scheduler_ec2.py` |

---

**Platform:** AWS EC2 Ubuntu  
**Automation:** Systemd service  
**Schedule:** Daily at 5:00 PM AEST  
**Status:** Production Ready ✅
