"""
Automated Google Calendar Setup - One-Click Solution
This will guide you through the entire setup automatically
"""

import os
import sys
import webbrowser
import time
from pathlib import Path
import shutil

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def check_credentials():
    """Check if credentials.json exists"""
    cred_file = Path("credentials.json")
    return cred_file.exists()

def find_downloaded_credentials():
    """Look for recently downloaded credentials in Downloads folder"""
    downloads = Path.home() / "Downloads"
    if not downloads.exists():
        return None

    # Look for client_secret files
    credential_files = list(downloads.glob("client_secret_*.json"))

    if credential_files:
        # Get the most recent one
        newest = max(credential_files, key=lambda p: p.stat().st_mtime)
        # Check if it's recent (within last 5 minutes)
        if time.time() - newest.stat().st_mtime < 300:
            return newest

    return None

def setup_credentials():
    """Guide user through getting credentials"""
    print_header("STEP 1: Get Google Cloud Credentials")

    if check_credentials():
        print("[OK] credentials.json already exists!")
        return True

    print("I'm going to open Google Cloud Console for you.")
    print("\nPlease follow these steps:")
    print("1. Sign in to your Google account")
    print("2. Create a new project (or select existing)")
    print("3. Click 'Enable APIs and Services'")
    print("4. Search for 'Google Calendar API' and enable it")
    print("5. Go to 'Credentials' tab")
    print("6. Click '+ CREATE CREDENTIALS' > 'OAuth client ID'")
    print("7. If prompted, configure consent screen:")
    print("   - Choose 'External'")
    print("   - Fill in app name: 'Personal Organizer'")
    print("   - Add your email")
    print("   - Save and continue")
    print("8. Select 'Desktop app' as application type")
    print("9. Click 'CREATE'")
    print("10. Click 'DOWNLOAD JSON'")
    print("\nOpening browser in 3 seconds...")
    time.sleep(3)

    webbrowser.open("https://console.cloud.google.com/")

    print("\n[WAITING] Looking for downloaded credentials...")
    print("I'll automatically detect when you download the file.\n")

    # Wait for file to appear
    for attempt in range(120):  # Wait up to 2 minutes
        found_file = find_downloaded_credentials()
        if found_file:
            print(f"\n[FOUND] {found_file.name}")
            shutil.copy2(found_file, "credentials.json")
            print("[OK] Copied to credentials.json")
            return True

        print(f"Waiting... ({attempt + 1}/120)", end='\r')
        time.sleep(1)

    print("\n\n[TIMEOUT] Could not auto-detect credentials.")
    print("Please manually copy the downloaded JSON file to:")
    print(f"  {Path.cwd() / 'credentials.json'}")

    input("\nPress Enter when you've copied the file...")
    return check_credentials()

def setup_api():
    """Ensure Calendar API is enabled"""
    print_header("STEP 2: Enable Google Calendar API")

    print("Opening the Calendar API page...")
    print("Click the 'ENABLE' button if it's not already enabled.\n")

    webbrowser.open("https://console.cloud.google.com/apis/library/calendar-json.googleapis.com")

    input("Press Enter after enabling the API...")
    return True

def authenticate():
    """Run OAuth authentication flow"""
    print_header("STEP 3: Sign In to Your Google Account")

    print("A browser window will open for you to sign in.")
    print("Please:")
    print("1. Sign in to your Google account")
    print("2. Click 'Allow' to grant calendar access")
    print("3. You can close the browser when you see 'Authentication successful'\n")

    input("Press Enter to start sign-in...")

    try:
        from google_calendar import GoogleCalendarClient

        client = GoogleCalendarClient()
        success = client.authenticate()

        if success:
            print("\n[SUCCESS] Signed in successfully!")
            print("[OK] token.pickle created")
            return True
        else:
            print("\n[ERROR] Sign-in failed")
            return False

    except Exception as e:
        print(f"\n[ERROR] {e}")
        return False

def test_export():
    """Test calendar export"""
    print_header("STEP 4: Test Calendar Export")

    print("Testing connection to Google Calendar...")

    try:
        from google_calendar import GoogleCalendarClient

        client = GoogleCalendarClient()
        events = client.get_upcoming_events(max_results=1)

        if events is not None:
            print(f"\n[SUCCESS] Connected to Google Calendar!")
            print(f"[OK] You have access to your calendar")
            return True
        else:
            print("\n[WARNING] Connected but couldn't fetch events")
            return True

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        return False

def main():
    print_header("GOOGLE CALENDAR INTEGRATION SETUP")
    print("This wizard will set up everything automatically.\n")

    # Step 1: Get credentials
    if not setup_credentials():
        print("\n[FAILED] Could not set up credentials")
        return False

    # Step 2: Enable API
    if not setup_api():
        print("\n[FAILED] Could not enable API")
        return False

    # Step 3: Authenticate
    if not authenticate():
        print("\n[FAILED] Authentication failed")
        return False

    # Step 4: Test
    if not test_export():
        print("\n[FAILED] Export test failed")
        return False

    # Success!
    print_header("SETUP COMPLETE!")
    print("Your Google Calendar is now connected!\n")
    print("Files created:")
    print(f"  - credentials.json (OAuth credentials)")
    print(f"  - token.pickle (Your sign-in token)\n")
    print("You can now:")
    print("  1. Go to http://localhost:5000/calendar")
    print("  2. Click 'Export to Real Calendar'")
    print("  3. Your tasks will sync to Google Calendar!\n")
    print("="*70)

    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
