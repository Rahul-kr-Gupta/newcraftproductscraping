#!/usr/bin/env python3
"""
Script to scrape product details from Newcraft using authenticated cookies.
Reads product URLs from CSV, extracts product information, and saves to CSV.
Refreshes cookies every 100 products to maintain session.
Uploads each product to Supabase in real-time as it's scraped.
"""

import os
import csv
import json
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime
from supabase import create_client, Client

# Load environment variables from .env if available (for EC2)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Running on Replit, uses Replit Secrets instead

# Configuration
INPUT_CSV = 'attached_assets/newcraft_sku_rows_1762764628083.csv'
OUTPUT_CSV = 'newcraft_product_data.csv'
COOKIES_FILE = 'newcraft_cookies.json'
COOKIES_DETAILED_FILE = 'newcraft_cookies_detailed.json'
REFRESH_INTERVAL = 100
BASE_URL = 'https://www.newcraft.com.au/'
SUPABASE_TABLE = 'newcraft_daily_data'

# Get credentials from environment variables (required)
USERNAME = os.environ.get('newcraft_USERNAME')
PASSWORD = os.environ.get('newcraft_PASSWORD')
SUPABASE_URL = os.environ.get('SUPABASE_URL')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY')

if not USERNAME or not PASSWORD:
    raise ValueError("Missing required environment variables: newcraft_USERNAME and newcraft_PASSWORD")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("⚠ Warning: Missing Supabase credentials. Real-time upload will be disabled.")
    SUPABASE_ENABLED = False
    supabase = None
else:
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        SUPABASE_ENABLED = True
        print("✓ Connected to Supabase for real-time uploads")
    except Exception as e:
        print(f"⚠ Warning: Could not connect to Supabase: {e}")
        SUPABASE_ENABLED = False
        supabase = None


def clear_supabase_table():
    """Clear all data from the Supabase table before starting."""
    if not SUPABASE_ENABLED:
        return
    
    try:
        print("\n🗑️  Clearing Supabase table...")
        # Delete all rows from the table
        supabase.table(SUPABASE_TABLE).delete().neq('product_name', '___IMPOSSIBLE_VALUE___').execute()
        print("✓ Supabase table cleared")
    except Exception as e:
        print(f"⚠ Warning: Could not clear Supabase table: {e}")


def upload_to_supabase(product_data):
    """Upload a single product to Supabase immediately after scraping."""
    if not SUPABASE_ENABLED:
        return
    
    try:
        # Convert empty strings to None for proper NULL handling
        cleaned_data = {}
        for key, value in product_data.items():
            # Skip the 'status' field as it's not in the database schema
            if key == 'status':
                continue
            cleaned_data[key] = value if value and value.strip() else None
        
        # Insert into Supabase
        supabase.table(SUPABASE_TABLE).insert(cleaned_data).execute()
        
    except Exception as e:
        print(f"    ⚠ Supabase upload failed: {e}")


def load_cookies():
    """Load cookies from JSON file."""
    try:
        with open(COOKIES_FILE, 'r') as f:
            cookies = json.load(f)
        print(f"✓ Loaded {len(cookies)} cookies from {COOKIES_FILE}")
        return cookies
    except FileNotFoundError:
        print(f"✗ Cookie file {COOKIES_FILE} not found!")
        return None


def refresh_cookies():
    """Refresh cookies by logging in again."""
    print("\n" + "="*60)
    print("🔄 Refreshing cookies...")
    print("="*60)
    
    session = requests.Session()
    login_url = urljoin(BASE_URL, '/wp-login.php')
    
    try:
        # Get login page
        response = session.get(login_url, timeout=30)
        
        # Prepare login data
        login_data = {
            'log': USERNAME,
            'pwd': PASSWORD,
            'wp-submit': 'Log In',
            'redirect_to': urljoin(BASE_URL, '/wp-admin/'),
            'testcookie': '1',
            'rememberme': 'forever',
        }
        
        # Submit login
        response = session.post(
            login_url,
            data=login_data,
            timeout=30,
            allow_redirects=True,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Content-Type': 'application/x-www-form-urlencoded',
                'Referer': login_url,
            }
        )
        
        # Get fresh cookies
        cookies_dict = session.cookies.get_dict()
        
        if cookies_dict:
            # Save updated cookies
            with open(COOKIES_FILE, 'w') as f:
                json.dump(cookies_dict, f, indent=2)
            
            print(f"✓ Refreshed {len(cookies_dict)} cookies")
            return cookies_dict
        else:
            print("✗ Failed to refresh cookies")
            return None
            
    except Exception as e:
        print(f"✗ Error refreshing cookies: {e}")
        return None


