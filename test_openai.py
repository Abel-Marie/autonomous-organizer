"""
Test script to verify OpenAI integration is working correctly.
Run this to test your API key and configuration before using the full system.
"""

from config import config
from organizer import get_structured_tasks


def test_openai_connection():
    """Test basic OpenAI API connectivity"""
    print("="*70)
    print("TESTING OPENAI INTEGRATION")
    print("="*70 + "\n")

    # Check configuration
    print("1. Checking configuration...")
    if not config.validate():
        print("   FAILED: Configuration invalid")
        return False
    print(f"   OK: Using model {config.OPENAI_MODEL}")
    print(f"   OK: Temperature set to {config.OPENAI_TEMPERATURE}\n")

    # Test simple task parsing
    print("2. Testing task parsing with OpenAI API...")
    test_input = """
    Tomorrow:
    - Morning coffee with Sarah at 9am
    - Dentist appointment at 2pm (important!)
    - Evening jog
    """

    try:
        tasks = get_structured_tasks(test_input, use_mock=False)

        if not tasks:
            print("   FAILED: No tasks returned")
            return False

        print(f"   OK: Successfully parsed {len(tasks)} tasks\n")

        print("3. Structured output:")
        print("-" * 70)
        for i, task in enumerate(tasks, 1):
            print(f"\nTask {i}:")
            print(f"  Title:       {task.get('title', 'N/A')}")
            print(f"  Priority:    {task.get('priority', 'N/A')}")
            print(f"  Category:    {task.get('category', 'N/A')}")
            print(f"  Start Time:  {task.get('start_time', 'N/A')}")
            print(f"  Duration:    {task.get('duration_minutes', 'N/A')} minutes")
            print(f"  Description: {task.get('description', 'N/A')}")

        print("\n" + "="*70)
        print("ALL TESTS PASSED!")
        print("="*70)
        return True

    except Exception as e:
        print(f"   FAILED: {e}")
        return False


def test_mock_mode():
    """Test mock mode without API calls"""
    print("\n" + "="*70)
    print("TESTING MOCK MODE (NO API CALLS)")
    print("="*70 + "\n")

    try:
        tasks = get_structured_tasks("Test input", use_mock=True)
        print(f"OK: Mock mode returned {len(tasks)} sample tasks")
        return True
    except Exception as e:
        print(f"FAILED: {e}")
        return False


if __name__ == "__main__":
    import sys

    # Test mock mode first (no API required)
    if not test_mock_mode():
        print("\nMock mode test failed!")
        sys.exit(1)

    # Then test real API connection
    if not test_openai_connection():
        print("\nOpenAI integration test failed!")
        print("\nTroubleshooting:")
        print("1. Check that your .env file exists and has OPENAI_API_KEY set")
        print("2. Verify your API key is valid at https://platform.openai.com/api-keys")
        print("3. Ensure you have API credits available")
        print("4. Check your internet connection")
        sys.exit(1)

    print("\n" + "="*70)
    print("Your OpenAI integration is working correctly!")
    print("You can now run: python organizer.py")
    print("="*70)
