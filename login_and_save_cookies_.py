#!/usr/bin/env python3
"""
Script to log into https://www.newcraft.com.au/ and save cookies.
"""

import os
import json
import requests
from urllib.parse import urljoin

# Get credentials from environment variables
USERNAME = os.environ.get('newcraft_USERNAME', 'barryspetfoodandwire')
PASSWORD = os.environ.get('newcraft_PASSWORD', 'Petfood#123')

BASE_URL = 'https://www.newcraft.com.au/'
COOKIES_FILE = 'newcraft_cookies.json'


def login_and_save_cookies():
    """
    Log into the WordPress site and save all cookies to a JSON file.
    """
    # Create a session to persist cookies
    session = requests.Session()
    
    print(f"Attempting to log into {BASE_URL}...")
    
    # WordPress login URL
    login_url = urljoin(BASE_URL, '/wp-login.php')
    
    # First, get the login page to retrieve session cookies
    try:
        print(f"Loading login page: {login_url}")
        response = session.get(login_url, timeout=30)
        print(f"Login page loaded: Status {response.status_code}")
    except Exception as e:
        print(f"Error loading login page: {e}")
        return False
    
    # Prepare WordPress login data
    login_data = {
        'log': USERNAME,  # WordPress username field
        'pwd': PASSWORD,  # WordPress password field
        'wp-submit': 'Log In',
        'redirect_to': urljoin(BASE_URL, '/wp-admin/'),
        'testcookie': '1',
        'rememberme': 'forever',  # Keep session alive
    }
    
    print(f"\nSubmitting login credentials to WordPress...")
    
    try:
        # Submit login form
        response = session.post(
            login_url,
            data=login_data,
            timeout=30,
            allow_redirects=True,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Content-Type': 'application/x-www-form-urlencoded',
                'Referer': login_url,
            }
        )
        
        print(f"Response status: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        # Check if login was successful
        login_successful = False
        if 'wp-admin' in response.url:
            print("✓ Login successful! Redirected to wp-admin")
            login_successful = True
        elif 'wp-login.php' in response.url and 'loggedout=true' not in response.url:
            # Still on login page - check for error messages
            if 'login_error' in response.text or 'incorrect' in response.text.lower():
                print("✗ Login failed - incorrect credentials or other error")
            else:
                print("⚠ Still on login page - login may have failed")
        else:
            print(f"⚠ Unexpected redirect to: {response.url}")
            
    except requests.exceptions.RequestException as e:
        print(f"Error during login: {e}")
        return False
    
    # Save cookies regardless of apparent login success
    # (some sites set session cookies even before full login)
    cookies_dict = session.cookies.get_dict()
    
    if cookies_dict:
        print(f"\nFound {len(cookies_dict)} cookies:")
        for name, value in cookies_dict.items():
            print(f"  - {name}: {value[:50]}..." if len(value) > 50 else f"  - {name}: {value}")
        
        # Save cookies to JSON file
        with open(COOKIES_FILE, 'w') as f:
            json.dump(cookies_dict, f, indent=2)
        
        print(f"\n✓ Cookies saved to {COOKIES_FILE}")
        
        # Also save detailed cookie information
        detailed_cookies = []
        for cookie in session.cookies:
            detailed_cookies.append({
                'name': cookie.name,
                'value': cookie.value,
                'domain': cookie.domain,
                'path': cookie.path,
                'secure': cookie.secure,
                'expires': cookie.expires,
            })
        
        with open('newcraft_cookies_detailed.json', 'w') as f:
            json.dump(detailed_cookies, f, indent=2)
        
        print(f"✓ Detailed cookies saved to newcraft_cookies_detailed.json")
        return True
    else:
        print("\n✗ No cookies were set")
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("Newcraft Login & Cookie Saver")
    print("=" * 60)
    print(f"Username: {USERNAME}")
    print(f"Password: {'*' * len(PASSWORD)}")
    print("=" * 60)
    
    success = login_and_save_cookies()
    
    if success:
        print("\n✓ Script completed successfully")
    else:
        print("\n✗ Script completed with errors")
        print("\nNote: This script uses a basic HTTP approach.")
        print("If the login page uses JavaScript, you may need to use Selenium instead.")
