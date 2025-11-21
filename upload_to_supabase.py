#!/usr/bin/env python3
"""
Upload scraped product data to Supabase.
Overwrites the newcraft_daily_data table with fresh daily data.
"""

import os
import sys
import csv
from datetime import datetime
import pytz
from supabase import create_client, Client

def log(message):
    """Print timestamped log message."""
    timestamp = datetime.now(pytz.timezone('Australia/Sydney')).strftime('%Y-%m-%d %H:%M:%S AEST')
    print(f"[{timestamp}] {message}")
    sys.stdout.flush()

def upload_to_supabase(csv_file='newcraft_product_data.csv'):
    """
    Upload CSV data to Supabase table newcraft_daily_data.
    Performs a full overwrite (delete all existing rows, then insert new data).
    """
    
    # Get Supabase credentials from environment
    url = os.environ.get('SUPABASE_URL')
    key = os.environ.get('SUPABASE_KEY')
    
    if not url or not key:
        log("✗ ERROR: Missing SUPABASE_URL or SUPABASE_KEY environment variables")
        return False
    
    # Check if CSV file exists
    if not os.path.exists(csv_file):
        log(f"✗ ERROR: CSV file not found: {csv_file}")
        return False
    
    try:
        # Initialize Supabase client
        log("Connecting to Supabase...")
        supabase: Client = create_client(url, key)
        log("✓ Connected to Supabase")
        
        # Read CSV data
        log(f"Reading data from {csv_file}...")
        products = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convert empty strings to None for proper NULL handling
                product = {}
                for key, value in row.items():
                    product[key] = value if value.strip() else None
                products.append(product)
        
        log(f"✓ Loaded {len(products)} products from CSV")
        
        # Step 1: Delete all existing rows from the table
        log("Deleting existing data from newcraft_daily_data table...")
        try:
            # Delete all rows (Supabase requires a filter, so we use a condition that matches all rows)
            result = supabase.table('newcraft_daily_data').delete().neq('product_name', '___IMPOSSIBLE_VALUE___').execute()
            log("✓ Existing data cleared")
        except Exception as e:
            log(f"Note: Could not delete existing data (table might be empty): {str(e)}")
        
        # Step 2: Insert new data in batches
        log("Uploading new data to Supabase...")
        batch_size = 100
        total_uploaded = 0
        
        for i in range(0, len(products), batch_size):
            batch = products[i:i + batch_size]
            try:
                supabase.table('newcraft_daily_data').insert(batch).execute()
                total_uploaded += len(batch)
                log(f"  Uploaded batch {i // batch_size + 1}: {total_uploaded}/{len(products)} products")
            except Exception as e:
                log(f"✗ ERROR uploading batch {i // batch_size + 1}: {str(e)}")
                return False
        
        log(f"✓ Successfully uploaded {total_uploaded} products to Supabase")
        log(f"✓ Table newcraft_daily_data updated with fresh data")
        return True
        
    except Exception as e:
        log(f"✗ ERROR: {str(e)}")
        import traceback
        log(traceback.format_exc())
        return False

def main():
    """Main execution."""
    log("="*70)
    log("SUPABASE UPLOAD - Starting")
    log("="*70)
    
    success = upload_to_supabase()
    
    if success:
        log("="*70)
        log("✓ SUPABASE UPLOAD COMPLETED SUCCESSFULLY")
        log("="*70)
        sys.exit(0)
    else:
        log("="*70)
        log("✗ SUPABASE UPLOAD FAILED")
        log("="*70)
        sys.exit(1)

if __name__ == '__main__':
    main()
