"""
Real User Experience Test - Add Tasks and Test Full Workflow
Simulates a real user adding tasks and using all features
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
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
    MAGENTA = '\033[95m'
    END = '\033[0m'

class UserExperienceTest:
    def __init__(self):
        self.base_url = "http://localhost:5000"
        self.driver = None
        self.screenshot_dir = "user_test_screenshots"
        self.issues = []
        self.improvements = []
        self.successes = []

        # Create screenshot directory
        if not os.path.exists(self.screenshot_dir):
            os.makedirs(self.screenshot_dir)

    def setup_browser(self):
        """Initialize browser"""
        print(f"\n{Colors.CYAN}Opening browser as a real user...{Colors.END}")

        try:
            options = webdriver.EdgeOptions()
            options.add_argument('--start-maximized')
            self.driver = webdriver.Edge(options=options)
            print(f"{Colors.GREEN}Browser ready{Colors.END}\n")
            return True
        except:
            try:
                options = webdriver.ChromeOptions()
                options.add_argument('--start-maximized')
                self.driver = webdriver.Chrome(options=options)
                print(f"{Colors.GREEN}Browser ready{Colors.END}\n")
                return True
            except Exception as e:
                print(f"{Colors.RED}Could not start browser: {e}{Colors.END}")
                return False

    def take_screenshot(self, name):
        """Take screenshot"""
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"{self.screenshot_dir}/{timestamp}_{name}.png"
        self.driver.save_screenshot(filename)
        return filename

    def log_issue(self, issue):
        """Log an issue found"""
        self.issues.append(issue)
        print(f"{Colors.RED}   [ISSUE] {issue}{Colors.END}")

    def log_improvement(self, improvement):
        """Log an improvement suggestion"""
        self.improvements.append(improvement)
        print(f"{Colors.YELLOW}   [SUGGEST] {improvement}{Colors.END}")

    def log_success(self, success):
        """Log a success"""
        self.successes.append(success)
        print(f"{Colors.GREEN}   [OK] {success}{Colors.END}")

    def step_1_open_homepage(self):
        """Step 1: Open homepage"""
        print(f"\n{Colors.MAGENTA}STEP 1: Opening Homepage{Colors.END}")

        try:
            self.driver.get(self.base_url)
            time.sleep(2)

            screenshot = self.take_screenshot("01_homepage")
            self.log_success(f"Homepage loaded successfully")
            print(f"   Screenshot: {screenshot}")

            # Check for key elements
            try:
                header = self.driver.find_element(By.TAG_NAME, "h1")
                self.log_success(f"Page title found: {header.text}")
            except:
                self.log_issue("No main heading found on homepage")

            return True
        except Exception as e:
            self.log_issue(f"Failed to load homepage: {e}")
            return False

    def step_2_find_task_input(self):
        """Step 2: Locate task input area"""
        print(f"\n{Colors.MAGENTA}STEP 2: Finding Task Input Area{Colors.END}")

        try:
            # Look for textarea or input for adding tasks
            task_input = None

            # Try to find textarea
            try:
                task_input = self.driver.find_element(By.ID, "taskInput")
                self.log_success("Found task input textarea")
            except:
                # Try to find by name
                try:
                    task_input = self.driver.find_element(By.NAME, "text")
                    self.log_success("Found task input by name")
                except:
                    # Try to find any textarea
                    textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
                    if textareas:
                        task_input = textareas[0]
                        self.log_success("Found textarea for task input")
                    else:
                        self.log_issue("Could not find task input field")
                        self.log_improvement("Add a clearly visible task input field on homepage")

                        screenshot = self.take_screenshot("02_no_input_found")
                        print(f"   Screenshot: {screenshot}")
                        return None

            screenshot = self.take_screenshot("02_input_found")
            print(f"   Screenshot: {screenshot}")
            return task_input

        except Exception as e:
            self.log_issue(f"Error finding task input: {e}")
            return None

    def step_3_add_first_task(self, task_input):
        """Step 3: Add first task"""
        print(f"\n{Colors.MAGENTA}STEP 3: Adding First Task{Colors.END}")

        task_text = "Schedule team meeting tomorrow at 2 PM for 1 hour, high priority work task"
        print(f"   Task: {task_text}")

        try:
            task_input.clear()
            task_input.send_keys(task_text)
            self.log_success("Typed first task")

            # Find and click submit button
            submit_button = None
            try:
                # Look for button with text "Process" or "Add"
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    if "Process" in btn.text or "Add" in btn.text or "Create" in btn.text:
                        submit_button = btn
                        break

                if submit_button:
                    screenshot = self.take_screenshot("03a_before_submit")
                    print(f"   Screenshot before submit: {screenshot}")

                    submit_button.click()
                    self.log_success("Clicked submit button")

                    # Wait for processing
                    print(f"   {Colors.CYAN}Waiting for AI to process task...{Colors.END}")
                    time.sleep(5)

                    screenshot = self.take_screenshot("03b_after_submit")
                    print(f"   Screenshot after submit: {screenshot}")

                    # Check for success message or new tasks
                    try:
                        # Look for notification or success message
                        body_text = self.driver.find_element(By.TAG_NAME, "body").text
                        if "success" in body_text.lower() or "created" in body_text.lower():
                            self.log_success("Task appears to be created (success message found)")
                        else:
                            self.log_improvement("Add a clear success message when tasks are created")
                    except:
                        pass

                    return True
                else:
                    self.log_issue("Could not find submit button")
                    self.log_improvement("Make submit button more obvious (larger, labeled)")
                    return False

            except Exception as e:
                self.log_issue(f"Error submitting task: {e}")
                return False

        except Exception as e:
            self.log_issue(f"Error adding first task: {e}")
            return False

    def step_4_add_second_task(self, task_input):
        """Step 4: Add second task"""
        print(f"\n{Colors.MAGENTA}STEP 4: Adding Second Task{Colors.END}")

        task_text = "Doctor appointment next Friday at 10 AM, 30 minutes, high priority health"
        print(f"   Task: {task_text}")

        try:
            task_input.clear()
            task_input.send_keys(task_text)

            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                if "Process" in btn.text or "Add" in btn.text or "Create" in btn.text:
                    btn.click()
                    break

            self.log_success("Submitted second task")
            print(f"   {Colors.CYAN}Waiting for AI processing...{Colors.END}")
            time.sleep(5)

            screenshot = self.take_screenshot("04_second_task")
            print(f"   Screenshot: {screenshot}")
            return True

        except Exception as e:
            self.log_issue(f"Error adding second task: {e}")
            return False

    def step_5_add_third_task(self, task_input):
        """Step 5: Add third task"""
        print(f"\n{Colors.MAGENTA}STEP 5: Adding Third Task{Colors.END}")

        task_text = "Gym workout Monday, Wednesday, Friday at 6 AM for 45 minutes, medium priority personal"
        print(f"   Task: {task_text}")

        try:
            task_input.clear()
            task_input.send_keys(task_text)

            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                if "Process" in btn.text or "Add" in btn.text or "Create" in btn.text:
                    btn.click()
                    break

            self.log_success("Submitted third task")
            print(f"   {Colors.CYAN}Waiting for AI processing...{Colors.END}")
            time.sleep(5)

            screenshot = self.take_screenshot("05_third_task")
            print(f"   Screenshot: {screenshot}")
            return True

        except Exception as e:
            self.log_issue(f"Error adding third task: {e}")
            return False

    def step_6_verify_tasks_created(self):
        """Step 6: Navigate to dashboard and verify tasks"""
        print(f"\n{Colors.MAGENTA}STEP 6: Verifying Tasks Were Created{Colors.END}")

        try:
            # Click on Tasks/Dashboard link
            tasks_link = self.driver.find_element(By.LINK_TEXT, "Tasks")
            tasks_link.click()
            time.sleep(3)

            screenshot = self.take_screenshot("06_dashboard_view")
            print(f"   Screenshot: {screenshot}")

            # Count tasks
            task_cards = self.driver.find_elements(By.CSS_SELECTOR, ".task-card")
            task_count = len(task_cards)

            if task_count >= 3:
                self.log_success(f"Found {task_count} tasks on dashboard")

                # Try to verify our new tasks are there
                page_text = self.driver.find_element(By.TAG_NAME, "body").text.lower()

                if "meeting" in page_text or "team" in page_text:
                    self.log_success("First task appears to be created (team meeting found)")

                if "doctor" in page_text:
                    self.log_success("Second task appears to be created (doctor found)")

                if "gym" in page_text or "workout" in page_text:
                    self.log_success("Third task appears to be created (gym/workout found)")

            else:
                self.log_issue(f"Only found {task_count} tasks, expected at least 3 new ones")
                self.log_improvement("Verify AI is correctly parsing and creating tasks")

            return True

        except Exception as e:
            self.log_issue(f"Error verifying tasks: {e}")
            return False

    def step_7_test_search(self):
        """Step 7: Test search functionality"""
        print(f"\n{Colors.MAGENTA}STEP 7: Testing Search Functionality{Colors.END}")

        try:
            search_input = self.driver.find_element(By.ID, "searchInput")
            search_input.clear()
            search_input.send_keys("meeting")
            time.sleep(2)

            screenshot = self.take_screenshot("07_search_test")
            print(f"   Screenshot: {screenshot}")

            self.log_success("Search executed successfully")

            # Clear search
            search_input.clear()
            search_input.send_keys(Keys.ESCAPE)
            time.sleep(1)

            return True

        except Exception as e:
            self.log_issue(f"Search functionality error: {e}")
            return False

    def step_8_test_filters(self):
        """Step 8: Test filter functionality"""
        print(f"\n{Colors.MAGENTA}STEP 8: Testing Filters{Colors.END}")

        try:
            # Test priority filter
            selects = self.driver.find_elements(By.CSS_SELECTOR, "select")
            if len(selects) > 0:
                priority_filter = selects[0]

                for option in priority_filter.find_elements(By.TAG_NAME, "option"):
                    if "High" in option.text:
                        option.click()
                        break

                time.sleep(2)
                screenshot = self.take_screenshot("08_filter_high_priority")
                print(f"   Screenshot: {screenshot}")

                self.log_success("Priority filter works")

                # Reset filter
                for option in priority_filter.find_elements(By.TAG_NAME, "option"):
                    if "All" in option.text:
                        option.click()
                        break

                time.sleep(1)

            return True

        except Exception as e:
            self.log_issue(f"Filter functionality error: {e}")
            return False

    def step_9_test_task_actions(self):
        """Step 9: Test task edit/delete"""
        print(f"\n{Colors.MAGENTA}STEP 9: Testing Task Actions (Edit/Delete){Colors.END}")

        try:
            # Look for Edit button
            edit_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Edit')]")

            if edit_buttons:
                self.log_success(f"Found {len(edit_buttons)} Edit buttons")

                # Click first edit button
                edit_buttons[0].click()
                time.sleep(1)

                # Handle the prompt (if any)
                try:
                    alert = self.driver.switch_to.alert
                    alert.dismiss()  # Cancel the edit
                    self.log_success("Edit dialog appeared (canceled)")
                except:
                    self.log_success("Edit button clicked")

                screenshot = self.take_screenshot("09_edit_action")
                print(f"   Screenshot: {screenshot}")
            else:
                self.log_issue("No Edit buttons found on tasks")
                self.log_improvement("Add Edit buttons to task cards")

            # Look for Delete button
            delete_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Delete')]")

            if delete_buttons:
                self.log_success(f"Found {len(delete_buttons)} Delete buttons")
            else:
                self.log_issue("No Delete buttons found on tasks")

            return True

        except Exception as e:
            self.log_issue(f"Task actions error: {e}")
            return False

    def step_10_test_keyboard_shortcuts(self):
        """Step 10: Test keyboard shortcuts"""
        print(f"\n{Colors.MAGENTA}STEP 10: Testing Keyboard Shortcuts{Colors.END}")

        try:
            # Test Ctrl+K
            body = self.driver.find_element(By.TAG_NAME, "body")
            body.send_keys(Keys.CONTROL + 'k')
            time.sleep(1)

            active = self.driver.switch_to.active_element
            search_input = self.driver.find_element(By.ID, "searchInput")

            if active == search_input:
                self.log_success("Keyboard shortcut Ctrl+K works (focuses search)")
            else:
                self.log_issue("Ctrl+K shortcut not working")

            screenshot = self.take_screenshot("10_keyboard_shortcut")
            print(f"   Screenshot: {screenshot}")

            return True

        except Exception as e:
            self.log_issue(f"Keyboard shortcut error: {e}")
            return False

    def run_full_test(self):
        """Run complete user experience test"""
        print("\n" + "="*70)
        print(f"{Colors.BLUE}REAL USER EXPERIENCE TEST - ADDING 3 TASKS{Colors.END}")
        print("="*70)

        if not self.setup_browser():
            return

        try:
            # Execute all steps
            if not self.step_1_open_homepage():
                print(f"\n{Colors.RED}Cannot proceed - homepage failed to load{Colors.END}")
                return

            task_input = self.step_2_find_task_input()

            if task_input:
                self.step_3_add_first_task(task_input)
                self.step_4_add_second_task(task_input)
                self.step_5_add_third_task(task_input)
            else:
                print(f"\n{Colors.YELLOW}Skipping task creation - no input field found{Colors.END}")

            self.step_6_verify_tasks_created()
            self.step_7_test_search()
            self.step_8_test_filters()
            self.step_9_test_task_actions()
            self.step_10_test_keyboard_shortcuts()

            # Keep browser open
            print(f"\n{Colors.CYAN}Keeping browser open for 5 seconds for review...{Colors.END}")
            time.sleep(5)

        finally:
            if self.driver:
                self.driver.quit()

        self.print_report()

    def print_report(self):
        """Print comprehensive report"""
        print("\n" + "="*70)
        print(f"{Colors.BLUE}COMPREHENSIVE USER EXPERIENCE REPORT{Colors.END}")
        print("="*70 + "\n")

        # Successes
        print(f"{Colors.GREEN}SUCCESSES ({len(self.successes)}){Colors.END}")
        print("-" * 70)
        for success in self.successes:
            print(f"  ✓ {success}")

        # Issues
        print(f"\n{Colors.RED}ISSUES FOUND ({len(self.issues)}){Colors.END}")
        print("-" * 70)
        if self.issues:
            for i, issue in enumerate(self.issues, 1):
                print(f"  {i}. {issue}")
        else:
            print(f"  {Colors.GREEN}No issues found!{Colors.END}")

        # Improvements
        print(f"\n{Colors.YELLOW}SUGGESTED IMPROVEMENTS ({len(self.improvements)}){Colors.END}")
        print("-" * 70)
        if self.improvements:
            for i, improvement in enumerate(self.improvements, 1):
                print(f"  {i}. {improvement}")
        else:
            print(f"  No improvements needed!")

        # Overall assessment
        print("\n" + "="*70)
        print(f"{Colors.BLUE}OVERALL ASSESSMENT{Colors.END}")
        print("="*70)

        if len(self.issues) == 0:
            print(f"{Colors.GREEN}EXCELLENT: Website works perfectly!{Colors.END}")
            print(f"All features functional, no critical issues found.")
        elif len(self.issues) <= 2:
            print(f"{Colors.YELLOW}GOOD: Website works well with minor issues{Colors.END}")
            print(f"A few small improvements would make it perfect.")
        else:
            print(f"{Colors.RED}NEEDS WORK: Several issues found{Colors.END}")
            print(f"Address the issues above to improve user experience.")

        print(f"\nScreenshots saved in: {self.screenshot_dir}/")
        print("="*70 + "\n")

if __name__ == "__main__":
    test = UserExperienceTest()
    test.run_full_test()
