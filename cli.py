"""
Command-line interface for Autonomous Personal Organizer
Provides an interactive way to input and manage tasks.
"""

import sys
from datetime import datetime
from typing import List, Dict, Any, Optional

from organizer import process_text_input, export_to_google_calendar, load_tasks, save_tasks
from google_calendar import GoogleCalendarClient
from config import config


def print_banner():
    """Print application banner"""
    print("\n" + "="*70)
    print("  AUTONOMOUS PERSONAL ORGANIZER - Interactive CLI")
    print("="*70 + "\n")


def print_menu():
    """Print main menu"""
    print("\nWhat would you like to do?")
    print("-" * 70)
    print("  1. Add tasks from natural language")
    print("  2. View saved tasks")
    print("  3. Export tasks to Google Calendar")
    print("  4. Check for scheduling conflicts")
    print("  5. Add a single task manually")
    print("  6. Clear all saved tasks")
    print("  7. View upcoming calendar events")
    print("  8. Help")
    print("  9. Exit")
    print("-" * 70)


def get_user_input(prompt: str, default: Optional[str] = None) -> str:
    """Get input from user with optional default"""
    if default:
        user_input = input(f"{prompt} [{default}]: ").strip()
        return user_input if user_input else default
    return input(f"{prompt}: ").strip()


def add_tasks_from_text():
    """Interactive task addition from natural language"""
    print("\n" + "="*70)
    print("ADD TASKS FROM NATURAL LANGUAGE")
    print("="*70)
    print("\nEnter your tasks in natural language.")
    print("You can describe multiple tasks, with times, priorities, etc.")
    print("Type 'END' on a new line when finished.\n")
    print("Example:")
    print("  Team meeting Monday 10am (high priority)")
    print("  Gym session every Tuesday and Thursday at 6pm")
    print("  Doctor appointment next Friday 2pm")
    print("  END")
    print()

    lines = []
    while True:
        line = input("> ")
        if line.strip().upper() == 'END':
            break
        lines.append(line)

    if not lines:
        print("No tasks entered.")
        return

    text = '\n'.join(lines)

    print(f"\nProcessing {len(lines)} lines of input...")

    try:
        # Ask about mock mode
        use_mock = get_user_input("Use Gemini API or mock data? (api/mock)", "api").lower() == "mock"

        tasks = process_text_input(text, use_mock=use_mock)

        print(f"\n✓ Successfully processed {len(tasks)} tasks!")
        print("\nTasks have been saved to tasks.json")

        # Ask if user wants to export to calendar
        export = get_user_input("\nExport to Google Calendar now? (y/n)", "n").lower()
        if export == 'y':
            export_to_calendar_menu()

    except Exception as e:
        print(f"\n✗ Error processing tasks: {e}")


def view_saved_tasks():
    """Display saved tasks"""
    print("\n" + "="*70)
    print("SAVED TASKS")
    print("="*70 + "\n")

    tasks = load_tasks()

    if not tasks:
        print("No saved tasks found.")
        return

    for i, task in enumerate(tasks, 1):
        print(f"\n{i}. {task['title']}")
        print(f"   Priority: {task.get('priority', 'N/A')} | Category: {task.get('category', 'N/A')}")
        print(f"   Time: {task.get('start_time', 'N/A')} ({task.get('duration_minutes', 'N/A')} min)")
        print(f"   Description: {task.get('description', 'N/A')}")
        if task.get('recurrence'):
            print(f"   Recurrence: {task['recurrence']}")

    print(f"\n{'='*70}")
    print(f"Total: {len(tasks)} task(s)")


