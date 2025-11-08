# Autonomous Personal Organizer

A Python application that takes natural language task descriptions, processes them with an LLM (OpenAI), and exports them to Google Calendar.

## Features

- Natural language task input
- AI-powered task parsing and prioritization using OpenAI
- Automatic categorization (work, personal, health, social, learning)
- Priority assignment (high, medium, low)
- JSON-based persistent storage
- Google Calendar integration with OAuth2 authentication

## Architecture

The system consists of:
1. **Text Processing**: Accepts natural language task descriptions
2. **LLM Integration**: Uses OpenAI to parse and structure tasks
3. **Data Persistence**: Stores tasks in JSON format
4. **Calendar Export**: Exports to Google Calendar API with OAuth2 authentication

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.3
```

### 3. Get an OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy it to your `.env` file

### 4. Set Up Google Calendar API (Required for Calendar Export)

#### 4.1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Click on the project name at the top to confirm it's selected

#### 4.2. Enable Google Calendar API

1. In the Google Cloud Console, go to **APIs & Services > Library**
2. Search for "Google Calendar API"
3. Click on it and click **Enable**

#### 4.3. Create OAuth 2.0 Credentials

1. Go to **APIs & Services > Credentials**
2. Click **Create Credentials > OAuth client ID**
3. If prompted, configure the OAuth consent screen:
   - User Type: **External** (unless you have a Google Workspace)
   - App name: `Autonomous Personal Organizer`
   - User support email: Your email
   - Developer contact: Your email
   - Scopes: You can skip this for now
   - Test users: Add your Google account email
   - Click **Save and Continue** through the rest
4. Back on the Credentials page, click **Create Credentials > OAuth client ID**
5. Application type: **Desktop app**
6. Name: `Organizer Desktop Client`
7. Click **Create**
8. Download the credentials file (click the download button)
9. Save it as `credentials.json` in your project directory

#### 4.4. Test Google Calendar Integration

Run the test script to verify your setup:

```bash
python test_calendar.py
```

This will:
- Open a browser window for OAuth authentication
- Ask you to sign in with your Google account
- Request permission to access your calendar
- Create a `token.pickle` file to store your credentials
- Optionally create a test event

**Note**: The first time you run this, Google will show a warning that the app is unverified. Click "Advanced" and "Go to Autonomous Personal Organizer (unsafe)" to proceed. This is safe for personal projects.

## Usage

### Web Interface (Recommended) 🌐

The easiest and most beautiful way to use the organizer:

```bash
python app.py
```

Then open your browser to: **http://localhost:5000**

**Features:**
- 🎨 Beautiful, modern UI with responsive design
- 📝 Natural language task input
- 🤖 Real-time AI processing
- 📊 Visual task preview and statistics
- 📅 One-click calendar export
- ⚠️ Conflict detection
- 📱 Mobile-friendly

See `WEB_APP.md` for complete web interface documentation.

### Interactive CLI

Command-line interface with menu-driven navigation:

```bash
python cli.py
```

This provides a menu-driven interface with options to:
- Add tasks from natural language
- View saved tasks
- Export to Google Calendar
- Check for scheduling conflicts
- Add recurring events
- View upcoming calendar events

### Basic Script Usage

Run the main script:

```bash
python organizer.py
```

### Using Mock Mode (No API Calls)

For testing without consuming API credits or making real calendar changes, you can use mock mode. Edit `organizer.py` main() function and change:

```python
# Configuration: Set to True to test without making API calls
USE_MOCK_OPENAI = True       # Set to True to use mock OpenAI data
USE_MOCK_CALENDAR = True     # Set to True to use mock Calendar export
```

This is useful when:
- Testing the application flow without using API credits
- You haven't set up Google Calendar API yet
- You want to see what would be created without actually creating events

### Custom Task Input

You can modify the `sample_input` in `main()` or create your own script:

```python
from organizer import process_text_input, export_to_google_calendar

my_tasks = """
This week:
- Team meeting Monday 10am (urgent)
- Dentist appointment Tuesday 2pm
- Finish quarterly report by Friday
- Gym sessions Mon/Wed/Fri evenings
"""

tasks = process_text_input(my_tasks)
export_to_google_calendar(tasks)
```

### Advanced Features

#### Recurring Events

Create recurring events by adding a `recurrence` field to your tasks:

```python
task = {
    'title': 'Weekly Team Standup',
    'priority': 'high',
    'category': 'work',
    'start_time': '2025-11-11T10:00:00',
    'duration_minutes': 30,
    'description': 'Weekly team sync',
    'recurrence': {
        'frequency': 'weekly',  # daily, weekly, monthly, yearly
        'days': ['MO', 'WE', 'FR'],  # For weekly recurrence
        'count': 12  # Number of occurrences (or use 'until' for end date)
    }
}
```

Recurrence options:
- `frequency`: 'daily', 'weekly', 'monthly', 'yearly'
- `interval`: Repeat every N periods (e.g., every 2 weeks)
- `count`: Number of occurrences
- `until`: End date (ISO format: 'YYYY-MM-DD')
- `days`: Days of week for weekly recurrence (MO, TU, WE, TH, FR, SA, SU)

#### Conflict Detection

Check for scheduling conflicts before exporting:

```python
from google_calendar import GoogleCalendarClient

