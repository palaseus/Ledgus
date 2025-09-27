#!/usr/bin/env python3
"""
Network Fault Simulators for Ledgus v6 Chaos Testing
Implements network partition, latency, and fault injection mechanisms
"""

import asyncio
import time
import random
import logging
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
import subprocess
import psutil

class NetworkFaultType(Enum):
    """Types of network faults."""
    LATENCY = "latency"
    PACKET_LOSS = "packet_loss"
    BANDWIDTH_LIMIT = "bandwidth_limit"
    PARTITION = "partition"
    CONNECTION_DROP = "connection_drop"
    DNS_FAILURE = "dns_failure"
    ROUTING_LOOP = "routing_loop"
    CONGESTION = "congestion"
    INTERMITTENT_FAILURE = "intermittent_failure"
    ASYMMETRIC_NETWORK = "asymmetric_network"

@dataclass
class NetworkFault:
    """Represents a network fault configuration."""
    fault_id: str
    fault_type: NetworkFaultType
    source_node: str
    target_nodes: List[str]
    parameters: Dict[str, Any]
    duration: float
    severity: float  # 0.0 to 1.0
    start_time: float
    end_time: Optional[float] = None
    
    def to_dict(self):
        return {
            "fault_id": self.fault_id,
            "fault_type": self.fault_type.value,
            "source_node": self.source_node,
            "target_nodes": self.target_nodes,
            "parameters": self.parameters,
            "duration": self.duration,
            "severity": self.severity,
            "start_time": self.start_time,
            "end_time": self.end_time
        }

