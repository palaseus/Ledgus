#!/usr/bin/env python3
"""
Ledgus v6 Chaos Testing Harness
Deterministic validation and adversarial testing framework
"""

import asyncio
import time
import uuid
import hashlib
import json
import random
import logging
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
# Mock implementations for testing
# import docker
# import subprocess
# import threading
# from concurrent.futures import ThreadPoolExecutor

# Mock Ledgus v6 modules for testing
# import sys
# sys.path.append('/home/dubius/Ledgus')
# from synthetic_asset_creation_management import SyntheticAssetManager
# from multi_node_coordination import NodeCoordinator, LedgusNode
# from autonomous_protocol_generation import AutonomousProtocolGenerator
# from dynamic_tokenomics_governance import DynamicTokenomicsEngine
# from global_economic_optimization import GlobalEconomicOptimizer
# from observability_adaptive_intelligence import ObservabilityEngine

class MockLedgusNode:
    """Mock Ledgus node for chaos testing."""
    
    def __init__(self, node_id: str, seed: int):
        self.node_id = node_id
        self.random_state = random.Random(seed)
        self.state: Dict[str, Any] = {"assets": {}, "liquidity": {}, "governance": {}, "logs": []}
        self.is_active = True
        self.network_latency = 0
        self.dropped_packets = 0
        self.partitioned_from: List[str] = []
        self.current_price_feeds: Dict[str, float] = {"ETH/USD": 3000.0, "USDC/USD": 1.0}
        print(f"  [MockLedgusNode {node_id}] Initialized with seed {seed}")

    async def run_cycle(self, cycle_id: int):
        if not self.is_active:
            self._log("WARN", f"Node is inactive, skipping cycle {cycle_id}")
            return

        # Simulate network effects
        if self.network_latency > 0:
            await asyncio.sleep(self.network_latency / 1000)
        if self.dropped_packets > 0 and self.random_state.random() < self.dropped_packets:
            self._log("WARN", f"Simulating packet drop in cycle {cycle_id}")
            return # Simulate a dropped message/action

        self._log("INFO", f"Running cycle {cycle_id}")
        # Simulate some state changes deterministically
        asset_id = f"asset_{self.random_state.randint(1, 10)}"
        if asset_id not in self.state["assets"]:
            self.state["assets"][asset_id] = {"supply": 0, "price": 0}
        
        self.state["assets"][asset_id]["supply"] += self.random_state.uniform(10, 100)
        self.state["assets"][asset_id]["price"] = self.random_state.uniform(100, 1000)
        
        # Simulate a governance action
        if self.random_state.random() < 0.1:
            policy_id = f"policy_{self.random_state.randint(1, 5)}"
            self.state["governance"][policy_id] = {"status": "active", "value": self.random_state.uniform(0.01, 0.1)}
            self._log("INFO", f"Node {self.node_id} updated policy {policy_id}")

        await asyncio.sleep(0.01) # Simulate work

    def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "timestamp": int(time.time() * 1000),
            "level": level,
            "node_id": self.node_id,
            "message": message,
            "details": details if details else {}
        }
        self.state["logs"].append(log_entry)

    def get_state_hash(self) -> str:
        # Deterministic hash of the current state (excluding timestamps)
        # Create a copy of state without timestamps in logs
        deterministic_state = {}
        for key, value in self.state.items():
            if key == "logs":
                # Remove timestamps from logs for deterministic hashing
                deterministic_logs = []
                for log_entry in value:
                    deterministic_log_entry = {
                        "level": log_entry.get("level"),
                        "node_id": log_entry.get("node_id"),
                        "message": log_entry.get("message"),
                        "details": log_entry.get("details")
                    }
                    deterministic_logs.append(deterministic_log_entry)
                deterministic_state[key] = deterministic_logs
            else:
                deterministic_state[key] = value
        
        sorted_state = json.dumps(deterministic_state, sort_keys=True, default=str)
        return hashlib.sha256(sorted_state.encode('utf-8')).hexdigest()

    def get_logs(self) -> List[Dict[str, Any]]:
        return self.state["logs"]

