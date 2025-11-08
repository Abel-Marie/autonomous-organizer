"""
Automated Google Calendar Setup Script
This script will guide you through setting up Google Calendar integration
"""

import os
import sys
import webbrowser
import time
from pathlib import Path
import shutil

print("="*70)
print("GOOGLE CALENDAR INTEGRATION SETUP")
print("="*70)

# Step 1: Check if credentials already exist
credentials_file = Path("credentials.json")
if credentials_file.exists():
    print("\n[OK] credentials.json already exists!")
else:
    print("\n[STEP 1] Create Google Cloud Project and Download Credentials")
    print("-" * 70)
    print("\nI will open the Google Cloud Console for you...")
    print("\nPlease follow these steps:")
    print("1. Create a new project (or select existing)")
    print("2. Enable Google Calendar API")
    print("3. Create OAuth 2.0 Desktop credentials")
    print("4. Download the JSON file")
    print("\nPress Enter when you're ready to open Google Cloud Console...")
    input()

    # Open Google Cloud Console
    webbrowser.open("https://console.cloud.google.com/apis/credentials")

    print("\n[WAITING] Looking for downloaded credentials file...")
    print("Please download the credentials JSON and save it in your Downloads folder.")
    print("I'll automatically detect and move it for you.\n")

    # Common download locations
    downloads_folder = Path.home() / "Downloads"

    # Wait for file to appear in Downloads
    found = False
    for attempt in range(60):  # Wait up to 60 seconds
        # Look for any recently downloaded credential files
        credential_files = list(downloads_folder.glob("client_secret_*.json"))

        if credential_files:
            # Get the most recent one
            newest_file = max(credential_files, key=lambda p: p.stat().st_mtime)

            # Check if it's recent (within last 5 minutes)
            if time.time() - newest_file.stat().st_mtime < 300:
                print(f"\n[FOUND] {newest_file.name}")

                # Copy to project directory as credentials.json
                shutil.copy2(newest_file, credentials_file)
                print(f"[OK] Copied to {credentials_file}")
                found = True
                break

        print(f"Checking... ({attempt + 1}/60)", end='\r')
        time.sleep(1)

    if not found:
        print("\n\n[MANUAL] Could not auto-detect credentials file.")
        print(f"Please manually copy your downloaded JSON file to:")
        print(f"  {Path.cwd() / 'credentials.json'}")
        print("\nThen press Enter to continue...")
        input()

# Step 2: Verify credentials file exists
if not credentials_file.exists():
    print("\n[ERROR] credentials.json not found!")
    print("Please download credentials and save as 'credentials.json' in this folder.")
    sys.exit(1)

print("\n" + "="*70)
print("[STEP 2] Authenticate with Google")
print("="*70)
print("\nNow I'll open a browser window for you to sign in to Google...")
print("This will create a token.pickle file for future use.")
print("\nPress Enter to start authentication...")
input()

# Run the authentication
print("\n[RUNNING] Starting authentication flow...\n")
try:
    from google_calendar import GoogleCalendarClient

    client = GoogleCalendarClient()
    success = client.authenticate()

    if success:
        print("\n[SUCCESS] Authentication complete!")
        print("[OK] token.pickle has been created")

        # Test the connection
        print("\n" + "="*70)
        print("[STEP 3] Testing Connection")
        print("="*70)

        events = client.get_upcoming_events(max_results=1)
        if events is not None:
            print(f"\n[SUCCESS] Connected to Google Calendar!")
            print(f"[OK] Found {len(events)} upcoming event(s)")
        else:
            print("\n[WARNING] Connected but could not fetch events")

    else:
        print("\n[ERROR] Authentication failed!")
        sys.exit(1)

except Exception as e:
    print(f"\n[ERROR] {e}")
    print("\nPlease check:")
    print("1. credentials.json is valid")
    print("2. Google Calendar API is enabled")
    print("3. You granted permission in the browser")
    sys.exit(1)

print("\n" + "="*70)
print("SETUP COMPLETE!")
print("="*70)
print("\nYou can now use Google Calendar export in the web interface!")
print("\nFiles created:")
print(f"  - {credentials_file} (OAuth credentials)")
print(f"  - token.pickle (Authentication token)")
print("\nNext steps:")
print("  1. Restart the web server (if running)")
print("  2. Go to the Calendar page")
print("  3. Click 'Export to Calendar' to sync your tasks!")
print("\n" + "="*70)
