# Google Calendar API Setup Guide

Complete step-by-step guide with screenshots descriptions to set up Google Calendar API for your Autonomous Personal Organizer.

## Overview

You'll need to:
1. Create a Google Cloud Project (5 minutes)
2. Enable Google Calendar API (1 minute)
3. Create OAuth 2.0 Credentials (3 minutes)
4. Download credentials.json (1 minute)

Total time: ~10 minutes

## Step 1: Create Google Cloud Project

### 1.1 Go to Google Cloud Console

Navigate to: https://console.cloud.google.com/

- Sign in with your Google account
- Accept the Terms of Service if prompted

### 1.2 Create a New Project

1. Click the **project dropdown** at the top of the page (next to "Google Cloud")
   - It may say "Select a project" if you don't have any projects yet

2. Click **"NEW PROJECT"** button in the top right of the dialog

3. Fill in project details:
   - **Project name**: `Autonomous Personal Organizer`
   - **Organization**: Leave as "No organization" (unless you have a workspace)
   - **Location**: Leave as default

4. Click **"CREATE"**

5. Wait for the project to be created (~10 seconds)

6. You'll see a notification when it's ready. Click **"SELECT PROJECT"** or select it from the dropdown.

### 1.3 Verify Project Selection

Look at the top of the page - you should see "Autonomous Personal Organizer" next to the Google Cloud logo.

## Step 2: Enable Google Calendar API

### 2.1 Navigate to APIs & Services

1. Click the **hamburger menu** (☰) in the top left
2. Navigate to: **APIs & Services > Library**
3. Or use this direct link: https://console.cloud.google.com/apis/library

### 2.2 Search for Calendar API

1. In the search box, type: `Google Calendar API`
2. Click on **"Google Calendar API"** in the results
3. You'll see the API details page

### 2.3 Enable the API

1. Click the blue **"ENABLE"** button
2. Wait a few seconds for it to enable
3. You'll be redirected to the API details page showing it's enabled

## Step 3: Configure OAuth Consent Screen

Before creating credentials, you need to configure the OAuth consent screen.

### 3.1 Go to OAuth Consent Screen

1. Click **hamburger menu** (☰) > **APIs & Services > OAuth consent screen**
2. Or use this link: https://console.cloud.google.com/apis/credentials/consent

### 3.2 Choose User Type

1. Select **"External"** (unless you have Google Workspace, then choose "Internal")
2. Click **"CREATE"**

### 3.3 Fill in App Information

**OAuth consent screen (Step 1 of 4)**

Required fields:
- **App name**: `Autonomous Personal Organizer`
- **User support email**: Select your email from dropdown
- **Developer contact information**: Enter your email

Optional fields (you can skip these):
- App logo
- Application home page
- Application privacy policy
- Application terms of service

Click **"SAVE AND CONTINUE"**

### 3.4 Scopes (Step 2 of 4)

1. Click **"ADD OR REMOVE SCOPES"**
2. In the filter box, type: `calendar`
3. Check the box for: `Google Calendar API .../auth/calendar`
   - Description: "See, edit, share, and permanently delete all the calendars you can access using Google Calendar"
4. Click **"UPDATE"** at the bottom
5. Click **"SAVE AND CONTINUE"**

### 3.5 Test Users (Step 3 of 4)

