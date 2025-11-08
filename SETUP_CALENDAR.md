# Google Calendar Integration Setup

Follow these 3 simple steps to enable Google Calendar integration:

## Step 1: Get Google Cloud Credentials (5 minutes)

1. Open this link in your browser:
   **https://console.cloud.google.com/apis/credentials**

2. Create a new project or select an existing one

3. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**

4. If prompted to configure consent screen:
   - Click **"CONFIGURE CONSENT SCREEN"**
   - Select **"External"** → Click **"CREATE"**
   - Fill in:
     - App name: `Autonomous Personal Organizer`
     - User support email: Your email
     - Developer contact: Your email
   - Click **"SAVE AND CONTINUE"** through all screens
   - Click **"BACK TO DASHBOARD"**

5. Go back to **Credentials** page, click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**

6. Select:
   - Application type: **Desktop app**
   - Name: `Personal Organizer`
   - Click **"CREATE"**

7. Click **"DOWNLOAD JSON"** button

8. Save the downloaded file as `credentials.json` in this folder:
   ```
   C:\Users\Y\Desktop\AutonomousPersonalOrganizer\credentials.json
   ```

## Step 2: Enable Google Calendar API

1. Go to: **https://console.cloud.google.com/apis/library/calendar-json.googleapis.com**

2. Click **"ENABLE"**

3. Wait for it to enable (takes a few seconds)

## Step 3: Authenticate

1. Run this command in a new terminal:
   ```bash
   cd C:\Users\Y\Desktop\AutonomousPersonalOrganizer
   python -c "from google_calendar import GoogleCalendarClient; client = GoogleCalendarClient(); client.authenticate()"
   ```

2. A browser window will open asking you to sign in to Google

3. Sign in and click **"Allow"** to grant permissions

4. You should see "Authentication successful!" in the terminal

5. A file `token.pickle` will be created

## Step 4: Test It!

1. Restart your web server

2. Open http://localhost:5000/calendar

3. Click **"Export to Calendar"**

4. Your tasks should now sync to Google Calendar!

---

## Troubleshooting

**Problem:** "credentials.json not found"
- Make sure you renamed the downloaded file to exactly `credentials.json`
- Make sure it's in the correct folder: `C:\Users\Y\Desktop\AutonomousPersonalOrganizer\`

**Problem:** "API not enabled"
- Make sure you enabled the Google Calendar API (Step 2)
- Wait a few minutes for Google to propagate the changes

**Problem:** "Access denied"
- Make sure you clicked "Allow" when signing in
- Check that you're using the correct Google account
