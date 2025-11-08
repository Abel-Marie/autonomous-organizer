"""
Google Calendar API integration for Autonomous Personal Organizer
Handles authentication and event creation in Google Calendar.
"""

import os
import pickle
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# If modifying these scopes, delete the file token.pickle
SCOPES = ['https://www.googleapis.com/auth/calendar']

# File to store user's access and refresh tokens
TOKEN_FILE = Path('token.pickle')
CREDENTIALS_FILE = Path('credentials.json')


class GoogleCalendarClient:
    """Client for interacting with Google Calendar API"""

    def __init__(self, credentials_path: Optional[Path] = None):
        """
        Initialize the Google Calendar client.

        Args:
            credentials_path: Path to credentials.json file
        """
        self.credentials_path = credentials_path or CREDENTIALS_FILE
        self.service = None
        self.creds = None

    def authenticate(self) -> bool:
        """
        Authenticate with Google Calendar API using OAuth2.

        Returns:
            True if authentication successful, False otherwise
        """
        creds = None

        # Check if we have stored credentials
        if TOKEN_FILE.exists():
            print("Loading stored credentials...")
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)

        # If credentials are invalid or don't exist, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing expired credentials...")
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Error refreshing credentials: {e}")
                    # Delete the token file and re-authenticate
                    TOKEN_FILE.unlink(missing_ok=True)
                    creds = None

            if not creds:
                if not self.credentials_path.exists():
                    print(f"ERROR: Credentials file not found at {self.credentials_path}")
                    print("\nTo set up Google Calendar API:")
                    print("1. Go to https://console.cloud.google.com/")
                    print("2. Create a new project or select existing one")
                    print("3. Enable Google Calendar API")
                    print("4. Create OAuth 2.0 credentials (Desktop app)")
                    print("5. Download credentials.json to this directory")
                    return False

                print("Starting OAuth2 authentication flow...")
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                    print("Authentication successful!")
                except Exception as e:
                    print(f"Error during authentication: {e}")
                    return False

            # Save credentials for next run
            with open(TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)
                print(f"Credentials saved to {TOKEN_FILE}")

        self.creds = creds

        # Build the service
        try:
            self.service = build('calendar', 'v3', credentials=creds)
            print("Google Calendar service initialized successfully")
            return True
        except Exception as e:
            print(f"Error building Calendar service: {e}")
            return False

    def create_event(self, task: Dict[str, Any], calendar_id: str = 'primary') -> Optional[str]:
        """
        Create a single event in Google Calendar.

        Args:
            task: Task dictionary with title, start_time, duration_minutes, etc.
            calendar_id: Calendar ID to create event in (default: 'primary')

        Returns:
            Event ID if successful, None otherwise
        """
        if not self.service:
            print("ERROR: Not authenticated. Call authenticate() first.")
            return None

        try:
            # Parse start time
            start_time = datetime.fromisoformat(task['start_time'])

            # Calculate end time
            duration = task.get('duration_minutes', 60)
            end_time = start_time + timedelta(minutes=duration)

            # Build event description
            description_parts = []
            if task.get('description'):
                description_parts.append(task['description'])
            description_parts.append(f"\nPriority: {task.get('priority', 'medium')}")
            description_parts.append(f"Category: {task.get('category', 'other')}")
            description_parts.append("\n---\nCreated by Autonomous Personal Organizer")

            # Create event object
            event = {
                'summary': task['title'],
                'description': '\n'.join(description_parts),
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'UTC',  # You can make this configurable
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'colorId': self._get_color_for_priority(task.get('priority', 'medium')),
            }

            # Add category as a custom extended property
            event['extendedProperties'] = {
                'private': {
                    'category': task.get('category', 'other'),
                    'priority': task.get('priority', 'medium'),
                }
            }

            # Add recurrence rule if specified
            if task.get('recurrence'):
                event['recurrence'] = self._build_recurrence_rule(task['recurrence'])

            # Insert event
            created_event = self.service.events().insert(
                calendarId=calendar_id,
                body=event
            ).execute()

            print(f"  ✓ Created: {task['title']} (ID: {created_event['id']})")
            return created_event['id']

        except HttpError as e:
            print(f"  ✗ HTTP Error creating event '{task.get('title', 'Unknown')}': {e}")
            return None
        except Exception as e:
            print(f"  ✗ Error creating event '{task.get('title', 'Unknown')}': {e}")
            return None

    def create_events_batch(self, tasks: List[Dict[str, Any]], calendar_id: str = 'primary') -> Dict[str, Any]:
        """
        Create multiple events in Google Calendar.

        Args:
            tasks: List of task dictionaries
            calendar_id: Calendar ID to create events in

        Returns:
            Dictionary with 'successful', 'failed', and 'event_ids' keys
        """
        if not self.service:
            print("ERROR: Not authenticated. Call authenticate() first.")
            return {'successful': 0, 'failed': len(tasks), 'event_ids': []}

        print(f"\nCreating {len(tasks)} events in Google Calendar...")
        print("-" * 70)

        results = {
            'successful': 0,
            'failed': 0,
            'event_ids': []
        }

        for task in tasks:
            event_id = self.create_event(task, calendar_id)
            if event_id:
                results['successful'] += 1
                results['event_ids'].append(event_id)
            else:
                results['failed'] += 1

        print("-" * 70)
        print(f"Results: {results['successful']} successful, {results['failed']} failed")

        return results

    def list_calendars(self) -> List[Dict[str, str]]:
        """
        List all available calendars for the authenticated user.

        Returns:
            List of calendar dictionaries with 'id' and 'summary' keys
        """
        if not self.service:
            print("ERROR: Not authenticated. Call authenticate() first.")
            return []

        try:
            calendar_list = self.service.calendarList().list().execute()
            calendars = calendar_list.get('items', [])

            result = []
            for calendar in calendars:
                result.append({
                    'id': calendar['id'],
                    'summary': calendar.get('summary', 'Untitled'),
                    'primary': calendar.get('primary', False)
                })

            return result
        except HttpError as e:
            print(f"Error listing calendars: {e}")
            return []

    def get_upcoming_events(self, max_results: int = 10, calendar_id: str = 'primary') -> List[Dict[str, Any]]:
        """
        Get upcoming events from the calendar.

        Args:
            max_results: Maximum number of events to return
            calendar_id: Calendar ID to query

        Returns:
            List of event dictionaries
        """
        if not self.service:
            print("ERROR: Not authenticated. Call authenticate() first.")
            return []

        try:
            now = datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time

            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=now,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            return events_result.get('items', [])
        except HttpError as e:
            print(f"Error getting events: {e}")
            return []

    def check_conflicts(self, task: Dict[str, Any], calendar_id: str = 'primary') -> List[Dict[str, Any]]:
        """
        Check for scheduling conflicts with existing events.

        Args:
            task: Task dictionary with start_time and duration_minutes
            calendar_id: Calendar ID to check

        Returns:
            List of conflicting events
        """
        if not self.service:
            print("ERROR: Not authenticated. Call authenticate() first.")
            return []

        try:
            start_time = datetime.fromisoformat(task['start_time'])
            duration = task.get('duration_minutes', 60)
            end_time = start_time + timedelta(minutes=duration)

            # Query events in the time range
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=start_time.isoformat() + 'Z',
                timeMax=end_time.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            conflicts = []
            for event in events_result.get('items', []):
                # Check if event actually overlaps (not just touches)
                event_start = event['start'].get('dateTime', event['start'].get('date'))
                event_end = event['end'].get('dateTime', event['end'].get('date'))

                if event_start and event_end:
                    conflicts.append({
                        'title': event.get('summary', 'Untitled'),
                        'start': event_start,
                        'end': event_end,
                        'id': event['id']
                    })

            return conflicts

        except Exception as e:
            print(f"Error checking conflicts: {e}")
            return []

    @staticmethod
    def _build_recurrence_rule(recurrence: Dict[str, Any]) -> List[str]:
        """
        Build RFC 5545 recurrence rule from recurrence dictionary.

        Args:
            recurrence: Dictionary with recurrence information
                - frequency: 'daily', 'weekly', 'monthly', 'yearly'
                - interval: Number of frequency units (default: 1)
                - count: Number of occurrences (optional)
                - until: End date in ISO format (optional)
                - days: List of days for weekly recurrence (optional)

        Returns:
            List with RRULE string

        Examples:
            {'frequency': 'daily', 'count': 10} -> ['RRULE:FREQ=DAILY;COUNT=10']
            {'frequency': 'weekly', 'days': ['MO', 'WE', 'FR']} -> ['RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR']
        """
        freq_map = {
            'daily': 'DAILY',
            'weekly': 'WEEKLY',
            'monthly': 'MONTHLY',
            'yearly': 'YEARLY'
        }

        freq = freq_map.get(recurrence.get('frequency', 'weekly').lower(), 'WEEKLY')
        parts = [f'FREQ={freq}']

        # Add interval if specified
        if 'interval' in recurrence and recurrence['interval'] > 1:
            parts.append(f'INTERVAL={recurrence["interval"]}')

        # Add count or until (mutually exclusive)
        if 'count' in recurrence:
            parts.append(f'COUNT={recurrence["count"]}')
        elif 'until' in recurrence:
            # Convert ISO date to RRULE format (YYYYMMDD)
            until_date = recurrence['until'].replace('-', '').split('T')[0]
            parts.append(f'UNTIL={until_date}')

        # Add days for weekly recurrence
        if 'days' in recurrence and recurrence['days']:
            days_str = ','.join(recurrence['days'])
            parts.append(f'BYDAY={days_str}')

        rrule = 'RRULE:' + ';'.join(parts)
        return [rrule]

    @staticmethod
    def _get_color_for_priority(priority: str) -> str:
        """
        Map priority to Google Calendar color ID.

        Args:
            priority: 'high', 'medium', or 'low'

        Returns:
            Color ID string
        """
        color_map = {
            'high': '11',      # Red
            'medium': '5',     # Yellow
            'low': '2',        # Green
        }
        return color_map.get(priority.lower(), '9')  # Default: Blue


def export_tasks_to_calendar(tasks: List[Dict[str, Any]], calendar_id: str = 'primary') -> bool:
    """
    High-level function to export tasks to Google Calendar.

    Args:
        tasks: List of task dictionaries
        calendar_id: Calendar ID to create events in

    Returns:
        True if all events created successfully, False otherwise
    """
    print("\n" + "="*70)
    print("EXPORTING TO GOOGLE CALENDAR")
    print("="*70)

    # Initialize client
    client = GoogleCalendarClient()

    # Authenticate
    if not client.authenticate():
        print("Failed to authenticate with Google Calendar")
        return False

    # Create events
    results = client.create_events_batch(tasks, calendar_id)

    print("\n" + "="*70)
    print(f"Export complete: {results['successful']}/{len(tasks)} events created")
    print("="*70 + "\n")

    return results['failed'] == 0
