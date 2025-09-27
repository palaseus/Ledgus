"""
Autonomous Consensus Monitor for Ledgus v2

Provides intelligent chain health monitoring, anomaly detection, and deterministic alerts
for multi-chain consensus state tracking.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import statistics
import hashlib
from collections import deque, defaultdict
import numpy as np
from scipy import stats
import aiohttp
from web3 import Web3
from solana.rpc.async_api import AsyncClient


class AlertLevel(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class ChainHealthStatus(Enum):
    """Chain health status levels"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    CRITICAL = "critical"


@dataclass
class ChainMetrics:
    """Chain performance metrics"""
    chain_id: str
    block_time_avg: float
    block_time_std: float
    block_size_avg: int
    transaction_count_avg: int
    gas_price_avg: float
    network_congestion: float
    finality_time: float
    reorg_count: int
    fork_count: int
    timestamp: int


@dataclass
class AnomalyDetection:
    """Anomaly detection result"""
    anomaly_type: str
    severity: AlertLevel
    confidence: float
    description: str
    affected_blocks: List[int]
    timestamp: int
    mitigation_suggestions: List[str]


@dataclass
class ChainAlert:
    """Chain health alert"""
    alert_id: str
    chain_id: str
    level: AlertLevel
    title: str
    description: str
    timestamp: int
    metrics: Dict[str, Any]
    recommendations: List[str]
    resolved: bool = False


@dataclass
class ReconciliationResult:
    """Off-chain reconciliation result"""
    chain_id: str
    reconciliation_type: str
    discrepancies: List[Dict[str, Any]]
    corrections: List[Dict[str, Any]]
    confidence: float
    timestamp: int


