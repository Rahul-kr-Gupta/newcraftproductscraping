# SSH Manual Trigger Guide

This guide explains how to manually trigger the scraper on EC2 via SSH.

## Prerequisites

✅ EC2 instance set up (ran `setup_ec2.sh`)  
✅ Virtual environment created  
✅ `.env` file configured with credentials  
✅ SSH access to EC2 instance  

---

## Method 1: Direct SSH Command (Recommended)

Trigger the scraper from your local machine without logging into EC2:

```bash
ssh ubuntu@your-ec2-ip 'bash /home/ubuntu/newcraft-scraper/run_scraper.sh'
```

**Replace:**
- `ubuntu` with your EC2 username
- `your-ec2-ip` with your EC2 instance IP address
- `/home/ubuntu/newcraft-scraper` with your actual project path

### Example:
```bash
ssh ubuntu@54.123.45.67 'bash /home/ubuntu/newcraft-scraper/run_scraper.sh'
```

---

## Method 2: Run After SSH Login

1. **SSH into your EC2 instance:**
   ```bash
   ssh ubuntu@your-ec2-ip
   ```

2. **Navigate to project directory:**
   ```bash
   cd /home/ubuntu/newcraft-scraper
   ```

3. **Run the scraper:**
   ```bash
   ./run_scraper.sh
   ```

   Or:
   ```bash
   bash run_scraper.sh
   ```

---

## What the Script Does

When you run `run_scraper.sh`, it automatically:

1. ✅ Checks if virtual environment exists
2. ✅ Activates the virtual environment (`venv`)
3. ✅ Loads environment variables from `.env` file
4. ✅ Verifies all required credentials are present
5. ✅ Runs the complete scraping workflow:
   - Login and save cookies
   - Clear Supabase table & CSV file
   - Scrape all 714 products with real-time upload
6. ✅ Shows completion status and statistics

---

## Expected Output

```
========================================================================
  Newcraft Web Scraper - Manual Trigger
========================================================================

Working directory: /home/ubuntu/newcraft-scraper

🔧 Activating virtual environment...
🐍 Python version: Python 3.11.x

🔑 Loading environment variables from .env...

========================================================================
  Starting Scraper Workflow
========================================================================

📅 Timestamp: 2025-11-21 14:30:45 AEST

========================================================================
NEWCRAFT DAILY SCRAPER
========================================================================

STEP 1: Login and Cookie Generation
... (login process)

STEP 2: Product Scraping with Real-Time Supabase Upload
[1/714] Scraping: https://...
  ✓ Product Name
  📤 Uploaded to Supabase

... (continues for all products)

========================================================================
  ✅ SCRAPER COMPLETED SUCCESSFULLY
========================================================================
📊 Output: newcraft_product_data.csv
📈 CSV Stats: 715 rows, 2.3M
🕐 Finished: 2025-11-21 14:45:30 AEST
========================================================================
```

---

## Monitoring Progress

### While Running Locally (SSH logged in):
- Watch the real-time output in your terminal
- See each product being scraped and uploaded

### While Running Remotely (via SSH command):
- All output will stream to your local terminal
- You can safely Ctrl+C to disconnect (scraper continues running)

### To Check If Still Running:
```bash
ssh ubuntu@your-ec2-ip 'ps aux | grep daily_scraper'
```

### To View Recent Logs:
```bash
ssh ubuntu@your-ec2-ip 'tail -f /home/ubuntu/newcraft-scraper/nohup.out'
```

---

## Troubleshooting

### Error: "Virtual environment not found"
**Solution:** Run the setup script first:
```bash
ssh ubuntu@your-ec2-ip 'cd /home/ubuntu/newcraft-scraper && bash setup_ec2.sh'
```

### Error: ".env file not found"
**Solution:** Create the `.env` file with your credentials:
```bash
ssh ubuntu@your-ec2-ip
cd /home/ubuntu/newcraft-scraper
nano .env
```

Add these lines:
```
newcraft_USERNAME=your_username
newcraft_PASSWORD=your_password
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

### Error: "Missing newcraft credentials"
**Solution:** Check that your `.env` file has the correct variable names and values.

### Permission Denied
**Solution:** Make the script executable:
```bash
ssh ubuntu@your-ec2-ip 'chmod +x /home/ubuntu/newcraft-scraper/run_scraper.sh'
```

---

## Run in Background (Non-blocking)

If you want to trigger the scraper and disconnect immediately:

```bash
ssh ubuntu@your-ec2-ip 'cd /home/ubuntu/newcraft-scraper && nohup ./run_scraper.sh > scraper_output.log 2>&1 &'
```

Then check the log file later:
```bash
ssh ubuntu@your-ec2-ip 'cat /home/ubuntu/newcraft-scraper/scraper_output.log'
```

---

## Quick Reference

| Task | Command |
|------|---------|
| **Trigger scraper** | `ssh user@ip 'bash /path/to/run_scraper.sh'` |
| **Check if running** | `ssh user@ip 'ps aux \| grep daily_scraper'` |
| **View output file** | `ssh user@ip 'head /path/to/newcraft_product_data.csv'` |
| **Download CSV** | `scp user@ip:/path/to/newcraft_product_data.csv ./` |
| **Check systemd status** | `ssh user@ip 'systemctl --user status newcraft-scraper'` |

---

## Notes

- ✅ The script automatically activates the virtual environment
- ✅ Environment variables are loaded from `.env` file
- ✅ The scraper clears and rebuilds data from scratch each run
- ✅ Real-time upload to Supabase happens during scraping
- ✅ You can run this as many times as needed (manual testing)
- ✅ This is separate from the automatic daily 5 PM AEST schedule

---

## Compare: Automatic vs Manual

| Aspect | Automatic (systemd) | Manual (run_scraper.sh) |
|--------|---------------------|-------------------------|
| **Trigger** | Timer (5 PM AEST daily) | SSH command |
| **When** | Scheduled | On-demand |
| **Control** | systemd service | Direct script execution |
| **Logs** | journalctl | Terminal output |
| **Use Case** | Daily automation | Testing, troubleshooting |

Both methods use the same scraping code and produce identical results!

---

**Ready to test?** Run:
```bash
ssh ubuntu@YOUR_EC2_IP 'bash /home/ubuntu/newcraft-scraper/run_scraper.sh'
```
