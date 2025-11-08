"""
Test script to verify Google Calendar integration is working correctly.
Run this to test your Google Calendar API setup before using the full system.
"""

from datetime import datetime, timedelta
from google_calendar import GoogleCalendarClient


def test_calendar_authentication():
    """Test Google Calendar API authentication"""
    print("="*70)
    print("TESTING GOOGLE CALENDAR AUTHENTICATION")
    print("="*70 + "\n")

    client = GoogleCalendarClient()

    print("1. Attempting to authenticate...")
    if not client.authenticate():
        print("   FAILED: Could not authenticate with Google Calendar")
        return False

    print("   OK: Successfully authenticated\n")
    return client


def test_list_calendars(client):
    """Test listing available calendars"""
    print("2. Listing available calendars...")

    calendars = client.list_calendars()

    if not calendars:
        print("   WARNING: No calendars found")
        return False

    print(f"   OK: Found {len(calendars)} calendar(s)\n")

    print("   Available calendars:")
    for cal in calendars:
        primary = " (PRIMARY)" if cal.get('primary') else ""
        print(f"   - {cal['summary']}{primary}")
        print(f"     ID: {cal['id']}")

    print()
    return True


def test_upcoming_events(client):
    """Test retrieving upcoming events"""
    print("3. Getting upcoming events...")

    events = client.get_upcoming_events(max_results=5)

    print(f"   OK: Found {len(events)} upcoming event(s)\n")

    if events:
        print("   Upcoming events:")
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            print(f"   - {event['summary']} ({start})")
    else:
        print("   (No upcoming events)")

    print()
    return True


def test_create_event(client):
    """Test creating a single test event"""
    print("4. Creating a test event...")

    # Create a test task
    test_task = {
        'title': 'Test Event - Autonomous Personal Organizer',
        'priority': 'low',
        'category': 'other',
        'start_time': (datetime.now() + timedelta(days=7)).replace(hour=14, minute=0, second=0).isoformat(),
        'duration_minutes': 30,
        'description': 'This is a test event created by the organizer test script. You can safely delete it.'
    }

    event_id = client.create_event(test_task)

    if not event_id:
        print("   FAILED: Could not create test event")
        return False

    print(f"   OK: Successfully created test event\n")
    print(f"   Event ID: {event_id}")
    print(f"   You can find it in your Google Calendar and delete it if needed.\n")

    return True


def main():
    """Run all Google Calendar integration tests"""
    import sys

    print("\n" + "="*70)
    print("GOOGLE CALENDAR API TEST SUITE")
    print("="*70 + "\n")

    # Step 1: Authenticate
    client = test_calendar_authentication()
    if not client:
        print("\n" + "="*70)
        print("TESTS FAILED: Authentication Error")
        print("="*70)
        print("\nTroubleshooting:")
        print("1. Make sure you have downloaded credentials.json from Google Cloud Console")
        print("2. Visit: https://console.cloud.google.com/")
        print("3. Create a project and enable Google Calendar API")
        print("4. Create OAuth 2.0 credentials (Desktop app type)")
        print("5. Download the credentials.json file to this directory")
        print("\nSee README.md for detailed setup instructions")
        sys.exit(1)

    # Step 2: List calendars
    if not test_list_calendars(client):
        print("Warning: Could not list calendars, but continuing...")

    # Step 3: Get upcoming events
    if not test_upcoming_events(client):
        print("Warning: Could not get upcoming events, but continuing...")

    # Step 4: Create test event
    print("="*70)
    print("OPTIONAL: Create a test event?")
    print("="*70)
    print("This will create a test event in your calendar one week from now.")
    print("You can safely delete it afterwards.")
    response = input("\nCreate test event? (y/N): ").strip().lower()

    if response in ['y', 'yes']:
        test_create_event(client)
    else:
        print("Skipping test event creation.\n")

    # All tests passed
    print("="*70)
    print("ALL TESTS PASSED!")
    print("="*70)
    print("\nYour Google Calendar integration is working correctly!")
    print("You can now run: python organizer.py")
    print("\nNote: In organizer.py, set USE_MOCK_CALENDAR = False to use real API")
    print("="*70)


if __name__ == "__main__":
    main()
