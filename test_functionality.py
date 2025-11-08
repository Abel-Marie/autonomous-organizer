"""
Comprehensive Functionality Test Suite
Tests all features of the Autonomous Personal Organizer
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name, status, message=""):
    symbol = f"{Colors.GREEN}[PASS]{Colors.END}" if status else f"{Colors.RED}[FAIL]{Colors.END}"
    print(f"{symbol} {name}")
    if message:
        print(f"      {message}")

def test_homepage():
    """Test 1: Homepage loads"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print_test("Homepage loads", response.status_code == 200, f"Status: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print_test("Homepage loads", False, str(e))
        return False

def test_dashboard():
    """Test 2: Dashboard loads"""
    try:
        response = requests.get(f"{BASE_URL}/dashboard")
        print_test("Dashboard loads", response.status_code == 200, f"Status: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print_test("Dashboard loads", False, str(e))
        return False

def test_get_tasks():
    """Test 3: Get all tasks"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks")
        data = response.json()
        success = data.get('success', False)
        print_test("GET /api/tasks", success, f"Tasks: {len(data.get('data', {}).get('tasks', []))}")
        return success, data
    except Exception as e:
        print_test("GET /api/tasks", False, str(e))
        return False, None

def test_get_tasks_with_pagination():
    """Test 4: Pagination"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks?page=1&per_page=2")
        data = response.json()
        success = data.get('success', False)
        task_data = data.get('data', {})
        print_test("Pagination (page 1, 2 per page)", success,
                   f"Page: {task_data.get('current_page')}, Total: {task_data.get('total')}")
        return success
    except Exception as e:
        print_test("Pagination", False, str(e))
        return False

def test_search_tasks():
    """Test 5: Search functionality"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks?search=task")
        data = response.json()
        success = data.get('success', False)
        print_test("Search functionality", success,
                   f"Found: {len(data.get('data', {}).get('tasks', []))} tasks")
        return success
    except Exception as e:
        print_test("Search functionality", False, str(e))
        return False

def test_filter_by_priority():
    """Test 6: Filter by priority"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks?filter_priority=high")
        data = response.json()
        success = data.get('success', False)
        tasks = data.get('data', {}).get('tasks', [])
        print_test("Filter by priority (high)", success,
                   f"High priority tasks: {len(tasks)}")
        return success
    except Exception as e:
        print_test("Filter by priority", False, str(e))
        return False

def test_filter_by_category():
    """Test 7: Filter by category"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks?filter_category=work")
        data = response.json()
        success = data.get('success', False)
        tasks = data.get('data', {}).get('tasks', [])
        print_test("Filter by category (work)", success,
                   f"Work tasks: {len(tasks)}")
        return success
    except Exception as e:
        print_test("Filter by category", False, str(e))
        return False

def test_sort_tasks():
    """Test 8: Sort functionality"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks?sort_by=priority&order=desc")
        data = response.json()
        success = data.get('success', False)
        print_test("Sort by priority (desc)", success)
        return success
    except Exception as e:
        print_test("Sort functionality", False, str(e))
        return False

def test_get_stats():
    """Test 9: Statistics API"""
    try:
        response = requests.get(f"{BASE_URL}/api/stats")
        data = response.json()
        success = data.get('success', False)
        stats = data.get('data', {})
        print_test("Statistics API", success,
                   f"Total: {stats.get('total_tasks')}, High priority: {stats.get('high_priority')}")
        return success
    except Exception as e:
        print_test("Statistics API", False, str(e))
        return False

def test_create_task():
    """Test 10: Create a new task"""
    try:
        task_data = {
            "title": "Test Task - Automated",
            "description": "This is a test task created by automated testing",
            "priority": "high",
            "category": "work",
            "start_time": (datetime.now() + timedelta(hours=2)).isoformat(),
            "duration_minutes": 30
        }
        response = requests.post(f"{BASE_URL}/api/tasks",
                                json=task_data,
                                headers={'Content-Type': 'application/json'})
        data = response.json()
        success = data.get('success', False)
        task_id = data.get('data', {}).get('id') if success else None
        print_test("Create task (POST)", success, f"Task ID: {task_id}")
        return success, task_id
    except Exception as e:
        print_test("Create task", False, str(e))
        return False, None

