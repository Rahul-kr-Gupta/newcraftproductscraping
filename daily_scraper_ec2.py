#!/usr/bin/env python3
"""
Daily automated scraper for Newcraft products (EC2 Version).
Runs login, scraping, and Supabase upload.
"""

import os
import sys
import subprocess
import time
from datetime import datetime
import pytz
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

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

def run_command(script_name, description):
    """Run a Python script and return success status."""
    log(f"Starting: {description}")
    python_cmd = get_python_command()
    
    try:
        result = subprocess.run(
            [python_cmd, script_name],
            capture_output=True,
            text=True,
            timeout=7200,  # 2 hour timeout
            env=os.environ.copy()  # Pass environment variables
        )
        
        if result.returncode == 0:
            log(f"✓ Completed: {description}")
            return True
        else:
            log(f"✗ Failed: {description}")
            log(f"Error: {result.stderr[:500]}")
            return False
    except subprocess.TimeoutExpired:
        log(f"✗ Timeout: {description}")
        return False
    except Exception as e:
        log(f"✗ Exception in {description}: {str(e)}")
        return False

def main():
    """Main workflow orchestrator."""
    log("="*70)
    log("NEWCRAFT DAILY SCRAPER - Starting Automated Workflow (EC2)")
    log("="*70)
    
    start_time = time.time()
    
    # Step 1: Authenticate and get fresh cookies
    log("STEP 1: Authentication & Cookie Retrieval")
    if not run_command('login_and_save_cookies_.py', 'Login and save cookies'):
        log("✗ FAILED: Cannot proceed without valid authentication")
        sys.exit(1)
    
    # Brief pause to ensure cookies are written
    time.sleep(2)
    
    # Step 2: Run the scraper with real-time Supabase upload
    log("")
    log("STEP 2: Product Scraping with Real-Time Supabase Upload")
    log("Note: Cookies will auto-refresh every 100 products")
    log("Note: Each product uploaded to Supabase immediately after scraping")
    
    if not run_command('scrape_products_with_cookies.py', 'Scrape all products'):
        log("✗ FAILED: Scraping encountered errors")
        sys.exit(1)
    
    # Verify output file exists
    if not os.path.exists('newcraft_product_data.csv'):
        log("✗ FAILED: Output file not created")
        sys.exit(1)
    
    file_size = os.path.getsize('newcraft_product_data.csv')
    log(f"✓ CSV file created: newcraft_product_data.csv ({file_size:,} bytes)")
    
    # Calculate total runtime
    elapsed = time.time() - start_time
    minutes = int(elapsed / 60)
    seconds = int(elapsed % 60)
    
    # Final success message
    log("")
    log("="*70)
    log("✓ DAILY WORKFLOW COMPLETED SUCCESSFULLY")
    log("="*70)
    log(f"✓ CSV saved: newcraft_product_data.csv ({file_size:,} bytes)")
    log(f"✓ Database updated: Real-time upload during scraping")
    log(f"Total runtime: {minutes}m {seconds}s")
    log("="*70)

if __name__ == '__main__':
    main()