class ChainHealthMonitor:
    """Monitors chain health and detects anomalies"""
    
    def __init__(self, chain_id: str, rpc_url: str):
        self.chain_id = chain_id
        self.rpc_url = rpc_url
        self.metrics_history = deque(maxlen=1000)  # Keep last 1000 data points
        self.anomaly_detectors = []
        self.alert_handlers = []
        self.logger = logging.getLogger(f"ChainHealthMonitor-{chain_id}")
        
        # Initialize chain-specific client
        if "ethereum" in chain_id.lower():
            self.client = Web3(Web3.HTTPProvider(rpc_url))
        elif "solana" in chain_id.lower():
            self.client = AsyncClient(rpc_url)
        else:
            self.client = Web3(Web3.HTTPProvider(rpc_url))
    
    async def start_monitoring(self, interval: int = 30):
        """Start continuous chain monitoring"""
        self.logger.info(f"Starting monitoring for {self.chain_id}")
        
        while True:
            try:
                await self._collect_metrics()
                await self._detect_anomalies()
                await self._check_health_status()
                await asyncio.sleep(interval)
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(interval)
    
    async def _collect_metrics(self):
        """Collect current chain metrics"""
        try:
            if "ethereum" in self.chain_id.lower():
                metrics = await self._collect_ethereum_metrics()
            elif "solana" in self.chain_id.lower():
                metrics = await self._collect_solana_metrics()
            else:
                metrics = await self._collect_generic_metrics()
            
            self.metrics_history.append(metrics)
            self.logger.debug(f"Collected metrics for {self.chain_id}: {metrics}")
            
        except Exception as e:
            self.logger.error(f"Failed to collect metrics: {e}")
    
    async def _collect_ethereum_metrics(self) -> ChainMetrics:
        """Collect Ethereum-specific metrics"""
        try:
            # Get latest block
            latest_block = self.client.eth.get_block('latest')
            previous_block = self.client.eth.get_block(latest_block.number - 1)
            
            # Calculate block time
            block_time = latest_block.timestamp - previous_block.timestamp
            
            # Get gas price
            gas_price = self.client.eth.gas_price
            
            # Calculate network congestion (simplified)
            gas_used = latest_block.gasUsed
            gas_limit = latest_block.gasLimit
            congestion = gas_used / gas_limit if gas_limit > 0 else 0
            
            # Calculate finality time (simplified)
            finality_time = block_time * 12  # Assuming 12 block finality
            
            return ChainMetrics(
                chain_id=self.chain_id,
                block_time_avg=float(block_time),
                block_time_std=0.0,  # Will be calculated from history
                block_size_avg=len(str(latest_block)),
                transaction_count_avg=len(latest_block.transactions),
                gas_price_avg=float(gas_price),
                network_congestion=float(congestion),
                finality_time=float(finality_time),
                reorg_count=0,  # Would need historical analysis
                fork_count=0,   # Would need historical analysis
                timestamp=int(time.time())
            )
            
        except Exception as e:
            self.logger.error(f"Failed to collect Ethereum metrics: {e}")
            return self._get_default_metrics()
    
    async def _collect_solana_metrics(self) -> ChainMetrics:
        """Collect Solana-specific metrics"""
        try:
            # Get latest slot
            latest_slot = await self.client.get_slot()
            block = await self.client.get_block(latest_slot)
            
            if not block.value:
                return self._get_default_metrics()
            
            # Calculate block time (Solana uses slots, not timestamps)
            block_time = 0.4  # Solana target block time
            
            # Calculate network congestion
            congestion = 0.1  # Simplified for Solana
            
            return ChainMetrics(
                chain_id=self.chain_id,
                block_time_avg=block_time,
                block_time_std=0.0,
                block_size_avg=len(str(block.value)),
                transaction_count_avg=len(block.value.transactions) if block.value.transactions else 0,
                gas_price_avg=5000.0,  # Solana fee in lamports
                network_congestion=float(congestion),
                finality_time=float(block_time * 32),  # 32 slots for finality
                reorg_count=0,
                fork_count=0,
                timestamp=int(time.time())
            )
            
        except Exception as e:
            self.logger.error(f"Failed to collect Solana metrics: {e}")
            return self._get_default_metrics()
    
    async def _collect_generic_metrics(self) -> ChainMetrics:
        """Collect generic chain metrics"""
        return ChainMetrics(
            chain_id=self.chain_id,
            block_time_avg=12.0,
            block_time_std=2.0,
            block_size_avg=1000,
            transaction_count_avg=100,
            gas_price_avg=20.0,
            network_congestion=0.5,
            finality_time=120.0,
            reorg_count=0,
            fork_count=0,
            timestamp=int(time.time())
        )
    
    def _get_default_metrics(self) -> ChainMetrics:
        """Get default metrics when collection fails"""
        return ChainMetrics(
            chain_id=self.chain_id,
            block_time_avg=12.0,
            block_time_std=2.0,
            block_size_avg=1000,
            transaction_count_avg=100,
            gas_price_avg=20.0,
            network_congestion=0.5,
            finality_time=120.0,
            reorg_count=0,
            fork_count=0,
            timestamp=int(time.time())
        )
    
    async def _detect_anomalies(self):
        """Detect anomalies in chain metrics"""
        if len(self.metrics_history) < 10:
            return  # Need enough data for anomaly detection
        
        recent_metrics = list(self.metrics_history)[-10:]
        
        # Detect block time anomalies
        block_times = [m.block_time_avg for m in recent_metrics]
        if len(block_times) > 1:
            mean_time = statistics.mean(block_times)
            std_time = statistics.stdev(block_times) if len(block_times) > 1 else 0
            
            for i, block_time in enumerate(block_times):
                if abs(block_time - mean_time) > 3 * std_time and std_time > 0:
                    anomaly = AnomalyDetection(
                        anomaly_type="block_time_anomaly",
                        severity=AlertLevel.WARNING,
                        confidence=0.8,
                        description=f"Block time {block_time}s deviates significantly from mean {mean_time}s",
                        affected_blocks=[i],
                        timestamp=int(time.time()),
                        mitigation_suggestions=[
                            "Check network connectivity",
                            "Monitor for chain congestion",
                            "Verify node synchronization"
                        ]
                    )
                    await self._handle_anomaly(anomaly)
        
        # Detect congestion anomalies
        congestion_levels = [m.network_congestion for m in recent_metrics]
        if len(congestion_levels) > 1:
            mean_congestion = statistics.mean(congestion_levels)
            
            for i, congestion in enumerate(congestion_levels):
                if congestion > mean_congestion * 2:  # 2x normal congestion
                    anomaly = AnomalyDetection(
                        anomaly_type="congestion_anomaly",
                        severity=AlertLevel.CRITICAL,
                        confidence=0.9,
                        description=f"Network congestion {congestion:.2f} exceeds normal levels",
                        affected_blocks=[i],
                        timestamp=int(time.time()),
                        mitigation_suggestions=[
                            "Increase gas price for transactions",
                            "Consider alternative routes",
                            "Monitor for network issues"
                        ]
                    )
                    await self._handle_anomaly(anomaly)
    
    async def _check_health_status(self):
        """Check overall chain health status"""
        if len(self.metrics_history) < 5:
            return
        
        recent_metrics = list(self.metrics_history)[-5:]
        
        # Calculate health score
        health_score = self._calculate_health_score(recent_metrics)
        
        # Determine health status
        if health_score >= 0.9:
            status = ChainHealthStatus.HEALTHY
        elif health_score >= 0.7:
            status = ChainHealthStatus.DEGRADED
        elif health_score >= 0.5:
            status = ChainHealthStatus.UNHEALTHY
        else:
            status = ChainHealthStatus.CRITICAL
        
        # Generate alert if status is not healthy
        if status != ChainHealthStatus.HEALTHY:
            alert = ChainAlert(
                alert_id=f"health_{self.chain_id}_{int(time.time())}",
                chain_id=self.chain_id,
                level=AlertLevel.WARNING if status == ChainHealthStatus.DEGRADED else AlertLevel.CRITICAL,
                title=f"Chain Health Alert: {status.value}",
                description=f"Chain {self.chain_id} health score: {health_score:.2f}",
                timestamp=int(time.time()),
                metrics={
                    "health_score": health_score,
                    "status": status.value,
                    "recent_metrics": [asdict(m) for m in recent_metrics]
                },
                recommendations=self._get_health_recommendations(status, health_score)
            )
            await self._handle_alert(alert)
    
    def _calculate_health_score(self, metrics: List[ChainMetrics]) -> float:
        """Calculate overall health score (0-1)"""
        if not metrics:
            return 0.0
        
        # Weight different factors
        block_time_score = self._score_block_time([m.block_time_avg for m in metrics])
        congestion_score = self._score_congestion([m.network_congestion for m in metrics])
        finality_score = self._score_finality([m.finality_time for m in metrics])
        
        # Weighted average
        health_score = (
            block_time_score * 0.4 +
            congestion_score * 0.3 +
            finality_score * 0.3
        )
        
        return min(1.0, max(0.0, health_score))
    
    def _score_block_time(self, block_times: List[float]) -> float:
        """Score block time consistency (0-1)"""
        if not block_times:
            return 0.0
        
        # Target block time (chain-specific)
        target_time = 12.0 if "ethereum" in self.chain_id.lower() else 0.4
        
        # Calculate consistency score
        mean_time = statistics.mean(block_times)
        std_time = statistics.stdev(block_times) if len(block_times) > 1 else 0
        
        # Score based on how close to target and how consistent
        target_score = 1.0 - abs(mean_time - target_time) / target_time
        consistency_score = 1.0 - (std_time / mean_time) if mean_time > 0 else 0.0
        
        return (target_score + consistency_score) / 2
    
    def _score_congestion(self, congestion_levels: List[float]) -> float:
        """Score network congestion (0-1)"""
        if not congestion_levels:
            return 0.0
        
        # Lower congestion is better
        mean_congestion = statistics.mean(congestion_levels)
        return max(0.0, 1.0 - mean_congestion)
    
    def _score_finality(self, finality_times: List[float]) -> float:
        """Score finality time (0-1)"""
        if not finality_times:
            return 0.0
        
        # Target finality time (chain-specific)
        target_finality = 120.0 if "ethereum" in self.chain_id.lower() else 12.8
        
        mean_finality = statistics.mean(finality_times)
        return max(0.0, 1.0 - abs(mean_finality - target_finality) / target_finality)
    
    def _get_health_recommendations(self, status: ChainHealthStatus, health_score: float) -> List[str]:
        """Get recommendations based on health status"""
        recommendations = []
        
        if status == ChainHealthStatus.DEGRADED:
            recommendations.extend([
                "Monitor chain performance closely",
                "Check for network congestion",
                "Verify node synchronization"
            ])
        elif status == ChainHealthStatus.UNHEALTHY:
            recommendations.extend([
                "Investigate chain connectivity issues",
                "Consider switching to backup nodes",
                "Check for chain-specific problems"
            ])
        elif status == ChainHealthStatus.CRITICAL:
            recommendations.extend([
                "Immediate attention required",
                "Consider pausing operations",
                "Switch to alternative chains"
            ])
        
        return recommendations
    
    async def _handle_anomaly(self, anomaly: AnomalyDetection):
        """Handle detected anomaly"""
        self.logger.warning(f"Anomaly detected: {anomaly.anomaly_type} - {anomaly.description}")
        
        # Notify anomaly handlers
        for handler in self.anomaly_detectors:
            try:
                await handler(anomaly)
            except Exception as e:
                self.logger.error(f"Anomaly handler error: {e}")
    
    async def _handle_alert(self, alert: ChainAlert):
        """Handle chain alert"""
        self.logger.warning(f"Alert generated: {alert.title} - {alert.description}")
        
        # Notify alert handlers
        for handler in self.alert_handlers:
            try:
                await handler(alert)
            except Exception as e:
                self.logger.error(f"Alert handler error: {e}")
    
    def add_anomaly_detector(self, detector: Callable[[AnomalyDetection], None]):
        """Add anomaly detection handler"""
        self.anomaly_detectors.append(detector)
    
    def add_alert_handler(self, handler: Callable[[ChainAlert], None]):
        """Add alert handler"""
        self.alert_handlers.append(handler)
    
    def get_current_metrics(self) -> Optional[ChainMetrics]:
        """Get current chain metrics"""
        return self.metrics_history[-1] if self.metrics_history else None
    
    def get_metrics_history(self, limit: int = 100) -> List[ChainMetrics]:
        """Get metrics history"""
        return list(self.metrics_history)[-limit:]


