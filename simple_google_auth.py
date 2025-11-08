"""
Simplified Google Calendar Authentication for Web Apps
Uses Google OAuth 2.0 Web Server Flow
"""

from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import pickle
from pathlib import Path
import json

# Scopes required for calendar access
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/calendar.events'
]

class SimpleGoogleAuth:
    def __init__(self, credentials_file='credentials.json'):
        self.credentials_file = Path(credentials_file)
        self.token_file = Path('token.pickle')
        self.flow = None

    def get_authorization_url(self, redirect_uri='http://localhost:5000/oauth2callback'):
        """Generate the authorization URL for the user to visit"""
        try:
            # Read client configuration
            client_config = self._read_client_config()

            # Create the flow
            self.flow = Flow.from_client_config(
                client_config,
                scopes=SCOPES,
                redirect_uri=redirect_uri
            )

            # Generate authorization URL
            authorization_url, state = self.flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                prompt='consent'
            )

            return authorization_url, state

        except Exception as e:
            print(f"Error generating authorization URL: {e}")
            return None, None

    def exchange_code_for_token(self, authorization_response):
        """Exchange the authorization code for access tokens"""
        try:
            if not self.flow:
                # Recreate flow if needed
                client_config = self._read_client_config()
                self.flow = Flow.from_client_config(
                    client_config,
                    scopes=SCOPES,
                    redirect_uri='http://localhost:5000/oauth2callback'
                )

            # Fetch the token
            self.flow.fetch_token(authorization_response=authorization_response)

            # Save credentials
            credentials = self.flow.credentials
            self._save_credentials(credentials)

            return True

        except Exception as e:
            print(f"Error exchanging code for token: {e}")
            return False

    def get_credentials(self):
        """Get valid credentials, refreshing if necessary"""
        credentials = None

        # Load existing token
        if self.token_file.exists():
            with open(self.token_file, 'rb') as token:
                credentials = pickle.load(token)

        # Refresh if expired
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            self._save_credentials(credentials)

        return credentials

    def is_authenticated(self):
        """Check if user is authenticated"""
        credentials = self.get_credentials()
        return credentials is not None and credentials.valid

    def _read_client_config(self):
        """Read OAuth client configuration from credentials.json"""
        with open(self.credentials_file, 'r') as f:
            config = json.load(f)

        # Handle both 'installed' and 'web' types
        if 'installed' in config:
            client_data = config['installed']
        elif 'web' in config:
            client_data = config['web']
        else:
            raise ValueError("Invalid credentials file format")

        # Return in the format expected by Flow
        return {
            "web": {
                "client_id": client_data['client_id'],
                "client_secret": client_data['client_secret'],
                "auth_uri": client_data.get('auth_uri', 'https://accounts.google.com/o/oauth2/auth'),
                "token_uri": client_data.get('token_uri', 'https://oauth2.googleapis.com/token'),
                "redirect_uris": client_data.get('redirect_uris', ['http://localhost:5000/oauth2callback'])
            }
        }

    def _save_credentials(self, credentials):
        """Save credentials to file"""
        with open(self.token_file, 'wb') as token:
            pickle.dump(credentials, token)
