import asyncio
import time
import uuid
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional, Deque, Tuple
import random
import json
import numpy as np

class SystemMetric:
    def __init__(self, metric_id: str, name: str, value: float, unit: str, 
                 category: str, timestamp: int, tags: Dict[str, str] = None):
        self.metric_id = metric_id
        self.name = name
        self.value = value
        self.unit = unit
        self.category = category  # "performance", "economic", "security", "governance"
        self.timestamp = timestamp
        self.tags = tags or {}
        self.anomaly_score: float = 0.0
        self.threshold_breach: bool = False

    def to_dict(self):
        return {
            "metric_id": self.metric_id,
            "name": self.name,
            "value": self.value,
            "unit": self.unit,
            "category": self.category,
            "timestamp": self.timestamp,
            "tags": self.tags,
            "anomaly_score": self.anomaly_score,
            "threshold_breach": self.threshold_breach,
        }

class Alert:
    def __init__(self, alert_id: str, severity: str, title: str, description: str,
                 metric_name: str, current_value: float, threshold_value: float,
                 node_id: str = None, chain_id: str = None):
        self.alert_id = alert_id
        self.severity = severity  # "low", "medium", "high", "critical"
        self.title = title
        self.description = description
        self.metric_name = metric_name
        self.current_value = current_value
        self.threshold_value = threshold_value
        self.node_id = node_id
        self.chain_id = chain_id
        self.created_at: int = int(time.time())
        self.status: str = "active"  # active, acknowledged, resolved
        self.resolved_at: Optional[int] = None

    def to_dict(self):
        return {
            "alert_id": self.alert_id,
            "severity": self.severity,
            "title": self.title,
            "description": self.description,
            "metric_name": self.metric_name,
            "current_value": self.current_value,
            "threshold_value": self.threshold_value,
            "node_id": self.node_id,
            "chain_id": self.chain_id,
            "created_at": self.created_at,
            "status": self.status,
            "resolved_at": self.resolved_at,
        }

class Dashboard:
    def __init__(self, dashboard_id: str, name: str, description: str, 
                 widgets: List[Dict[str, Any]], refresh_interval: int = 30):
        self.dashboard_id = dashboard_id
        self.name = name
        self.description = description
        self.widgets = widgets
        self.refresh_interval = refresh_interval
        self.created_at: int = int(time.time())
        self.last_updated: int = int(time.time())
        self.is_public: bool = False

    def to_dict(self):
        return {
            "dashboard_id": self.dashboard_id,
            "name": self.name,
            "description": self.description,
            "widgets": self.widgets,
            "refresh_interval": self.refresh_interval,
            "created_at": self.created_at,
            "last_updated": self.last_updated,
            "is_public": self.is_public,
        }