1. Click **"ADD USERS"**
2. Enter your Google email address (the one you'll use to access the calendar)
3. Click **"ADD"**
4. Click **"SAVE AND CONTINUE"**

### 3.6 Summary (Step 4 of 4)

1. Review your settings
2. Click **"BACK TO DASHBOARD"**

## Step 4: Create OAuth 2.0 Credentials

### 4.1 Go to Credentials Page

1. Click **hamburger menu** (☰) > **APIs & Services > Credentials**
2. Or use this link: https://console.cloud.google.com/apis/credentials

### 4.2 Create Credentials

1. Click **"+ CREATE CREDENTIALS"** at the top
2. Select **"OAuth client ID"**

### 4.3 Configure OAuth Client

1. **Application type**: Select **"Desktop app"** from dropdown
2. **Name**: `Organizer Desktop Client`
3. Click **"CREATE"**

### 4.4 Download Credentials

1. A dialog appears: "OAuth client created"
2. Click the **"DOWNLOAD JSON"** button
3. Save the file to your computer

**Important**: Remember where you saved this file!

## Step 5: Set Up Your Application

### 5.1 Rename the Credentials File

1. Find the downloaded file (usually in Downloads folder)
2. It will be named something like: `client_secret_123456789-abc.apps.googleusercontent.com.json`
3. **Rename it to**: `credentials.json`

### 5.2 Move to Project Directory

1. Move/copy `credentials.json` to your project directory:
   ```
   C:\Users\Y\Desktop\AutonomousPersonalOrganizer\credentials.json
   ```

### 5.3 Verify Setup

Your project directory should now have:
```
AutonomousPersonalOrganizer/
├── credentials.json  ← Your new file
├── organizer.py
├── config.py
└── ... (other files)
```

## Step 6: Test the Integration

### 6.1 Run Test Script

Open a terminal in your project directory and run:

```bash
python test_calendar.py
```

### 6.2 Complete OAuth Flow

1. Your web browser will open automatically
2. You'll see a Google sign-in page
3. Sign in with your Google account

4. **"Google hasn't verified this app" warning**:
   - This is NORMAL for personal projects
   - Click **"Advanced"**
   - Click **"Go to Autonomous Personal Organizer (unsafe)"**
   - This is safe because it's your own app

5. **Permission screen**:
   - Review the permissions
   - Click **"Continue"**

6. **Success**:
   - Browser shows: "The authentication flow has completed"
   - You can close the browser tab
   - Terminal shows: "Authentication successful!"

### 6.3 Verify Token Creation

Check your project directory - you should now see:
```
AutonomousPersonalOrganizer/
├── credentials.json
├── token.pickle      ← New file (stores your auth token)
└── ... (other files)
```

The `token.pickle` file means authentication succeeded! You won't need to re-authenticate unless you delete this file.

## Troubleshooting

### "Access blocked: This app's request is invalid"

**Problem**: OAuth consent screen not configured properly

**Solution**:
1. Go back to OAuth consent screen
2. Make sure you added your email as a test user
3. Make sure you added the Calendar API scope

### "The redirect URI in the request does not match"

**Problem**: Wrong application type selected

**Solution**:
1. Delete the OAuth client credential
2. Create a new one with **Desktop app** type (not Web application)

### "credentials.json not found"

**Problem**: File not in the right location

**Solution**:
1. Make sure you renamed the file to exactly `credentials.json`
2. Make sure it's in the project root directory
3. Check the path in your terminal

### "API not enabled"

**Problem**: Google Calendar API not enabled for the project

**Solution**:
1. Go to APIs & Services > Library
2. Search for "Google Calendar API"
3. Click "Enable"

## Security Notes

### Keep These Files Private

**NEVER** share or commit these files to GitHub:
- `credentials.json` - Your OAuth client secret
- `token.pickle` - Your access token
- `.env` - Your API keys

They're already in `.gitignore` to prevent accidental commits.

### Rotate Credentials If Exposed

If you accidentally share `credentials.json`:
1. Go to Google Cloud Console > Credentials
2. Delete the compromised OAuth client
3. Create a new one
4. Download new credentials.json

## Publishing Your App (Optional)

If you want to share this app with others:

1. Go to OAuth consent screen
2. Click "PUBLISH APP"
3. Submit for verification (Google review process)
4. Once verified, other users won't see the "unverified app" warning

For personal use, you don't need to publish.

## Next Steps

Once you see "ALL TESTS PASSED!" from `test_calendar.py`, you're ready to:

```bash
python organizer.py
```

Enjoy your automated calendar! 🎉

## Additional Resources

- [Google Calendar API Documentation](https://developers.google.com/calendar/api/guides/overview)
- [OAuth 2.0 for Desktop Apps](https://developers.google.com/identity/protocols/oauth2/native-app)
- [Google Cloud Console](https://console.cloud.google.com/)

## Support

If you're still stuck:
1. Check the Troubleshooting section in `README.md`
2. Verify each step in this guide
3. Make sure your Google account has Calendar enabled
