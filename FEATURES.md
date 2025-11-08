# Autonomous Personal Organizer - Features Overview

A comprehensive guide to all features available in the Autonomous Personal Organizer.

## Core Features

### 1. Natural Language Task Input

Parse tasks from natural language descriptions using OpenAI's GPT models.

**Capabilities:**
- Automatic priority detection (urgent, important, high → high priority)
- Smart categorization (work, personal, health, social, learning, other)
- Time inference (when specific times aren't mentioned)
- Duration estimation based on task type
- Multi-task parsing from a single text block

**Example:**
```
This week I need to:
- Team meeting Monday 10am (urgent)
- Gym session Tuesday 6pm for 1 hour
- Dentist appointment Wednesday at 2pm
```

Will automatically:
- Detect "urgent" → set priority to "high"
- Categorize team meeting as "work"
- Categorize gym as "health"
- Parse times and durations
- Infer reasonable defaults for missing information

### 2. Recurring Events

Create recurring tasks that repeat on a schedule.

**Supported Frequencies:**
- Daily
- Weekly (with specific days)
- Monthly
- Yearly

**Recurrence Options:**
```python
'recurrence': {
    'frequency': 'weekly',
    'days': ['MO', 'WE', 'FR'],  # Monday, Wednesday, Friday
    'count': 12                   # 12 occurrences
}
```

Or with end date:
```python
'recurrence': {
    'frequency': 'daily',
    'until': '2025-12-31'  # Until end of year
}
```

**Examples:**
- Daily standup meetings
- Weekly team syncs
- Monthly budget reviews
- Yearly performance reviews
- Gym sessions 3x per week

### 3. Conflict Detection

Check for scheduling conflicts before creating events.

**Features:**
- Detects overlapping events in your calendar
- Shows conflicting event details
- Warns before exporting to prevent double-booking
- Supports checking multiple tasks at once

**Usage:**
```python
from google_calendar import GoogleCalendarClient

client = GoogleCalendarClient()
client.authenticate()

conflicts = client.check_conflicts(task)
if conflicts:
    print(f"Warning: {len(conflicts)} conflicts found")
```

### 4. Priority-Based Color Coding

Tasks are automatically color-coded in Google Calendar based on priority:

- **High Priority** → 🔴 Red
- **Medium Priority** → 🟡 Yellow
- **Low Priority** → 🟢 Green
- **No Priority** → 🔵 Blue

This provides visual organization in your calendar.

### 5. Task Categorization

Automatically categorizes tasks into:
- **Work**: Meetings, projects, deadlines
- **Personal**: Errands, appointments, personal tasks
- **Health**: Exercise, medical appointments
- **Social**: Social events, gatherings
- **Learning**: Courses, reading, skill development
- **Other**: Miscellaneous tasks

Categories are stored as metadata and visible in event descriptions.

### 6. Interactive CLI

User-friendly command-line interface with menu-driven navigation.

**Features:**
- Natural language task input with guided prompts
- View and manage saved tasks
- Export to Google Calendar with conflict checking
- Add single tasks manually
- View upcoming calendar events
- Help and documentation

**Launch:**
```bash
python cli.py
```

### 7. Google Calendar Integration

Full OAuth2-authenticated integration with Google Calendar API.

**Features:**
- Secure OAuth2 authentication
- Token caching (no need to re-auth every time)
- Create events with rich metadata
- Support for recurring events
- List available calendars
- Query upcoming events
- Check for conflicts

**Event Details:**
Events include:
- Title and description
- Start time and duration
- Priority (as color)
- Category (in metadata)
- Recurrence rules (if applicable)
- Custom properties for filtering

### 8. JSON Task Persistence

All tasks are saved to `tasks.json` for:
- Local backup
- Re-processing
- Editing before export
- Historical tracking

**Format:**
```json
{
  "last_updated": "2025-11-08T12:00:00",
  "tasks": [
    {
      "title": "Team Meeting",
      "priority": "high",
      "category": "work",
      "start_time": "2025-11-10T10:00:00",
      "duration_minutes": 60,
      "description": "Weekly sync",
      "recurrence": {
        "frequency": "weekly",
        "days": ["MO"]
      }
    }
  ]
}
```

### 9. Mock Mode

Test the system without consuming API credits or creating real calendar events.

**Benefits:**
- Test workflows without cost
- Develop and debug
- Demo the system
- Learn how it works

**Enable Mock Mode:**
```python
# In organizer.py
USE_MOCK_OPENAI = True      # Use sample data instead of OpenAI
USE_MOCK_CALENDAR = True    # Print instead of creating events
```

## Advanced Features

### Multi-Calendar Support (In Configuration)

Configure which calendar to use:
```python
GOOGLE_CALENDAR_ID = 'primary'  # Default calendar
# Or use a specific calendar ID:
GOOGLE_CALENDAR_ID = 'your-calendar-id@group.calendar.google.com'
```

### Timezone Configuration

Set your preferred timezone:
```python
GOOGLE_TIMEZONE = 'UTC'           # Default
GOOGLE_TIMEZONE = 'America/New_York'  # US Eastern
GOOGLE_TIMEZONE = 'Europe/London'     # UK
```

### Configurable OpenAI Models

Choose which model to use:
```python
OPENAI_MODEL = 'gpt-4o-mini'    # Fast and cost-effective (default)
OPENAI_MODEL = 'gpt-4o'         # More powerful
OPENAI_MODEL = 'gpt-4-turbo'    # Latest GPT-4 Turbo
```

### Temperature Control

Adjust creativity vs consistency:
```python
OPENAI_TEMPERATURE = 0.3   # Default: More consistent
OPENAI_TEMPERATURE = 0.7   # More creative/varied responses
```

## Testing Tools

### 1. OpenAI Test Script

Verify OpenAI API integration:
```bash
python test_openai.py
```

Tests:
- API key validity
- Model access
- Task parsing functionality

### 2. Google Calendar Test Script

Verify Google Calendar integration:
```bash
python test_calendar.py
```

Tests:
- OAuth2 authentication
- Calendar listing
- Event querying
- Optional test event creation

### 3. Examples Script

Interactive examples of all features:
```bash
python examples.py
```

Includes:
1. Recurring events
2. Conflict detection
3. Natural language parsing
4. Priority and colors
5. Task categories

## File Organization

### Core Application Files
- `organizer.py` - Main application logic
- `config.py` - Configuration management
- `google_calendar.py` - Google Calendar API wrapper
- `cli.py` - Interactive CLI interface

### Testing & Examples
- `test_openai.py` - OpenAI integration tests
- `test_calendar.py` - Google Calendar tests
- `examples.py` - Feature demonstrations

### Documentation
- `README.md` - Main documentation
- `QUICKSTART.md` - Quick setup guide
- `GOOGLE_SETUP.md` - Detailed Google API setup
- `FEATURES.md` - This file

### Configuration
- `.env` - Your API keys (create from .env.example)
- `.env.example` - Example configuration
- `credentials.json` - Google OAuth credentials (download)
- `token.pickle` - Cached auth token (generated)

### Data
- `tasks.json` - Saved tasks (generated)

## Usage Patterns

### Pattern 1: Quick Task Addition

```bash
python cli.py
# Select option 1: Add tasks from natural language
# Enter tasks
# Export to calendar
```

### Pattern 2: Batch Processing

```python
from organizer import process_text_input, export_to_google_calendar

tasks_text = """
[Your tasks here]
"""

tasks = process_text_input(tasks_text)
export_to_google_calendar(tasks)
```

### Pattern 3: Manual Task Creation with Recurrence

```python
task = {
    'title': 'Gym Workout',
    'priority': 'medium',
    'category': 'health',
    'start_time': '2025-11-11T18:00:00',
    'duration_minutes': 60,
    'recurrence': {
        'frequency': 'weekly',
        'days': ['MO', 'WE', 'FR'],
        'count': 24  # 8 weeks
    }
}

from organizer import save_tasks, export_to_google_calendar
save_tasks([task])
export_to_google_calendar([task])
```

### Pattern 4: Conflict-Aware Export

```python
from google_calendar import GoogleCalendarClient
from organizer import load_tasks, export_to_google_calendar

client = GoogleCalendarClient()
client.authenticate()

tasks = load_tasks()

# Check each task
for task in tasks:
    conflicts = client.check_conflicts(task)
    if conflicts:
        print(f"Warning: {task['title']} has conflicts")

# Export after review
export_to_google_calendar(tasks)
```

## API Integration Details

### OpenAI Integration

**Model:** GPT-4o-mini (default)
**Purpose:** Parse natural language into structured task data

**Input:** Natural language text
**Output:** Structured JSON with:
- Task titles
- Priorities
- Categories
- Times and durations
- Descriptions

**Prompt Engineering:**
- System prompt defines task structure
- User prompt provides current date/time context
- JSON mode ensures valid output
- Temperature controlled for consistency

### Google Calendar Integration

**API:** Google Calendar API v3
**Auth:** OAuth 2.0 (Desktop app flow)
**Scopes:** `https://www.googleapis.com/auth/calendar`

**Operations:**
- List calendars
- Create events (single and batch)
- Query events (upcoming, time range)
- Check for conflicts
- Support recurring events (RFC 5545 RRULE)

## Security & Privacy

### API Keys
- OpenAI API key stored in `.env`
- Google OAuth credentials in `credentials.json`
- Both files excluded from git (`.gitignore`)

### Authentication
- Google: OAuth2 with token refresh
- Tokens cached in `token.pickle`
- Re-authentication only when needed

### Data Storage
- All data stored locally
- No cloud storage except Google Calendar
- Tasks saved in plain JSON
- Can be backed up/exported easily

## Performance

### API Usage
- OpenAI: 1 API call per task parsing operation
- Google Calendar: 1 call per event creation
- Batch operations minimize API calls

### Optimization
- Token caching reduces auth overhead
- JSON persistence enables offline work
- Mock mode for testing without API costs

## Extensibility

The system is designed to be extended:

### Adding New Categories
Edit the OpenAI prompt in `organizer.py` to include new categories.

### Custom Recurrence Patterns
Extend `_build_recurrence_rule()` in `google_calendar.py`.

### Additional Calendar Services
Create new modules following the `google_calendar.py` pattern.

### Web Interface
The core functions can be wrapped in Flask/FastAPI for a web UI.

## Limitations

### Current Limitations
- Single calendar per export (can be configured)
- No task dependencies
- No automatic scheduling
- English language only for natural language parsing
- Requires internet connection for API calls

### Known Issues
- Date parsing relies on OpenAI inference
- Timezone handling is basic (uses UTC by default)
- No undo functionality for calendar exports

## Future Enhancements

See the Features Roadmap in `README.md` for planned features.

## Support

- Documentation: See `README.md`
- Quick Start: See `QUICKSTART.md`
- Google Setup: See `GOOGLE_SETUP.md`
- Examples: Run `python examples.py`
- Issues: Check troubleshooting in `README.md`

---

**Version:** 1.0.0
**Last Updated:** November 2025
**License:** MIT
