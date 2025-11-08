"""
Autonomous Personal Organizer
A system that takes natural language task lists, processes them with an LLM,
and exports to Google Calendar.
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

import google.generativeai as genai
from config import config
from google_calendar import export_tasks_to_calendar, GoogleCalendarClient


# ============================================================================
# Configuration
# ============================================================================

TASKS_FILE = config.TASKS_FILE

# Gemini client will be initialized when needed


# ============================================================================
# Core Processing Functions
# ============================================================================

def process_text_input(text: str, use_mock: bool = False) -> List[Dict[str, Any]]:
    """
    Main entry point for processing natural language task input.

    Args:
        text: Natural language description of tasks for the week
        use_mock: If True, use mock data instead of calling Gemini API

    Returns:
        List of structured task dictionaries
    """
    print(f"Processing input text ({len(text)} characters)...")

    # Get structured tasks from LLM
    tasks = get_structured_tasks(text, use_mock=use_mock)

    # Save tasks to persistent storage
    save_tasks(tasks)

    print(f"Successfully processed {len(tasks)} tasks")
    return tasks


def get_structured_tasks(text: str, use_mock: bool = False) -> List[Dict[str, Any]]:
    """
    Send text to Google Gemini LLM and get structured tasks.

    Args:
        text: Natural language task description
        use_mock: If True, return mock data instead of calling API (for testing)

    Returns:
        List of structured task dictionaries with title, priority, category,
        start_time, duration_minutes, description

    Raises:
        Exception: If Gemini API call fails
    """
    if use_mock:
        print("[MOCK] Using sample data instead of calling Gemini API...")
        return _get_mock_tasks()

    print("Calling Google Gemini API to structure tasks...")

    try:
        # Configure Gemini API key
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set. Please check your .env file.")

        genai.configure(api_key=config.GEMINI_API_KEY)

        # Create the system prompt
        system_prompt = """You are a task organization assistant. Parse natural language task descriptions and return structured JSON data.

Current date and time: {current_time}

For each task, extract:
- title: Clear, concise task name
- priority: 'high', 'medium', or 'low'
- category: 'work', 'personal', 'health', 'social', 'learning', or 'other'
- start_time: ISO 8601 format (YYYY-MM-DDTHH:MM:SS). Infer reasonable times based on context.
- duration_minutes: Estimated duration in minutes
- description: Brief description or notes

Rules:
1. If no specific time is mentioned, infer a reasonable time based on the task type
2. If no date is mentioned, assume it's for the upcoming week
3. For recurring tasks, create a single instance
4. Prioritize based on urgency indicators (e.g., "ASAP", "urgent", "important")
5. Use sensible defaults for missing information""".format(
            current_time=datetime.now().isoformat()
        )

        user_prompt = f"""Parse the following task list and return a JSON object with a 'tasks' array:

{text}

