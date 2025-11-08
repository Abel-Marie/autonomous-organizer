"""
Example usage of Autonomous Personal Organizer
Demonstrates advanced features like recurring events and conflict detection.
"""

from datetime import datetime, timedelta
from organizer import process_text_input, export_to_google_calendar, save_tasks
from google_calendar import GoogleCalendarClient


def example_1_recurring_events():
    """Example: Creating recurring events"""
    print("\n" + "="*70)
    print("EXAMPLE 1: RECURRING EVENTS")
    print("="*70 + "\n")

    # Create recurring tasks manually
    tasks = [
        {
            'title': 'Weekly Team Standup',
            'priority': 'high',
            'category': 'work',
            'start_time': '2025-11-11T10:00:00',
            'duration_minutes': 30,
            'description': 'Weekly team sync meeting',
            'recurrence': {
                'frequency': 'weekly',
                'days': ['MO', 'WE', 'FR'],
                'count': 12  # 12 occurrences (4 weeks)
            }
        },
        {
            'title': 'Daily Morning Exercise',
            'priority': 'medium',
            'category': 'health',
            'start_time': '2025-11-11T07:00:00',
            'duration_minutes': 45,
            'description': 'Morning workout routine',
            'recurrence': {
                'frequency': 'daily',
                'until': '2025-12-31'  # Until end of year
            }
        },
        {
            'title': 'Monthly Budget Review',
            'priority': 'high',
            'category': 'personal',
            'start_time': '2025-11-15T19:00:00',
            'duration_minutes': 60,
            'description': 'Review monthly expenses and budget',
            'recurrence': {
                'frequency': 'monthly',
                'count': 6  # Next 6 months
            }
        }
    ]

    # Save tasks
    save_tasks(tasks)
    print(f"Created {len(tasks)} recurring tasks:")
    for task in tasks:
        rec = task['recurrence']
        print(f"\n• {task['title']}")
        print(f"  Frequency: {rec['frequency']}")
        if 'days' in rec:
            print(f"  Days: {', '.join(rec['days'])}")
        if 'count' in rec:
            print(f"  Occurrences: {rec['count']}")
        if 'until' in rec:
            print(f"  Until: {rec['until']}")

    # Export to calendar (mock mode)
    print("\n" + "-"*70)
    print("Exporting to Google Calendar (mock mode)...")
    export_to_google_calendar(tasks, use_mock=True)


def example_2_conflict_detection():
    """Example: Detecting scheduling conflicts"""
    print("\n" + "="*70)
    print("EXAMPLE 2: CONFLICT DETECTION")
    print("="*70 + "\n")

    # Create tasks that might conflict
    tomorrow = datetime.now() + timedelta(days=1)
    base_time = tomorrow.replace(hour=14, minute=0, second=0, microsecond=0)

    tasks = [
        {
            'title': 'Client Meeting',
            'priority': 'high',
            'category': 'work',
            'start_time': base_time.isoformat(),
            'duration_minutes': 90,
            'description': 'Important client presentation'
        },
        {
            'title': 'Team Lunch',
            'priority': 'medium',
            'category': 'work',
            'start_time': (base_time + timedelta(minutes=60)).isoformat(),
            'duration_minutes': 60,
            'description': 'Team building lunch'
        }
    ]

    print("Created 2 tasks:")
    for task in tasks:
        print(f"\n• {task['title']}")
        print(f"  Time: {task['start_time']}")
        print(f"  Duration: {task['duration_minutes']} minutes")

    # Check for conflicts
    print("\n" + "-"*70)
    print("Checking for conflicts...")

    # Note: This requires authentication with Google Calendar
    print("\n⚠ Note: Conflict detection requires Google Calendar authentication")
    print("Run this with: python examples.py")
    print("\nTo check conflicts in real mode, uncomment the code below:")

    # Uncomment to actually check conflicts:
    # client = GoogleCalendarClient()
    # if client.authenticate():
    #     for task in tasks:
    #         conflicts = client.check_conflicts(task)
    #         if conflicts:
    #             print(f"\n⚠ '{task['title']}' conflicts with:")
    #             for conflict in conflicts:
    #                 print(f"  - {conflict['title']}")

    print("\nThese tasks overlap by 30 minutes (2:00-3:30 and 3:00-4:00)")


