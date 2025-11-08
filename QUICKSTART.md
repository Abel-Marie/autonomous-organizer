# Quick Start Guide

Get your Autonomous Personal Organizer up and running in 5 minutes!

## Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- A Google account
- An OpenAI account with API access

## Installation Steps

### Step 1: Install Dependencies (1 minute)

```bash
pip install -r requirements.txt
```

### Step 2: Set Up OpenAI (2 minutes)

1. Get your API key from https://platform.openai.com/api-keys
2. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
3. Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

### Step 3: Test OpenAI Integration (30 seconds)

```bash
python test_openai.py
```

You should see "ALL TESTS PASSED!"

### Step 4: Set Up Google Calendar (2 minutes)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable "Google Calendar API"
4. Create OAuth 2.0 credentials (Desktop app)
5. Download and save as `credentials.json`

### Step 5: Test Google Calendar (1 minute)

```bash
python test_calendar.py
```

This will:
- Open your browser for authentication
- Request calendar access
- List your calendars

### Step 6: Run the Organizer!

```bash
python organizer.py
```

## First Run Example

Edit `organizer.py` and customize the `sample_input`:

```python
sample_input = """
This week I need to:
- Team meeting Monday 10am
- Gym session Tuesday 6pm
- Doctor appointment Wednesday 2pm
- Finish project report by Friday
"""
```

Then run:

```bash
python organizer.py
```

The app will:
1. Parse your tasks with OpenAI
2. Categorize and prioritize them
3. Create events in your Google Calendar
4. Save them to `tasks.json`

## Testing Without API Calls

Want to test the flow without using API credits or creating real calendar events? Edit `organizer.py`:

```python
# In the main() function:
USE_MOCK_OPENAI = True      # Use sample data instead of OpenAI
USE_MOCK_CALENDAR = True    # Print events instead of creating them
```

## Common Issues

**"OPENAI_API_KEY not found"**
→ Make sure you created the `.env` file and added your key

**"credentials.json not found"**
→ Download OAuth credentials from Google Cloud Console

**"This app isn't verified" warning**
→ Click "Advanced" then "Go to Autonomous Personal Organizer (unsafe)" - this is normal for personal projects

## Next Steps

- Customize the task input in `organizer.py`
- Adjust priorities and categories
- Create your own Python scripts using the organizer functions
- Check out `README.md` for advanced configuration

## Support

For detailed documentation, see `README.md`

For issues, check the Troubleshooting section in `README.md`

---

Enjoy your automated personal organization! 🎯