def extract_product_data(url, cookies):
    """
    Scrape product details from a single product page.
    
    Args:
        url: Product URL
        cookies: Authentication cookies
        
    Returns:
        Tuple of (product_data dict, updated_cookies or None)
        updated_cookies is set if cookies were refreshed during extraction
    """
    product_data = {
        'product_url': url,
        'product_name': '',
        'product_code': '',
        'product_sku': '',
        'product_price': '',
        'regular_price': '',
        'sale_price': '',
        'stock_status': '',
        'stock_quantity': '',
        'categories': '',
        'short_description': '',
        'weight': '',
        'dimensions': '',
        'status': 'pending'
    }
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        
        response = requests.get(url, cookies=cookies, headers=headers, timeout=30)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract product name
            name_tag = soup.find('h1', class_='product_title')
            if name_tag:
                product_data['product_name'] = name_tag.get_text(strip=True)
            
            # Extract SKU
            sku_tag = soup.find('span', class_='sku')
            if sku_tag:
                product_data['product_sku'] = sku_tag.get_text(strip=True)
                product_data['product_code'] = sku_tag.get_text(strip=True)
            
            # Extract price information
            price_container = soup.find('p', class_='price')
            if price_container:
                # Check for sale price
                sale_price_tag = price_container.find('ins')
                regular_price_tag = price_container.find('del')
                
                if sale_price_tag and regular_price_tag:
                    # Product on sale
                    sale_amount = sale_price_tag.find('bdi')
                    regular_amount = regular_price_tag.find('bdi')
                    if sale_amount:
                        product_data['sale_price'] = sale_amount.get_text(strip=True)
                        product_data['product_price'] = sale_amount.get_text(strip=True)
                    if regular_amount:
                        product_data['regular_price'] = regular_amount.get_text(strip=True)
                else:
                    # Regular price only
                    price_bdi = price_container.find('bdi')
                    if price_bdi:
                        price_text = price_bdi.get_text(strip=True)
                        product_data['product_price'] = price_text
                        product_data['regular_price'] = price_text
            
            # Extract stock status
            stock_tag = soup.find('p', class_='stock')
            if stock_tag:
                stock_text = stock_tag.get_text(strip=True)
                product_data['stock_status'] = stock_text
                
                # Try to extract quantity if available
                if 'in stock' in stock_text.lower():
                    # Look for quantity in stock text
                    import re
                    qty_match = re.search(r'(\d+)\s+in stock', stock_text, re.IGNORECASE)
                    if qty_match:
                        product_data['stock_quantity'] = qty_match.group(1)
                    else:
                        product_data['stock_quantity'] = 'Available'
                else:
                    product_data['stock_quantity'] = '0'
            
            # Extract categories
            categories = []
            breadcrumb = soup.find('nav', class_='woocommerce-breadcrumb')
            if breadcrumb:
                cat_links = breadcrumb.find_all('a')
                categories = [link.get_text(strip=True) for link in cat_links if link.get_text(strip=True) not in ['Home', 'Shop']]
            product_data['categories'] = ' > '.join(categories) if categories else ''
            
            # Extract short description
            short_desc = soup.find('div', class_='woocommerce-product-details__short-description')
            if short_desc:
                product_data['short_description'] = short_desc.get_text(strip=True)[:500]
            
            # Extract product details (weight, dimensions)
            details_table = soup.find('table', class_='woocommerce-product-attributes')
            if details_table:
                rows = details_table.find_all('tr')
                for row in rows:
                    label = row.find('th')
                    value = row.find('td')
                    if label and value:
                        label_text = label.get_text(strip=True).lower()
                        value_text = value.get_text(strip=True)
                        
                        if 'weight' in label_text:
                            product_data['weight'] = value_text
                        elif 'dimension' in label_text:
                            product_data['dimensions'] = value_text
            
            product_data['status'] = 'success'
            return (product_data, None)
            
        elif response.status_code == 403:
            # Session expired, refresh cookies and retry
            print(f"    ⚠ Session expired (403), refreshing cookies...")
            new_cookies = refresh_cookies()
            if new_cookies:
                # Retry with fresh cookies
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                }
                response = requests.get(url, cookies=new_cookies, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Re-extract with fresh data
                    name_tag = soup.find('h1', class_='product_title')
                    if name_tag:
                        product_data['product_name'] = name_tag.get_text(strip=True)
                    
                    sku_tag = soup.find('span', class_='sku')
                    if sku_tag:
                        product_data['product_sku'] = sku_tag.get_text(strip=True)
                        product_data['product_code'] = sku_tag.get_text(strip=True)
                    
                    price_container = soup.find('p', class_='price')
                    if price_container:
                        sale_price_tag = price_container.find('ins')
                        regular_price_tag = price_container.find('del')
                        
                        if sale_price_tag and regular_price_tag:
                            sale_amount = sale_price_tag.find('bdi')
                            regular_amount = regular_price_tag.find('bdi')
                            if sale_amount:
                                product_data['sale_price'] = sale_amount.get_text(strip=True)
                                product_data['product_price'] = sale_amount.get_text(strip=True)
                            if regular_amount:
                                product_data['regular_price'] = regular_amount.get_text(strip=True)
                        else:
                            price_bdi = price_container.find('bdi')
                            if price_bdi:
                                price_text = price_bdi.get_text(strip=True)
                                product_data['product_price'] = price_text
                                product_data['regular_price'] = price_text
                    
                    stock_tag = soup.find('p', class_='stock')
                    if stock_tag:
                        stock_text = stock_tag.get_text(strip=True)
                        product_data['stock_status'] = stock_text
                        
                        if 'in stock' in stock_text.lower():
                            import re
                            qty_match = re.search(r'(\d+)\s+in stock', stock_text, re.IGNORECASE)
                            if qty_match:
                                product_data['stock_quantity'] = qty_match.group(1)
                            else:
                                product_data['stock_quantity'] = 'Available'
                        else:
                            product_data['stock_quantity'] = '0'
                    
                    categories = []
                    breadcrumb = soup.find('nav', class_='woocommerce-breadcrumb')
                    if breadcrumb:
                        cat_links = breadcrumb.find_all('a')
                        categories = [link.get_text(strip=True) for link in cat_links if link.get_text(strip=True) not in ['Home', 'Shop']]
                    product_data['categories'] = ' > '.join(categories) if categories else ''
                    
                    short_desc = soup.find('div', class_='woocommerce-product-details__short-description')
                    if short_desc:
                        product_data['short_description'] = short_desc.get_text(strip=True)[:500]
                    
                    details_table = soup.find('table', class_='woocommerce-product-attributes')
                    if details_table:
                        rows = details_table.find_all('tr')
                        for row in rows:
                            label = row.find('th')
                            value = row.find('td')
                            if label and value:
                                label_text = label.get_text(strip=True).lower()
                                value_text = value.get_text(strip=True)
                                
                                if 'weight' in label_text:
                                    product_data['weight'] = value_text
                                elif 'dimension' in label_text:
                                    product_data['dimensions'] = value_text
                    
                    product_data['status'] = 'success'
                    return (product_data, new_cookies)
                else:
                    product_data['status'] = f'error_{response.status_code}_after_refresh'
                    return (product_data, new_cookies)
            else:
                product_data['status'] = 'error_403_refresh_failed'
                return (product_data, None)
        else:
            product_data['status'] = f'error_{response.status_code}'
            return (product_data, None)
            
    except Exception as e:
        product_data['status'] = f'error: {str(e)[:50]}'
        return (product_data, None)
    
    return (product_data, None)


def scrape_all_products():
    """Main function to scrape all products from CSV."""
    print("="*60)
    print("Newcraft Product Scraper - Real-Time Supabase Upload")
    print("="*60)
    print(f"Input CSV: {INPUT_CSV}")
    print(f"Output CSV: {OUTPUT_CSV}")
    print(f"Supabase table: {SUPABASE_TABLE}")
    print(f"Cookie refresh interval: Every {REFRESH_INTERVAL} products")
    print(f"Real-time upload: {'ENABLED' if SUPABASE_ENABLED else 'DISABLED'}")
    print("="*60)
    
    # Clear Supabase table before starting
    if SUPABASE_ENABLED:
        clear_supabase_table()
    
    # Load initial cookies
    cookies = load_cookies()
    if not cookies:
        print("\n✗ No cookies found. Please run login_and_save_cookies_.py first!")
        return
    
    # Read product URLs from CSV
    product_urls = []
    try:
        with open(INPUT_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if 'product_link' in row and row['product_link']:
                    product_urls.append(row['product_link'].strip())
    except FileNotFoundError:
        print(f"\n✗ Input CSV file not found: {INPUT_CSV}")
        return
    
    total_products = len(product_urls)
    print(f"\n✓ Found {total_products} product URLs to scrape")
    print("="*60)
    
    # Initialize CSV output file with headers (removed 'tags' as it's not extracted)
    fieldnames = [
        'product_url', 'product_name', 'product_code', 'product_sku',
        'product_price', 'regular_price', 'sale_price',
        'stock_status', 'stock_quantity',
        'categories', 'short_description',
        'weight', 'dimensions', 'status'
    ]
    
    # Create fresh CSV file
    print("\n📄 Creating fresh CSV file...")
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        # Scrape each product
        success_count = 0
        error_count = 0
        start_time = time.time()
        
        for idx, url in enumerate(product_urls, 1):
            # Refresh cookies every REFRESH_INTERVAL products
            if idx > 1 and (idx - 1) % REFRESH_INTERVAL == 0:
                new_cookies = refresh_cookies()
                if new_cookies:
                    cookies = new_cookies
                time.sleep(2)
            
            # Progress indicator
            print(f"\n[{idx}/{total_products}] Scraping: {url}")
            
            # Extract product data (returns tuple: product_data, updated_cookies)
            product_data, updated_cookies = extract_product_data(url, cookies)
            
            # If cookies were refreshed during extraction, update our working set
            if updated_cookies is not None:
                cookies = updated_cookies
                print(f"    → Updated cookies from on-demand refresh")
            
            # Write to CSV immediately
            writer.writerow(product_data)
            csvfile.flush()
            
            # Upload to Supabase in real-time (only if scraping was successful)
            if product_data['status'] == 'success':
                upload_to_supabase(product_data)
            
            # Update counters
            if product_data['status'] == 'success':
                success_count += 1
                print(f"  ✓ {product_data['product_name']}")
                print(f"    SKU: {product_data['product_sku']} | Price: {product_data['product_price']} | Stock: {product_data['stock_status']}")
                if SUPABASE_ENABLED:
                    print(f"    📤 Uploaded to Supabase")
            else:
                error_count += 1
                print(f"  ✗ Failed: {product_data['status']}")
            
            # Progress summary every 50 products
            if idx % 50 == 0:
                elapsed = time.time() - start_time
                avg_time = elapsed / idx
                remaining = (total_products - idx) * avg_time
                print(f"\n{'='*60}")
                print(f"Progress: {idx}/{total_products} ({idx/total_products*100:.1f}%)")
                print(f"Success: {success_count} | Errors: {error_count}")
                print(f"Elapsed: {elapsed/60:.1f}m | Est. remaining: {remaining/60:.1f}m")
                print(f"{'='*60}")
            
            # Be nice to the server
            time.sleep(0.5)
    
    # Final summary
    elapsed = time.time() - start_time
    print("\n" + "="*60)
    print("SCRAPING COMPLETED")
    print("="*60)
    print(f"Total products: {total_products}")
    print(f"Successfully scraped: {success_count}")
    print(f"Errors: {error_count}")
    print(f"Total time: {elapsed/60:.1f} minutes")
    print(f"Output saved to: {OUTPUT_CSV}")
    if SUPABASE_ENABLED:
        print(f"Supabase uploads: {success_count} products to {SUPABASE_TABLE} table")
    print("="*60)


if __name__ == '__main__':
    scrape_all_products()
