# EC2 Deployment - Complete Summary

## 🎯 What's Ready for You

Your Newcraft scraper is now **fully configured for EC2 Ubuntu deployment**. Everything you need is in this project folder.

## 📦 Files to Transfer to EC2

### Transfer ALL files to your EC2 instance:
```bash
# From your local machine (where you have these files):
scp -i /path/to/your-key.pem -r * ubuntu@your-ec2-ip:~/newcraft-scraper/
```

Or if you prefer rsync:
```bash
rsync -avz -e "ssh -i /path/to/your-key.pem" * ubuntu@your-ec2-ip:~/newcraft-scraper/
```

## 🚀 Installation on EC2 (3 Commands)

Once files are uploaded, run these commands on your EC2 instance:

```bash
# 1. Navigate to the project directory
cd ~/newcraft-scraper

# 2. Run the automated setup (installs everything)
chmod +x setup_ec2.sh
./setup_ec2.sh

# 3. Enable daily automation
sudo systemctl enable newcraft-scheduler
sudo systemctl start newcraft-scheduler
```

**That's it!** The scraper will now run automatically every day at 5 PM AEST.

## ✅ What the Setup Script Does

The `setup_ec2.sh` script automatically:
1. ✓ Updates Ubuntu packages
2. ✓ Installs Python 3 and pip
3. ✓ Installs Google Chrome
4. ✓ Installs ChromeDriver for Selenium
5. ✓ Creates Python virtual environment
6. ✓ Installs all Python dependencies (from requirements.txt)
7. ✓ Creates `.env` file with your credentials
8. ✓ Sets up systemd service for daily scheduling
9. ✓ Makes all scripts executable

**Total setup time: ~5 minutes**

## 🧪 Testing Before Going Live

After setup completes, test the scraper manually:

```bash
source venv/bin/activate
python test_daily_scraper_ec2.py
```

This runs the complete workflow immediately:
- Login to newcraft.com.au
- Scrape all 714 products
- Save to CSV
- Upload to Supabase

Expected runtime: 10-15 minutes

## 📊 Monitoring Your Scraper

### Check if the scheduler is running:
```bash
sudo systemctl status newcraft-scheduler
```

### View live logs:
```bash
sudo journalctl -u newcraft-scheduler -f
```

### View recent activity:
```bash
sudo journalctl -u newcraft-scheduler -n 100
```

## 🔧 Key Differences from Replit

| Feature | Replit | EC2 Ubuntu |
|---------|--------|------------|
| **Environment Variables** | Replit Secrets | `.env` file |
| **Scheduler** | Replit Workflows | systemd service |
| **Python Environment** | Pre-configured | Virtual environment (venv) |
| **Chrome/Selenium** | Pre-installed | Installed by setup script |
| **Daily Scripts** | `daily_scraper.py` | `daily_scraper_ec2.py` |
| **Scheduler Script** | `scheduler.sh` | `scheduler_ec2.py` |

## 📁 Important Files on EC2

After setup, your EC2 directory will look like:

```
~/newcraft-scraper/
├── venv/                      # Python virtual environment
├── .env                       # Your credentials (auto-created)
├── daily_scraper_ec2.py      # Main workflow
├── scheduler_ec2.py          # Scheduler daemon
├── newcraft_product_data.csv # Daily output
└── (all other files)
```

## 🔒 Security Notes

Your credentials are stored in `.env` file:
```bash
# View/edit credentials
nano .env

# Protect the file
chmod 600 .env
```

## 📅 Daily Schedule

- **Time:** 17:00 AEST (5:00 PM Australian Eastern Standard Time)
- **What happens:**
  1. Login and get fresh cookies
  2. Scrape 714 products
  3. Save to `newcraft_product_data.csv`
  4. Upload to Supabase `newcraft_daily_data` table

## 🛠 Common Management Commands

```bash
# Start the scheduler
sudo systemctl start newcraft-scheduler

# Stop the scheduler
sudo systemctl stop newcraft-scheduler

# Restart the scheduler
sudo systemctl restart newcraft-scheduler

# Enable auto-start on boot
sudo systemctl enable newcraft-scheduler

# Disable auto-start on boot
sudo systemctl disable newcraft-scheduler

# View status
sudo systemctl status newcraft-scheduler
```

## 🆘 If Something Goes Wrong

### 1. Check the logs
```bash
sudo journalctl -u newcraft-scheduler -n 50
```

### 2. Run manually to see errors
```bash
source venv/bin/activate
python test_daily_scraper_ec2.py
```

### 3. Verify Chrome/ChromeDriver
```bash
google-chrome --version
chromedriver --version
```

### 4. Reinstall if needed
```bash
./setup_ec2.sh
```

## 💾 System Requirements

**Minimum EC2 Instance:**
- Type: `t2.small` or larger (t2.micro works but tight on RAM)
- RAM: 2 GB minimum
- Storage: 8 GB minimum
- OS: Ubuntu 20.04 LTS or Ubuntu 22.04 LTS

**Network Requirements:**
- Outbound HTTPS (port 443) access to:
  - newcraft.com.au
  - supabase.co

## 📖 Complete Documentation

For more details, see:
- `README_EC2.md` - Quick start guide
- `EC2_DEPLOYMENT.md` - Complete deployment documentation
- `AUTOMATION_GUIDE.md` - How automation works
- `SUPABASE_SETUP.md` - Database configuration

## 🎉 You're All Set!

Once you complete the 3-step installation, your scraper will:
- ✅ Run automatically every day at 5 PM AEST
- ✅ Save data to CSV and Supabase
- ✅ Auto-restart if it crashes
- ✅ Start automatically when EC2 boots
- ✅ Log all activity for monitoring

No manual intervention needed after setup! 🚀

---

**Questions?** Check the documentation files or run commands with `-h` flag for help.
