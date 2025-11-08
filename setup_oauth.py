"""
Simple Google Calendar OAuth Setup
Run this script and follow the browser prompts
"""

import webbrowser
import time
from pathlib import Path

print("=" * 70)
print("  GOOGLE CALENDAR OAUTH SETUP")
print("=" * 70)
print()

# Step 1: Open Google Cloud Console
print("STEP 1: Get OAuth Credentials")
print("-" * 70)
print()
print("I'll open Google Cloud Console in your browser.")
print("Please follow these steps:")
print()
print("1. Sign in to your Google account")
print("2. Create a new project or select an existing one")
print("3. Click 'APIs & Services' > 'Enable APIs and Services'")
print("4. Search for 'Google Calendar API' and click ENABLE")
print("5. Go to 'Credentials' tab (left sidebar)")
print("6. Click '+ CREATE CREDENTIALS' > 'OAuth client ID'")
print("7. If prompted to configure consent screen:")
print("   - Choose 'External' and click CREATE")
print("   - App name: Personal Organizer")
print("   - User support email: (your email)")
print("   - Developer contact: (your email)")
print("   - Click 'SAVE AND CONTINUE' through all steps")
print("8. Back at Create OAuth client ID:")
print("   - Application type: 'Desktop app'")
print("   - Name: Personal Organizer")
print("   - Click CREATE")
print("9. Click 'DOWNLOAD JSON'")
print("10. Save the file to your Downloads folder")
print()

input("Press Enter to open Google Cloud Console...")
webbrowser.open("https://console.cloud.google.com/apis/credentials")

print()
print("-" * 70)
print("Waiting for you to download the credentials file...")
print("-" * 70)
print()
print("After downloading:")

# Step 2: Find and move the credentials file
downloads = Path.home() / "Downloads"
print(f"1. Go to your Downloads folder: {downloads}")
print("2. Find the file named 'client_secret_*.json'")
print("3. Copy it to:")
print(f"   {Path.cwd() / 'credentials.json'}")
print()
print("OR just drag and drop the file here:")

input("Press Enter after you've copied the file...")

# Check if credentials exist
if (Path.cwd() / "credentials.json").exists():
    # Check if it's not the placeholder
    content = (Path.cwd() / "credentials.json").read_text()
    if "YOUR_CLIENT_ID" not in content:
        print()
        print("✓ credentials.json found!")
        print()
        print("=" * 70)
        print("  SETUP COMPLETE!")
        print("=" * 70)
        print()
        print("Next steps:")
        print("1. Go to http://localhost:5000/calendar")
        print("2. Click 'Export to Real Calendar'")
        print("3. Sign in when prompted")
        print("4. Your tasks will be exported to Google Calendar!")
        print()
    else:
        print()
        print("⚠ Warning: credentials.json still has placeholder values")
        print("Please make sure you copied the correct file from Downloads")
        print()
else:
    print()
    print("⚠ credentials.json not found")
    print("Please copy the downloaded file to:")
    print(f"  {Path.cwd() / 'credentials.json'}")
    print()
