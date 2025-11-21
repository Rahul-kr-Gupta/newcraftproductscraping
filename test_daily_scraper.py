#!/usr/bin/env python3
"""
Manual test script for the daily scraper.
Use this to test the daily workflow without waiting for the scheduled time.
"""

import subprocess
import sys

print("="*70)
print("MANUAL TEST - Daily Scraper Workflow")
print("="*70)
print("This will run the full daily scraping workflow immediately.")
print("Press Ctrl+C to cancel within 3 seconds...")
print("")

import time
time.sleep(3)

# Run the daily scraper
sys.exit(subprocess.call(['python', 'daily_scraper.py']))