class NetworkFaultSimulator:
    """Simulates various network faults for chaos testing."""
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed or int(time.time())
        random.seed(self.seed)
        self.active_faults: Dict[str, NetworkFault] = {}
        self.fault_history: List[NetworkFault] = []
        self.logger = logging.getLogger("network_fault_simulator")
        self.executor = ThreadPoolExecutor(max_workers=10)
        
    async def inject_latency(self, source_node: str, target_nodes: List[str], 
                           latency_ms: float, duration: float, jitter: float = 0.0) -> str:
        """Inject network latency between nodes."""
        fault_id = f"latency_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.LATENCY,
            source_node=source_node,
            target_nodes=target_nodes,
            parameters={
                "latency_ms": latency_ms,
                "jitter": jitter,
                "distribution": "normal"
            },
            duration=duration,
            severity=min(1.0, latency_ms / 5000.0),  # Normalize to 0-1
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate latency injection
        await self._simulate_latency(fault)
        
        return fault_id
    
    async def inject_packet_loss(self, source_node: str, target_nodes: List[str], 
                                loss_percentage: float, duration: float) -> str:
        """Inject packet loss between nodes."""
        fault_id = f"packet_loss_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.PACKET_LOSS,
            source_node=source_node,
            target_nodes=target_nodes,
            parameters={
                "loss_percentage": loss_percentage,
                "burst_size": random.randint(1, 10),
                "correlation": random.uniform(0.0, 0.5)
            },
            duration=duration,
            severity=loss_percentage / 100.0,
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate packet loss
        await self._simulate_packet_loss(fault)
        
        return fault_id
    
    async def inject_bandwidth_limit(self, source_node: str, target_nodes: List[str], 
                                   bandwidth_mbps: float, duration: float) -> str:
        """Inject bandwidth limitation between nodes."""
        fault_id = f"bandwidth_limit_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.BANDWIDTH_LIMIT,
            source_node=source_node,
            target_nodes=target_nodes,
            parameters={
                "bandwidth_mbps": bandwidth_mbps,
                "burst_size": random.randint(100, 1000),
                "queue_size": random.randint(50, 500)
            },
            duration=duration,
            severity=1.0 - (bandwidth_mbps / 1000.0),  # Lower bandwidth = higher severity
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate bandwidth limitation
        await self._simulate_bandwidth_limit(fault)
        
        return fault_id
    
    async def inject_partition(self, partition_groups: List[List[str]], duration: float) -> str:
        """Inject network partition between groups of nodes."""
        fault_id = f"partition_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.PARTITION,
            source_node="network",
            target_nodes=[node for group in partition_groups for node in group],
            parameters={
                "partition_groups": partition_groups,
                "isolation_level": random.uniform(0.5, 1.0),
                "recovery_probability": random.uniform(0.1, 0.3)
            },
            duration=duration,
            severity=0.8,  # High severity for partitions
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate network partition
        await self._simulate_partition(fault)
        
        return fault_id
    
    async def inject_connection_drop(self, source_node: str, target_nodes: List[str], 
                                   drop_probability: float, duration: float) -> str:
        """Inject connection drops between nodes."""
        fault_id = f"connection_drop_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.CONNECTION_DROP,
            source_node=source_node,
            target_nodes=target_nodes,
            parameters={
                "drop_probability": drop_probability,
                "reconnect_delay": random.uniform(1.0, 10.0),
                "max_retries": random.randint(3, 10)
            },
            duration=duration,
            severity=drop_probability,
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate connection drops
        await self._simulate_connection_drop(fault)
        
        return fault_id
    
    async def inject_dns_failure(self, target_nodes: List[str], failure_rate: float, 
                               duration: float) -> str:
        """Inject DNS failures for target nodes."""
        fault_id = f"dns_failure_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.DNS_FAILURE,
            source_node="dns",
            target_nodes=target_nodes,
            parameters={
                "failure_rate": failure_rate,
                "timeout": random.uniform(5.0, 30.0),
                "fallback_dns": ["8.8.8.8", "1.1.1.1"]
            },
            duration=duration,
            severity=failure_rate,
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate DNS failure
        await self._simulate_dns_failure(fault)
        
        return fault_id
    
    async def inject_congestion(self, target_nodes: List[str], congestion_level: float, 
                              duration: float) -> str:
        """Inject network congestion."""
        fault_id = f"congestion_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.CONGESTION,
            source_node="network",
            target_nodes=target_nodes,
            parameters={
                "congestion_level": congestion_level,
                "queue_size": int(congestion_level * 1000),
                "drop_threshold": random.uniform(0.7, 0.9)
            },
            duration=duration,
            severity=congestion_level,
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate congestion
        await self._simulate_congestion(fault)
        
        return fault_id
    
    async def inject_intermittent_failure(self, source_node: str, target_nodes: List[str], 
                                        failure_interval: float, failure_duration: float, 
                                        total_duration: float) -> str:
        """Inject intermittent network failures."""
        fault_id = f"intermittent_{int(time.time())}"
        
        fault = NetworkFault(
            fault_id=fault_id,
            fault_type=NetworkFaultType.INTERMITTENT_FAILURE,
            source_node=source_node,
            target_nodes=target_nodes,
            parameters={
                "failure_interval": failure_interval,
                "failure_duration": failure_duration,
                "failure_pattern": "random"
            },
            duration=total_duration,
            severity=0.6,  # Medium severity
            start_time=time.time()
        )
        
        self.active_faults[fault_id] = fault
        
        # Simulate intermittent failures
        await self._simulate_intermittent_failure(fault)
        
        return fault_id
    
    async def _simulate_latency(self, fault: NetworkFault):
        """Simulate network latency."""
        self.logger.info(f"Simulating latency: {fault.parameters['latency_ms']}ms for {fault.duration}s")
        
        start_time = time.time()
        while time.time() - start_time < fault.duration:
            # Simulate latency by adding delays to network operations
            latency_ms = fault.parameters["latency_ms"]
            jitter = fault.parameters.get("jitter", 0.0)
            
            # Add jitter to latency
            actual_latency = latency_ms + random.uniform(-jitter, jitter)
            actual_latency = max(0, actual_latency)  # Ensure non-negative
            
            # Simulate network delay
            await asyncio.sleep(actual_latency / 1000.0)
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_packet_loss(self, fault: NetworkFault):
        """Simulate packet loss."""
        self.logger.info(f"Simulating packet loss: {fault.parameters['loss_percentage']}% for {fault.duration}s")
        
        start_time = time.time()
        while time.time() - start_time < fault.duration:
            # Simulate packet loss
            loss_percentage = fault.parameters["loss_percentage"]
            
            if random.random() < (loss_percentage / 100.0):
                # Simulate packet loss
                self.logger.debug("Packet lost due to simulated loss")
                await asyncio.sleep(0.1)  # Brief delay for lost packet
            else:
                # Simulate successful packet transmission
                await asyncio.sleep(0.01)  # Normal network delay
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_bandwidth_limit(self, fault: NetworkFault):
        """Simulate bandwidth limitation."""
        self.logger.info(f"Simulating bandwidth limit: {fault.parameters['bandwidth_mbps']}Mbps for {fault.duration}s")
        
        start_time = time.time()
        bandwidth_mbps = fault.parameters["bandwidth_mbps"]
        
        while time.time() - start_time < fault.duration:
            # Simulate bandwidth limitation
            # Calculate delay based on bandwidth limit
            delay = 1.0 / (bandwidth_mbps / 8.0)  # Convert to bytes and add delay
            await asyncio.sleep(delay)
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_partition(self, fault: NetworkFault):
        """Simulate network partition."""
        self.logger.info(f"Simulating network partition for {fault.duration}s")
        
        partition_groups = fault.parameters["partition_groups"]
        start_time = time.time()
        
        while time.time() - start_time < fault.duration:
            # Simulate partition by blocking communication between groups
            for i, group1 in enumerate(partition_groups):
                for j, group2 in enumerate(partition_groups):
                    if i != j:
                        # Block communication between different groups
                        self.logger.debug(f"Blocking communication between group {i} and group {j}")
            
            await asyncio.sleep(1.0)  # Check every second
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_connection_drop(self, fault: NetworkFault):
        """Simulate connection drops."""
        self.logger.info(f"Simulating connection drops: {fault.parameters['drop_probability']}% for {fault.duration}s")
        
        start_time = time.time()
        drop_probability = fault.parameters["drop_probability"]
        
        while time.time() - start_time < fault.duration:
            # Simulate connection drops
            if random.random() < (drop_probability / 100.0):
                # Simulate connection drop
                self.logger.debug("Connection dropped")
                await asyncio.sleep(fault.parameters["reconnect_delay"])
            else:
                # Simulate normal connection
                await asyncio.sleep(0.1)
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_dns_failure(self, fault: NetworkFault):
        """Simulate DNS failures."""
        self.logger.info(f"Simulating DNS failure: {fault.parameters['failure_rate']}% for {fault.duration}s")
        
        start_time = time.time()
        failure_rate = fault.parameters["failure_rate"]
        
        while time.time() - start_time < fault.duration:
            # Simulate DNS failures
            if random.random() < (failure_rate / 100.0):
                # Simulate DNS failure
                self.logger.debug("DNS resolution failed")
                await asyncio.sleep(fault.parameters["timeout"])
            else:
                # Simulate successful DNS resolution
                await asyncio.sleep(0.05)
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_congestion(self, fault: NetworkFault):
        """Simulate network congestion."""
        self.logger.info(f"Simulating network congestion: {fault.parameters['congestion_level']}% for {fault.duration}s")
        
        start_time = time.time()
        congestion_level = fault.parameters["congestion_level"]
        
        while time.time() - start_time < fault.duration:
            # Simulate congestion by adding delays
            delay = congestion_level * 0.1  # Scale congestion to delay
            await asyncio.sleep(delay)
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    async def _simulate_intermittent_failure(self, fault: NetworkFault):
        """Simulate intermittent failures."""
        self.logger.info(f"Simulating intermittent failures for {fault.duration}s")
        
        start_time = time.time()
        failure_interval = fault.parameters["failure_interval"]
        failure_duration = fault.parameters["failure_duration"]
        
        while time.time() - start_time < fault.duration:
            # Simulate normal operation
            await asyncio.sleep(failure_interval)
            
            # Simulate failure period
            failure_start = time.time()
            while time.time() - failure_start < failure_duration:
                self.logger.debug("Intermittent failure active")
                await asyncio.sleep(0.1)
            
            # Check if fault should end
            if time.time() - start_time >= fault.duration:
                break
        
        fault.end_time = time.time()
        self.fault_history.append(fault)
        del self.active_faults[fault.fault_id]
    
    def get_active_faults(self) -> List[NetworkFault]:
        """Get list of currently active faults."""
        return list(self.active_faults.values())
    
    def get_fault_history(self) -> List[NetworkFault]:
        """Get history of all faults."""
        return self.fault_history
    
    def get_fault_statistics(self) -> Dict[str, Any]:
        """Get comprehensive fault statistics."""
        total_faults = len(self.fault_history)
        active_faults = len(self.active_faults)
        
        fault_types = {}
        for fault in self.fault_history:
            fault_type = fault.fault_type.value
            fault_types[fault_type] = fault_types.get(fault_type, 0) + 1
        
        total_duration = sum(fault.duration for fault in self.fault_history)
        avg_severity = sum(fault.severity for fault in self.fault_history) / total_faults if total_faults > 0 else 0.0
        
        return {
            "total_faults": total_faults,
            "active_faults": active_faults,
            "fault_types": fault_types,
            "total_duration": total_duration,
            "average_severity": avg_severity,
            "fault_history": [fault.to_dict() for fault in self.fault_history[-10:]]  # Last 10 faults
        }
    
    async def cleanup(self):
        """Clean up all active faults."""
        self.logger.info("Cleaning up network fault simulator")
        
        # End all active faults
        for fault in list(self.active_faults.values()):
            fault.end_time = time.time()
            self.fault_history.append(fault)
        
        self.active_faults.clear()
        
        # Shutdown executor
        self.executor.shutdown(wait=True)

