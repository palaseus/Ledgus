"""
Snapshot Comparison Tool

Deterministic diff tool for comparing canonical snapshots and reporting
bitwise differences and field-level diffs in deterministic order.
"""

import json
import hashlib
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path
import argparse
import sys

class SnapshotComparator:
    """Deterministic snapshot comparator."""
    
    def __init__(self):
        self.differences = []
        self.field_diffs = []
    
    def compare_snapshots(self, snapshot1_path: str, snapshot2_path: str) -> Dict[str, Any]:
        """Compare two canonical snapshots and report differences."""
        print(f"🔍 Comparing snapshots:")
        print(f"   Snapshot 1: {snapshot1_path}")
        print(f"   Snapshot 2: {snapshot2_path}")
        
        # Load snapshots
        try:
            with open(snapshot1_path, 'r') as f:
                snapshot1 = json.load(f)
        except FileNotFoundError:
            return {"error": f"Snapshot 1 not found: {snapshot1_path}"}
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON in snapshot 1: {e}"}
        
        try:
            with open(snapshot2_path, 'r') as f:
                snapshot2 = json.load(f)
        except FileNotFoundError:
            return {"error": f"Snapshot 2 not found: {snapshot2_path}"}
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON in snapshot 2: {e}"}
        
        # Compare snapshots
        self._compare_recursive(snapshot1, snapshot2, "")
        
        # Generate report
        report = {
            "snapshot1_path": snapshot1_path,
            "snapshot2_path": snapshot2_path,
            "identical": len(self.differences) == 0,
            "total_differences": len(self.differences),
            "differences": self.differences,
            "field_diffs": self.field_diffs
        }
        
        return report
    
    def _compare_recursive(self, obj1: Any, obj2: Any, path: str):
        """Recursively compare objects and record differences."""
        if type(obj1) != type(obj2):
            self.differences.append({
                "path": path,
                "type": "type_mismatch",
                "value1": str(type(obj1)),
                "value2": str(type(obj2))
            })
            return
        
        if isinstance(obj1, dict):
            self._compare_dicts(obj1, obj2, path)
        elif isinstance(obj1, list):
            self._compare_lists(obj1, obj2, path)
        elif isinstance(obj1, (str, int, float, bool)) or obj1 is None:
            if obj1 != obj2:
                self.differences.append({
                    "path": path,
                    "type": "value_mismatch",
                    "value1": obj1,
                    "value2": obj2
                })
        else:
            # Handle other types
            if str(obj1) != str(obj2):
                self.differences.append({
                    "path": path,
                    "type": "string_mismatch",
                    "value1": str(obj1),
                    "value2": str(obj2)
                })
    
    def _compare_dicts(self, dict1: Dict[str, Any], dict2: Dict[str, Any], path: str):
        """Compare dictionaries with deterministic key ordering."""
        all_keys = sorted(set(dict1.keys()) | set(dict2.keys()))
        
        for key in all_keys:
            new_path = f"{path}.{key}" if path else key
            
            if key not in dict1:
                self.differences.append({
                    "path": new_path,
                    "type": "missing_in_snapshot1",
                    "value2": dict2[key]
                })
            elif key not in dict2:
                self.differences.append({
                    "path": new_path,
                    "type": "missing_in_snapshot2",
                    "value1": dict1[key]
                })
            else:
                self._compare_recursive(dict1[key], dict2[key], new_path)
    
    def _compare_lists(self, list1: List[Any], list2: List[Any], path: str):
        """Compare lists with deterministic ordering."""
        if len(list1) != len(list2):
            self.differences.append({
                "path": path,
                "type": "length_mismatch",
                "value1": len(list1),
                "value2": len(list2)
            })
            return
        
        for i, (item1, item2) in enumerate(zip(list1, list2)):
            new_path = f"{path}[{i}]"
            self._compare_recursive(item1, item2, new_path)
    
    def generate_report(self, report: Dict[str, Any]) -> str:
        """Generate human-readable comparison report."""
        lines = []
        lines.append("=" * 80)
        lines.append("CANONICAL SNAPSHOT COMPARISON REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        lines.append(f"Snapshot 1: {report['snapshot1_path']}")
        lines.append(f"Snapshot 2: {report['snapshot2_path']}")
        lines.append("")
        
        if report["identical"]:
            lines.append("✅ SNAPSHOTS ARE IDENTICAL")
            lines.append("   No differences detected.")
        else:
            lines.append("❌ SNAPSHOTS DIFFER")
            lines.append(f"   Total differences: {report['total_differences']}")
            lines.append("")
            
            # Group differences by type
            by_type = {}
            for diff in report["differences"]:
                diff_type = diff["type"]
                if diff_type not in by_type:
                    by_type[diff_type] = []
                by_type[diff_type].append(diff)
            
            # Report differences by type
            for diff_type, diffs in by_type.items():
                lines.append(f"📊 {diff_type.upper()} DIFFERENCES ({len(diffs)}):")
                for diff in diffs:
                    lines.append(f"   Path: {diff['path']}")
                    if "value1" in diff:
                        lines.append(f"   Snapshot 1: {diff['value1']}")
                    if "value2" in diff:
                        lines.append(f"   Snapshot 2: {diff['value2']}")
                    lines.append("")
        
        lines.append("=" * 80)
        return "\n".join(lines)
    
    def compute_hash(self, snapshot_path: str) -> str:
        """Compute SHA256 hash of snapshot file."""
        try:
            with open(snapshot_path, 'rb') as f:
                content = f.read()
            return hashlib.sha256(content).hexdigest()
        except FileNotFoundError:
            return "FILE_NOT_FOUND"
        except Exception as e:
            return f"ERROR: {e}"

def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description="Compare canonical snapshots")
    parser.add_argument("snapshot1", help="Path to first snapshot")
    parser.add_argument("snapshot2", help="Path to second snapshot")
    parser.add_argument("--output", "-o", help="Output file for report")
    parser.add_argument("--hash", action="store_true", help="Show file hashes")
    
    args = parser.parse_args()
    
    comparator = SnapshotComparator()
    
    # Compare snapshots
    report = comparator.compare_snapshots(args.snapshot1, args.snapshot2)
    
    # Generate report
    report_text = comparator.generate_report(report)
    
    # Add hash information if requested
    if args.hash:
        hash1 = comparator.compute_hash(args.snapshot1)
        hash2 = comparator.compute_hash(args.snapshot2)
        report_text += f"\n\nFILE HASHES:\n"
        report_text += f"Snapshot 1: {hash1}\n"
        report_text += f"Snapshot 2: {hash2}\n"
        report_text += f"Hash match: {hash1 == hash2}\n"
    
    # Output report
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report_text)
        print(f"Report written to: {args.output}")
    else:
        print(report_text)
    
    # Exit with appropriate code
    if report.get("identical", False):
        sys.exit(0)  # Success
    else:
        sys.exit(1)  # Differences found

if __name__ == "__main__":
    main()