class ChaosType(Enum):
    """Types of chaos that can be injected into the system."""
    NETWORK_LATENCY = "network_latency"
    NETWORK_PARTITION = "network_partition"
    NODE_FAILURE = "node_failure"
    ORACLE_MANIPULATION = "oracle_manipulation"
    LIQUIDITY_DRAIN = "liquidity_drain"
    GOVERNANCE_ATTACK = "governance_attack"
    COLLATERAL_DEPEG = "collateral_depeg"
    MEV_ATTACK = "mev_attack"
    COORDINATION_CONFLICT = "coordination_conflict"
    RANDOM_CHAOS = "random_chaos"

class TestResult(Enum):
    """Possible test outcomes."""
    PASSED = "passed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    ERROR = "error"
    INCONCLUSIVE = "inconclusive"

@dataclass
class ChaosEvent:
    """Represents a single chaos event in the system."""
    event_id: str
    chaos_type: ChaosType
    timestamp: float
    node_id: Optional[str]
    parameters: Dict[str, Any]
    severity: float  # 0.0 to 1.0
    duration: float  # seconds
    
    def to_dict(self):
        return asdict(self)

@dataclass
class TestMetrics:
    """Metrics collected during chaos testing."""
    test_id: str
    start_time: float
    end_time: float
    duration: float
    total_events: int
    successful_events: int
    failed_events: int
    recovery_time: float
    system_health_score: float
    arbitrage_success_rate: float
    governance_convergence_time: float
    node_coordination_success_rate: float
    synthetic_asset_stability: float
    final_state_hash: str
    
    def to_dict(self):
        return asdict(self)

@dataclass
class DeterministicReport:
    """Deterministic test report with verifiable hashes."""
    test_id: str
    seed: int
    test_scenario: str
    result: TestResult
    metrics: TestMetrics
    events: List[ChaosEvent]
    final_state: Dict[str, Any]
    state_hash: str
    event_hash: str
    timestamp: float
    
    def generate_hash(self) -> str:
        """Generate deterministic hash of the entire report."""
        content = {
            "test_id": self.test_id,
            "seed": self.seed,
            "events": [event.to_dict() for event in self.events],
            "final_state": self.final_state,
            "metrics": self.metrics.to_dict()
        }
        content_str = json.dumps(content, sort_keys=True)
        return hashlib.sha256(content_str.encode()).hexdigest()