client = GoogleCalendarClient()
client.authenticate()

# Check a single task for conflicts
conflicts = client.check_conflicts(task)
if conflicts:
    print(f"Warning: Task conflicts with {len(conflicts)} events")
    for conflict in conflicts:
        print(f"  - {conflict['title']}: {conflict['start']} to {conflict['end']}")
```

#### Examples

See `examples.py` for complete examples:

```bash
python examples.py
```

Examples include:
- Creating recurring events
- Detecting conflicts
- Using different priorities and categories
- Natural language parsing

## Project Structure

```
AutonomousPersonalOrganizer/
├── organizer.py          # Main application logic
├── config.py             # Configuration management
├── google_calendar.py    # Google Calendar API integration
├── cli.py                # Interactive command-line interface
├── examples.py           # Example usage and demonstrations
├── test_openai.py        # OpenAI integration test script
├── test_calendar.py      # Google Calendar integration test script
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment variables
├── .env                  # Your actual API keys (not committed)
├── .gitignore           # Git ignore rules
├── credentials.json     # Google OAuth credentials (not committed)
├── token.pickle         # Google OAuth token cache (generated, not committed)
├── tasks.json           # Persistent task storage (generated)
├── README.md            # This file
├── QUICKSTART.md        # Quick start guide
└── GOOGLE_SETUP.md      # Detailed Google Calendar API setup
```

## Task Schema

Each task contains:

```json
{
  "title": "Task name",
  "priority": "high|medium|low",
  "category": "work|personal|health|social|learning|other",
  "start_time": "2025-11-10T09:00:00",
  "duration_minutes": 60,
  "description": "Task description",
  "recurrence": {
    "frequency": "daily|weekly|monthly|yearly",
    "interval": 1,
    "count": 10,
    "until": "2025-12-31",
    "days": ["MO", "WE", "FR"]
  }
}
```

**Note**: The `recurrence` field is optional. If omitted, the task is a one-time event.

## Configuration Options

Edit `config.py` or set environment variables in `.env`:

### OpenAI Configuration
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Model to use (default: `gpt-4o-mini`)
- `OPENAI_TEMPERATURE`: Response randomness 0.0-2.0 (default: `0.3`)

### Google Calendar Configuration
- `GOOGLE_CREDENTIALS_FILE`: Path to credentials.json (default: `credentials.json`)
- `GOOGLE_TOKEN_FILE`: Path to token cache (default: `token.pickle`)
- `GOOGLE_CALENDAR_ID`: Calendar ID to use (default: `primary`)
- `GOOGLE_TIMEZONE`: Timezone for events (default: `UTC`)

### Other Configuration
- `TASKS_FILE`: Path to JSON storage (default: `tasks.json`)

## Features Roadmap

### Completed ✓
- [x] OpenAI LLM integration for task parsing
- [x] Google Calendar API integration with OAuth2
- [x] Recurring events support (daily, weekly, monthly, yearly)
- [x] Conflict detection for scheduling
- [x] Interactive CLI interface
- [x] Priority-based color coding in calendar
- [x] Task categorization (work, personal, health, social, learning)
- [x] JSON-based task persistence
- [x] Mock mode for testing without API calls

### Planned
- [ ] Support for multiple calendars
- [ ] Smart scheduling with auto time allocation
- [ ] Natural language date parsing improvements
- [ ] Task dependencies and prerequisites
- [ ] Create web interface
- [ ] Add email/SMS notifications
- [ ] Mobile app integration
- [ ] Task templates and quick actions
- [ ] Integration with other calendar services (Outlook, iCal)
- [ ] Analytics and productivity insights

## Troubleshooting

### OpenAI Errors

1. **API Key Error**: Verify your `.env` file has a valid `OPENAI_API_KEY`
2. **Import Error**: Run `pip install -r requirements.txt`
3. **JSON Parse Error**: Check the OpenAI response format or try a different model
4. **Rate Limit Error**: You've exceeded your API quota. Wait or upgrade your plan

### Google Calendar Errors

1. **credentials.json not found**:
   - Download OAuth credentials from Google Cloud Console
   - Save as `credentials.json` in project directory

2. **Authentication Error**:
   - Delete `token.pickle` and re-authenticate
   - Ensure you've enabled Google Calendar API in Cloud Console

3. **Permission Denied**:
   - Check that you granted calendar access during OAuth flow
   - Verify the OAuth consent screen has your email as a test user

4. **Event Creation Failed**:
   - Check that task dates are in valid ISO 8601 format
   - Ensure calendar ID is correct (use `test_calendar.py` to list calendars)

### General Errors

1. **Permission Error**: Ensure write permissions for `tasks.json`
2. **Module Not Found**: Run `pip install -r requirements.txt`
3. **Encoding Error**: Ensure your terminal supports UTF-8

## License

MIT

## Contributing

Feel free to open issues or submit pull requests!
