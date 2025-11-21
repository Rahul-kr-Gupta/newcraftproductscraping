# Newcraft Daily Scraper - Automation Guide

## 🎯 Overview
Your scraper now runs **automatically every day at 5:00 PM AEST** to collect fresh product data from https://www.newcraft.com.au/

## ✅ What Happens Daily

### Step 1: Fresh Login (5:00 PM AEST)
- Runs `login_and_save_cookies_.py`
- Authenticates with your credentials
- Generates fresh session cookies
- Overwrites old cookie file

### Step 2: Product Scraping (5:00-5:15 PM AEST)
- Runs `scrape_products_with_cookies.py`
- Scrapes all 714 products from CSV
- Auto-refreshes cookies every 100 products
- Expected duration: 10-15 minutes

### Step 3: Real-Time Data Storage (5:00-5:15 PM AEST)
- **CSV File**: Saves each product to `newcraft_product_data.csv` immediately after scraping
- **Supabase Database**: Uploads each product to `newcraft_daily_data` table in real-time
- **Process**: Scrape 1 product → Save to CSV → Upload to Supabase → Repeat
- **Fresh Start**: CSV file and Supabase table are cleared before scraping begins
- **Data Integrity**: Only successfully scraped products are uploaded to database

## 📊 Current Status

**Scheduler Status:** ✅ RUNNING  
**Current Time:** 2025-11-10 09:59 AEST  
**Next Run:** Tomorrow at 17:00 AEST (5:00 PM)  
**Frequency:** Daily, automatic

## 🔍 Monitoring

### View Scheduler Logs
The scheduler runs in the background workflow called `daily-scheduler`. 

**To check status:**
1. Look at the Console output pane in Replit
2. You'll see hourly status updates
3. At 5 PM AEST, you'll see the full scraping process

### Expected Log Output
```
[2025-11-10 17:00 AEST] ⏰ Scheduled time reached - Starting daily scrape
[2025-11-10 17:00 AEST] Starting: Login and save cookies
[2025-11-10 17:01 AEST] ✓ Completed: Login and save cookies
[2025-11-10 17:01 AEST] Starting: Scrape all products with real-time upload
[2025-11-10 17:01 AEST] 🗑️  Clearing Supabase table...
[2025-11-10 17:01 AEST] ✓ Supabase table cleared
[2025-11-10 17:01 AEST] [1/714] Scraping: https://...
[2025-11-10 17:01 AEST]   ✓ Product Name
[2025-11-10 17:01 AEST]   📤 Uploaded to Supabase
[2025-11-10 17:15 AEST] ✓ Completed: Scrape all products
[2025-11-10 17:15 AEST] ✓ Daily workflow completed successfully
```

## 🧪 Manual Testing

### Test the full workflow immediately:
```bash
python test_daily_scraper.py
```

### Test just the login:
```bash
python login_and_save_cookies_.py
```

### Test just the scraper:
```bash
python scrape_products_with_cookies.py
```

### Test just the Supabase upload:
```bash
python test_supabase_upload.py
```

## 📁 Files Created

| File | Purpose | Updated |
|------|---------|---------|
| `daily_scraper.py` | Orchestrates full workflow | N/A |
| `scheduler.sh` | Runs 24/7, triggers at 5 PM | N/A |
| `upload_to_supabase.py` | Uploads CSV to database | N/A |
| `test_daily_scraper.py` | Manual testing tool | N/A |
| `test_supabase_upload.py` | Test upload independently | N/A |
| `newcraft_cookies.json` | Session cookies | Daily at 5:00 PM |
| `newcraft_product_data.csv` | Product data (CSV) | Daily at 5:00-5:15 PM |
| **Supabase: `newcraft_daily_data`** | **Product data (Database)** | **Daily at 5:16 PM** |

## 🔧 Configuration

### Change Schedule Time
Edit `scheduler.sh` and modify:
```bash
SCHEDULE_HOUR=17  # Change to desired hour (0-23)
SCHEDULE_MINUTE=0 # Change to desired minute (0-59)
```
Then restart the workflow.

### Credentials
Stored as environment secrets:
- `newcraft_USERNAME` - Website login username
- `newcraft_PASSWORD` - Website login password
- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_KEY` - Your Supabase API key

## ⚠️ Important Notes

1. **Data Overwrite:** 
   - CSV file: Overwrites daily at 5 PM AEST
   - Supabase table: Full overwrite (old data deleted, fresh data inserted)
   - If you need historical tracking, modify the upload script to append instead of overwrite

2. **Always Running:** The scheduler runs continuously. Don't stop the `daily-scheduler` workflow.

3. **Cookie Refresh:** Cookies are refreshed:
   - At the start of each daily run
   - Every 100 products during scraping
   - On-demand if session expires (403 error)

4. **Timezone:** All times are in AEST (Australian Eastern Standard Time)

## 🆘 Troubleshooting

### Scraper didn't run
- Check the Console output for error messages
- Verify the `daily-scheduler` workflow is running
- Check system time: `TZ=Australia/Sydney date`

### Authentication failed
- Verify environment secrets are set
- Try manual login: `python login_and_save_cookies_.py`

### Incomplete data
- Check `newcraft_product_data.csv` for error statuses
- Review scraper logs for specific failures
- Failed products will show `error_404` or `error_XXX` in status column

## 📞 Support

For issues:
1. Check Console output logs
2. Run manual test: `python test_daily_scraper.py`
3. Review `newcraft_product_data.csv` status column

---
**Setup Date:** November 10, 2025  
**Version:** 1.0  
**Status:** ✅ Active & Running