def example_3_natural_language_parsing():
    """Example: Using natural language to create tasks"""
    print("\n" + "="*70)
    print("EXAMPLE 3: NATURAL LANGUAGE PARSING")
    print("="*70 + "\n")

    # Example input in natural language
    task_input = """
    This week's schedule:

    Monday:
    - Morning standup at 9:30am (high priority, work)
    - Lunch with Sarah at 12:30pm
    - Dentist appointment at 3pm (important!)

    Tuesday:
    - Gym session from 6pm to 7pm
    - Code review session at 11am

    Wednesday:
    - All-hands meeting 10am to 11:30am (high priority)
    - Project deadline 5pm (urgent!)

    Recurring:
    - Team sync every Monday and Friday at 2pm
    - Weekly report every Friday at 4pm
    """

    print("Input text:")
    print("-" * 70)
    print(task_input)
    print("-" * 70)

    print("\n⚠ Note: This example uses OpenAI API")
    print("To run with real API, set USE_MOCK=False")
    print("To run in mock mode, set USE_MOCK=True")

    # Process with OpenAI (using mock mode for this example)
    USE_MOCK = True  # Change to False to use real API

    if USE_MOCK:
        print("\n[MOCK MODE] Simulating OpenAI parsing...")
        print("In real mode, this would parse the text and create structured tasks")
    else:
        tasks = process_text_input(task_input, use_mock=False)
        print(f"\n✓ Parsed {len(tasks)} tasks from natural language!")
        for i, task in enumerate(tasks, 1):
            print(f"\n{i}. {task['title']}")
            print(f"   Priority: {task['priority']} | Category: {task['category']}")
            print(f"   Time: {task['start_time']}")


def example_4_priority_and_colors():
    """Example: Tasks with different priorities (shown as colors in calendar)"""
    print("\n" + "="*70)
    print("EXAMPLE 4: PRIORITY-BASED COLOR CODING")
    print("="*70 + "\n")

    tasks = [
        {
            'title': 'URGENT: System Outage Response',
            'priority': 'high',
            'category': 'work',
            'start_time': datetime.now().replace(hour=9, minute=0).isoformat(),
            'duration_minutes': 120,
            'description': 'Critical production issue'
        },
        {
            'title': 'Review Pull Requests',
            'priority': 'medium',
            'category': 'work',
            'start_time': datetime.now().replace(hour=14, minute=0).isoformat(),
            'duration_minutes': 60,
            'description': 'Code review session'
        },
        {
            'title': 'Read Industry News',
            'priority': 'low',
            'category': 'learning',
            'start_time': datetime.now().replace(hour=16, minute=0).isoformat(),
            'duration_minutes': 30,
            'description': 'Stay updated with tech trends'
        }
    ]

    print("Tasks with different priorities:")
    print("\nIn Google Calendar, these will appear as:")
    for task in tasks:
        color = {
            'high': '🔴 RED',
            'medium': '🟡 YELLOW',
            'low': '🟢 GREEN'
        }.get(task['priority'], '🔵 BLUE')

        print(f"\n• {task['title']}")
        print(f"  Priority: {task['priority']} → {color}")

    print("\n" + "-"*70)
    print("Export these to see the colors in your calendar!")


def example_5_categories():
    """Example: Different task categories"""
    print("\n" + "="*70)
    print("EXAMPLE 5: TASK CATEGORIES")
    print("="*70 + "\n")

    tasks = [
        {
            'title': 'Sprint Planning',
            'priority': 'high',
            'category': 'work',
            'start_time': '2025-11-11T10:00:00',
            'duration_minutes': 90,
            'description': 'Plan next 2-week sprint'
        },
        {
            'title': 'Guitar Practice',
            'priority': 'medium',
            'category': 'personal',
            'start_time': '2025-11-11T19:00:00',
            'duration_minutes': 45,
            'description': 'Practice new song'
        },
        {
            'title': 'Cardio Workout',
            'priority': 'medium',
            'category': 'health',
            'start_time': '2025-11-11T07:00:00',
            'duration_minutes': 60,
            'description': 'Morning run'
        },
        {
            'title': 'Coffee with Alex',
            'priority': 'medium',
            'category': 'social',
            'start_time': '2025-11-12T15:00:00',
            'duration_minutes': 60,
            'description': 'Catch up with friend'
        },
        {
            'title': 'Python Course - Chapter 5',
            'priority': 'medium',
            'category': 'learning',
            'start_time': '2025-11-12T20:00:00',
            'duration_minutes': 90,
            'description': 'Advanced decorators'
        }
    ]

    print("Available categories:")
    categories = {}
    for task in tasks:
        cat = task['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(task['title'])

    for category, task_titles in categories.items():
        print(f"\n📁 {category.upper()}:")
        for title in task_titles:
            print(f"  • {title}")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("  AUTONOMOUS PERSONAL ORGANIZER - EXAMPLES")
    print("="*70)

    examples = [
        ("Recurring Events", example_1_recurring_events),
        ("Conflict Detection", example_2_conflict_detection),
        ("Natural Language Parsing", example_3_natural_language_parsing),
        ("Priority & Colors", example_4_priority_and_colors),
        ("Task Categories", example_5_categories),
    ]

    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    print(f"  {len(examples)+1}. Run all examples")

    choice = input(f"\nEnter your choice (1-{len(examples)+1}): ").strip()

    try:
        choice_num = int(choice)
        if 1 <= choice_num <= len(examples):
            examples[choice_num - 1][1]()
        elif choice_num == len(examples) + 1:
            for name, func in examples:
                func()
                input("\nPress Enter to continue to next example...")
        else:
            print("Invalid choice!")
    except ValueError:
        print("Invalid input!")


if __name__ == "__main__":
    main()
