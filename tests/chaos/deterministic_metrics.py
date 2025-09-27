#!/usr/bin/env python3
"""
Deterministic Metrics & Reporting System for Ledgus v6 Chaos Testing
Provides deterministic metrics collection, analysis, and reporting
"""

import asyncio
import time
import json
import hashlib
import logging
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
# import seaborn as sns  # Optional dependency
from collections import defaultdict, deque

class MetricType(Enum):
    """Types of metrics that can be collected."""
    SYSTEM_HEALTH = "system_health"
    PERFORMANCE = "performance"
    SECURITY = "security"
    ECONOMIC = "economic"
    COORDINATION = "coordination"
    RECOVERY = "recovery"
    DETERMINISM = "determinism"

class MetricSeverity(Enum):
    """Severity levels for metrics."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class MetricDataPoint:
    """Represents a single metric data point."""
    metric_id: str
    metric_type: MetricType
    value: float
    timestamp: float
    node_id: Optional[str]
    context: Dict[str, Any]
    severity: MetricSeverity
    
    def to_dict(self):
        return asdict(self)

@dataclass
class MetricAggregation:
    """Represents aggregated metric data."""
    metric_id: str
    metric_type: MetricType
    count: int
    sum_value: float
    mean_value: float
    min_value: float
    max_value: float
    std_dev: float
    percentiles: Dict[str, float]
    time_range: Tuple[float, float]
    
    def to_dict(self):
        return asdict(self)

@dataclass
class DeterministicReport:
    """Deterministic test report with verifiable hashes."""
    report_id: str
    test_id: str
    test_name: str
    start_time: float
    end_time: float
    duration: float
    seed: int
    metrics: Dict[str, MetricAggregation]
    events: List[Dict[str, Any]]
    final_state: Dict[str, Any]
    state_hash: str
    metrics_hash: str
    events_hash: str
    report_hash: str
    timestamp: float
    
    def generate_verification_hash(self) -> str:
        """Generate verification hash for the entire report."""
        content = {
            "report_id": self.report_id,
            "test_id": self.test_id,
            "seed": self.seed,
            "metrics": {k: v.to_dict() for k, v in self.metrics.items()},
            "events": self.events,
            "final_state": self.final_state
        }
        content_str = json.dumps(content, sort_keys=True)
        return hashlib.sha256(content_str.encode()).hexdigest()

class DeterministicMetricsCollector:
    """Collects and processes deterministic metrics."""
    
    def __init__(self, test_id: str, seed: Optional[int] = None):
        self.test_id = test_id
        self.seed = seed or int(time.time())
        self.metrics: Dict[str, List[MetricDataPoint]] = defaultdict(list)
        self.events: List[Dict[str, Any]] = []
        self.start_time = time.time()
        self.logger = logging.getLogger(f"metrics_collector_{test_id}")
        
    def record_metric(self, metric_id: str, metric_type: MetricType, value: float, 
                     node_id: Optional[str] = None, context: Optional[Dict[str, Any]] = None,
                     severity: MetricSeverity = MetricSeverity.LOW):
        """Record a metric data point."""
        data_point = MetricDataPoint(
            metric_id=metric_id,
            metric_type=metric_type,
            value=value,
            timestamp=time.time(),
            node_id=node_id,
            context=context or {},
            severity=severity
        )
        
        self.metrics[metric_id].append(data_point)
        self.logger.debug(f"Recorded metric {metric_id}: {value}")
    
    def record_event(self, event_type: str, event_data: Dict[str, Any]):
        """Record an event."""
        event = {
            "event_type": event_type,
            "timestamp": time.time(),
            "test_id": self.test_id,
            "data": event_data
        }
        
        self.events.append(event)
        self.logger.debug(f"Recorded event {event_type}")
    
    def get_metric_aggregation(self, metric_id: str) -> Optional[MetricAggregation]:
        """Get aggregated data for a metric."""
        if metric_id not in self.metrics or not self.metrics[metric_id]:
            return None
        
        data_points = self.metrics[metric_id]
        values = [dp.value for dp in data_points]
        timestamps = [dp.timestamp for dp in data_points]
        
        aggregation = MetricAggregation(
            metric_id=metric_id,
            metric_type=data_points[0].metric_type,
            count=len(data_points),
            sum_value=sum(values),
            mean_value=np.mean(values),
            min_value=np.min(values),
            max_value=np.max(values),
            std_dev=np.std(values),
            percentiles={
                "p25": np.percentile(values, 25),
                "p50": np.percentile(values, 50),
                "p75": np.percentile(values, 75),
                "p90": np.percentile(values, 90),
                "p95": np.percentile(values, 95),
                "p99": np.percentile(values, 99)
            },
            time_range=(min(timestamps), max(timestamps))
        )
        
        return aggregation
    
    def get_all_aggregations(self) -> Dict[str, MetricAggregation]:
        """Get aggregations for all metrics."""
        aggregations = {}
        for metric_id in self.metrics:
            aggregation = self.get_metric_aggregation(metric_id)
            if aggregation:
                aggregations[metric_id] = aggregation
        return aggregations
    
    def detect_anomalies(self, metric_id: str, threshold: float = 2.0) -> List[MetricDataPoint]:
        """Detect anomalies in a metric using statistical methods."""
        if metric_id not in self.metrics:
            return []
        
        data_points = self.metrics[metric_id]
        values = [dp.value for dp in data_points]
        
        if len(values) < 3:
            return []
        
        mean_value = np.mean(values)
        std_value = np.std(values)
        
        anomalies = []
        for dp in data_points:
            z_score = abs(dp.value - mean_value) / std_value if std_value > 0 else 0
            if z_score > threshold:
                anomalies.append(dp)
        
        return anomalies
    
    def calculate_determinism_score(self) -> float:
        """Calculate overall determinism score for the test."""
        # Check for non-deterministic behavior
        determinism_issues = 0
        total_checks = 0
        
        # Check for random values in metrics
        for metric_id, data_points in self.metrics.items():
            if len(data_points) < 2:
                continue
            
            values = [dp.value for dp in data_points]
            
            # Check for unexpected randomness
            if len(set(values)) > len(values) * 0.8:  # Too much variation
                determinism_issues += 1
            total_checks += 1
        
        # Check for timing inconsistencies
        for event in self.events:
            if "timestamp" in event:
                # Check for reasonable timing
                if event["timestamp"] < self.start_time:
                    determinism_issues += 1
                total_checks += 1
        
        determinism_score = 1.0 - (determinism_issues / total_checks) if total_checks > 0 else 1.0
        return max(0.0, determinism_score)
    
    def generate_report(self, test_name: str, final_state: Dict[str, Any]) -> DeterministicReport:
        """Generate a deterministic report."""
        end_time = time.time()
        duration = end_time - self.start_time
        
        # Get all metric aggregations
        metrics = self.get_all_aggregations()
        
        # Generate hashes
        state_hash = hashlib.sha256(json.dumps(final_state, sort_keys=True).encode()).hexdigest()
        
        metrics_content = {k: v.to_dict() for k, v in metrics.items()}
        metrics_hash = hashlib.sha256(json.dumps(metrics_content, sort_keys=True).encode()).hexdigest()
        
        events_hash = hashlib.sha256(json.dumps(self.events, sort_keys=True).encode()).hexdigest()
        
        report = DeterministicReport(
            report_id=f"report_{int(time.time())}",
            test_id=self.test_id,
            test_name=test_name,
            start_time=self.start_time,
            end_time=end_time,
            duration=duration,
            seed=self.seed,
            metrics=metrics,
            events=self.events,
            final_state=final_state,
            state_hash=state_hash,
            metrics_hash=metrics_hash,
            events_hash=events_hash,
            report_hash="",  # Will be calculated
            timestamp=time.time()
        )
        
        # Calculate report hash
        report.report_hash = report.generate_verification_hash()
        
        return report

class MetricsAnalyzer:
    """Analyzes collected metrics for insights and patterns."""
    
    def __init__(self):
        self.logger = logging.getLogger("metrics_analyzer")
    
    def analyze_system_health(self, metrics: Dict[str, MetricAggregation]) -> Dict[str, Any]:
        """Analyze system health metrics."""
        health_metrics = {k: v for k, v in metrics.items() 
                         if v.metric_type == MetricType.SYSTEM_HEALTH}
        
        if not health_metrics:
            return {"status": "no_data", "score": 0.0}
        
        # Calculate overall health score
        health_scores = [v.mean_value for v in health_metrics.values()]
        overall_health = np.mean(health_scores)
        
        # Analyze trends
        trends = {}
        for metric_id, aggregation in health_metrics.items():
            if aggregation.count > 1:
                # Simple trend analysis
                trend = "stable"
                if aggregation.std_dev > aggregation.mean_value * 0.2:
                    trend = "volatile"
                elif aggregation.mean_value < 0.5:
                    trend = "degraded"
                trends[metric_id] = trend
        
        return {
            "status": "healthy" if overall_health > 0.8 else "degraded" if overall_health > 0.5 else "unhealthy",
            "score": overall_health,
            "trends": trends,
            "metric_count": len(health_metrics)
        }
    
    def analyze_performance(self, metrics: Dict[str, MetricAggregation]) -> Dict[str, Any]:
        """Analyze performance metrics."""
        perf_metrics = {k: v for k, v in metrics.items() 
                       if v.metric_type == MetricType.PERFORMANCE}
        
        if not perf_metrics:
            return {"status": "no_data", "score": 0.0}
        
        # Calculate performance score
        perf_scores = []
        for aggregation in perf_metrics.values():
            # Normalize performance metrics (higher is better)
            normalized_score = min(1.0, aggregation.mean_value / 100.0)
            perf_scores.append(normalized_score)
        
        overall_performance = np.mean(perf_scores)
        
        # Identify bottlenecks
        bottlenecks = []
        for metric_id, aggregation in perf_metrics.items():
            if aggregation.mean_value > aggregation.percentiles["p95"]:
                bottlenecks.append({
                    "metric": metric_id,
                    "value": aggregation.mean_value,
                    "threshold": aggregation.percentiles["p95"]
                })
        
        return {
            "status": "good" if overall_performance > 0.8 else "fair" if overall_performance > 0.6 else "poor",
            "score": overall_performance,
            "bottlenecks": bottlenecks,
            "metric_count": len(perf_metrics)
        }
    
    def analyze_security(self, metrics: Dict[str, MetricAggregation]) -> Dict[str, Any]:
        """Analyze security metrics."""
        security_metrics = {k: v for k, v in metrics.items() 
                           if v.metric_type == MetricType.SECURITY}
        
        if not security_metrics:
            return {"status": "no_data", "score": 0.0}
        
        # Calculate security score
        security_scores = []
        for aggregation in security_metrics.values():
            # For security, lower values are often better (e.g., attack attempts)
            normalized_score = max(0.0, 1.0 - aggregation.mean_value)
            security_scores.append(normalized_score)
        
        overall_security = np.mean(security_scores)
        
        # Identify security issues
        security_issues = []
        for metric_id, aggregation in security_metrics.items():
            if aggregation.mean_value > 0.1:  # Threshold for security issues
                security_issues.append({
                    "metric": metric_id,
                    "value": aggregation.mean_value,
                    "severity": "high" if aggregation.mean_value > 0.5 else "medium"
                })
        
        return {
            "status": "secure" if overall_security > 0.8 else "vulnerable" if overall_security > 0.5 else "compromised",
            "score": overall_security,
            "issues": security_issues,
            "metric_count": len(security_metrics)
        }
    
    def analyze_economic_metrics(self, metrics: Dict[str, MetricAggregation]) -> Dict[str, Any]:
        """Analyze economic metrics."""
        economic_metrics = {k: v for k, v in metrics.items() 
                           if v.metric_type == MetricType.ECONOMIC}
        
        if not economic_metrics:
            return {"status": "no_data", "score": 0.0}
        
        # Calculate economic health
        economic_scores = []
        for aggregation in economic_metrics.values():
            # Normalize economic metrics
            normalized_score = min(1.0, aggregation.mean_value / 100.0)
            economic_scores.append(normalized_score)
        
        overall_economic = np.mean(economic_scores)
        
        # Analyze economic stability
        stability_issues = []
        for metric_id, aggregation in economic_metrics.items():
            if aggregation.std_dev > aggregation.mean_value * 0.3:
                stability_issues.append({
                    "metric": metric_id,
                    "volatility": aggregation.std_dev / aggregation.mean_value,
                    "severity": "high" if aggregation.std_dev > aggregation.mean_value * 0.5 else "medium"
                })
        
        return {
            "status": "stable" if overall_economic > 0.8 else "volatile" if overall_economic > 0.5 else "unstable",
            "score": overall_economic,
            "stability_issues": stability_issues,
            "metric_count": len(economic_metrics)
        }
    
    def generate_comprehensive_analysis(self, metrics: Dict[str, MetricAggregation]) -> Dict[str, Any]:
        """Generate comprehensive analysis of all metrics."""
        analysis = {
            "system_health": self.analyze_system_health(metrics),
            "performance": self.analyze_performance(metrics),
            "security": self.analyze_security(metrics),
            "economic": self.analyze_economic_metrics(metrics),
            "overall_score": 0.0,
            "recommendations": []
        }
        
        # Calculate overall score
        scores = []
        for category in ["system_health", "performance", "security", "economic"]:
            if analysis[category]["score"] > 0:
                scores.append(analysis[category]["score"])
        
        if scores:
            analysis["overall_score"] = np.mean(scores)
        
        # Generate recommendations
        recommendations = []
        
        if analysis["system_health"]["score"] < 0.7:
            recommendations.append("Improve system health monitoring and recovery mechanisms")
        
        if analysis["performance"]["score"] < 0.7:
            recommendations.append("Optimize performance bottlenecks and resource allocation")
        
        if analysis["security"]["score"] < 0.7:
            recommendations.append("Strengthen security measures and threat detection")
        
        if analysis["economic"]["score"] < 0.7:
            recommendations.append("Improve economic stability and risk management")
        
        analysis["recommendations"] = recommendations
        
        return analysis

class ReportGenerator:
    """Generates comprehensive reports from test data."""
    
    def __init__(self, output_dir: str = "/tmp/ledgus_chaos_reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger("report_generator")
    
    def generate_html_report(self, report: DeterministicReport, 
                           analysis: Dict[str, Any]) -> str:
        """Generate HTML report."""
        report_file = self.output_dir / f"report_{report.report_id}.html"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Ledgus v6 Chaos Test Report - {report.test_name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .metric {{ margin: 10px 0; padding: 10px; background-color: #f9f9f9; }}
                .score {{ font-weight: bold; color: #2e7d32; }}
                .recommendation {{ background-color: #fff3cd; padding: 10px; margin: 5px 0; border-radius: 3px; }}
                .hash {{ font-family: monospace; background-color: #f5f5f5; padding: 5px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Ledgus v6 Chaos Test Report</h1>
                <h2>{report.test_name}</h2>
                <p><strong>Test ID:</strong> {report.test_id}</p>
                <p><strong>Duration:</strong> {report.duration:.2f} seconds</p>
                <p><strong>Seed:</strong> {report.seed}</p>
                <p><strong>Generated:</strong> {datetime.fromtimestamp(report.timestamp)}</p>
            </div>
            
            <div class="section">
                <h3>Overall Analysis</h3>
                <p><strong>Overall Score:</strong> <span class="score">{analysis['overall_score']:.2f}</span></p>
                <p><strong>System Health:</strong> {analysis['system_health']['status']} ({analysis['system_health']['score']:.2f})</p>
                <p><strong>Performance:</strong> {analysis['performance']['status']} ({analysis['performance']['score']:.2f})</p>
                <p><strong>Security:</strong> {analysis['security']['status']} ({analysis['security']['score']:.2f})</p>
                <p><strong>Economic:</strong> {analysis['economic']['status']} ({analysis['economic']['score']:.2f})</p>
            </div>
            
            <div class="section">
                <h3>Metrics Summary</h3>
                <p><strong>Total Metrics:</strong> {len(report.metrics)}</p>
                <p><strong>Total Events:</strong> {len(report.events)}</p>
            </div>
            
            <div class="section">
                <h3>Detailed Metrics</h3>
        """
        
        for metric_id, aggregation in report.metrics.items():
            html_content += f"""
                <div class="metric">
                    <h4>{metric_id}</h4>
                    <p><strong>Type:</strong> {aggregation.metric_type.value}</p>
                    <p><strong>Count:</strong> {aggregation.count}</p>
                    <p><strong>Mean:</strong> {aggregation.mean_value:.4f}</p>
                    <p><strong>Std Dev:</strong> {aggregation.std_dev:.4f}</p>
                    <p><strong>Min:</strong> {aggregation.min_value:.4f}</p>
                    <p><strong>Max:</strong> {aggregation.max_value:.4f}</p>
                </div>
            """
        
        html_content += """
            </div>
            
            <div class="section">
                <h3>Recommendations</h3>
        """
        
        for recommendation in analysis.get("recommendations", []):
            html_content += f'<div class="recommendation">{recommendation}</div>'
        
        html_content += """
            </div>
            
            <div class="section">
                <h3>Verification Hashes</h3>
                <p><strong>State Hash:</strong> <span class="hash">{report.state_hash}</span></p>
                <p><strong>Metrics Hash:</strong> <span class="hash">{report.metrics_hash}</span></p>
                <p><strong>Events Hash:</strong> <span class="hash">{report.events_hash}</span></p>
                <p><strong>Report Hash:</strong> <span class="hash">{report.report_hash}</span></p>
            </div>
        </body>
        </html>
        """.format(**report.__dict__)
        
        with open(report_file, 'w') as f:
            f.write(html_content)
        
        self.logger.info(f"Generated HTML report: {report_file}")
        return str(report_file)
    
    def generate_json_report(self, report: DeterministicReport) -> str:
        """Generate JSON report."""
        report_file = self.output_dir / f"report_{report.report_id}.json"
        
        report_data = {
            "report_id": report.report_id,
            "test_id": report.test_id,
            "test_name": report.test_name,
            "start_time": report.start_time,
            "end_time": report.end_time,
            "duration": report.duration,
            "seed": report.seed,
            "metrics": {k: v.to_dict() for k, v in report.metrics.items()},
            "events": report.events,
            "final_state": report.final_state,
            "state_hash": report.state_hash,
            "metrics_hash": report.metrics_hash,
            "events_hash": report.events_hash,
            "report_hash": report.report_hash,
            "timestamp": report.timestamp
        }
        
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        self.logger.info(f"Generated JSON report: {report_file}")
        return str(report_file)
    
    def generate_csv_metrics(self, report: DeterministicReport) -> str:
        """Generate CSV file with metrics data."""
        csv_file = self.output_dir / f"metrics_{report.report_id}.csv"
        
        # Prepare data for CSV
        csv_data = []
        for metric_id, aggregation in report.metrics.items():
            csv_data.append({
                "metric_id": metric_id,
                "metric_type": aggregation.metric_type.value,
                "count": aggregation.count,
                "sum_value": aggregation.sum_value,
                "mean_value": aggregation.mean_value,
                "min_value": aggregation.min_value,
                "max_value": aggregation.max_value,
                "std_dev": aggregation.std_dev,
                "p25": aggregation.percentiles["p25"],
                "p50": aggregation.percentiles["p50"],
                "p75": aggregation.percentiles["p75"],
                "p90": aggregation.percentiles["p90"],
                "p95": aggregation.percentiles["p95"],
                "p99": aggregation.percentiles["p99"]
            })
        
        # Create DataFrame and save to CSV
        df = pd.DataFrame(csv_data)
        df.to_csv(csv_file, index=False)
        
        self.logger.info(f"Generated CSV metrics: {csv_file}")
        return str(csv_file)