class AnomalyDetector:
    def __init__(self):
        self.anomaly_models: Dict[str, Dict[str, float]] = {}
        self.anomaly_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        print("[AnomalyDetector] Initialized.")

    async def detect_anomalies(self, metrics: List[SystemMetric]) -> List[Dict[str, Any]]:
        """Detects anomalies in system metrics using various detection algorithms."""
        anomalies = []
        
        for metric in metrics:
            # Statistical anomaly detection
            if metric.category == "performance":
                anomaly_score = await self._detect_performance_anomaly(metric)
            elif metric.category == "economic":
                anomaly_score = await self._detect_economic_anomaly(metric)
            elif metric.category == "security":
                anomaly_score = await self._detect_security_anomaly(metric)
            else:
                anomaly_score = await self._detect_general_anomaly(metric)
            
            metric.anomaly_score = anomaly_score
            
            if anomaly_score > 0.7:  # High anomaly score threshold
                anomaly = {
                    "anomaly_id": str(uuid.uuid4()),
                    "metric_id": metric.metric_id,
                    "metric_name": metric.name,
                    "anomaly_score": anomaly_score,
                    "current_value": metric.value,
                    "expected_range": self._get_expected_range(metric),
                    "detection_timestamp": int(time.time()),
                    "severity": "high" if anomaly_score > 0.9 else "medium"
                }
                anomalies.append(anomaly)
                self.anomaly_logs.append(anomaly)
        
        return anomalies

    async def _detect_performance_anomaly(self, metric: SystemMetric) -> float:
        """Detects performance-related anomalies."""
        await asyncio.sleep(0.01)  # Simulate detection time
        
        # Simulate anomaly detection based on metric type
        if "cpu" in metric.name.lower():
            return 0.9 if metric.value > 90 else 0.1
        elif "memory" in metric.name.lower():
            return 0.8 if metric.value > 85 else 0.1
        elif "latency" in metric.name.lower():
            return 0.7 if metric.value > 5.0 else 0.1
        else:
            return random.uniform(0.0, 0.3)

    async def _detect_economic_anomaly(self, metric: SystemMetric) -> float:
        """Detects economic-related anomalies."""
        await asyncio.sleep(0.01)
        
        if "tvl" in metric.name.lower():
            return 0.8 if metric.value < 100000 else 0.1
        elif "volume" in metric.name.lower():
            return 0.7 if metric.value < 10000 else 0.1
        elif "profit" in metric.name.lower():
            return 0.9 if metric.value < 0 else 0.1
        else:
            return random.uniform(0.0, 0.2)

    async def _detect_security_anomaly(self, metric: SystemMetric) -> float:
        """Detects security-related anomalies."""
        await asyncio.sleep(0.01)
        
        if "failed" in metric.name.lower():
            return 0.9 if metric.value > 10 else 0.1
        elif "error" in metric.name.lower():
            return 0.8 if metric.value > 5 else 0.1
        else:
            return random.uniform(0.0, 0.1)

    async def _detect_general_anomaly(self, metric: SystemMetric) -> float:
        """Detects general anomalies."""
        await asyncio.sleep(0.01)
        return random.uniform(0.0, 0.3)

    def _get_expected_range(self, metric: SystemMetric) -> Tuple[float, float]:
        """Gets expected range for a metric."""
        if "cpu" in metric.name.lower():
            return (0.0, 80.0)
        elif "memory" in metric.name.lower():
            return (0.0, 80.0)
        elif "latency" in metric.name.lower():
            return (0.0, 2.0)
        else:
            return (0.0, 100.0)