class AutonomousConsensusMonitor:
    """Main autonomous consensus monitoring system"""
    
    def __init__(self):
        self.monitors: Dict[str, ChainHealthMonitor] = {}
        self.reconciliation_engines: Dict[str, ReconciliationEngine] = {}
        self.alert_aggregator = AlertAggregator()
        self.logger = logging.getLogger("AutonomousConsensusMonitor")
        
        # Initialize alert handlers
        self.alert_aggregator.add_handler(self._handle_global_alert)
    
    async def add_chain(self, chain_id: str, rpc_url: str):
        """Add a chain for monitoring"""
        monitor = ChainHealthMonitor(chain_id, rpc_url)
        self.monitors[chain_id] = monitor
        
        # Add alert handler
        monitor.add_alert_handler(self.alert_aggregator.handle_alert)
        
        # Start monitoring
        asyncio.create_task(monitor.start_monitoring())
        
        self.logger.info(f"Added chain {chain_id} for monitoring")
    
    async def start_monitoring(self, chains: Dict[str, str]):
        """Start monitoring multiple chains"""
        tasks = []
        
        for chain_id, rpc_url in chains.items():
            await self.add_chain(chain_id, rpc_url)
        
        self.logger.info(f"Started monitoring {len(chains)} chains")
        
        # Keep running
        while True:
            await asyncio.sleep(60)  # Check every minute
    
    async def _handle_global_alert(self, alert: ChainAlert):
        """Handle global alerts"""
        self.logger.critical(f"Global alert: {alert.title}")
        
        # Implement global alert handling logic
        if alert.level == AlertLevel.EMERGENCY:
            await self._handle_emergency(alert)
        elif alert.level == AlertLevel.CRITICAL:
            await self._handle_critical(alert)
    
    async def _handle_emergency(self, alert: ChainAlert):
        """Handle emergency alerts"""
        self.logger.critical(f"EMERGENCY: {alert.title}")
        # Implement emergency procedures
    
    async def _handle_critical(self, alert: ChainAlert):
        """Handle critical alerts"""
        self.logger.error(f"CRITICAL: {alert.title}")
        # Implement critical alert procedures
    
    def get_chain_health(self, chain_id: str) -> Optional[ChainHealthStatus]:
        """Get chain health status"""
        if chain_id not in self.monitors:
            return None
        
        monitor = self.monitors[chain_id]
        metrics = monitor.get_current_metrics()
        
        if not metrics:
            return None
        
        recent_metrics = monitor.get_metrics_history(5)
        health_score = monitor._calculate_health_score(recent_metrics)
        
        if health_score >= 0.9:
            return ChainHealthStatus.HEALTHY
        elif health_score >= 0.7:
            return ChainHealthStatus.DEGRADED
        elif health_score >= 0.5:
            return ChainHealthStatus.UNHEALTHY
        else:
            return ChainHealthStatus.CRITICAL
    
    def get_all_chain_health(self) -> Dict[str, ChainHealthStatus]:
        """Get health status for all chains"""
        health_status = {}
        
        for chain_id in self.monitors:
            health_status[chain_id] = self.get_chain_health(chain_id)
        
        return health_status