def export_to_calendar_menu():
    """Export tasks to Google Calendar"""
    print("\n" + "="*70)
    print("EXPORT TO GOOGLE CALENDAR")
    print("="*70 + "\n")

    tasks = load_tasks()

    if not tasks:
        print("No tasks to export. Add some tasks first.")
        return

    print(f"Found {len(tasks)} task(s) to export.\n")

    # Ask about conflict checking
    check_conflicts = get_user_input("Check for scheduling conflicts? (y/n)", "y").lower() == 'y'

    if check_conflicts:
        print("\nChecking for conflicts...")
        client = GoogleCalendarClient()
        if client.authenticate():
            for task in tasks:
                conflicts = client.check_conflicts(task)
                if conflicts:
                    print(f"\n⚠ Warning: '{task['title']}' conflicts with:")
                    for conflict in conflicts:
                        print(f"  - {conflict['title']} ({conflict['start']} to {conflict['end']})")

            proceed = get_user_input("\nProceed with export? (y/n)", "y").lower()
            if proceed != 'y':
                print("Export cancelled.")
                return

    # Export
    try:
        use_mock = get_user_input("\nUse real Calendar API or mock? (real/mock)", "real").lower() == "mock"
        success = export_to_google_calendar(tasks, use_mock=use_mock)

        if success:
            print("\n✓ Successfully exported all tasks to Google Calendar!")
        else:
            print("\n⚠ Some tasks failed to export. Check the output above.")

    except Exception as e:
        print(f"\n✗ Error exporting to calendar: {e}")


def check_conflicts_menu():
    """Check for scheduling conflicts"""
    print("\n" + "="*70)
    print("CHECK SCHEDULING CONFLICTS")
    print("="*70 + "\n")

    tasks = load_tasks()

    if not tasks:
        print("No tasks to check. Add some tasks first.")
        return

    print("Authenticating with Google Calendar...")
    client = GoogleCalendarClient()

    if not client.authenticate():
        print("Failed to authenticate. Please check your credentials.")
        return

    print(f"\nChecking {len(tasks)} task(s) for conflicts...\n")

    total_conflicts = 0
    for i, task in enumerate(tasks, 1):
        conflicts = client.check_conflicts(task)
        if conflicts:
            total_conflicts += len(conflicts)
            print(f"\n{i}. '{task['title']}' ({task['start_time']}) has {len(conflicts)} conflict(s):")
            for conflict in conflicts:
                print(f"   ⚠ {conflict['title']}")
                print(f"      {conflict['start']} to {conflict['end']}")

    if total_conflicts == 0:
        print("✓ No conflicts found! All tasks can be scheduled.")
    else:
        print(f"\n{'='*70}")
        print(f"Total conflicts: {total_conflicts}")


def add_single_task():
    """Manually add a single task"""
    print("\n" + "="*70)
    print("ADD SINGLE TASK")
    print("="*70 + "\n")

    title = get_user_input("Task title")
    if not title:
        print("Title is required.")
        return

    # Get priority
    print("\nPriority: high, medium, or low")
    priority = get_user_input("Priority", "medium")

    # Get category
    print("\nCategory: work, personal, health, social, learning, other")
    category = get_user_input("Category", "personal")

    # Get start time
    print("\nStart time (ISO format: YYYY-MM-DDTHH:MM:SS)")
    print(f"Example: {datetime.now().isoformat()[:19]}")
    start_time = get_user_input("Start time")

    if not start_time:
        print("Start time is required.")
        return

    # Get duration
    duration = get_user_input("Duration in minutes", "60")
    try:
        duration = int(duration)
    except ValueError:
        print("Invalid duration. Using 60 minutes.")
        duration = 60

    # Get description
    description = get_user_input("Description (optional)", "")

    # Ask about recurrence
    recurring = get_user_input("Is this a recurring task? (y/n)", "n").lower() == 'y'
    recurrence = None

    if recurring:
        print("\nRecurrence frequency: daily, weekly, monthly, yearly")
        freq = get_user_input("Frequency", "weekly")

        count_or_until = get_user_input("Number of occurrences or end date? (count/until)", "count")

        if count_or_until == "count":
            count = int(get_user_input("Number of occurrences", "10"))
            recurrence = {'frequency': freq, 'count': count}
        else:
            until = get_user_input("End date (YYYY-MM-DD)", "")
            recurrence = {'frequency': freq, 'until': until}

        if freq.lower() == 'weekly':
            print("\nDays of week: MO, TU, WE, TH, FR, SA, SU (comma-separated)")
            days = get_user_input("Days", "MO,WE,FR")
            recurrence['days'] = [d.strip().upper() for d in days.split(',')]

    # Create task
    task = {
        'title': title,
        'priority': priority,
        'category': category,
        'start_time': start_time,
        'duration_minutes': duration,
        'description': description
    }

    if recurrence:
        task['recurrence'] = recurrence

    # Save task
    tasks = load_tasks()
    tasks.append(task)
    save_tasks(tasks)

    print(f"\n✓ Task '{title}' added successfully!")

    # Ask if user wants to export
    export = get_user_input("\nExport to Google Calendar now? (y/n)", "n").lower()
    if export == 'y':
        try:
            use_mock = get_user_input("Use real Calendar API or mock? (real/mock)", "real").lower() == "mock"
            success = export_to_google_calendar([task], use_mock=use_mock)
            if success:
                print("✓ Task exported to calendar!")
        except Exception as e:
            print(f"✗ Error exporting: {e}")


