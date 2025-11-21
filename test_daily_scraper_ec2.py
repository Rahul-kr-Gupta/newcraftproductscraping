#!/usr/bin/env python3
"""
Manual test script for the daily scraper on EC2.
Use this to test the daily workflow without waiting for the scheduled time.
"""

import subprocess
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("="*70)
print("MANUAL TEST - Daily Scraper Workflow (EC2)")
print("="*70)
print("This will run the full daily scraping workflow immediately.")
print("Press Ctrl+C to cancel within 3 seconds...")
print("")

import time
time.sleep(3)

# Get the appropriate Python command
venv_python = os.path.join(os.path.dirname(__file__), 'venv', 'bin', 'python')
if os.path.exists(venv_python):
    python_cmd = venv_python
else:
    python_cmd = 'python3'

# Run the daily scraper
sys.exit(subprocess.call([python_cmd, 'daily_scraper_ec2.py'], env=os.environ.copy()))
