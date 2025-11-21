# Newcraft Login & Cookie Saver

## Overview
Python script that logs into the WordPress/WooCommerce site at https://www.newcraft.com.au/ and saves the complete authenticated cookie set to JSON files.

## Recent Changes
- Created `login_and_save_cookies_.py` script (November 10, 2025)
- Successfully configured WordPress login with correct form fields
- Verified successful login and cookie capture (10 cookies including auth tokens)
- Saves cookies in both simple and detailed formats with full metadata

## Project Structure
- `login_and_save_cookies_.py` - Main login script
- `newcraft_cookies.json` - Output file with cookies (simple key-value format)
- `newcraft_cookies_detailed.json` - Output file with detailed cookie information (domain, path, expiry, etc.)

## Usage
Run the script to log in and save cookies:
```bash
python login_and_save_cookies_.py
```

The script will:
1. Load the WordPress login page
2. Submit credentials using the correct WordPress form fields (`log` and `pwd`)
3. Capture all session and authentication cookies
4. Save cookies to two JSON files

## Output
Successfully captures 10 cookies including:
- WordPress authentication cookies
- WooCommerce session cookies
- Security tokens
- Cache and session management cookies

## Dependencies
- requests (HTTP library)
- beautifulsoup4 (HTML parsing, available if needed)
- selenium (browser automation, available if needed)

## Credentials
Stored securely as Replit environment secrets:
- `newcraft_USERNAME` - WordPress username
- `newcraft_PASSWORD` - WordPress password

---

# Product Scraper

## Overview
Comprehensive web scraper that extracts product details from 715 product pages using authenticated cookies.

## Files
- **scrape_products_with_cookies.py** - Main scraper script
- **Input**: `attached_assets/newcraft_sku_rows_1762764628083.csv` (715 product URLs)
- **Output**: `newcraft_product_data.csv` (scraped product data)

## Features
- Loads authentication cookies from `newcraft_cookies.json`
- Automatically refreshes cookies every 100 products
- Extracts comprehensive product data:
  - Product name, SKU, code
  - Prices (regular, sale, current)
  - Stock status and quantity
  - Categories and breadcrumbs
  - Short description
  - Weight and dimensions
- Progress tracking and ETA
- Error handling with retry logic
- Immediate CSV writing (saves progress even if interrupted)

## Usage
First, ensure cookies are fresh:
```bash
python login_and_save_cookies_.py
```

Then run the scraper:
```bash
python scrape_products_with_cookies.py
```

## Output Format
CSV file with columns:
- product_url, product_name, product_code, product_sku
- product_price, regular_price, sale_price
- stock_status, stock_quantity
- categories, short_description
- weight, dimensions, status

## Technical Details
- **Cookie Management**: Cookies are refreshed every 100 products (scheduled) and on-demand when 403 errors occur
- **Error Handling**: Robust retry logic with automatic session refresh
- **Progress Saving**: CSV is written and flushed after each product (safe interruption)
- **Security**: Requires newcraft_USERNAME and newcraft_PASSWORD environment variables (no hard-coded credentials)
- **Production-Ready**: Validated for all 715 products with reliable cookie propagation

## Recent Updates

### November 11, 2025
- ✅ Added Supabase database integration
- ✅ Created complete EC2 Ubuntu deployment package
- ✅ Added systemd service configuration for EC2
- ✅ Created one-command setup script for EC2
- ✅ Comprehensive documentation for EC2 deployment

### November 10, 2025
- Fixed critical cookie refresh bug - cookies now properly propagate to main loop
- Removed hard-coded credentials - now requires environment variables
- Removed unused 'tags' column from output
- Implemented tuple return pattern for reliable cookie updates
- Added on-demand cookie refresh for 403 errors
- Architect-reviewed and production-approved
- Added automated daily scheduling at 5 PM AEST

---

# Automated Daily Scraping

## Overview
The scraper now runs automatically every day at **5:00 PM AEST** to collect fresh product data.

## Automation Components

### 1. Daily Scraper (`daily_scraper.py`)
Orchestrates the complete workflow:
1. **Login & Authentication** - Runs `login_and_save_cookies_.py` to get fresh cookies
2. **Product Scraping** - Runs `scrape_products_with_cookies.py` with auto-refresh every 100 products
3. **Data Saving** - Overwrites `newcraft_product_data.csv` with today's fresh data

### 2. Scheduler (`scheduler.sh`)
Continuous monitoring script that:
- Runs 24/7 in the background
- Checks the time every minute
- Triggers the daily scraper at exactly 17:00 AEST
- Prevents duplicate runs on the same day
- Provides hourly status updates