class AlertAggregator:
    """Aggregates and manages alerts from multiple chains"""
    
    def __init__(self):
        self.alert_handlers = []
        self.alert_history = deque(maxlen=1000)
        self.logger = logging.getLogger("AlertAggregator")
    
    def add_handler(self, handler: Callable[[ChainAlert], None]):
        """Add alert handler"""
        self.alert_handlers.append(handler)
    
    async def handle_alert(self, alert: ChainAlert):
        """Handle incoming alert"""
        self.alert_history.append(alert)
        
        # Notify handlers
        for handler in self.alert_handlers:
            try:
                await handler(alert)
            except Exception as e:
                self.logger.error(f"Alert handler error: {e}")
    
    def get_recent_alerts(self, limit: int = 100) -> List[ChainAlert]:
        """Get recent alerts"""
        return list(self.alert_history)[-limit:]


class ReconciliationEngine:
    """Off-chain reconciliation engine"""
    
    def __init__(self, chain_id: str):
        self.chain_id = chain_id
        self.logger = logging.getLogger(f"ReconciliationEngine-{chain_id}")
    
    async def reconcile_state(self, expected_state: Dict[str, Any], actual_state: Dict[str, Any]) -> ReconciliationResult:
        """Reconcile expected vs actual state"""
        discrepancies = []
        corrections = []
        
        # Compare balances
        if "balances" in expected_state and "balances" in actual_state:
            balance_discrepancies = self._compare_balances(
                expected_state["balances"],
                actual_state["balances"]
            )
            discrepancies.extend(balance_discrepancies)
        
        # Compare transactions
        if "transactions" in expected_state and "transactions" in actual_state:
            tx_discrepancies = self._compare_transactions(
                expected_state["transactions"],
                actual_state["transactions"]
            )
            discrepancies.extend(tx_discrepancies)
        
        # Generate corrections
        if discrepancies:
            corrections = self._generate_corrections(discrepancies)
        
        confidence = self._calculate_confidence(discrepancies, corrections)
        
        return ReconciliationResult(
            chain_id=self.chain_id,
            reconciliation_type="state_reconciliation",
            discrepancies=discrepancies,
            corrections=corrections,
            confidence=confidence,
            timestamp=int(time.time())
        )
    
    def _compare_balances(self, expected: Dict[str, int], actual: Dict[str, int]) -> List[Dict[str, Any]]:
        """Compare balance discrepancies"""
        discrepancies = []
        
        for address, expected_balance in expected.items():
            actual_balance = actual.get(address, 0)
            if expected_balance != actual_balance:
                discrepancies.append({
                    "type": "balance_discrepancy",
                    "address": address,
                    "expected": expected_balance,
                    "actual": actual_balance,
                    "difference": actual_balance - expected_balance
                })
        
        return discrepancies
    
    def _compare_transactions(self, expected: List[Dict], actual: List[Dict]) -> List[Dict[str, Any]]:
        """Compare transaction discrepancies"""
        discrepancies = []
        
        expected_hashes = {tx.get("hash") for tx in expected if "hash" in tx}
        actual_hashes = {tx.get("hash") for tx in actual if "hash" in tx}
        
        missing_txs = expected_hashes - actual_hashes
        extra_txs = actual_hashes - expected_hashes
        
        for tx_hash in missing_txs:
            discrepancies.append({
                "type": "missing_transaction",
                "hash": tx_hash,
                "description": "Transaction present in expected state but missing in actual state"
            })
        
        for tx_hash in extra_txs:
            discrepancies.append({
                "type": "extra_transaction",
                "hash": tx_hash,
                "description": "Transaction present in actual state but not in expected state"
            })
        
        return discrepancies
    
    def _generate_corrections(self, discrepancies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate correction suggestions"""
        corrections = []
        
        for discrepancy in discrepancies:
            if discrepancy["type"] == "balance_discrepancy":
                corrections.append({
                    "type": "balance_correction",
                    "address": discrepancy["address"],
                    "suggested_balance": discrepancy["expected"],
                    "action": "update_balance"
                })
            elif discrepancy["type"] == "missing_transaction":
                corrections.append({
                    "type": "transaction_correction",
                    "hash": discrepancy["hash"],
                    "action": "add_transaction"
                })
            elif discrepancy["type"] == "extra_transaction":
                corrections.append({
                    "type": "transaction_correction",
                    "hash": discrepancy["hash"],
                    "action": "remove_transaction"
                })
        
        return corrections
    
    def _calculate_confidence(self, discrepancies: List[Dict], corrections: List[Dict]) -> float:
        """Calculate reconciliation confidence"""
        if not discrepancies:
            return 1.0
        
        # Simple confidence calculation based on discrepancy severity
        total_discrepancies = len(discrepancies)
        critical_discrepancies = sum(1 for d in discrepancies if d.get("type") == "balance_discrepancy")
        
        confidence = 1.0 - (critical_discrepancies / total_discrepancies) * 0.5
        return max(0.0, min(1.0, confidence))


# Example usage and testing
async def main():
    """Example usage of autonomous consensus monitor"""
    monitor = AutonomousConsensusMonitor()
    
    # Define chains to monitor
    chains = {
        "ethereum_goerli": "https://goerli.infura.io/v3/YOUR_PROJECT_ID",
        "solana_devnet": "https://api.devnet.solana.com",
        "polygon_mumbai": "https://polygon-mumbai.g.alchemy.com/v2/YOUR_API_KEY"
    }
    
    # Start monitoring
    await monitor.start_monitoring(chains)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
