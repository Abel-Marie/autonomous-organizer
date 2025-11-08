"""
Interactive Google OAuth Credentials Setup Helper
This will guide you through getting real credentials from Google Cloud Console
"""

import webbrowser
import time
from pathlib import Path
import shutil
import os

def print_step(step_num, title):
    print("\n" + "="*70)
    print(f"  STEP {step_num}: {title}")
    print("="*70 + "\n")

def wait_for_enter(message="Press Enter to continue..."):
    input(f"\n{message}")

def check_for_downloaded_credentials():
    """Check Downloads folder for recently downloaded credentials"""
    downloads = Path.home() / "Downloads"

    # Look for client_secret files
    credential_files = list(downloads.glob("client_secret_*.json"))

    if credential_files:
        # Get the most recent one
        newest = max(credential_files, key=lambda p: p.stat().st_mtime)
        # Check if it's recent (within last 10 minutes)
        if time.time() - newest.stat().st_mtime < 600:
            return newest

    return None

print("\n" + "="*70)
print("  GOOGLE CLOUD OAUTH CREDENTIALS SETUP")
print("="*70)
print("\nThis wizard will help you download real OAuth credentials.")
print("Just follow the steps and I'll guide you through the process.\n")

wait_for_enter("Press Enter to start...")

# Step 1: Open Google Cloud Console
print_step(1, "Open Google Cloud Console")
print("I'll open the Google Cloud Console in your browser.")
print("If you don't have a Google Cloud account, you can create one for free.")
wait_for_enter()

webbrowser.open("https://console.cloud.google.com/")
print("✓ Opened Google Cloud Console")
print("\nPlease sign in with your Google account.")
wait_for_enter("Press Enter after signing in...")

# Step 2: Create/Select Project
print_step(2, "Create or Select a Project")
print("Opening the project selector...")
webbrowser.open("https://console.cloud.google.com/projectcreate")

print("\nIn the browser:")
print("  Option A: Create a new project")
print("    - Enter project name: 'Personal Organizer' (or any name)")
print("    - Click CREATE")
print()
print("  Option B: Select an existing project")
print("    - Use the project dropdown at the top")
print("    - Select your project")

wait_for_enter("Press Enter after creating/selecting a project...")

# Step 3: Enable Google Calendar API
print_step(3, "Enable Google Calendar API")
print("Opening the Calendar API page...")
time.sleep(1)
webbrowser.open("https://console.cloud.google.com/apis/library/calendar-json.googleapis.com")

print("\nIn the browser:")
print("  - Click the 'ENABLE' button")
print("  - Wait for it to enable (takes a few seconds)")

wait_for_enter("Press Enter after enabling the API...")

# Step 4: Configure OAuth Consent Screen
print_step(4, "Configure OAuth Consent Screen")
print("Opening OAuth consent screen configuration...")
time.sleep(1)
webbrowser.open("https://console.cloud.google.com/apis/credentials/consent")

print("\nIn the browser:")
print("  1. Select 'External' user type")
print("  2. Click CREATE")
print("  3. Fill in the form:")
print("     - App name: Personal Organizer")
print("     - User support email: (select your email)")
print("     - Developer contact: (enter your email)")
print("  4. Click 'SAVE AND CONTINUE'")
print("  5. On Scopes page: Click 'SAVE AND CONTINUE'")
print("  6. On Test users page: Click 'SAVE AND CONTINUE'")
print("  7. Click 'BACK TO DASHBOARD'")

wait_for_enter("Press Enter after completing OAuth consent screen setup...")

# Step 5: Create OAuth Credentials
print_step(5, "Create OAuth Client ID")
print("Opening credentials creation page...")
time.sleep(1)
webbrowser.open("https://console.cloud.google.com/apis/credentials")

print("\nIn the browser:")
print("  1. Click '+ CREATE CREDENTIALS' at the top")
print("  2. Select 'OAuth client ID'")
print("  3. For Application type: Select 'Desktop app'")
print("  4. Name: Personal Organizer Desktop")
print("  5. Click 'CREATE'")
print("  6. A dialog will appear with your credentials")
print("  7. Click 'DOWNLOAD JSON' button")
print("  8. The file will download to your Downloads folder")
print()
print("IMPORTANT: Make sure the file downloads to your Downloads folder!")

wait_for_enter("Press Enter AFTER you've clicked 'DOWNLOAD JSON'...")

# Step 6: Find and copy the credentials file
print_step(6, "Locate and Install Credentials")

print("Looking for the downloaded credentials file...")
print("Checking your Downloads folder...\n")

# Try to find the file
found_file = None
for attempt in range(60):  # Check for 1 minute
    found_file = check_for_downloaded_credentials()
    if found_file:
        break
    print(f"Searching... ({attempt + 1}/60 seconds)", end='\r')
    time.sleep(1)

if found_file:
    print(f"\n\n✓ Found credentials file: {found_file.name}")

    # Copy to project directory
    dest = Path.cwd() / "credentials.json"

    # Backup old credentials if exists
    if dest.exists():
        backup = Path.cwd() / "credentials.json.backup"
        shutil.copy2(dest, backup)
        print(f"✓ Backed up old credentials to: credentials.json.backup")

    # Copy new credentials
    shutil.copy2(found_file, dest)
    print(f"✓ Copied credentials to: {dest}")

    # Verify it's not a placeholder
    import json
    with open(dest, 'r') as f:
        creds_data = json.load(f)
        client_id = creds_data.get('installed', {}).get('client_id', '')

        if 'YOUR_CLIENT_ID' in client_id:
            print("\n⚠ WARNING: File still contains placeholder values!")
            print("Please make sure you downloaded the correct file.")
        else:
            print("\n" + "="*70)
            print("  ✓ SUCCESS! CREDENTIALS INSTALLED")
            print("="*70)
            print("\nYour OAuth credentials are now set up!")
            print("\nNext steps:")
            print("  1. Go to: http://localhost:5000/calendar")
            print("  2. Click 'Sign in with Google'")
            print("  3. Sign in and grant calendar permissions")
            print("  4. Start exporting your tasks!")
            print("\n" + "="*70)

else:
    print("\n\n⚠ Could not auto-detect the credentials file.")
    print("\nManual setup:")
    print(f"  1. Open your Downloads folder: {Path.home() / 'Downloads'}")
    print("  2. Find the file named 'client_secret_*.json'")
    print("  3. Copy it to:")
    print(f"     {Path.cwd() / 'credentials.json'}")
    print("\n  Replace the existing credentials.json file.")

    wait_for_enter("\nPress Enter after copying the file manually...")

    # Check if they copied it
    dest = Path.cwd() / "credentials.json"
    if dest.exists():
        import json
        try:
            with open(dest, 'r') as f:
                creds_data = json.load(f)
                client_id = creds_data.get('installed', {}).get('client_id', '')

                if 'YOUR_CLIENT_ID' not in client_id:
                    print("\n✓ Credentials file looks good!")
                    print("\nNext steps:")
                    print("  1. Go to: http://localhost:5000/calendar")
                    print("  2. Click 'Sign in with Google'")
                    print("  3. Start exporting your tasks!")
                else:
                    print("\n⚠ File still has placeholder values.")
                    print("Please download the real credentials from Google Cloud Console.")
        except:
            print("\n⚠ Error reading credentials file.")

print("\n" + "="*70)
print("Setup wizard complete!")
print("="*70 + "\n")