def clear_tasks():
    """Clear all saved tasks"""
    print("\n" + "="*70)
    print("CLEAR ALL TASKS")
    print("="*70 + "\n")

    tasks = load_tasks()
    if not tasks:
        print("No tasks to clear.")
        return

    confirm = get_user_input(f"Are you sure you want to delete {len(tasks)} task(s)? (yes/no)", "no")

    if confirm.lower() == 'yes':
        save_tasks([])
        print("✓ All tasks cleared!")
    else:
        print("Cancelled.")


def view_upcoming_events():
    """View upcoming calendar events"""
    print("\n" + "="*70)
    print("UPCOMING CALENDAR EVENTS")
    print("="*70 + "\n")

    client = GoogleCalendarClient()

    if not client.authenticate():
        print("Failed to authenticate. Please check your credentials.")
        return

    max_results = int(get_user_input("Number of events to show", "10"))

    events = client.get_upcoming_events(max_results=max_results)

    if not events:
        print("No upcoming events found.")
        return

    for i, event in enumerate(events, 1):
        start = event['start'].get('dateTime', event['start'].get('date'))
        print(f"\n{i}. {event['summary']}")
        print(f"   Start: {start}")
        if 'description' in event:
            print(f"   Description: {event['description'][:100]}...")

    print(f"\n{'='*70}")
    print(f"Total: {len(events)} event(s)")


def show_help():
    """Show help information"""
    print("\n" + "="*70)
    print("HELP")
    print("="*70 + "\n")

    print("This tool helps you organize your tasks using natural language.")
    print("\nFeatures:")
    print("  • Natural language task parsing with AI")
    print("  • Automatic priority and category assignment")
    print("  • Google Calendar integration")
    print("  • Recurring events support")
    print("  • Conflict detection")
    print("\nWorkflow:")
    print("  1. Add tasks using natural language (option 1)")
    print("  2. Review saved tasks (option 2)")
    print("  3. Check for conflicts (option 4)")
    print("  4. Export to Google Calendar (option 3)")
    print("\nRecurring Events:")
    print("  You can specify recurring tasks like:")
    print("  • 'Team meeting every Monday at 10am'")
    print("  • 'Gym session Mon/Wed/Fri at 6pm'")
    print("\nFor more information, see README.md")


def main():
    """Main CLI loop"""
    print_banner()

    # Validate configuration
    if not config.validate():
        print("\n⚠ Configuration issue detected.")
        print("Make sure you have set up your .env file with GEMINI_API_KEY")
        print("See README.md for setup instructions.\n")
        print("You can still use mock mode to test the system.")

    while True:
        print_menu()

        choice = input("\nEnter your choice (1-9): ").strip()

        if choice == '1':
            add_tasks_from_text()
        elif choice == '2':
            view_saved_tasks()
        elif choice == '3':
            export_to_calendar_menu()
        elif choice == '4':
            check_conflicts_menu()
        elif choice == '5':
            add_single_task()
        elif choice == '6':
            clear_tasks()
        elif choice == '7':
            view_upcoming_events()
        elif choice == '8':
            show_help()
        elif choice == '9':
            print("\nGoodbye! 👋\n")
            sys.exit(0)
        else:
            print("\n⚠ Invalid choice. Please enter a number between 1 and 9.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye! 👋\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n✗ Unexpected error: {e}")
        print("Please report this issue.\n")
        sys.exit(1)
