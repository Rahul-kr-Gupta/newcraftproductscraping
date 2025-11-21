#!/usr/bin/env python3
"""
Test script for Supabase upload.
Use this to test the upload independently.
"""

import subprocess
import sys
import os

print("="*70)
print("SUPABASE UPLOAD TEST")
print("="*70)

# Check if CSV exists
if not os.path.exists('newcraft_product_data.csv'):
    print("✗ ERROR: newcraft_product_data.csv not found")
    print("Run the scraper first: python scrape_products_with_cookies.py")
    sys.exit(1)

print(f"✓ Found CSV file: newcraft_product_data.csv")
print("")
print("Starting upload to Supabase...")
print("")

# Run the upload script
sys.exit(subprocess.call(['python', 'upload_to_supabase.py']))