# Example usage
async def example_metrics_collection():
    """Example of metrics collection and reporting."""
    # Create metrics collector
    collector = DeterministicMetricsCollector("test_001", seed=42)
    
    # Record some metrics
    collector.record_metric("system_health", MetricType.SYSTEM_HEALTH, 0.95, "node_1")
    collector.record_metric("system_health", MetricType.SYSTEM_HEALTH, 0.92, "node_2")
    collector.record_metric("response_time", MetricType.PERFORMANCE, 150.0, "node_1")
    collector.record_metric("response_time", MetricType.PERFORMANCE, 180.0, "node_2")
    collector.record_metric("attack_attempts", MetricType.SECURITY, 0.05, "node_1")
    collector.record_metric("arbitrage_profit", MetricType.ECONOMIC, 2.5, "node_1")
    
    # Record some events
    collector.record_event("chaos_injection", {"type": "network_latency", "severity": 0.7})
    collector.record_event("recovery", {"type": "automatic_healing", "duration": 30.0})
    
    # Generate report
    final_state = {"nodes": {"node_1": "running", "node_2": "running"}, "health": 0.9}
    report = collector.generate_report("Chaos Test Example", final_state)
    
    # Analyze metrics
    analyzer = MetricsAnalyzer()
    analysis = analyzer.generate_comprehensive_analysis(report.metrics)
    
    # Generate reports
    generator = ReportGenerator()
    html_file = generator.generate_html_report(report, analysis)
    json_file = generator.generate_json_report(report)
    csv_file = generator.generate_csv_metrics(report)
    
    print(f"Generated reports:")
    print(f"  HTML: {html_file}")
    print(f"  JSON: {json_file}")
    print(f"  CSV: {csv_file}")
    print(f"  Report hash: {report.report_hash}")
    print(f"  Overall score: {analysis['overall_score']:.2f}")