Return ONLY valid JSON in this exact format:
{{
  "tasks": [
    {{
      "title": "Task name",
      "priority": "high|medium|low",
      "category": "work|personal|health|social|learning|other",
      "start_time": "2025-11-10T09:00:00",
      "duration_minutes": 60,
      "description": "Task description"
    }}
  ]
}}"""

        # Call Gemini API
        model = genai.GenerativeModel(
            model_name=config.GEMINI_MODEL,
            generation_config={
                "temperature": config.AI_TEMPERATURE,
                "response_mime_type": "application/json"
            }
        )

        # Combine prompts for Gemini
        full_prompt = f"{system_prompt}\n\n{user_prompt}"

        response = model.generate_content(full_prompt)

        # Parse the response
        response_text = response.text
        parsed_response = json.loads(response_text)

        tasks = parsed_response.get('tasks', [])

        if not tasks:
            print("Warning: No tasks found in LLM response")
            return []

        print(f"Successfully parsed {len(tasks)} tasks from LLM")
        return tasks

    except json.JSONDecodeError as e:
        response_text = response.text if 'response' in locals() and hasattr(response, 'text') else "No response"
        print(f"Error parsing JSON from Gemini response: {e}")
        print(f"Response was: {response_text}")
        raise
    except ValueError as e:
        print(f"Configuration error: {e}")
        raise
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        import traceback
        traceback.print_exc()
        raise


def _get_mock_tasks() -> List[Dict[str, Any]]:
    """
    Return mock tasks for testing without API calls.

    Returns:
        List of sample task dictionaries
    """
    return [
        {
            'title': 'Team standup meeting',
            'priority': 'high',
            'category': 'work',
            'start_time': '2025-11-10T09:00:00',
            'duration_minutes': 30,
            'description': 'Daily team sync'
        },
        {
            'title': 'Finish project proposal',
            'priority': 'high',
            'category': 'work',
            'start_time': '2025-11-10T14:00:00',
            'duration_minutes': 120,
            'description': 'Complete and submit Q1 proposal'
        },
        {
            'title': 'Gym workout',
            'priority': 'medium',
            'category': 'health',
            'start_time': '2025-11-11T18:00:00',
            'duration_minutes': 60,
            'description': 'Leg day'
        },
        {
            'title': 'Grocery shopping',
            'priority': 'medium',
            'category': 'personal',
            'start_time': '2025-11-12T10:00:00',
            'duration_minutes': 45,
            'description': 'Weekly groceries'
        },
        {
            'title': 'Code review session',
            'priority': 'high',
            'category': 'work',
            'start_time': '2025-11-13T11:00:00',
            'duration_minutes': 90,
            'description': 'Review PRs from the team'
        },
    ]


def export_to_google_calendar(tasks: List[Dict[str, Any]], use_mock: bool = False, calendar_id: str = 'primary') -> bool:
    """
    Export tasks to Google Calendar.

    Args:
        tasks: List of structured task dictionaries
        use_mock: If True, only print tasks without calling API
        calendar_id: Google Calendar ID to export to (default: 'primary')

    Returns:
        True if export successful, False otherwise
    """
    if use_mock:
        print("\n" + "="*70)
        print("[MOCK] Exporting to Google Calendar...")
        print("="*70)

        for i, task in enumerate(tasks, 1):
            print(f"\nEvent #{i}:")
            print(f"  Title:       {task['title']}")
            print(f"  Category:    {task['category']}")
            print(f"  Priority:    {task['priority']}")
            print(f"  Start Time:  {task['start_time']}")
            print(f"  Duration:    {task['duration_minutes']} minutes")
            print(f"  Description: {task.get('description', 'N/A')}")

        print("\n" + "="*70)
        print(f"[MOCK] Successfully exported {len(tasks)} events to Google Calendar")
        print("="*70 + "\n")
        return True
    else:
        # Use real Google Calendar API
        return export_tasks_to_calendar(tasks, calendar_id)


# ============================================================================
# Persistence Functions (JSON Storage)
# ============================================================================

def save_tasks(tasks: List[Dict[str, Any]]) -> None:
    """
    Save tasks to JSON file for persistence.

    Args:
        tasks: List of task dictionaries to save
    """
    try:
        with open(TASKS_FILE, 'w', encoding='utf-8') as f:
            json.dump({
                'last_updated': datetime.now().isoformat(),
                'tasks': tasks
            }, f, indent=2, ensure_ascii=False)
        print(f"Tasks saved to {TASKS_FILE}")
    except Exception as e:
        print(f"Error saving tasks: {e}")


def load_tasks() -> List[Dict[str, Any]]:
    """
    Load tasks from JSON file.

    Returns:
        List of task dictionaries, or empty list if file doesn't exist
    """
    if not TASKS_FILE.exists():
        print(f"No existing tasks file found at {TASKS_FILE}")
        return []

    try:
        with open(TASKS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            tasks = data.get('tasks', [])
            last_updated = data.get('last_updated', 'Unknown')
            print(f"Loaded {len(tasks)} tasks from {TASKS_FILE}")
            print(f"Last updated: {last_updated}")
            return tasks
    except Exception as e:
        print(f"Error loading tasks: {e}")
        return []


# ============================================================================
# Main Flow
# ============================================================================

def main():
    """
    Main entry point for the Autonomous Personal Organizer.
    Demonstrates the complete workflow.
    """
    print("\n" + "="*70)
    print("AUTONOMOUS PERSONAL ORGANIZER")
    print("="*70 + "\n")

    # Validate configuration
    if not config.validate():
        print("\nConfiguration validation failed!")
        print("Please set up your .env file with required API keys.")
        return

    # Sample input: Natural language task list
    sample_input = """
    This week I need to:
    - Attend daily standup Monday at 9am
    - Finish the project proposal by Monday 2pm (high priority)
    - Hit the gym Tuesday evening
    - Do grocery shopping Wednesday morning
    - Code review session Thursday at 11am
    """

    print("Input Tasks:")
    print("-" * 70)
    print(sample_input)
    print("-" * 70 + "\n")

    # Configuration: Set to True to test without making API calls
    USE_MOCK_GEMINI = False      # Set to True to use mock Gemini data
    USE_MOCK_CALENDAR = False    # Set to True to use mock Calendar export

    try:
        # Step 1: Process the text input and get structured tasks
        tasks = process_text_input(sample_input, use_mock=USE_MOCK_GEMINI)

        # Step 2: Export to Google Calendar
        success = export_to_google_calendar(tasks, use_mock=USE_MOCK_CALENDAR)

        if not success:
            print("Warning: Calendar export encountered some errors")

        # Step 3: Demonstrate loading tasks from storage
        print("\nDemonstrating task persistence...")
        print("-" * 70)
        loaded_tasks = load_tasks()
        print(f"Successfully loaded {len(loaded_tasks)} tasks from storage\n")

        print("="*70)
        print("WORKFLOW COMPLETE")
        print("="*70 + "\n")

    except Exception as e:
        print(f"\nError during execution: {e}")
        print("Please check your configuration and try again.")


if __name__ == "__main__":
    main()