class NetworkPartitionSimulator:
    """Specialized simulator for network partitions."""
    
    def __init__(self):
        self.partitions: Dict[str, List[str]] = {}
        self.logger = logging.getLogger("network_partition_simulator")
    
    async def create_partition(self, partition_id: str, groups: List[List[str]], 
                             isolation_level: float = 1.0) -> str:
        """Create a network partition between groups."""
        self.partitions[partition_id] = groups
        
        self.logger.info(f"Created partition {partition_id} with {len(groups)} groups")
        
        # Simulate partition by blocking communication between groups
        await self._enforce_partition(partition_id, groups, isolation_level)
        
        return partition_id
    
    async def _enforce_partition(self, partition_id: str, groups: List[List[str]], 
                               isolation_level: float):
        """Enforce partition by blocking communication between groups."""
        # This would typically involve network-level blocking
        # For simulation, we log the partition enforcement
        self.logger.info(f"Enforcing partition {partition_id} with isolation level {isolation_level}")
        
        # Simulate partition enforcement
        await asyncio.sleep(0.1)
    
    async def heal_partition(self, partition_id: str):
        """Heal a network partition."""
        if partition_id in self.partitions:
            del self.partitions[partition_id]
            self.logger.info(f"Healed partition {partition_id}")
    
    def get_partition_status(self) -> Dict[str, Any]:
        """Get current partition status."""
        return {
            "active_partitions": len(self.partitions),
            "partitions": {
                partition_id: {
                    "groups": groups,
                    "group_count": len(groups),
                    "total_nodes": sum(len(group) for group in groups)
                }
                for partition_id, groups in self.partitions.items()
            }
        }