class AdaptiveIntelligence:
    def __init__(self):
        self.learning_models: Dict[str, Dict[str, Any]] = {}
        self.adaptation_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        print("[AdaptiveIntelligence] Initialized.")

    async def adapt_system_parameters(self, current_metrics: List[SystemMetric], 
                                    anomalies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Adapts system parameters based on current metrics and anomalies."""
        adaptations = []
        
        # Analyze anomalies to determine adaptations
        for anomaly in anomalies:
            if anomaly["severity"] == "high":
                adaptation = await self._create_high_severity_adaptation(anomaly)
                adaptations.append(adaptation)
            elif anomaly["severity"] == "medium":
                adaptation = await self._create_medium_severity_adaptation(anomaly)
                adaptations.append(adaptation)
        
        # Analyze metrics for proactive adaptations
        for metric in current_metrics:
            if metric.threshold_breach:
                adaptation = await self._create_threshold_adaptation(metric)
                adaptations.append(adaptation)
        
        adaptation_result = {
            "adaptation_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "adaptations": adaptations,
            "total_adaptations": len(adaptations)
        }
        
        self.adaptation_logs.append(adaptation_result)
        return adaptation_result

    async def _create_high_severity_adaptation(self, anomaly: Dict[str, Any]) -> Dict[str, Any]:
        """Creates high severity adaptations."""
        await asyncio.sleep(0.05)
        
        return {
            "type": "emergency_response",
            "action": "immediate_parameter_adjustment",
            "target_metric": anomaly["metric_name"],
            "adjustment": "reduce_load",
            "confidence": 0.9,
            "estimated_impact": "high"
        }

    async def _create_medium_severity_adaptation(self, anomaly: Dict[str, Any]) -> Dict[str, Any]:
        """Creates medium severity adaptations."""
        await asyncio.sleep(0.03)
        
        return {
            "type": "gradual_adjustment",
            "action": "optimize_parameters",
            "target_metric": anomaly["metric_name"],
            "adjustment": "fine_tune",
            "confidence": 0.7,
            "estimated_impact": "medium"
        }

    async def _create_threshold_adaptation(self, metric: SystemMetric) -> Dict[str, Any]:
        """Creates threshold-based adaptations."""
        await asyncio.sleep(0.02)
        
        return {
            "type": "threshold_response",
            "action": "adjust_thresholds",
            "target_metric": metric.name,
            "adjustment": "update_thresholds",
            "confidence": 0.8,
            "estimated_impact": "low"
        }

class ObservabilityEngine:
    def __init__(self):
        self.metrics: Deque[SystemMetric] = deque(maxlen=10000)
        self.alerts: Deque[Alert] = deque(maxlen=1000)
        self.dashboards: Dict[str, Dashboard] = {}
        self.anomaly_detector = AnomalyDetector()
        self.adaptive_intelligence = AdaptiveIntelligence()
        self.observability_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        self.mu = asyncio.Lock()
        print("[ObservabilityEngine] Initialized.")

        self._create_default_dashboards()

    def _create_default_dashboards(self):
        # System Overview Dashboard
        system_dashboard = Dashboard(
            dashboard_id="system_overview",
            name="System Overview",
            description="High-level system metrics and health",
            widgets=[
                {"type": "metric", "name": "Total TVL", "metric": "total_tvl", "format": "currency"},
                {"type": "metric", "name": "Active Nodes", "metric": "active_nodes", "format": "number"},
                {"type": "metric", "name": "System Efficiency", "metric": "system_efficiency", "format": "percentage"},
                {"type": "chart", "name": "Volume Over Time", "chart_type": "line", "metric": "volume_24h"},
                {"type": "alert", "name": "Active Alerts", "severity": "high"}
            ],
            refresh_interval=30
        )
        self.dashboards[system_dashboard.dashboard_id] = system_dashboard

        # Economic Dashboard
        economic_dashboard = Dashboard(
            dashboard_id="economic_overview",
            name="Economic Overview",
            description="Economic metrics and optimization",
            widgets=[
                {"type": "metric", "name": "Total Profit", "metric": "total_profit", "format": "currency"},
                {"type": "metric", "name": "Capital Efficiency", "metric": "capital_efficiency", "format": "percentage"},
                {"type": "chart", "name": "Cross-Chain Flows", "chart_type": "bar", "metric": "cross_chain_flows"},
                {"type": "table", "name": "Top Allocations", "data_source": "capital_allocations"}
            ],
            refresh_interval=60
        )
        self.dashboards[economic_dashboard.dashboard_id] = economic_dashboard

    async def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "level": level,
            "message": message,
            "details": details if details else {}
        }
        self.observability_logs.append(log_entry)
        print(f"[ObservabilityEngine][{level}] {message} {details if details else ''}")

    async def collect_metrics(self) -> List[SystemMetric]:
        """Collects metrics from all system components."""
        metrics = []
        
        # System Performance Metrics
        metrics.extend([
            SystemMetric(
                str(uuid.uuid4()), "cpu_usage", random.uniform(20, 90), "percent", "performance", int(time.time()),
                {"node": f"node_{i:03d}"}
            ) for i in range(1, 6)
        ])
        
        metrics.extend([
            SystemMetric(
                str(uuid.uuid4()), "memory_usage", random.uniform(30, 85), "percent", "performance", int(time.time()),
                {"node": f"node_{i:03d}"}
            ) for i in range(1, 6)
        ])
        
        # Economic Metrics
        metrics.extend([
            SystemMetric(
                str(uuid.uuid4()), "total_tvl", random.uniform(5000000, 50000000), "USD", "economic", int(time.time())
            ),
            SystemMetric(
                str(uuid.uuid4()), "total_volume", random.uniform(1000000, 10000000), "USD", "economic", int(time.time())
            ),
            SystemMetric(
                str(uuid.uuid4()), "total_profit", random.uniform(10000, 100000), "USD", "economic", int(time.time())
            )
        ])
        
        # Security Metrics
        metrics.extend([
            SystemMetric(
                str(uuid.uuid4()), "failed_operations", random.randint(0, 5), "count", "security", int(time.time())
            ),
            SystemMetric(
                str(uuid.uuid4()), "security_score", random.uniform(0.8, 0.98), "score", "security", int(time.time())
            )
        ])
        
        # Governance Metrics
        metrics.extend([
            SystemMetric(
                str(uuid.uuid4()), "active_proposals", random.randint(0, 10), "count", "governance", int(time.time())
            ),
            SystemMetric(
                str(uuid.uuid4()), "voting_participation", random.uniform(0.6, 0.95), "percent", "governance", int(time.time())
            )
        ])
        
        # Store metrics
        self.metrics.extend(metrics)
        
        self._log("INFO", f"Collected {len(metrics)} metrics")
        return metrics

    async def generate_alerts(self, metrics: List[SystemMetric]) -> List[Alert]:
        """Generates alerts based on metric thresholds."""
        alerts = []
        
        # Define thresholds
        thresholds = {
            "cpu_usage": 85.0,
            "memory_usage": 80.0,
            "total_tvl": 1000000.0,
            "failed_operations": 3.0,
            "security_score": 0.9
        }
        
        for metric in metrics:
            threshold = thresholds.get(metric.name)
            if threshold and metric.value > threshold:
                severity = "critical" if metric.value > threshold * 1.5 else "high"
                
                alert = Alert(
                    alert_id=str(uuid.uuid4()),
                    severity=severity,
                    title=f"{metric.name} threshold exceeded",
                    description=f"{metric.name} is {metric.value} {metric.unit}, exceeding threshold of {threshold} {metric.unit}",
                    metric_name=metric.name,
                    current_value=metric.value,
                    threshold_value=threshold,
                    node_id=metric.tags.get("node"),
                    chain_id=metric.tags.get("chain")
                )
                
                self.alerts.append(alert)
                alerts.append(alert)
                metric.threshold_breach = True
        
        self._log("INFO", f"Generated {len(alerts)} alerts")
        return alerts

    async def run_observability_cycle(self):
        """Runs a complete observability and adaptive intelligence cycle."""
        self._log("INFO", "Starting observability cycle...")
        
        # 1. Collect metrics
        metrics = await self.collect_metrics()
        
        # 2. Generate alerts
        alerts = await self.generate_alerts(metrics)
        
        # 3. Detect anomalies
        anomalies = await self.anomaly_detector.detect_anomalies(metrics)
        if anomalies:
            self._log("WARN", f"Detected {len(anomalies)} anomalies")
        
        # 4. Run adaptive intelligence
        adaptations = await self.adaptive_intelligence.adapt_system_parameters(metrics, anomalies)
        if adaptations["total_adaptations"] > 0:
            self._log("INFO", f"Applied {adaptations['total_adaptations']} adaptations")
        
        # 5. Update dashboards
        for dashboard in self.dashboards.values():
            dashboard.last_updated = int(time.time())
        
        self._log("INFO", "Observability cycle completed.")

    def get_observability_status(self) -> Dict[str, Any]:
        """Returns the current status of the observability system."""
        return {
            "metrics": [metric.to_dict() for metric in list(self.metrics)[-100:]],  # Last 100 metrics
            "alerts": [alert.to_dict() for alert in list(self.alerts)[-50:]],  # Last 50 alerts
            "dashboards": {did: dashboard.to_dict() for did, dashboard in self.dashboards.items()},
            "anomalies": list(self.anomaly_detector.anomaly_logs)[-20:],  # Last 20 anomalies
            "adaptations": list(self.adaptive_intelligence.adaptation_logs)[-20:],  # Last 20 adaptations
            "logs": list(self.observability_logs)[-50:],  # Last 50 logs
        }

async def main():
    observability_engine = ObservabilityEngine()
    
    print("\n--- Initial Observability Status ---")
    status = observability_engine.get_observability_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Running First Observability Cycle ---")
    await observability_engine.run_observability_cycle()
    
    print("\n--- Observability Status After First Cycle ---")
    status = observability_engine.get_observability_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Running Second Observability Cycle ---")
    await observability_engine.run_observability_cycle()
    
    print("\n--- Final Observability Status ---")
    status = observability_engine.get_observability_status()
    print(json.dumps(status, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