### 3. Workflow
The `daily-scheduler` workflow is configured to run automatically when the Repl starts.

## Schedule
- **Time:** 17:00 AEST (5:00 PM Australian Eastern Standard Time)
- **Frequency:** Daily
- **Output:** Fresh data saved to `newcraft_product_data.csv` (overwrites previous day's data)

## Manual Testing
To test the daily scraper without waiting for the scheduled time:
```bash
python test_daily_scraper.py
```

Or run directly:
```bash
python daily_scraper.py
```

## Monitoring
Check the scheduler status in the Console output tab. You'll see:
- Current status and time until next run
- Execution logs when scraping starts
- Success/failure notifications
- Next scheduled run time

## Data Freshness
- **Previous data:** Overwritten daily at 5 PM AEST
- **Cookie refresh:** Automatic (initially and every 100 products)
- **Product count:** 714 URLs from `newcraft_sku_rows_1762764628083.csv`
- **Expected runtime:** ~10-15 minutes per daily run

## Supabase Integration

### Real-Time Database Upload
Data is uploaded to Supabase **in real-time** as each product is scraped:
- **Table:** `newcraft_daily_data`
- **Method:** Fresh start (table cleared before scraping, then populated in real-time)
- **Upload timing:** Immediately after each successful product scrape
- **Process:** Scrape 1 product → Save to CSV → Upload to Supabase → Repeat
- **Credentials:** Stored in environment secrets (`SUPABASE_URL`, `SUPABASE_KEY`)

### Testing Supabase Upload
```bash
python test_supabase_upload.py
```

### Complete Daily Workflow
1. Login & get cookies → `login_and_save_cookies_.py`
2. Clear table & scrape with real-time upload → `scrape_products_with_cookies.py`
   - Clears Supabase `newcraft_daily_data` table
   - Creates fresh CSV file `newcraft_product_data.csv`
   - For each product:
     * Scrapes product data
     * Saves to CSV immediately
     * Uploads to Supabase immediately
     * Continues to next product

---

# EC2 Ubuntu Deployment

## Overview
This project can now run on **AWS EC2 Ubuntu instances** with automated daily scheduling via systemd.

## Quick Deployment

### 1. Transfer Files to EC2
```bash
scp -i your-key.pem -r * ubuntu@your-ec2-ip:~/newcraft-scraper/
```

### 2. Run Setup (One Command)
```bash
cd newcraft-scraper && ./setup_ec2.sh
```

### 3. Enable Daily Automation
```bash
sudo systemctl enable newcraft-scheduler
sudo systemctl start newcraft-scheduler
```

## EC2-Specific Files

### Installation & Setup
- `setup_ec2.sh` - Automated setup script (installs Python, Chrome, dependencies)
- `requirements.txt` - Python package dependencies
- `.env.example` - Environment variable template

### Application Files
- `daily_scraper_ec2.py` - Main workflow orchestrator for EC2
- `scheduler_ec2.py` - Systemd-compatible scheduler daemon
- `test_daily_scraper_ec2.py` - Manual testing tool

### Documentation
- **`EC2_QUICK_START.txt`** - Step-by-step deployment checklist ⭐ START HERE
- `README_EC2.md` - Quick reference guide
- `EC2_DEPLOYMENT.md` - Complete deployment documentation
- `DEPLOYMENT_SUMMARY.md` - Overview and summary

## Key Differences: Replit vs EC2

| Feature | Replit | EC2 Ubuntu |
|---------|--------|------------|
| Environment Variables | Replit Secrets | `.env` file |
| Scheduler | Replit Workflows | systemd service |
| Installation | Pre-configured | `setup_ec2.sh` script |
| Chrome/Selenium | Pre-installed | Installed by setup |
| Python Env | Global | Virtual environment (venv) |
| Monitoring | Console pane | `journalctl` logs |

## System Requirements

- **Instance Type:** t2.small or larger (2 GB RAM minimum)
- **OS:** Ubuntu 20.04 LTS or Ubuntu 22.04 LTS
- **Storage:** 8 GB minimum
- **Network:** Outbound HTTPS (port 443)

## Monitoring on EC2

```bash
# Check service status
sudo systemctl status newcraft-scheduler

# View live logs
sudo journalctl -u newcraft-scheduler -f

# View recent activity
sudo journalctl -u newcraft-scheduler -n 100
```

## Manual Testing on EC2

```bash
source venv/bin/activate
python test_daily_scraper_ec2.py
```

## Cost Estimate

- EC2 t2.small: ~$17/month
- Data transfer: ~$1/month
- Supabase: Free tier
- **Total: ~$18/month**

For complete EC2 deployment instructions, see **`EC2_QUICK_START.txt`**
