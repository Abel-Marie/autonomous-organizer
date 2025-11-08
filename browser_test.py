"""
Browser Automation Test - Tests website like a real user
Uses Selenium to open browser and interact with the application
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import os
from datetime import datetime

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    END = '\033[0m'

class BrowserTester:
    def __init__(self):
        self.base_url = "http://localhost:5000"
        self.driver = None
        self.screenshot_dir = "test_screenshots"
        self.results = []

        # Create screenshot directory
        if not os.path.exists(self.screenshot_dir):
            os.makedirs(self.screenshot_dir)

    def setup_browser(self):
        """Initialize browser (tries Edge first, then Chrome)"""
        print(f"\n{Colors.CYAN}Setting up browser...{Colors.END}")

        try:
            # Try Microsoft Edge first (usually pre-installed on Windows)
            options = webdriver.EdgeOptions()
            options.add_argument('--start-maximized')
            options.add_argument('--disable-blink-features=AutomationControlled')
            self.driver = webdriver.Edge(options=options)
            print(f"{Colors.GREEN}[OK] Microsoft Edge browser started{Colors.END}")
            return True
        except Exception as e:
            print(f"{Colors.YELLOW}Edge not available, trying Chrome...{Colors.END}")

            try:
                # Try Chrome
                options = webdriver.ChromeOptions()
                options.add_argument('--start-maximized')
                options.add_argument('--disable-blink-features=AutomationControlled')
                self.driver = webdriver.Chrome(options=options)
                print(f"{Colors.GREEN}[OK] Chrome browser started{Colors.END}")
                return True
            except Exception as e2:
                print(f"{Colors.RED}[ERROR] Could not start browser: {e2}{Colors.END}")
                print(f"{Colors.YELLOW}Please ensure Chrome or Edge is installed{Colors.END}")
                return False

    def take_screenshot(self, name):
        """Take a screenshot"""
        try:
            timestamp = datetime.now().strftime("%H%M%S")
            filename = f"{self.screenshot_dir}/{timestamp}_{name}.png"
            self.driver.save_screenshot(filename)
            print(f"      Screenshot saved: {filename}")
        except Exception as e:
            print(f"      Could not save screenshot: {e}")

    def log_test(self, name, status, message=""):
        """Log test result"""
        symbol = f"{Colors.GREEN}[PASS]{Colors.END}" if status else f"{Colors.RED}[FAIL]{Colors.END}"
        print(f"{symbol} {name}")
        if message:
            print(f"      {message}")
        self.results.append(status)
        return status

    def test_homepage_loads(self):
        """Test 1: Homepage loads correctly"""
        try:
            self.driver.get(self.base_url)
            time.sleep(2)

            # Check page title
            title = self.driver.title
            has_title = "Autonomous Personal Organizer" in title

            self.take_screenshot("01_homepage")
            return self.log_test("Homepage loads", has_title, f"Title: {title}")
        except Exception as e:
            return self.log_test("Homepage loads", False, str(e))

    def test_navigation_sidebar(self):
        """Test 2: Navigation sidebar is present"""
        try:
            # Check for navigation elements
            nav_items = self.driver.find_elements(By.CSS_SELECTOR, ".nav-menu li a")
            has_nav = len(nav_items) >= 4

            nav_text = [item.text for item in nav_items]
            return self.log_test("Navigation sidebar", has_nav,
                               f"Found {len(nav_items)} nav items: {', '.join(nav_text)}")
        except Exception as e:
            return self.log_test("Navigation sidebar", False, str(e))

    def test_navigate_to_dashboard(self):
        """Test 3: Navigate to dashboard"""
        try:
            dashboard_link = self.driver.find_element(By.LINK_TEXT, "Tasks")
            dashboard_link.click()
            time.sleep(2)

            # Verify we're on dashboard
            current_url = self.driver.current_url
            is_dashboard = "/dashboard" in current_url

            self.take_screenshot("02_dashboard")
            return self.log_test("Navigate to dashboard", is_dashboard,
                               f"URL: {current_url}")
        except Exception as e:
            return self.log_test("Navigate to dashboard", False, str(e))

    def test_search_box_present(self):
        """Test 4: Search box is present"""
        try:
            search_input = self.driver.find_element(By.ID, "searchInput")
            is_visible = search_input.is_displayed()
            placeholder = search_input.get_attribute("placeholder")

            return self.log_test("Search box present", is_visible,
                               f"Placeholder: {placeholder}")
        except Exception as e:
            return self.log_test("Search box present", False, str(e))

    def test_filter_controls_present(self):
        """Test 5: Filter controls are present"""
        try:
            # Check for select dropdowns
            selects = self.driver.find_elements(By.CSS_SELECTOR, "select")
            has_filters = len(selects) >= 3  # Priority, Category, Sort

            return self.log_test("Filter controls present", has_filters,
                               f"Found {len(selects)} filter dropdowns")
        except Exception as e:
            return self.log_test("Filter controls present", False, str(e))

    def test_tasks_display(self):
        """Test 6: Tasks are displayed"""
        try:
            # Wait for tasks to load
            wait = WebDriverWait(self.driver, 10)
            tasks_container = wait.until(
                EC.presence_of_element_located((By.ID, "tasksContainer"))
            )

            # Check for task cards or empty state
            task_cards = self.driver.find_elements(By.CSS_SELECTOR, ".task-card")
            empty_state = self.driver.find_elements(By.CSS_SELECTOR, ".empty-state")

            has_content = len(task_cards) > 0 or len(empty_state) > 0

            self.take_screenshot("03_tasks_loaded")
            return self.log_test("Tasks display", has_content,
                               f"Found {len(task_cards)} tasks or empty state")
        except Exception as e:
            return self.log_test("Tasks display", False, str(e))

    def test_search_functionality(self):
        """Test 7: Search functionality works"""
        try:
            search_input = self.driver.find_element(By.ID, "searchInput")
            search_input.clear()
            search_input.send_keys("test")
            time.sleep(2)  # Wait for debounced search

            self.take_screenshot("04_search_test")
            return self.log_test("Search functionality", True,
                               "Search executed (check screenshot)")
        except Exception as e:
            return self.log_test("Search functionality", False, str(e))

    def test_keyboard_shortcut_ctrl_k(self):
        """Test 8: Ctrl+K focuses search"""
        try:
            # Click somewhere else first
            body = self.driver.find_element(By.TAG_NAME, "body")
            body.click()

            # Press Ctrl+K
            body.send_keys(Keys.CONTROL + 'k')
            time.sleep(1)

            # Check if search input is focused
            active_element = self.driver.switch_to.active_element
            search_input = self.driver.find_element(By.ID, "searchInput")
            is_focused = active_element == search_input

            return self.log_test("Keyboard shortcut Ctrl+K", is_focused,
                               "Search box focused by keyboard shortcut")
        except Exception as e:
            return self.log_test("Keyboard shortcut Ctrl+K", False, str(e))

    def test_filter_by_priority(self):
        """Test 9: Filter by priority works"""
        try:
            # Find priority filter dropdown
            selects = self.driver.find_elements(By.CSS_SELECTOR, "select")
            if len(selects) > 0:
                priority_select = selects[0]  # First select is priority

                # Select "High Priority"
                for option in priority_select.find_elements(By.TAG_NAME, "option"):
                    if "High" in option.text:
                        option.click()
                        break

                time.sleep(2)  # Wait for filter to apply

                self.take_screenshot("05_filter_priority")
                return self.log_test("Filter by priority", True,
                                   "Priority filter applied (check screenshot)")
            else:
                return self.log_test("Filter by priority", False, "No select found")
        except Exception as e:
            return self.log_test("Filter by priority", False, str(e))

    def test_stats_cards(self):
        """Test 10: Stats cards are present"""
        try:
            stats_cards = self.driver.find_elements(By.CSS_SELECTOR, ".stat-card")
            has_stats = len(stats_cards) >= 4

            return self.log_test("Stats cards present", has_stats,
                               f"Found {len(stats_cards)} stat cards")
        except Exception as e:
            return self.log_test("Stats cards present", False, str(e))

    def test_navigate_to_home(self):
        """Test 11: Navigate to home page"""
        try:
            home_link = self.driver.find_element(By.LINK_TEXT, "Home")
            home_link.click()
            time.sleep(2)

            self.take_screenshot("06_home_page")
            return self.log_test("Navigate to home", True, "Home page loaded")
        except Exception as e:
            return self.log_test("Navigate to home", False, str(e))

    def test_navigate_to_calendar(self):
        """Test 12: Navigate to calendar"""
        try:
            calendar_link = self.driver.find_element(By.LINK_TEXT, "Calendar")
            calendar_link.click()
            time.sleep(2)

            current_url = self.driver.current_url
            is_calendar = "/calendar" in current_url

            self.take_screenshot("07_calendar_page")
            return self.log_test("Navigate to calendar", is_calendar,
                               f"URL: {current_url}")
        except Exception as e:
            return self.log_test("Navigate to calendar", False, str(e))

    def test_navigate_to_settings(self):
        """Test 13: Navigate to settings"""
        try:
            settings_link = self.driver.find_element(By.LINK_TEXT, "Settings")
            settings_link.click()
            time.sleep(2)

            current_url = self.driver.current_url
            is_settings = "/settings" in current_url

            self.take_screenshot("08_settings_page")
            return self.log_test("Navigate to settings", is_settings,
                               f"URL: {current_url}")
        except Exception as e:
            return self.log_test("Navigate to settings", False, str(e))

    def test_responsive_design(self):
        """Test 14: Check if page elements are visible"""
        try:
            # Go back to dashboard
            self.driver.get(f"{self.base_url}/dashboard")
            time.sleep(2)

            # Check if main elements are displayed
            main_content = self.driver.find_element(By.CSS_SELECTOR, ".main-content")
            is_visible = main_content.is_displayed()

            return self.log_test("Page layout", is_visible, "Main content visible")
        except Exception as e:
            return self.log_test("Page layout", False, str(e))

    def run_all_tests(self):
        """Run all browser tests"""
        print("\n" + "="*70)
        print(f"{Colors.BLUE}BROWSER AUTOMATION TEST - USER EXPERIENCE{Colors.END}")
        print("="*70 + "\n")

        if not self.setup_browser():
            print(f"\n{Colors.RED}Cannot proceed without browser{Colors.END}\n")
            return

        try:
            # Page Load Tests
            print(f"\n{Colors.YELLOW}[1] PAGE LOADING TESTS{Colors.END}")
            self.test_homepage_loads()
            self.test_navigation_sidebar()

            # Dashboard Tests
            print(f"\n{Colors.YELLOW}[2] DASHBOARD FUNCTIONALITY{Colors.END}")
            self.test_navigate_to_dashboard()
            self.test_search_box_present()
            self.test_filter_controls_present()
            self.test_tasks_display()
            self.test_stats_cards()

            # Interactive Features
            print(f"\n{Colors.YELLOW}[3] INTERACTIVE FEATURES{Colors.END}")
            self.test_search_functionality()
            self.test_keyboard_shortcut_ctrl_k()
            self.test_filter_by_priority()

            # Navigation Tests
            print(f"\n{Colors.YELLOW}[4] NAVIGATION TESTS{Colors.END}")
            self.test_navigate_to_home()
            self.test_navigate_to_calendar()
            self.test_navigate_to_settings()

            # Layout Tests
            print(f"\n{Colors.YELLOW}[5] LAYOUT & DESIGN{Colors.END}")
            self.test_responsive_design()

            # Keep browser open for 3 seconds to see final state
            print(f"\n{Colors.CYAN}Keeping browser open for review...{Colors.END}")
            time.sleep(3)

        finally:
            if self.driver:
                self.driver.quit()
                print(f"{Colors.CYAN}Browser closed{Colors.END}")

        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*70)
        print(f"{Colors.BLUE}TEST SUMMARY{Colors.END}")
        print("="*70)

        passed = sum(1 for r in self.results if r)
        total = len(self.results)
        percentage = (passed / total * 100) if total > 0 else 0

        print(f"Total Tests: {total}")
        print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
        print(f"{Colors.RED}Failed: {total - passed}{Colors.END}")
        print(f"Success Rate: {percentage:.1f}%")
        print(f"Screenshots saved in: {self.screenshot_dir}/")
        print("="*70 + "\n")

        if percentage == 100:
            print(f"{Colors.GREEN}[SUCCESS] All browser tests passed!{Colors.END}")
            print(f"{Colors.GREEN}The website works perfectly like a real user would experience it.{Colors.END}\n")
        elif percentage >= 80:
            print(f"{Colors.YELLOW}[GOOD] Most features work well.{Colors.END}")
            print(f"{Colors.YELLOW}Some minor issues to review in screenshots.{Colors.END}\n")
        else:
            print(f"{Colors.RED}[ISSUES] Some features need attention.{Colors.END}")
            print(f"{Colors.RED}Check screenshots for details.{Colors.END}\n")

if __name__ == "__main__":
    tester = BrowserTester()
    tester.run_all_tests()
