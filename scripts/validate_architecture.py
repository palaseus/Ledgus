#!/usr/bin/env python3
"""
Architecture Validation for Ledgus

Validates the consistency and integrity of the Ledgus architecture
across all modules and components.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Set
import yaml


class ArchitectureValidator:
    """Validates Ledgus architecture consistency"""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.validation_results = {
            "timestamp": None,
            "overall_status": "PASS",
            "modules": {},
            "interfaces": {},
            "data_flow": {},
            "errors": [],
            "warnings": []
        }
    
    def validate_project_structure(self) -> bool:
        """Validate project directory structure"""
        print("Validating project structure...")
        
        required_dirs = [
            "consensus_ingestor",
            "state_mirror", 
            "swap_simulator",
            "docs",
            "integration_tests"
        ]
        
        required_files = [
            "README.md",
            "Makefile",
            "test_requirements.txt",
            "generate_test_report.py",
            "validate_architecture.py"
        ]
        
        missing_dirs = []
        missing_files = []
        
        for dir_name in required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.exists():
                missing_dirs.append(dir_name)
        
        for file_name in required_files:
            file_path = self.project_root / file_name
            if not file_path.exists():
                missing_files.append(file_name)
        
        if missing_dirs or missing_files:
            self.validation_results["errors"].extend([
                f"Missing directories: {missing_dirs}",
                f"Missing files: {missing_files}"
            ])
            return False
        
        self.validation_results["modules"]["project_structure"] = {
            "status": "PASS",
            "required_dirs": len(required_dirs),
            "required_files": len(required_files),
            "missing_dirs": len(missing_dirs),
            "missing_files": len(missing_files)
        }
        
        return True
    
    def validate_consensus_ingestor(self) -> bool:
        """Validate consensus ingestor module"""
        print("Validating consensus ingestor...")
        
        module_path = self.project_root / "consensus_ingestor"
        required_files = [
            "main.py",
            "block_parser.py",
            "requirements.txt"
        ]
        
        required_dirs = [
            "tests"
        ]
        
        missing_files = []
        missing_dirs = []
        
        for file_name in required_files:
            file_path = module_path / file_name
            if not file_path.exists():
                missing_files.append(file_name)
        
        for dir_name in required_dirs:
            dir_path = module_path / dir_name
            if not dir_path.exists():
                missing_dirs.append(dir_name)
        
        # Check for test files
        test_files = list((module_path / "tests").glob("test_*.py")) if (module_path / "tests").exists() else []
        
        # Validate Python syntax
        syntax_errors = []
        for py_file in [module_path / "main.py", module_path / "block_parser.py"]:
            if py_file.exists():
                try:
                    with open(py_file, 'r') as f:
                        compile(f.read(), str(py_file), 'exec')
                except SyntaxError as e:
                    syntax_errors.append(f"{py_file.name}: {e}")
        
        status = "PASS" if not missing_files and not missing_dirs and not syntax_errors else "FAIL"
        
        self.validation_results["modules"]["consensus_ingestor"] = {
            "status": status,
            "required_files": len(required_files),
            "missing_files": len(missing_files),
            "required_dirs": len(required_dirs),
            "missing_dirs": len(missing_dirs),
            "test_files": len(test_files),
            "syntax_errors": len(syntax_errors),
            "missing_files_list": missing_files,
            "missing_dirs_list": missing_dirs,
            "syntax_errors_list": syntax_errors
        }
        
        if syntax_errors:
            self.validation_results["errors"].extend(syntax_errors)
        
        return status == "PASS"
    
    def validate_state_mirror(self) -> bool:
        """Validate state mirror module"""
        print("Validating state mirror...")
        
        module_path = self.project_root / "state_mirror"
        required_files = [
            "Cargo.toml",
            "src/lib.rs",
            "src/main.rs"
        ]
        
        required_dirs = [
            "src",
            "tests",
            "wasm"
        ]
        
        missing_files = []
        missing_dirs = []
        
        for file_name in required_files:
            file_path = module_path / file_name
            if not file_path.exists():
                missing_files.append(file_name)
        
        for dir_name in required_dirs:
            dir_path = module_path / dir_name
            if not dir_path.exists():
                missing_dirs.append(dir_name)
        
        # Check for WASM files
        wasm_files = list((module_path / "wasm").glob("*.rs")) if (module_path / "wasm").exists() else []
        
        # Validate Cargo.toml
        cargo_errors = []
        cargo_file = module_path / "Cargo.toml"
        if cargo_file.exists():
            try:
                with open(cargo_file, 'r') as f:
                    content = f.read()
                    if "wasmtime" not in content:
                        cargo_errors.append("Missing wasmtime dependency")
                    if "serde" not in content:
                        cargo_errors.append("Missing serde dependency")
            except Exception as e:
                cargo_errors.append(f"Cargo.toml parse error: {e}")
        
        status = "PASS" if not missing_files and not missing_dirs and not cargo_errors else "FAIL"
        
        self.validation_results["modules"]["state_mirror"] = {
            "status": status,
            "required_files": len(required_files),
            "missing_files": len(missing_files),
            "required_dirs": len(required_dirs),
            "missing_dirs": len(missing_dirs),
            "wasm_files": len(wasm_files),
            "cargo_errors": len(cargo_errors),
            "missing_files_list": missing_files,
            "missing_dirs_list": missing_dirs,
            "cargo_errors_list": cargo_errors
        }
        
        if cargo_errors:
            self.validation_results["errors"].extend(cargo_errors)
        
        return status == "PASS"
    
    def validate_swap_simulator(self) -> bool:
        """Validate swap simulator module"""
        print("Validating swap simulator...")
        
        module_path = self.project_root / "swap_simulator"
        required_files = [
            "main.go",
            "go.mod",
            "swap_simulator_test.go"
        ]
        
        missing_files = []
        
        for file_name in required_files:
            file_path = module_path / file_name
            if not file_path.exists():
                missing_files.append(file_name)
        
        # Validate Go module
        go_mod_errors = []
        go_mod_file = module_path / "go.mod"
        if go_mod_file.exists():
            try:
                with open(go_mod_file, 'r') as f:
                    content = f.read()
                    if "github.com/gorilla/mux" not in content:
                        go_mod_errors.append("Missing gorilla/mux dependency")
                    if "github.com/shopspring/decimal" not in content:
                        go_mod_errors.append("Missing shopspring/decimal dependency")
                    if "github.com/stretchr/testify" not in content:
                        go_mod_errors.append("Missing stretchr/testify dependency")
            except Exception as e:
                go_mod_errors.append(f"go.mod parse error: {e}")
        
        # Check for test coverage
        test_files = list(module_path.glob("*_test.go"))
        
        status = "PASS" if not missing_files and not go_mod_errors else "FAIL"
        
        self.validation_results["modules"]["swap_simulator"] = {
            "status": status,
            "required_files": len(required_files),
            "missing_files": len(missing_files),
            "test_files": len(test_files),
            "go_mod_errors": len(go_mod_errors),
            "missing_files_list": missing_files,
            "go_mod_errors_list": go_mod_errors
        }
        
        if go_mod_errors:
            self.validation_results["errors"].extend(go_mod_errors)
        
        return status == "PASS"
    
    def validate_data_flow(self) -> bool:
        """Validate data flow between modules"""
        print("Validating data flow...")
        
        # Check for data flow interfaces
        data_flow_issues = []
        
        # Consensus Ingestor -> State Mirror
        consensus_output = self.project_root / "consensus_ingestor" / "main.py"
        state_mirror_input = self.project_root / "state_mirror" / "src" / "main.rs"
        
        if consensus_output.exists() and state_mirror_input.exists():
            # Check if consensus ingestor can output data for state mirror
            with open(consensus_output, 'r') as f:
                consensus_content = f.read()
                if "export_state" not in consensus_content and "json" not in consensus_content:
                    data_flow_issues.append("Consensus ingestor may not export data for state mirror")
        
        # State Mirror -> Swap Simulator
        if state_mirror_input.exists():
            with open(state_mirror_input, 'r') as f:
                state_mirror_content = f.read()
                if "export" not in state_mirror_content and "json" not in state_mirror_content:
                    data_flow_issues.append("State mirror may not export data for swap simulator")
        
        # Check for integration tests
        integration_tests = self.project_root / "integration_tests"
        if not integration_tests.exists():
            data_flow_issues.append("Missing integration tests directory")
        
        status = "PASS" if not data_flow_issues else "WARN"
        
        self.validation_results["data_flow"] = {
            "status": status,
            "issues": len(data_flow_issues),
            "issues_list": data_flow_issues
        }
        
        if data_flow_issues:
            self.validation_results["warnings"].extend(data_flow_issues)
        
        return status in ["PASS", "WARN"]
    
    def validate_interfaces(self) -> bool:
        """Validate module interfaces"""
        print("Validating module interfaces...")
        
        interface_issues = []
        
        # Check for consistent data structures
        # UniversalToken should be consistent across modules
        
        # Check consensus ingestor exports
        consensus_file = self.project_root / "consensus_ingestor" / "block_parser.py"
        if consensus_file.exists():
            with open(consensus_file, 'r') as f:
                content = f.read()
                if "UniversalToken" not in content:
                    interface_issues.append("Consensus ingestor missing UniversalToken definition")
        
        # Check state mirror imports
        state_mirror_file = self.project_root / "state_mirror" / "src" / "lib.rs"
        if state_mirror_file.exists():
            with open(state_mirror_file, 'r') as f:
                content = f.read()
                if "UniversalToken" not in content:
                    interface_issues.append("State mirror missing UniversalToken definition")
        
        # Check swap simulator imports
        swap_simulator_file = self.project_root / "swap_simulator" / "main.go"
        if swap_simulator_file.exists():
            with open(swap_simulator_file, 'r') as f:
                content = f.read()
                if "UniversalToken" not in content:
                    interface_issues.append("Swap simulator missing UniversalToken definition")
        
        status = "PASS" if not interface_issues else "WARN"
        
        self.validation_results["interfaces"] = {
            "status": status,
            "issues": len(interface_issues),
            "issues_list": interface_issues
        }
        
        if interface_issues:
            self.validation_results["warnings"].extend(interface_issues)
        
        return status in ["PASS", "WARN"]
    
    def validate_testing_coverage(self) -> bool:
        """Validate testing coverage across modules"""
        print("Validating testing coverage...")
        
        coverage_issues = []
        
        # Check consensus ingestor tests
        consensus_tests = self.project_root / "consensus_ingestor" / "tests"
        if consensus_tests.exists():
            test_files = list(consensus_tests.glob("test_*.py"))
            if len(test_files) < 2:
                coverage_issues.append("Consensus ingestor has insufficient test files")
        else:
            coverage_issues.append("Consensus ingestor missing tests directory")
        
        # Check state mirror tests
        state_mirror_tests = self.project_root / "state_mirror" / "tests"
        if state_mirror_tests.exists():
            test_files = list(state_mirror_tests.glob("*.rs"))
            if len(test_files) < 1:
                coverage_issues.append("State mirror has insufficient test files")
        else:
            coverage_issues.append("State mirror missing tests directory")
        
        # Check swap simulator tests
        swap_simulator_tests = list((self.project_root / "swap_simulator").glob("*_test.go"))
        if len(swap_simulator_tests) < 1:
            coverage_issues.append("Swap simulator has insufficient test files")
        
        # Check integration tests
        integration_tests = self.project_root / "integration_tests"
        if not integration_tests.exists():
            coverage_issues.append("Missing integration tests")
        
        status = "PASS" if not coverage_issues else "WARN"
        
        self.validation_results["testing_coverage"] = {
            "status": status,
            "issues": len(coverage_issues),
            "issues_list": coverage_issues
        }
        
        if coverage_issues:
            self.validation_results["warnings"].extend(coverage_issues)
        
        return status in ["PASS", "WARN"]
    
    def validate_documentation(self) -> bool:
        """Validate documentation completeness"""
        print("Validating documentation...")
        
        doc_issues = []
        
        # Check README
        readme_file = self.project_root / "README.md"
        if readme_file.exists():
            with open(readme_file, 'r') as f:
                content = f.read()
                if "Architecture" not in content:
                    doc_issues.append("README missing architecture section")
                if "Quick Start" not in content:
                    doc_issues.append("README missing quick start section")
        else:
            doc_issues.append("Missing README.md")
        
        # Check Makefile
        makefile = self.project_root / "Makefile"
        if not makefile.exists():
            doc_issues.append("Missing Makefile")
        
        # Check for module-specific documentation
        for module in ["consensus_ingestor", "state_mirror", "swap_simulator"]:
            module_docs = self.project_root / module / "README.md"
            if not module_docs.exists():
                doc_issues.append(f"Missing {module} documentation")
        
        status = "PASS" if not doc_issues else "WARN"
        
        self.validation_results["documentation"] = {
            "status": status,
            "issues": len(doc_issues),
            "issues_list": doc_issues
        }
        
        if doc_issues:
            self.validation_results["warnings"].extend(doc_issues)
        
        return status in ["PASS", "WARN"]
    
    def run_validation(self) -> bool:
        """Run complete architecture validation"""
        print("Starting Ledgus architecture validation...")
        
        from datetime import datetime
        self.validation_results["timestamp"] = datetime.now().isoformat()
        
        # Run all validations
        validations = [
            self.validate_project_structure(),
            self.validate_consensus_ingestor(),
            self.validate_state_mirror(),
            self.validate_swap_simulator(),
            self.validate_data_flow(),
            self.validate_interfaces(),
            self.validate_testing_coverage(),
            self.validate_documentation()
        ]
        
        # Determine overall status
        if any(not v for v in validations):
            self.validation_results["overall_status"] = "FAIL"
        elif self.validation_results["warnings"]:
            self.validation_results["overall_status"] = "WARN"
        else:
            self.validation_results["overall_status"] = "PASS"
        
        return self.validation_results["overall_status"] in ["PASS", "WARN"]
    
    def generate_report(self):
        """Generate validation report"""
        # Generate JSON report
        with open(self.project_root / "architecture_validation.json", "w") as f:
            json.dump(self.validation_results, f, indent=2)
        
        # Generate summary
        print("\n" + "="*60)
        print("ARCHITECTURE VALIDATION SUMMARY")
        print("="*60)
        print(f"Overall Status: {self.validation_results['overall_status']}")
        print(f"Errors: {len(self.validation_results['errors'])}")
        print(f"Warnings: {len(self.validation_results['warnings'])}")
        
        if self.validation_results["errors"]:
            print("\nERRORS:")
            for error in self.validation_results["errors"]:
                print(f"  - {error}")
        
        if self.validation_results["warnings"]:
            print("\nWARNINGS:")
            for warning in self.validation_results["warnings"]:
                print(f"  - {warning}")
        
        print(f"\nDetailed report saved to: {self.project_root / 'architecture_validation.json'}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate Ledgus architecture")
    parser.add_argument("--project-root", default=".", help="Project root directory")
    
    args = parser.parse_args()
    
    validator = ArchitectureValidator(args.project_root)
    success = validator.run_validation()
    validator.generate_report()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
