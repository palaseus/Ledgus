#!/usr/bin/env python3
"""
Test Report Generator for Ledgus

Generates comprehensive test reports including coverage, performance metrics,
and validation results for all modules.
"""

import json
import subprocess
import sys
import os
from datetime import datetime
from pathlib import Path
import argparse


class TestReportGenerator:
    """Generates comprehensive test reports for Ledgus modules"""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.report_data = {
            "timestamp": datetime.now().isoformat(),
            "modules": {},
            "overall": {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "skipped": 0,
                "coverage_percentage": 0.0,
                "execution_time": 0.0
            }
        }
    
    def run_consensus_ingestor_tests(self):
        """Run tests for consensus ingestor module"""
        print("Running consensus ingestor tests...")
        
        try:
            # Change to consensus ingestor directory
            os.chdir(self.project_root / "consensus_ingestor")
            
            # Run pytest with coverage
            result = subprocess.run([
                "python", "-m", "pytest", "tests/", 
                "--cov=.", "--cov-report=json", "--cov-report=term-missing",
                "--junitxml=test-results.xml", "-v"
            ], capture_output=True, text=True, timeout=300)
            
            # Parse coverage data
            coverage_file = Path("coverage.json")
            coverage_data = {}
            if coverage_file.exists():
                with open(coverage_file) as f:
                    coverage_data = json.load(f)
            
            # Parse test results
            test_results = self._parse_pytest_output(result.stdout, result.stderr)
            
            self.report_data["modules"]["consensus_ingestor"] = {
                "language": "Python",
                "test_results": test_results,
                "coverage": coverage_data,
                "status": "passed" if result.returncode == 0 else "failed"
            }
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print("Consensus ingestor tests timed out")
            self.report_data["modules"]["consensus_ingestor"] = {
                "language": "Python",
                "status": "timeout",
                "error": "Tests timed out after 5 minutes"
            }
            return False
        except Exception as e:
            print(f"Error running consensus ingestor tests: {e}")
            self.report_data["modules"]["consensus_ingestor"] = {
                "language": "Python",
                "status": "error",
                "error": str(e)
            }
            return False
    
    def run_state_mirror_tests(self):
        """Run tests for state mirror module"""
        print("Running state mirror tests...")
        
        try:
            # Change to state mirror directory
            os.chdir(self.project_root / "state_mirror")
            
            # Run cargo test
            result = subprocess.run([
                "cargo", "test", "--", "--nocapture"
            ], capture_output=True, text=True, timeout=300)
            
            # Run cargo test with coverage (if tarpaulin is available)
            coverage_result = subprocess.run([
                "cargo", "tarpaulin", "--out", "Json", "--output-dir", "."
            ], capture_output=True, text=True, timeout=600)
            
            # Parse test results
            test_results = self._parse_cargo_test_output(result.stdout, result.stderr)
            
            # Parse coverage data
            coverage_data = {}
            coverage_file = Path("tarpaulin-report.json")
            if coverage_file.exists():
                with open(coverage_file) as f:
                    coverage_data = json.load(f)
            
            self.report_data["modules"]["state_mirror"] = {
                "language": "Rust",
                "test_results": test_results,
                "coverage": coverage_data,
                "status": "passed" if result.returncode == 0 else "failed"
            }
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print("State mirror tests timed out")
            self.report_data["modules"]["state_mirror"] = {
                "language": "Rust",
                "status": "timeout",
                "error": "Tests timed out after 5 minutes"
            }
            return False
        except Exception as e:
            print(f"Error running state mirror tests: {e}")
            self.report_data["modules"]["state_mirror"] = {
                "language": "Rust",
                "status": "error",
                "error": str(e)
            }
            return False
    
    def run_swap_simulator_tests(self):
        """Run tests for swap simulator module"""
        print("Running swap simulator tests...")
        
        try:
            # Change to swap simulator directory
            os.chdir(self.project_root / "swap_simulator")
            
            # Run go test with coverage
            result = subprocess.run([
                "go", "test", "-v", "-cover", "-coverprofile=coverage.out",
                "-covermode=atomic", "./..."
            ], capture_output=True, text=True, timeout=300)
            
            # Generate coverage report
            coverage_result = subprocess.run([
                "go", "tool", "cover", "-html=coverage.out", "-o", "coverage.html"
            ], capture_output=True, text=True)
            
            # Parse test results
            test_results = self._parse_go_test_output(result.stdout, result.stderr)
            
            # Parse coverage data
            coverage_data = self._parse_go_coverage("coverage.out")
            
            self.report_data["modules"]["swap_simulator"] = {
                "language": "Go",
                "test_results": test_results,
                "coverage": coverage_data,
                "status": "passed" if result.returncode == 0 else "failed"
            }
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print("Swap simulator tests timed out")
            self.report_data["modules"]["swap_simulator"] = {
                "language": "Go",
                "status": "timeout",
                "error": "Tests timed out after 5 minutes"
            }
            return False
        except Exception as e:
            print(f"Error running swap simulator tests: {e}")
            self.report_data["modules"]["swap_simulator"] = {
                "language": "Go",
                "status": "error",
                "error": str(e)
            }
            return False
    
    def run_integration_tests(self):
        """Run integration tests across all modules"""
        print("Running integration tests...")
        
        try:
            # Change to project root
            os.chdir(self.project_root)
            
            # Run integration tests
            result = subprocess.run([
                "python", "-m", "pytest", "integration_tests/",
                "--cov=.", "--cov-report=json", "--cov-report=term-missing",
                "-v", "--tb=short"
            ], capture_output=True, text=True, timeout=600)
            
            # Parse test results
            test_results = self._parse_pytest_output(result.stdout, result.stderr)
            
            self.report_data["modules"]["integration_tests"] = {
                "language": "Python",
                "test_results": test_results,
                "coverage": {},
                "status": "passed" if result.returncode == 0 else "failed"
            }
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print("Integration tests timed out")
            self.report_data["modules"]["integration_tests"] = {
                "language": "Python",
                "status": "timeout",
                "error": "Tests timed out after 10 minutes"
            }
            return False
        except Exception as e:
            print(f"Error running integration tests: {e}")
            self.report_data["modules"]["integration_tests"] = {
                "language": "Python",
                "status": "error",
                "error": str(e)
            }
            return False
    
    def _parse_pytest_output(self, stdout: str, stderr: str):
        """Parse pytest output to extract test results"""
        lines = stdout.split('\n')
        test_results = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": 0,
            "execution_time": 0.0
        }
        
        for line in lines:
            if "test session starts" in line:
                continue
            elif "collected" in line and "item" in line:
                # Extract total tests
                parts = line.split()
                for part in parts:
                    if part.isdigit():
                        test_results["total_tests"] = int(part)
                        break
            elif "passed" in line and "failed" in line:
                # Parse results line
                parts = line.split()
                for i, part in enumerate(parts):
                    if part == "passed":
                        test_results["passed"] = int(parts[i-1])
                    elif part == "failed":
                        test_results["failed"] = int(parts[i-1])
                    elif part == "skipped":
                        test_results["skipped"] = int(parts[i-1])
            elif "seconds" in line and "=" in line:
                # Extract execution time
                try:
                    time_part = line.split("seconds")[0].split()[-1]
                    test_results["execution_time"] = float(time_part)
                except:
                    pass
        
        return test_results
    
    def _parse_cargo_test_output(self, stdout: str, stderr: str):
        """Parse cargo test output to extract test results"""
        lines = stdout.split('\n')
        test_results = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": 0,
            "execution_time": 0.0
        }
        
        for line in lines:
            if "test result:" in line:
                # Parse test results
                parts = line.split()
                for i, part in enumerate(parts):
                    if part == "ok":
                        test_results["passed"] = int(parts[i-1])
                    elif part == "FAILED":
                        test_results["failed"] = int(parts[i-1])
            elif "running" in line and "test" in line:
                # Extract total tests
                parts = line.split()
                for part in parts:
                    if part.isdigit():
                        test_results["total_tests"] = int(part)
                        break
        
        return test_results
    
    def _parse_go_test_output(self, stdout: str, stderr: str):
        """Parse go test output to extract test results"""
        lines = stdout.split('\n')
        test_results = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": 0,
            "execution_time": 0.0
        }
        
        for line in lines:
            if "PASS:" in line:
                test_results["passed"] += 1
            elif "FAIL:" in line:
                test_results["failed"] += 1
            elif "coverage:" in line:
                # Extract coverage percentage
                try:
                    coverage_part = line.split("coverage:")[1].split("%")[0].strip()
                    test_results["coverage"] = float(coverage_part)
                except:
                    pass
        
        test_results["total_tests"] = test_results["passed"] + test_results["failed"]
        return test_results
    
    def _parse_go_coverage(self, coverage_file: str):
        """Parse Go coverage file"""
        coverage_data = {}
        try:
            with open(coverage_file, 'r') as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith("mode:"):
                        coverage_data["mode"] = line.split(":")[1].strip()
                    elif "total:" in line:
                        coverage_data["total"] = line.split(":")[1].strip()
        except FileNotFoundError:
            coverage_data["error"] = "Coverage file not found"
        
        return coverage_data
    
    def calculate_overall_metrics(self):
        """Calculate overall test metrics"""
        total_tests = 0
        total_passed = 0
        total_failed = 0
        total_skipped = 0
        total_time = 0.0
        coverage_scores = []
        
        for module_name, module_data in self.report_data["modules"].items():
            if "test_results" in module_data:
                test_results = module_data["test_results"]
                total_tests += test_results.get("total_tests", 0)
                total_passed += test_results.get("passed", 0)
                total_failed += test_results.get("failed", 0)
                total_skipped += test_results.get("skipped", 0)
                total_time += test_results.get("execution_time", 0.0)
            
            if "coverage" in module_data and module_data["coverage"]:
                coverage = module_data["coverage"]
                if "total" in coverage:
                    try:
                        coverage_pct = float(coverage["total"].split("%")[0])
                        coverage_scores.append(coverage_pct)
                    except:
                        pass
        
        self.report_data["overall"] = {
            "total_tests": total_tests,
            "passed": total_passed,
            "failed": total_failed,
            "skipped": total_skipped,
            "coverage_percentage": sum(coverage_scores) / len(coverage_scores) if coverage_scores else 0.0,
            "execution_time": total_time,
            "success_rate": (total_passed / total_tests * 100) if total_tests > 0 else 0.0
        }
    
    def generate_html_report(self):
        """Generate HTML test report"""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Ledgus Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .module {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .passed {{ background-color: #d4edda; }}
        .failed {{ background-color: #f8d7da; }}
        .error {{ background-color: #fff3cd; }}
        .metrics {{ display: flex; justify-content: space-around; margin: 20px 0; }}
        .metric {{ text-align: center; padding: 10px; background-color: #e9ecef; border-radius: 5px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Ledgus Test Report</h1>
        <p>Generated: {self.report_data['timestamp']}</p>
    </div>
    
    <div class="metrics">
        <div class="metric">
            <h3>Total Tests</h3>
            <p>{self.report_data['overall']['total_tests']}</p>
        </div>
        <div class="metric">
            <h3>Passed</h3>
            <p style="color: green;">{self.report_data['overall']['passed']}</p>
        </div>
        <div class="metric">
            <h3>Failed</h3>
            <p style="color: red;">{self.report_data['overall']['failed']}</p>
        </div>
        <div class="metric">
            <h3>Coverage</h3>
            <p>{self.report_data['overall']['coverage_percentage']:.1f}%</p>
        </div>
        <div class="metric">
            <h3>Success Rate</h3>
            <p>{self.report_data['overall']['success_rate']:.1f}%</p>
        </div>
    </div>
    
    <h2>Module Results</h2>
"""
        
        for module_name, module_data in self.report_data["modules"].items():
            status = module_data.get("status", "unknown")
            status_class = status if status in ["passed", "failed", "error"] else "error"
            
            html_content += f"""
    <div class="module {status_class}">
        <h3>{module_name.replace('_', ' ').title()}</h3>
        <p><strong>Language:</strong> {module_data.get('language', 'Unknown')}</p>
        <p><strong>Status:</strong> {status.title()}</p>
"""
            
            if "test_results" in module_data:
                test_results = module_data["test_results"]
                html_content += f"""
        <table>
            <tr><th>Metric</th><th>Value</th></tr>
            <tr><td>Total Tests</td><td>{test_results.get('total_tests', 0)}</td></tr>
            <tr><td>Passed</td><td style="color: green;">{test_results.get('passed', 0)}</td></tr>
            <tr><td>Failed</td><td style="color: red;">{test_results.get('failed', 0)}</td></tr>
            <tr><td>Skipped</td><td>{test_results.get('skipped', 0)}</td></tr>
            <tr><td>Execution Time</td><td>{test_results.get('execution_time', 0):.2f}s</td></tr>
        </table>
"""
            
            if "error" in module_data:
                html_content += f"<p><strong>Error:</strong> {module_data['error']}</p>"
            
            html_content += "</div>"
        
        html_content += """
</body>
</html>
"""
        
        # Write HTML report
        with open(self.project_root / "test_report.html", "w") as f:
            f.write(html_content)
        
        print(f"HTML report generated: {self.project_root / 'test_report.html'}")
    
    def generate_json_report(self):
        """Generate JSON test report"""
        with open(self.project_root / "test_report.json", "w") as f:
            json.dump(self.report_data, f, indent=2)
        
        print(f"JSON report generated: {self.project_root / 'test_report.json'}")
    
    def run_all_tests(self):
        """Run all tests and generate reports"""
        print("Starting comprehensive test suite...")
        
        # Run tests for each module
        consensus_success = self.run_consensus_ingestor_tests()
        state_mirror_success = self.run_state_mirror_tests()
        swap_simulator_success = self.run_swap_simulator_tests()
        integration_success = self.run_integration_tests()
        
        # Calculate overall metrics
        self.calculate_overall_metrics()
        
        # Generate reports
        self.generate_json_report()
        self.generate_html_report()
        
        # Print summary
        print("\n" + "="*50)
        print("TEST SUMMARY")
        print("="*50)
        print(f"Consensus Ingestor: {'PASSED' if consensus_success else 'FAILED'}")
        print(f"State Mirror: {'PASSED' if state_mirror_success else 'FAILED'}")
        print(f"Swap Simulator: {'PASSED' if swap_simulator_success else 'FAILED'}")
        print(f"Integration Tests: {'PASSED' if integration_success else 'FAILED'}")
        print(f"Overall Success Rate: {self.report_data['overall']['success_rate']:.1f}%")
        print(f"Overall Coverage: {self.report_data['overall']['coverage_percentage']:.1f}%")
        
        return all([consensus_success, state_mirror_success, swap_simulator_success, integration_success])


def main():
    parser = argparse.ArgumentParser(description="Generate comprehensive test report for Ledgus")
    parser.add_argument("--project-root", default=".", help="Project root directory")
    parser.add_argument("--module", choices=["consensus_ingestor", "state_mirror", "swap_simulator", "integration", "all"], 
                       default="all", help="Module to test")
    
    args = parser.parse_args()
    
    generator = TestReportGenerator(args.project_root)
    
    if args.module == "all":
        success = generator.run_all_tests()
        sys.exit(0 if success else 1)
    elif args.module == "consensus_ingestor":
        success = generator.run_consensus_ingestor_tests()
    elif args.module == "state_mirror":
        success = generator.run_state_mirror_tests()
    elif args.module == "swap_simulator":
        success = generator.run_swap_simulator_tests()
    elif args.module == "integration":
        success = generator.run_integration_tests()
    
    generator.calculate_overall_metrics()
    generator.generate_json_report()
    generator.generate_html_report()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
