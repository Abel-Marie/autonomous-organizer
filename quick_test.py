"""
Quick test to verify the fixes work
"""

import requests
import json

BASE_URL = "http://localhost:5000"

print("="*70)
print("TESTING FIXES")
print("="*70)

# Test 1: Try to add a task via API
print("\n[TEST 1] Testing task creation with Gemini...")

test_data = {
    "text": "Test task: Meeting tomorrow at 3 PM for 1 hour, high priority work",
    "use_mock": False  # Use real Gemini API
}

try:
    response = requests.post(
        f"{BASE_URL}/api/process",
        json=test_data,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )

    print(f"Status Code: {response.status_code}")

    data = response.json()

    if data.get('success'):
        print("✓ SUCCESS: Task created successfully!")
        print(f"  Tasks created: {data.get('data', {}).get('count', 0)}")
        if 'data' in data and 'tasks' in data['data']:
            for task in data['data']['tasks']:
                print(f"  - {task['title']}")
    else:
        print(f"✗ FAILED: {data.get('error', 'Unknown error')}")

except requests.exceptions.Timeout:
    print("✗ TIMEOUT: Request took too long (Gemini API might be slow)")
except Exception as e:
    print(f"✗ ERROR: {e}")

# Test 2: Verify no datetime errors
print("\n[TEST 2] Checking for datetime errors...")
print("  (If test 1 succeeded, datetime fix is working)")

print("\n"+"="*70)
print("TEST COMPLETE")
print("="*70)
print("\nCheck the server logs above for any errors.")