# Example usage
async def example_network_fault_testing():
    """Example of network fault testing."""
    simulator = NetworkFaultSimulator(seed=42)
    
    try:
        # Test latency injection
        print("Testing latency injection...")
        latency_fault = await simulator.inject_latency(
            source_node="node_1",
            target_nodes=["node_2", "node_3"],
            latency_ms=1000,
            duration=30.0,
            jitter=100.0
        )
        print(f"Latency fault injected: {latency_fault}")
        
        # Test packet loss
        print("Testing packet loss...")
        packet_loss_fault = await simulator.inject_packet_loss(
            source_node="node_1",
            target_nodes=["node_2"],
            loss_percentage=10.0,
            duration=20.0
        )
        print(f"Packet loss fault injected: {packet_loss_fault}")
        
        # Test network partition
        print("Testing network partition...")
        partition_fault = await simulator.inject_partition(
            partition_groups=[["node_1", "node_2"], ["node_3", "node_4"]],
            duration=60.0
        )
        print(f"Partition fault injected: {partition_fault}")
        
        # Wait for some faults to complete
        await asyncio.sleep(35)
        
        # Get statistics
        stats = simulator.get_fault_statistics()
        print(f"\nFault Statistics:")
        print(f"Total faults: {stats['total_faults']}")
        print(f"Active faults: {stats['active_faults']}")
        print(f"Fault types: {stats['fault_types']}")
        print(f"Average severity: {stats['average_severity']:.2f}")
        
    finally:
        await simulator.cleanup()