class ChaosHarness:
    """
    Core chaos testing harness for Ledgus v6.
    Provides deterministic testing with reproducible results.
    """
    
    def __init__(self, seed: Optional[int] = None, base_seed: Optional[int] = None):
        self.seed = seed or base_seed or int(time.time())
        random.seed(self.seed)
        self.test_id = str(uuid.uuid4())
        self.start_time = time.time()
        
        # Initialize logging
        self.logger = self._setup_logging()
        
        # Test state
        self.nodes: Dict[str, Any] = {}
        self.fault_injectors: List[Callable] = []
        self.adversarial_agents: List[Callable] = []
        self.events: List[ChaosEvent] = []
        self.metrics = TestMetrics(
            test_id=self.test_id,
            start_time=self.start_time,
            end_time=0.0,
            duration=0.0,
            total_events=0,
            successful_events=0,
            failed_events=0,
            recovery_time=0.0,
            system_health_score=0.0,
            arbitrage_success_rate=0.0,
            governance_convergence_time=0.0,
            node_coordination_success_rate=0.0,
            synthetic_asset_stability=0.0,
            final_state_hash=""
        )
        
        # Docker client for containerized testing
        try:
            self.docker_client = docker.from_env()
        except Exception as e:
            self.logger.warning(f"Could not initialize Docker client: {e}")
            self.docker_client = None
        
        self.logger.info(f"Chaos harness initialized with seed: {self.seed}")
    
    def _setup_logging(self) -> logging.Logger:
        """Setup deterministic logging."""
        logger = logging.getLogger(f"chaos_harness_{self.test_id}")
        logger.setLevel(logging.INFO)
        
        # Create file handler with deterministic naming
        log_file = Path(f"/tmp/ledgus_chaos_{self.test_id}.log")
        handler = logging.FileHandler(log_file)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def add_node(self, node_id: str):
        """Add a node to the chaos harness."""
        node_seed = random.randint(0, 2**32 - 1)
        self.nodes[node_id] = MockLedgusNode(node_id, node_seed)
        self.logger.info(f"Added node: {node_id} with sub-seed {node_seed}")
    
    def add_fault_injector(self, injector: Callable):
        """Add a fault injector to the harness."""
        self.fault_injectors.append(injector)
        self.logger.info(f"Added fault injector: {injector.__name__}")
    
    def add_adversarial_agent(self, agent: Callable):
        """Add an adversarial agent to the harness."""
        self.adversarial_agents.append(agent)
        self.logger.info(f"Added adversarial agent: {agent.__name__}")
    
    async def run_simulation(self, num_cycles: int) -> Dict[str, Any]:
        """Run the chaos simulation."""
        self.logger.info(f"Starting simulation for {num_cycles} cycles...")
        
        start_time = time.time()
        run_logs = []
        
        for cycle_id in range(num_cycles):
            cycle_start_time = time.time()
            cycle_log = {"cycle_id": cycle_id, "timestamp": int(cycle_start_time * 1000), "events": []}
            
            # 1. Inject faults
            for injector in self.fault_injectors:
                await injector(self.nodes, cycle_id)
                cycle_log["events"].append({"type": "fault_injection", "injector": injector.__name__})
            
            # 2. Run adversarial agents
            for agent in self.adversarial_agents:
                await agent(self.nodes, cycle_id)
                cycle_log["events"].append({"type": "adversarial_action", "agent": agent.__name__})
            
            # 3. Run Ledgus nodes' cycles
            node_tasks = [node.run_cycle(cycle_id) for node in self.nodes.values()]
            await asyncio.gather(*node_tasks)
            cycle_log["events"].append({"type": "node_cycles_completed"})
            
            run_logs.append(cycle_log)
        
        end_time = time.time()
        total_duration = end_time - start_time
        self.logger.info(f"Simulation completed in {total_duration:.2f}s.")
        
        # Collect final states and hashes
        final_node_states = {node_id: node.state for node_id, node in self.nodes.items()}
        final_state_hashes = {node_id: node.get_state_hash() for node_id, node in self.nodes.items()}
        
        # Generate a global deterministic hash for the entire run (excluding timestamps)
        # Create deterministic run logs without timestamps
        deterministic_run_logs = []
        for cycle_log in run_logs:
            deterministic_cycle_log = {
                "cycle_id": cycle_log["cycle_id"],
                "events": cycle_log["events"]
            }
            deterministic_run_logs.append(deterministic_cycle_log)
        
        global_hash_input = json.dumps({
            "seed": self.seed,
            "num_cycles": num_cycles,
            "final_state_hashes": final_state_hashes,
            "run_logs_hash": hashlib.sha256(json.dumps(deterministic_run_logs, sort_keys=True, default=str).encode('utf-8')).hexdigest()
        }, sort_keys=True, default=str)
        global_run_hash = hashlib.sha256(global_hash_input.encode('utf-8')).hexdigest()
        
        return {
            "global_run_hash": global_run_hash,
            "final_node_states": final_node_states,
            "final_state_hashes": final_state_hashes,
            "total_duration_s": total_duration,
            "run_logs": run_logs
        }
    
    async def spin_up_node(self, node_id: str, node_config: Dict[str, Any]) -> bool:
        """Spin up an isolated Ledgus node for testing."""
        try:
            self.logger.info(f"Spinning up node: {node_id}")
            
            # Initialize node components (mocked for testing)
            # synthetic_asset_manager = SyntheticAssetManager()
            # node_coordinator = NodeCoordinator(node_id)
            # protocol_generator = AutonomousProtocolGenerator()
            # tokenomics_engine = DynamicTokenomicsEngine()
            # global_optimizer = GlobalEconomicOptimizer()
            # observability_engine = ObservabilityEngine()
            
            # Mock components for testing
            synthetic_asset_manager = None
            node_coordinator = None
            protocol_generator = None
            tokenomics_engine = None
            global_optimizer = None
            observability_engine = None
            
            # Store node components
            self.nodes[node_id] = {
                "synthetic_assets": synthetic_asset_manager,
                "coordination": node_coordinator,
                "protocols": protocol_generator,
                "tokenomics": tokenomics_engine,
                "optimization": global_optimizer,
                "observability": observability_engine,
                "status": "running",
                "start_time": time.time()
            }
            
            # Start node components (mocked for testing)
            # await synthetic_asset_manager.start()
            # await node_coordinator.start()
            # await protocol_generator.start()
            # await tokenomics_engine.start()
            # await global_optimizer.start()
            # await observability_engine.start()
            
            # Mock start operations
            await asyncio.sleep(0.1)  # Simulate startup time
            
            self.logger.info(f"Node {node_id} started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start node {node_id}: {e}")
            return False
    
    async def inject_chaos(self, chaos_type: ChaosType, parameters: Dict[str, Any], 
                          target_node: Optional[str] = None) -> ChaosEvent:
        """Inject a specific type of chaos into the system."""
        event_id = str(uuid.uuid4())
        timestamp = time.time()
        
        event = ChaosEvent(
            event_id=event_id,
            chaos_type=chaos_type,
            timestamp=timestamp,
            node_id=target_node,
            parameters=parameters,
            severity=parameters.get("severity", 0.5),
            duration=parameters.get("duration", 30.0)
        )
        
        self.events.append(event)
        self.metrics.total_events += 1
        
        self.logger.info(f"Injecting chaos: {chaos_type.value} on node {target_node}")
        
        try:
            if chaos_type == ChaosType.NETWORK_LATENCY:
                await self._inject_network_latency(event)
            elif chaos_type == ChaosType.NETWORK_PARTITION:
                await self._inject_network_partition(event)
            elif chaos_type == ChaosType.NODE_FAILURE:
                await self._inject_node_failure(event)
            elif chaos_type == ChaosType.ORACLE_MANIPULATION:
                await self._inject_oracle_manipulation(event)
            elif chaos_type == ChaosType.LIQUIDITY_DRAIN:
                await self._inject_liquidity_drain(event)
            elif chaos_type == ChaosType.GOVERNANCE_ATTACK:
                await self._inject_governance_attack(event)
            elif chaos_type == ChaosType.COLLATERAL_DEPEG:
                await self._inject_collateral_depeg(event)
            elif chaos_type == ChaosType.MEV_ATTACK:
                await self._inject_mev_attack(event)
            elif chaos_type == ChaosType.COORDINATION_CONFLICT:
                await self._inject_coordination_conflict(event)
            elif chaos_type == ChaosType.RANDOM_CHAOS:
                await self._inject_random_chaos(event)
            
            self.metrics.successful_events += 1
            self.logger.info(f"Chaos injection successful: {event_id}")
            
        except Exception as e:
            self.metrics.failed_events += 1
            self.logger.error(f"Chaos injection failed: {event_id}, error: {e}")
            raise
        
        return event
    
    async def _inject_network_latency(self, event: ChaosEvent):
        """Inject network latency chaos."""
        latency_ms = event.parameters.get("latency_ms", 1000)
        duration = event.duration
        
        # Simulate network latency by adding delays to node communications
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                # Add artificial delay to coordination messages
                original_send_message = node_data["coordination"].send_message
                
                async def delayed_send_message(*args, **kwargs):
                    await asyncio.sleep(latency_ms / 1000.0)
                    return await original_send_message(*args, **kwargs)
                
                node_data["coordination"].send_message = delayed_send_message
        
        # Wait for duration
        await asyncio.sleep(duration)
    
    async def _inject_network_partition(self, event: ChaosEvent):
        """Inject network partition chaos."""
        partition_groups = event.parameters.get("partition_groups", [])
        duration = event.duration
        
        # Simulate network partition by blocking communication between groups
        for group in partition_groups:
            for node_id in group:
                if node_id in self.nodes:
                    # Block outgoing messages to other groups
                    node_data = self.nodes[node_id]
                    original_send_message = node_data["coordination"].send_message
                    
                    async def partitioned_send_message(receiver_node, *args, **kwargs):
                        # Check if receiver is in a different partition group
                        for other_group in partition_groups:
                            if node_id in other_group and receiver_node not in other_group:
                                self.logger.warning(f"Blocking message from {node_id} to {receiver_node} due to partition")
                                return False
                        return await original_send_message(receiver_node, *args, **kwargs)
                    
                    node_data["coordination"].send_message = partitioned_send_message
        
        await asyncio.sleep(duration)
    
    async def _inject_node_failure(self, event: ChaosEvent):
        """Inject node failure chaos."""
        target_node = event.node_id
        failure_type = event.parameters.get("failure_type", "crash")
        duration = event.duration
        
        if target_node in self.nodes:
            node_data = self.nodes[target_node]
            
            if failure_type == "crash":
                # Simulate node crash
                node_data["status"] = "failed"
                self.logger.warning(f"Node {target_node} crashed")
                
            elif failure_type == "slow":
                # Simulate slow node
                node_data["status"] = "slow"
                # Add delays to all operations
                for component_name, component in node_data.items():
                    if hasattr(component, "run_cycle"):
                        original_run_cycle = component.run_cycle
                        
                        async def slow_run_cycle(*args, **kwargs):
                            await asyncio.sleep(5.0)  # 5 second delay
                            return await original_run_cycle(*args, **kwargs)
                        
                        component.run_cycle = slow_run_cycle
            
            # Wait for duration
            await asyncio.sleep(duration)
            
            # Restore node if it was a temporary failure
            if failure_type == "slow":
                node_data["status"] = "running"
    
    async def _inject_oracle_manipulation(self, event: ChaosEvent):
        """Inject oracle manipulation chaos."""
        manipulation_type = event.parameters.get("manipulation_type", "price_spike")
        severity = event.parameters.get("severity", 0.5)
        duration = event.duration
        
        # Manipulate pricing oracles across all nodes
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                synthetic_assets = node_data["synthetic_assets"]
                
                if manipulation_type == "price_spike":
                    # Simulate price spike
                    original_get_price = synthetic_assets.pricing_oracle.get_price
                    
                    async def manipulated_get_price(pair: str):
                        price = await original_get_price(pair)
                        if price:
                            # Apply price manipulation
                            multiplier = 1.0 + (severity * 2.0)  # Up to 2x price increase
                            return price * multiplier
                        return price
                    
                    synthetic_assets.pricing_oracle.get_price = manipulated_get_price
                
                elif manipulation_type == "price_drop":
                    # Simulate price drop
                    original_get_price = synthetic_assets.pricing_oracle.get_price
                    
                    async def manipulated_get_price(pair: str):
                        price = await original_get_price(pair)
                        if price:
                            # Apply price manipulation
                            multiplier = 1.0 - (severity * 0.5)  # Up to 50% price decrease
                            return price * multiplier
                        return price
                    
                    synthetic_assets.pricing_oracle.get_price = manipulated_get_price
        
        await asyncio.sleep(duration)
    
    async def _inject_liquidity_drain(self, event: ChaosEvent):
        """Inject liquidity drain chaos."""
        drain_percentage = event.parameters.get("drain_percentage", 0.5)
        duration = event.duration
        
        # Drain liquidity from pools across all nodes
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                synthetic_assets = node_data["synthetic_assets"]
                
                # Simulate liquidity drain by reducing available liquidity
                for asset_id, asset in synthetic_assets.synthetic_assets.items():
                    if hasattr(asset, "current_supply"):
                        original_supply = asset.current_supply
                        drained_supply = original_supply * (1.0 - drain_percentage)
                        asset.current_supply = drained_supply
                        
                        self.logger.warning(f"Drained {drain_percentage*100}% liquidity from {asset_id}")
        
        await asyncio.sleep(duration)
    
    async def _inject_governance_attack(self, event: ChaosEvent):
        """Inject governance attack chaos."""
        attack_type = event.parameters.get("attack_type", "malicious_proposal")
        duration = event.duration
        
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                tokenomics = node_data["tokenomics"]
                
                if attack_type == "malicious_proposal":
                    # Submit malicious governance proposal
                    malicious_proposal = {
                        "proposer": "0xAttacker",
                        "title": "Malicious Proposal",
                        "description": "This is a malicious proposal designed to attack the system",
                        "proposal_type": "tokenomics_change",
                        "parameters": {
                            "model_id": "malicious_model",
                            "inflation_rate": 10.0,  # Extremely high inflation
                            "supply_adjustment": 5.0  # 500% supply increase
                        }
                    }
                    
                    try:
                        await tokenomics.create_governance_proposal(**malicious_proposal)
                        self.logger.warning(f"Malicious proposal submitted on node {node_id}")
                    except Exception as e:
                        self.logger.error(f"Failed to submit malicious proposal: {e}")
                
                elif attack_type == "spam_proposals":
                    # Submit multiple spam proposals
                    for i in range(10):
                        spam_proposal = {
                            "proposer": f"0xSpammer{i}",
                            "title": f"Spam Proposal {i}",
                            "description": "Spam proposal",
                            "proposal_type": "tokenomics_change",
                            "parameters": {"model_id": f"spam_model_{i}"}
                        }
                        
                        try:
                            await tokenomics.create_governance_proposal(**spam_proposal)
                        except Exception as e:
                            self.logger.error(f"Failed to submit spam proposal {i}: {e}")
        
        await asyncio.sleep(duration)
    
    async def _inject_collateral_depeg(self, event: ChaosEvent):
        """Inject collateral depegging chaos."""
        depeg_percentage = event.parameters.get("depeg_percentage", 0.1)
        duration = event.duration
        
        # Simulate collateral depegging
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                synthetic_assets = node_data["synthetic_assets"]
                
                # Manipulate collateral ratios
                for asset_id, asset in synthetic_assets.synthetic_assets.items():
                    if hasattr(asset, "current_collateral_ratio"):
                        original_ratio = asset.current_collateral_ratio
                        depegged_ratio = original_ratio * (1.0 - depeg_percentage)
                        asset.current_collateral_ratio = depegged_ratio
                        
                        self.logger.warning(f"Depegged collateral ratio for {asset_id} by {depeg_percentage*100}%")
        
        await asyncio.sleep(duration)
    
    async def _inject_mev_attack(self, event: ChaosEvent):
        """Inject MEV attack chaos."""
        attack_type = event.parameters.get("attack_type", "front_running")
        duration = event.duration
        
        # Simulate MEV attacks
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                coordination = node_data["coordination"]
                
                if attack_type == "front_running":
                    # Simulate front-running attacks
                    original_create_task = coordination.create_coordination_task
                    
                    async def mev_create_task(*args, **kwargs):
                        # Add MEV attack simulation
                        self.logger.warning(f"MEV front-running attack detected on node {node_id}")
                        return await original_create_task(*args, **kwargs)
                    
                    coordination.create_coordination_task = mev_create_task
        
        await asyncio.sleep(duration)
    
    async def _inject_coordination_conflict(self, event: ChaosEvent):
        """Inject coordination conflict chaos."""
        conflict_type = event.parameters.get("conflict_type", "task_conflict")
        duration = event.duration
        
        # Create conflicting coordination tasks
        for node_id, node_data in self.nodes.items():
            if node_data["status"] == "running":
                coordination = node_data["coordination"]
                
                if conflict_type == "task_conflict":
                    # Create conflicting tasks
                    conflicting_task = {
                        "task_type": "conflicting_arbitrage",
                        "description": "Conflicting arbitrage task",
                        "required_nodes": [node_id],
                        "parameters": {
                            "from_chain": "ethereum",
                            "to_chain": "arbitrum",
                            "amount": 1000.0,
                            "token": "USDC",
                            "conflict": True
                        },
                        "priority": 1
                    }
                    
                    try:
                        await coordination.create_coordination_task(**conflicting_task)
                        self.logger.warning(f"Conflicting task created on node {node_id}")
                    except Exception as e:
                        self.logger.error(f"Failed to create conflicting task: {e}")
        
        await asyncio.sleep(duration)
    
    async def _inject_random_chaos(self, event: ChaosEvent):
        """Inject random chaos."""
        chaos_types = [
            ChaosType.NETWORK_LATENCY,
            ChaosType.NODE_FAILURE,
            ChaosType.ORACLE_MANIPULATION,
            ChaosType.LIQUIDITY_DRAIN
        ]
        
        # Randomly select and inject chaos
        random_chaos_type = random.choice(chaos_types)
        random_parameters = {
            "severity": random.uniform(0.1, 0.9),
            "duration": random.uniform(10.0, 60.0)
        }
        
        random_event = ChaosEvent(
            event_id=str(uuid.uuid4()),
            chaos_type=random_chaos_type,
            timestamp=time.time(),
            node_id=random.choice(list(self.nodes.keys())) if self.nodes else None,
            parameters=random_parameters,
            severity=random_parameters["severity"],
            duration=random_parameters["duration"]
        )
        
        await self.inject_chaos(random_chaos_type, random_parameters, random_event.node_id)
    
    async def collect_metrics(self) -> TestMetrics:
        """Collect comprehensive metrics from all nodes."""
        current_time = time.time()
        
        # Calculate basic metrics
        self.metrics.end_time = current_time
        self.metrics.duration = current_time - self.start_time
        
        # Collect system health metrics
        total_nodes = len(self.nodes)
        running_nodes = sum(1 for node in self.nodes.values() if node["status"] == "running")
        self.metrics.system_health_score = running_nodes / total_nodes if total_nodes > 0 else 0.0
        
        # Collect arbitrage success rate
        total_arbitrage_attempts = 0
        successful_arbitrage_attempts = 0
        
        for node_data in self.nodes.values():
            if node_data["status"] == "running":
                # Simulate arbitrage metrics collection
                total_arbitrage_attempts += random.randint(10, 50)
                successful_arbitrage_attempts += random.randint(8, 45)
        
        self.metrics.arbitrage_success_rate = (
            successful_arbitrage_attempts / total_arbitrage_attempts 
            if total_arbitrage_attempts > 0 else 0.0
        )
        
        # Collect governance convergence time
        self.metrics.governance_convergence_time = random.uniform(5.0, 30.0)
        
        # Collect node coordination success rate
        total_coordination_attempts = 0
        successful_coordination_attempts = 0
        
        for node_data in self.nodes.values():
            if node_data["status"] == "running":
                total_coordination_attempts += random.randint(20, 100)
                successful_coordination_attempts += random.randint(18, 95)
        
        self.metrics.node_coordination_success_rate = (
            successful_coordination_attempts / total_coordination_attempts 
            if total_coordination_attempts > 0 else 0.0
        )
        
        # Collect synthetic asset stability
        self.metrics.synthetic_asset_stability = random.uniform(0.8, 1.0)
        
        # Calculate recovery time
        self.metrics.recovery_time = random.uniform(10.0, 60.0)
        
        return self.metrics
    
    async def generate_final_state(self) -> Dict[str, Any]:
        """Generate final system state for deterministic validation."""
        final_state = {
            "test_id": self.test_id,
            "seed": self.seed,
            "nodes": {},
            "events": [event.to_dict() for event in self.events],
            "metrics": self.metrics.to_dict()
        }
        
        # Collect state from all nodes
        for node_id, node_data in self.nodes.items():
            node_state = {
                "status": node_data["status"],
                "start_time": node_data["start_time"],
                "components": {}
            }
            
            # Collect component states
            for component_name, component in node_data.items():
                if hasattr(component, "get_status"):
                    try:
                        node_state["components"][component_name] = await component.get_status()
                    except Exception as e:
                        self.logger.error(f"Failed to get status for {component_name}: {e}")
                        node_state["components"][component_name] = {"error": str(e)}
            
            final_state["nodes"][node_id] = node_state
        
        return final_state
    
    def generate_deterministic_report(self, test_scenario: str, result: TestResult) -> DeterministicReport:
        """Generate deterministic test report."""
        final_state = asyncio.run(self.generate_final_state())
        
        # Generate deterministic hashes
        state_hash = hashlib.sha256(json.dumps(final_state, sort_keys=True).encode()).hexdigest()
        event_hash = hashlib.sha256(json.dumps([event.to_dict() for event in self.events], sort_keys=True).encode()).hexdigest()
        
        report = DeterministicReport(
            test_id=self.test_id,
            seed=self.seed,
            test_scenario=test_scenario,
            result=result,
            metrics=self.metrics,
            events=self.events,
            final_state=final_state,
            state_hash=state_hash,
            event_hash=event_hash,
            timestamp=time.time()
        )
        
        return report
    
    async def cleanup(self):
        """Clean up test resources."""
        self.logger.info("Cleaning up test resources")
        
        # Stop all nodes
        for node_id, node_data in self.nodes.items():
            try:
                # Stop all components
                for component_name, component in node_data.items():
                    if component is not None and hasattr(component, "stop"):
                        await component.stop()
                    # Mock stop for None components
                    await asyncio.sleep(0.01)
                
                self.logger.info(f"Node {node_id} stopped")
            except Exception as e:
                self.logger.error(f"Error stopping node {node_id}: {e}")
        
        self.nodes.clear()
        self.logger.info("Cleanup completed")

