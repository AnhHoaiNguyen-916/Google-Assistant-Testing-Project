"""
home_test_runner.py - Data-Driven Test Execution Engine
Senior QA Automation Engineer - Test Automation Framework

This script reads test cases from test_data.csv and executes them
using the HomeClient automation class.
"""

import csv
import os
import sys
from datetime import datetime
from home_client import HomeClient


class TestRunner:
    """
    Test Runner class for executing data-driven tests from CSV file.
    Manages test execution, result tracking, and summary reporting.
    """

    def __init__(self, csv_file="test_data.csv"):
        """
        Initialize the TestRunner with the CSV test data file.
        
        Args:
            csv_file (str): Path to the CSV file containing test cases
        """
        self.csv_file = csv_file
        self.test_cases = []
        self.results = {
            "passed": 0,
            "failed": 0,
            "total": 0
        }
        self.detailed_results = []

    def load_test_data(self):
        """
        Load test cases from the CSV file.
        
        Returns:
            bool: True if data loaded successfully, False otherwise
        """
        try:
            # Get the directory where this script is located
            script_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(script_dir, self.csv_file)
            
            with open(csv_path, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self.test_cases = list(reader)
            
            print(f"[INFO] Loaded {len(self.test_cases)} test cases from '{self.csv_file}'")
            return True
            
        except FileNotFoundError:
            print(f"[ERROR] Test data file not found: {self.csv_file}")
            return False
        except Exception as e:
            print(f"[ERROR] Failed to load test data: {e}")
            return False

    def run_tests(self):
        """
        Execute all test cases from the loaded CSV data.
        Initializes HomeClient, runs each test, and tracks results.
        """
        if not self.test_cases:
            print("[ERROR] No test cases loaded. Please call load_test_data() first.")
            return

        print("\n" + "=" * 70)
        print("STARTING TEST EXECUTION")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70 + "\n")

        # Initialize the Appium client
        client = None
        try:
            client = HomeClient()
        except Exception as e:
            print(f"[FATAL] Cannot initialize HomeClient: {e}")
            print("[INFO] Make sure Appium server is running and Android emulator is connected.")
            sys.exit(1)

        try:
            for index, test_case in enumerate(self.test_cases, 1):
                test_id = test_case.get('TestID', f'Unknown_{index}')
                command = test_case.get('Command', '')
                expected_keyword = test_case.get('ExpectedKeyword', '')

                print("-" * 70)
                print(f"TEST CASE: {test_id}")
                print(f"  Command: {command}")
                print(f"  Expected Keyword: {expected_keyword}")
                print("-" * 70)

                self.results["total"] += 1
                test_passed = False

                try:
                    # Execute the command
                    command_success = client.execute_command_text(command)
                    
                    if command_success:
                        # Check the result
                        result_found = client.check_result(expected_keyword)
                        test_passed = result_found
                    else:
                        print(f"[ERROR] Command execution failed for {test_id}")
                        test_passed = False

                except Exception as e:
                    print(f"[ERROR] Exception during test {test_id}: {e}")
                    test_passed = False

                # Record the result
                if test_passed:
                    self.results["passed"] += 1
                    status = "PASS"
                    print(f"\n>>> RESULT: {test_id} - ✅ PASS\n")
                else:
                    self.results["failed"] += 1
                    status = "FAIL"
                    print(f"\n>>> RESULT: {test_id} - ❌ FAIL\n")

                # Store detailed result
                self.detailed_results.append({
                    "test_id": test_id,
                    "command": command,
                    "expected_keyword": expected_keyword,
                    "status": status
                })

                # Go back to prepare for next test
                client.go_back()

        finally:
            # Clean up
            if client:
                client.quit()

    def print_summary(self):
        """
        Print the final test execution summary with pass/fail statistics.
        """
        total = self.results["total"]
        passed = self.results["passed"]
        failed = self.results["failed"]
        
        pass_rate = (passed / total * 100) if total > 0 else 0
        fail_rate = (failed / total * 100) if total > 0 else 0

        print("\n" + "=" * 70)
        print("TEST EXECUTION SUMMARY")
        print("=" * 70)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 70)
        
        # Detailed results table
        print("\n{:<15} {:<35} {:<10}".format("Test ID", "Command", "Status"))
        print("-" * 60)
        for result in self.detailed_results:
            status_icon = "✅" if result["status"] == "PASS" else "❌"
            print("{:<15} {:<35} {} {}".format(
                result["test_id"][:14],
                result["command"][:34],
                status_icon,
                result["status"]
            ))
        
        print("-" * 70)
        print("\nSTATISTICS:")
        print(f"  Total Tests:  {total}")
        print(f"  Passed:       {passed} ({pass_rate:.1f}%)")
        print(f"  Failed:       {failed} ({fail_rate:.1f}%)")
        print("-" * 70)
        
        # Overall status
        if failed == 0:
            print("\n🎉 ALL TESTS PASSED!")
        else:
            print(f"\n⚠️  {failed} TEST(S) FAILED - Review required")
        
        print("=" * 70 + "\n")

    def generate_report(self, output_file="test_report.txt"):
        """
        Generate a detailed test report file.
        
        Args:
            output_file (str): Path to the output report file
        """
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            report_path = os.path.join(script_dir, output_file)
            
            with open(report_path, 'w') as f:
                f.write("=" * 70 + "\n")
                f.write("GOOGLE HOME/ASSISTANT TEST AUTOMATION REPORT\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 70 + "\n\n")
                
                for result in self.detailed_results:
                    f.write(f"Test ID: {result['test_id']}\n")
                    f.write(f"Command: {result['command']}\n")
                    f.write(f"Expected Keyword: {result['expected_keyword']}\n")
                    f.write(f"Status: {result['status']}\n")
                    f.write("-" * 40 + "\n")
                
                total = self.results["total"]
                passed = self.results["passed"]
                failed = self.results["failed"]
                pass_rate = (passed / total * 100) if total > 0 else 0
                
                f.write(f"\nSUMMARY:\n")
                f.write(f"Total: {total} | Passed: {passed} | Failed: {failed}\n")
                f.write(f"Pass Rate: {pass_rate:.1f}%\n")
                
            print(f"[INFO] Test report saved to: {report_path}")
            
        except Exception as e:
            print(f"[ERROR] Failed to generate report: {e}")


def main():
    """
    Main entry point for the test runner.
    """
    print("\n" + "=" * 70)
    print("GOOGLE HOME/ASSISTANT - TEST AUTOMATION FRAMEWORK")
    print("Data-Driven Test Execution Engine")
    print("=" * 70 + "\n")

    # Create test runner instance
    runner = TestRunner(csv_file="test_data.csv")

    # Load test data
    if not runner.load_test_data():
        print("[FATAL] Failed to load test data. Exiting.")
        sys.exit(1)

    # Execute tests
    runner.run_tests()

    # Print summary
    runner.print_summary()

    # Generate report file
    runner.generate_report()

    # Exit with appropriate code
    if runner.results["failed"] > 0:
        sys.exit(1)  # Exit with error code if any tests failed
    sys.exit(0)


if __name__ == "__main__":
    main()