class DeterministicMetricsReporter:
    """Deterministic metrics reporter for chaos testing."""
    
    def __init__(self, run_results: Dict[str, Any]):
        self.run_results = run_results
        self.global_run_hash = run_results.get("global_run_hash", "N/A")
        self.final_node_states = run_results.get("final_node_states", {})
        self.final_state_hashes = run_results.get("final_state_hashes", {})
        self.total_duration_s = run_results.get("total_duration_s", 0.0)
        self.run_logs = run_results.get("run_logs", [])
        print("[DeterministicMetricsReporter] Initialized.")

    def generate_deterministic_hash(self) -> str:
        """Returns the global deterministic hash for the entire run."""
        return self.global_run_hash

    def analyze_performance_metrics(self) -> Dict[str, Any]:
        """Analyzes various performance metrics from the run logs."""
        metrics = {
            "total_duration_s": self.total_duration_s,
            "num_cycles": len(self.run_logs),
            "node_recovery_times_s": {},
            "arbitrage_success_rate": 0.0,
            "governance_convergence_score": 0.0,
            "anomaly_count": 0,
            "healing_action_count": 0,
        }

        # Parse individual node logs for metrics
        all_node_logs = []
        for node_id, state in self.final_node_states.items():
            all_node_logs.extend(state.get("logs", []))
        
        # Sort logs by timestamp
        all_node_logs.sort(key=lambda x: x.get("timestamp", 0))

        node_status = {node_id: True for node_id in self.final_node_states.keys()}
        node_failure_start_time = {}

        for log_entry in all_node_logs:
            node_id = log_entry.get("node_id")
            level = log_entry.get("level")
            message = log_entry.get("message")
            timestamp = log_entry.get("timestamp")

            if level == "CHAOS" and "has failed (became inactive)" in message:
                if node_status.get(node_id, True):
                    node_status[node_id] = False
                    node_failure_start_time[node_id] = timestamp
                    metrics["anomaly_count"] += 1
            elif level == "CHAOS" and "has recovered (became active)" in message:
                if not node_status.get(node_id, False):
                    node_status[node_id] = True
                    if node_id in node_failure_start_time:
                        recovery_time_ms = timestamp - node_failure_start_time[node_id]
                        metrics["node_recovery_times_s"][node_id] = recovery_time_ms / 1000.0
                        metrics["healing_action_count"] += 1
                        del node_failure_start_time[node_id]
            elif level == "ADVERSARY":
                metrics["anomaly_count"] += 1
            elif level == "REPLAY_EVENT":
                metrics["anomaly_count"] += 1

        # Mock metrics for demonstration
        import random
        metrics["arbitrage_success_rate"] = random.uniform(0.7, 0.99)
        metrics["governance_convergence_score"] = random.uniform(0.8, 0.95)

        return metrics

    def generate_report(self, output_format: str = "text") -> str:
        """Generates a human-readable report of the chaos test run."""
        metrics = self.analyze_performance_metrics()
        report_lines = []

        report_lines.append("--- Ledgus v6 Chaos Test Report ---")
        report_lines.append(f"Run Timestamp: {time.ctime(self.run_logs[0]['timestamp'] / 1000) if self.run_logs else 'N/A'}")
        report_lines.append(f"Global Run Hash: {self.global_run_hash}")
        report_lines.append(f"Total Simulation Duration: {metrics['total_duration_s']:.2f} seconds")
        report_lines.append(f"Number of Cycles: {metrics['num_cycles']}")
        report_lines.append("\n--- Node Status & Hashes ---")
        for node_id, state_hash in self.final_state_hashes.items():
            report_lines.append(f"  Node {node_id} Final State Hash: {state_hash}")
        
        report_lines.append("\n--- Performance Metrics ---")
        report_lines.append(f"  Total Anomalies/Events Detected: {metrics['anomaly_count']}")
        report_lines.append(f"  Total Healing Actions Initiated: {metrics['healing_action_count']}")
        report_lines.append(f"  Arbitrage Success Rate (Mock): {metrics['arbitrage_success_rate']:.2%}")
        report_lines.append(f"  Governance Convergence Score (Mock): {metrics['governance_convergence_score']:.2f}")
        
        if metrics["node_recovery_times_s"]:
            report_lines.append("\n--- Node Recovery Times ---")
            for node_id, recovery_time in metrics["node_recovery_times_s"].items():
                report_lines.append(f"  Node {node_id}: {recovery_time:.2f} seconds")
        else:
            report_lines.append("\n--- No Node Failures/Recoveries Detected ---")

        report_lines.append("\n--- Raw Run Logs (Excerpt) ---")
        for i, cycle_log in enumerate(self.run_logs):
            if i >= 5:
                report_lines.append(f"  ... (showing first 5 of {len(self.run_logs)} cycles) ...")
                break
            report_lines.append(f"  Cycle {cycle_log['cycle_id']}: {cycle_log['events']}")

        if output_format == "json":
            return json.dumps({
                "report_timestamp": time.time(),
                "global_run_hash": self.global_run_hash,
                "metrics": metrics,
                "final_state_hashes": self.final_state_hashes,
                "run_logs_summary": self.run_logs
            }, indent=2, default=str)
        
        return "\n".join(report_lines)

    def get_anomaly_detection_logs(self) -> List[Dict[str, Any]]:
        """Extracts logs related to anomalies and adversarial actions."""
        anomaly_logs = []
        for node_id, state in self.final_node_states.items():
            for log_entry in state.get("logs", []):
                if log_entry.get("level") in ["CHAOS", "ADVERSARY", "REPLAY_EVENT"]:
                    anomaly_logs.append(log_entry)
        return anomaly_logs

if __name__ == "__main__":
    asyncio.run(example_metrics_collection())