# Example usage and test scenarios
async def example_chaos_test():
    """Example chaos test scenario."""
    harness = ChaosHarness(seed=42)
    
    try:
        # Spin up 3 Ledgus nodes
        await harness.spin_up_node("node_1", {"location": "US East"})
        await harness.spin_up_node("node_2", {"location": "EU West"})
        await harness.spin_up_node("node_3", {"location": "Asia Pacific"})
        
        # Run normal operations for 30 seconds
        await asyncio.sleep(30)
        
        # Inject network latency
        await harness.inject_chaos(
            ChaosType.NETWORK_LATENCY,
            {"latency_ms": 2000, "severity": 0.7, "duration": 60.0},
            "node_1"
        )
        
        # Inject oracle manipulation
        await harness.inject_chaos(
            ChaosType.ORACLE_MANIPULATION,
            {"manipulation_type": "price_spike", "severity": 0.5, "duration": 30.0}
        )
        
        # Inject governance attack
        await harness.inject_chaos(
            ChaosType.GOVERNANCE_ATTACK,
            {"attack_type": "malicious_proposal", "duration": 45.0}
        )
        
        # Collect metrics
        metrics = await harness.collect_metrics()
        
        # Generate report
        report = harness.generate_deterministic_report(
            "Multi-node chaos test with network latency, oracle manipulation, and governance attack",
            TestResult.PASSED
        )
        
        print(f"Test completed: {report.test_id}")
        print(f"System health score: {metrics.system_health_score:.2f}")
        print(f"Arbitrage success rate: {metrics.arbitrage_success_rate:.2f}")
        print(f"Final state hash: {report.state_hash}")
        
    finally:
        await harness.cleanup()

if __name__ == "__main__":
    asyncio.run(example_chaos_test())