# Simple fault injector functions for compatibility
async def inject_random_latency(nodes: Dict[str, Any], cycle_id: int):
    """Simple random latency injection for compatibility."""
    if cycle_id % 3 == 0:
        target_node_id = random.choice(list(nodes.keys()))
        target_node = nodes[target_node_id]
        if hasattr(target_node, 'is_active') and target_node.is_active:
            latency_ms = random.randint(50, 500) if target_node.network_latency == 0 else 0
            target_node.network_latency = latency_ms
            if hasattr(target_node, '_log'):
                target_node._log("CHAOS", f"Injected network latency of {latency_ms}ms into {target_node_id}",
                                 {"cycle": cycle_id, "latency_ms": latency_ms})
    await asyncio.sleep(0.01)

async def inject_packet_loss(nodes: Dict[str, Any], cycle_id: int):
    """Simple packet loss injection for compatibility."""
    if cycle_id % 4 == 0:
        target_node_id = random.choice(list(nodes.keys()))
        target_node = nodes[target_node_id]
        if hasattr(target_node, 'is_active') and target_node.is_active:
            loss_prob = random.uniform(0.1, 0.5) if target_node.dropped_packets == 0 else 0.0
            target_node.dropped_packets = loss_prob
            if hasattr(target_node, '_log'):
                target_node._log("CHAOS", f"Injected packet loss probability of {loss_prob:.2f} into {target_node_id}",
                                 {"cycle": cycle_id, "loss_probability": loss_prob})
    await asyncio.sleep(0.01)

async def inject_network_partition(nodes: Dict[str, Any], cycle_id: int):
    """Simple network partition injection for compatibility."""
    if cycle_id == 2:
        partitioned_node_id = random.choice(list(nodes.keys()))
        partitioned_node = nodes[partitioned_node_id]
        
        for node_id, node in nodes.items():
            if node_id != partitioned_node_id:
                if hasattr(node, 'partitioned_from'):
                    node.partitioned_from.append(partitioned_node_id)
                if hasattr(partitioned_node, 'partitioned_from'):
                    partitioned_node.partitioned_from.append(node_id)
                if hasattr(node, '_log'):
                    node._log("CHAOS", f"Node {node_id} partitioned from {partitioned_node_id}",
                              {"cycle": cycle_id, "partitioned_with": partitioned_node_id})
        if hasattr(partitioned_node, '_log'):
            partitioned_node._log("CHAOS", f"Node {partitioned_node_id} is now partitioned from others",
                                  {"cycle": cycle_id, "partitioned_from_list": partitioned_node.partitioned_from})
    elif cycle_id == 4:
        for node in nodes.values():
            if hasattr(node, 'partitioned_from') and node.partitioned_from:
                if hasattr(node, '_log'):
                    node._log("CHAOS", f"Healing partition for node {node.node_id}",
                              {"cycle": cycle_id, "was_partitioned_from": node.partitioned_from})
                node.partitioned_from = []
    await asyncio.sleep(0.01)

async def inject_node_failure(nodes: Dict[str, Any], cycle_id: int):
    """Simple node failure injection for compatibility."""
    if cycle_id == 3:
        failed_node_id = random.choice(list(nodes.keys()))
        nodes[failed_node_id].is_active = False
        if hasattr(nodes[failed_node_id], '_log'):
            nodes[failed_node_id]._log("CHAOS", f"Node {failed_node_id} has failed (became inactive)",
                                       {"cycle": cycle_id, "status": "inactive"})
        print(f"    [CHAOS] Node {failed_node_id} FAILED!")
    elif cycle_id == 5:
        for node_id, node in nodes.items():
            if not node.is_active:
                node.is_active = True
                if hasattr(node, '_log'):
                    node._log("CHAOS", f"Node {node_id} has recovered (became active)",
                                       {"cycle": cycle_id, "status": "active"})
                print(f"    [CHAOS] Node {node_id} RECOVERED!")
    await asyncio.sleep(0.01)

if __name__ == "__main__":
    asyncio.run(example_network_fault_testing())