def test_get_single_task(task_id):
    """Test 11: Get single task by ID"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks/{task_id}")
        data = response.json()
        success = data.get('success', False)
        task = data.get('data', {})
        print_test("Get single task", success, f"Title: {task.get('title')}")
        return success
    except Exception as e:
        print_test("Get single task", False, str(e))
        return False

def test_update_task(task_id):
    """Test 12: Update task"""
    try:
        update_data = {
            "title": "Test Task - Updated",
            "priority": "medium"
        }
        response = requests.put(f"{BASE_URL}/api/tasks/{task_id}",
                               json=update_data,
                               headers={'Content-Type': 'application/json'})
        data = response.json()
        success = data.get('success', False)
        print_test("Update task (PUT)", success, "Title and priority updated")
        return success
    except Exception as e:
        print_test("Update task", False, str(e))
        return False

def test_toggle_complete(task_id):
    """Test 13: Toggle task completion"""
    try:
        response = requests.put(f"{BASE_URL}/api/tasks/{task_id}",
                               json={"completed": True},
                               headers={'Content-Type': 'application/json'})
        data = response.json()
        success = data.get('success', False)
        print_test("Toggle task completion", success)
        return success
    except Exception as e:
        print_test("Toggle completion", False, str(e))
        return False

def test_delete_task(task_id):
    """Test 14: Delete task (soft delete)"""
    try:
        response = requests.delete(f"{BASE_URL}/api/tasks/{task_id}")
        data = response.json()
        success = data.get('success', False)
        undo_id = data.get('data', {}).get('undo_id')
        print_test("Delete task (soft delete)", success, f"Undo ID: {undo_id}")
        return success, undo_id
    except Exception as e:
        print_test("Delete task", False, str(e))
        return False, None

def test_undo_delete(undo_id):
    """Test 15: Undo delete"""
    try:
        response = requests.post(f"{BASE_URL}/api/tasks/{undo_id}/undo")
        data = response.json()
        success = data.get('success', False)
        print_test("Undo delete", success, "Task restored")
        return success
    except Exception as e:
        print_test("Undo delete", False, str(e))
        return False

def test_permanent_delete(task_id):
    """Test 16: Permanent delete (cleanup)"""
    try:
        response = requests.delete(f"{BASE_URL}/api/tasks/{task_id}")
        success = response.status_code == 200
        print_test("Permanent delete (cleanup)", success)
        return success
    except Exception as e:
        print_test("Permanent delete", False, str(e))
        return False

def test_config_endpoint():
    """Test 17: Configuration endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/config")
        data = response.json()
        success = data.get('success', False)
        config = data.get('data', {})
        print_test("Configuration API", success,
                   f"Gemini: {config.get('gemini_configured')}")
        return success
    except Exception as e:
        print_test("Configuration API", False, str(e))
        return False

def test_input_validation():
    """Test 18: Input validation (should fail)"""
    try:
        # Invalid task - missing required fields
        response = requests.post(f"{BASE_URL}/api/tasks",
                                json={"title": ""},
                                headers={'Content-Type': 'application/json'})
        data = response.json()
        # Should fail validation
        failed_correctly = not data.get('success', True)
        print_test("Input validation (empty title)", failed_correctly,
                   "Correctly rejected invalid input")
        return failed_correctly
    except Exception as e:
        print_test("Input validation", False, str(e))
        return False

def test_rate_limiting_check():
    """Test 19: Rate limiting headers present"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks")
        has_rate_limit = 'X-RateLimit-Limit' in response.headers or 'RateLimit-Limit' in response.headers
        print_test("Rate limiting headers", has_rate_limit,
                   f"Headers: {list(response.headers.keys())[:3]}...")
        return has_rate_limit
    except Exception as e:
        print_test("Rate limiting", False, str(e))
        return False

def test_error_handling():
    """Test 20: Error handling (invalid endpoint)"""
    try:
        response = requests.get(f"{BASE_URL}/api/tasks/99999")
        data = response.json()
        # Should return error
        has_error = 'error' in data or response.status_code == 404
        print_test("Error handling (invalid ID)", has_error,
                   f"Status: {response.status_code}")
        return has_error
    except Exception as e:
        print_test("Error handling", False, str(e))
        return False

def main():
    print("\n" + "="*70)
    print(f"{Colors.BLUE}COMPREHENSIVE FUNCTIONALITY TEST SUITE{Colors.END}")
    print("="*70 + "\n")

    results = []

    # Basic page tests
    print(f"\n{Colors.YELLOW}[1] BASIC PAGE TESTS{Colors.END}")
    results.append(test_homepage())
    results.append(test_dashboard())

    # API Read tests
    print(f"\n{Colors.YELLOW}[2] API READ OPERATIONS{Colors.END}")
    success, task_data = test_get_tasks()
    results.append(success)
    results.append(test_get_tasks_with_pagination())
    results.append(test_search_tasks())
    results.append(test_filter_by_priority())
    results.append(test_filter_by_category())
    results.append(test_sort_tasks())
    results.append(test_get_stats())

    # CRUD operations
    print(f"\n{Colors.YELLOW}[3] CRUD OPERATIONS{Colors.END}")
    create_success, task_id = test_create_task()
    results.append(create_success)

    if task_id:
        results.append(test_get_single_task(task_id))
        results.append(test_update_task(task_id))
        results.append(test_toggle_complete(task_id))

        # Delete and undo
        delete_success, undo_id = test_delete_task(task_id)
        results.append(delete_success)

        if undo_id:
            results.append(test_undo_delete(undo_id))
            # Cleanup - delete again permanently
            test_permanent_delete(task_id)

    # Additional tests
    print(f"\n{Colors.YELLOW}[4] ADDITIONAL FEATURES{Colors.END}")
    results.append(test_config_endpoint())
    results.append(test_input_validation())
    results.append(test_rate_limiting_check())
    results.append(test_error_handling())

    # Summary
    print("\n" + "="*70)
    passed = sum(1 for r in results if r)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0

    print(f"{Colors.BLUE}TEST SUMMARY{Colors.END}")
    print("="*70)
    print(f"Total Tests: {total}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
    print(f"{Colors.RED}Failed: {total - passed}{Colors.END}")
    print(f"Success Rate: {percentage:.1f}%")
    print("="*70 + "\n")

    if percentage == 100:
        print(f"{Colors.GREEN}[SUCCESS] All tests passed! Application is fully functional.{Colors.END}\n")
    elif percentage >= 80:
        print(f"{Colors.YELLOW}[WARNING] Most tests passed, but some features need attention.{Colors.END}\n")
    else:
        print(f"{Colors.RED}[ERROR] Multiple failures detected. Application needs fixes.{Colors.END}\n")

if __name__ == "__main__":
    main()
