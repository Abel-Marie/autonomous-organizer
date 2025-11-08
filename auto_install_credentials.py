"""
Auto-installer for Google OAuth Credentials
Monitors Downloads folder and automatically installs credentials
"""

import time
from pathlib import Path
import shutil
import json

print("="*70)
print("  AUTO CREDENTIAL INSTALLER")
print("="*70)
print("\nThis script will watch your Downloads folder and automatically")
print("install the credentials.json file when you download it.")
print("\n" + "="*70)

def find_latest_credentials():
    """Find the most recently downloaded client_secret file"""
    downloads = Path.home() / "Downloads"

    if not downloads.exists():
        return None

    # Look for client_secret files
    credential_files = list(downloads.glob("client_secret_*.json"))

    if credential_files:
        # Get the most recent one
        newest = max(credential_files, key=lambda p: p.stat().st_mtime)
        # Check if it's recent (within last 10 minutes)
        if time.time() - newest.stat().st_mtime < 600:
            return newest

    return None

def verify_credentials(file_path):
    """Verify the credentials file is valid"""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        # Check structure
        if 'installed' not in data and 'web' not in data:
            return False, "Invalid format - missing 'installed' or 'web' key"

        # Check if it's not placeholder
        client_id = data.get('installed', {}).get('client_id', '')
        if not client_id:
            client_id = data.get('web', {}).get('client_id', '')

        if 'YOUR_CLIENT_ID' in client_id:
            return False, "File contains placeholder values"

        if not client_id:
            return False, "Missing client_id"

        return True, "Valid credentials"
    except Exception as e:
        return False, f"Error reading file: {e}"

def install_credentials(source_path):
    """Install the credentials file"""
    dest = Path.cwd() / "credentials.json"

    # Backup existing file
    if dest.exists():
        backup = Path.cwd() / f"credentials.json.backup.{int(time.time())}"
        shutil.copy2(dest, backup)
        print(f"\n✓ Backed up old credentials to: {backup.name}")

    # Copy new credentials
    shutil.copy2(source_path, dest)
    print(f"✓ Installed credentials from: {source_path.name}")

    # Verify installation
    valid, message = verify_credentials(dest)
    return valid, message

print("\nINSTRUCTIONS:")
print("-" * 70)
print("1. Go to: https://console.cloud.google.com/apis/credentials")
print("2. Click '+ CREATE CREDENTIALS' > 'OAuth client ID'")
print("3. Application type: Desktop app")
print("4. Click CREATE")
print("5. Click 'DOWNLOAD JSON'")
print("\nI'll detect the download and install it automatically!")
print("=" * 70)

print("\n[MONITORING] Watching Downloads folder...")
print("Press Ctrl+C to stop\n")

try:
    check_count = 0
    while True:
        check_count += 1

        # Look for credentials file
        found_file = find_latest_credentials()

        if found_file:
            print(f"\n[FOUND] Detected: {found_file.name}")
            print("[VERIFYING] Checking file...")

            valid, message = verify_credentials(found_file)

            if valid:
                print(f"[VALID] {message}")
                print("[INSTALLING] Installing credentials...")

                success, install_message = install_credentials(found_file)

                if success:
                    print("\n" + "="*70)
                    print("  ✓ SUCCESS! CREDENTIALS INSTALLED")
                    print("="*70)
                    print("\nNext steps:")
                    print("  1. Go to: http://localhost:5000/calendar")
                    print("  2. Refresh the page")
                    print("  3. Click 'Sign in with Google'")
                    print("  4. Grant calendar permissions")
                    print("  5. Start exporting tasks!")
                    print("\n" + "="*70)
                    break
                else:
                    print(f"\n[ERROR] Installation failed: {install_message}")
            else:
                print(f"\n[INVALID] {message}")
                print("Please download the correct credentials file from Google Cloud Console.")

        # Show progress every 10 seconds
        if check_count % 10 == 0:
            print(f"Still watching... ({check_count} seconds)")

        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n[STOPPED] Monitoring stopped by user")
    print("You can manually install credentials by copying the downloaded file to:")
    print(f"  {Path.cwd() / 'credentials.json'}")
