#!/usr/bin/env python3
"""
Scheduler for daily scraping at 5 PM AEST (EC2 Version).
This runs continuously and checks the time to trigger the daily scraper.
"""

import time
import subprocess
import sys
import os
from datetime import datetime
import pytz
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SCHEDULE_HOUR = 17  # 5 PM
SCHEDULE_MINUTE = 0

def log(message):
    """Print timestamped log message."""
    timestamp = datetime.now(pytz.timezone('Australia/Sydney')).strftime('%Y-%m-%d %H:%M:%S AEST')
    print(f"[{timestamp}] {message}")
    sys.stdout.flush()

def get_python_command():
    """Get the appropriate Python command (use venv if available)."""
    venv_python = os.path.join(os.path.dirname(__file__), 'venv', 'bin', 'python')
    if os.path.exists(venv_python):
        return venv_python
    return 'python3'

def main():
    log("="*70)
    log("Newcraft Daily Scraper Scheduler (EC2)")
    log(f"Scheduled to run daily at {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} AEST (5:00 PM AEST)")
    log("="*70)
    log("")
    
    # Track last run date to prevent duplicate runs
    last_run_date = None
    
    while True:
        try:
            # Get current time in AEST
            aest = pytz.timezone('Australia/Sydney')
            now = datetime.now(aest)
            current_date = now.strftime('%Y-%m-%d')
            current_hour = now.hour
            current_minute = now.minute
            
            # Check if it's time to run (17:00 AEST) and hasn't run today
            if (current_hour == SCHEDULE_HOUR and 
                current_minute == SCHEDULE_MINUTE and 
                last_run_date != current_date):
                
                log("⏰ Scheduled time reached - Starting daily scrape")
                log("="*70)
                
                # Run the daily scraper
                python_cmd = get_python_command()
                result = subprocess.run(
                    [python_cmd, 'daily_scraper_ec2.py'],
                    env=os.environ.copy()
                )
                
                # Update last run date
                last_run_date = current_date
                
                if result.returncode == 0:
                    log("✓ Daily scrape completed successfully")
                else:
                    log(f"✗ Daily scrape failed with exit code {result.returncode}")
                
                # Calculate next run time
                tomorrow = datetime.now(aest).replace(hour=17, minute=0, second=0) 
                from datetime import timedelta
                tomorrow = tomorrow + timedelta(days=1)
                log(f"Next scheduled run: {tomorrow.strftime('%Y-%m-%d %H:%M AEST')}")
                log("")
            
            # Display status every hour
            if current_minute == 0:
                hours_until = SCHEDULE_HOUR - current_hour
                if hours_until < 0:
                    hours_until += 24
                
                if last_run_date == current_date:
                    log(f"Status: Already ran today. Next run in ~{hours_until} hours")
                else:
                    log(f"Status: Waiting. Next run in ~{hours_until} hours")
            
            # Sleep for 60 seconds before checking again
            time.sleep(60)
            
        except KeyboardInterrupt:
            log("Scheduler stopped by user")
            sys.exit(0)
        except Exception as e:
            log(f"Error in scheduler: {str(e)}")
            time.sleep(60)

if __name__ == '__main__':
    main()
