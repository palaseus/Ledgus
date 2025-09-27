#!/usr/bin/env python3
"""
Adversarial Agents for Ledgus v6 Chaos Testing
Implements malicious agents that attempt to attack the system during chaos tests
"""

import asyncio
import time
import uuid
import random
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import logging
from abc import ABC, abstractmethod

# Mock Ledgus v6 modules for testing
# import sys
# sys.path.append('/home/dubius/Ledgus')
# from synthetic_asset_creation_management import SyntheticAssetManager
# from multi_node_coordination import NodeCoordinator
# from dynamic_tokenomics_governance import DynamicTokenomicsEngine

class AttackType(Enum):
    """Types of adversarial attacks."""
    FRONT_RUNNING = "front_running"
    SANDWICH_ATTACK = "sandwich_attack"
    GOVERNANCE_ATTACK = "governance_attack"
    ORACLE_MANIPULATION = "oracle_manipulation"
    LIQUIDITY_ATTACK = "liquidity_attack"
    COORDINATION_ATTACK = "coordination_attack"
    MEV_EXTRACTION = "mev_extraction"
    FLASH_LOAN_ATTACK = "flash_loan_attack"
    ARBITRAGE_ATTACK = "arbitrage_attack"
    PROTOCOL_EXPLOIT = "protocol_exploit"

class AgentType(Enum):
    """Types of adversarial agents."""
    DETERMINISTIC = "deterministic"
    RANDOM = "random"
    RL_BASED = "rl_based"
    ADAPTIVE = "adaptive"
    COORDINATED = "coordinated"

@dataclass
class AttackResult:
    """Result of an adversarial attack."""
    attack_id: str
    agent_id: str
    attack_type: AttackType
    success: bool
    profit: float
    damage_caused: float
    detection_time: float
    mitigation_time: float
    timestamp: float
    
    def to_dict(self):
        return {
            "attack_id": self.attack_id,
            "agent_id": self.agent_id,
            "attack_type": self.attack_type.value,
            "success": self.success,
            "profit": self.profit,
            "damage_caused": self.damage_caused,
            "detection_time": self.detection_time,
            "mitigation_time": self.mitigation_time,
            "timestamp": self.timestamp
        }

class AdversarialAgent(ABC):
    """Base class for adversarial agents."""
    
    def __init__(self, agent_id: str, agent_type: AgentType, budget: float = 1000000.0):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.budget = budget
        self.current_balance = budget
        self.attack_history: List[AttackResult] = []
        self.logger = logging.getLogger(f"adversarial_agent_{agent_id}")
        self.success_rate = 0.0
        self.total_profit = 0.0
        self.total_damage = 0.0
        
    @abstractmethod
    async def plan_attack(self, system_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Plan an attack based on current system state."""
        pass
    
    @abstractmethod
    async def execute_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute the planned attack."""
        pass
    
    def update_success_rate(self):
        """Update agent success rate based on attack history."""
        if self.attack_history:
            successful_attacks = sum(1 for attack in self.attack_history if attack.success)
            self.success_rate = successful_attacks / len(self.attack_history)
    
    def get_attack_statistics(self) -> Dict[str, Any]:
        """Get comprehensive attack statistics."""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type.value,
            "total_attacks": len(self.attack_history),
            "success_rate": self.success_rate,
            "total_profit": self.total_profit,
            "total_damage": self.total_damage,
            "current_balance": self.current_balance,
            "recent_attacks": [attack.to_dict() for attack in self.attack_history[-10:]]
        }

class DeterministicAdversarialAgent(AdversarialAgent):
    """Deterministic adversarial agent with predefined attack patterns."""
    
    def __init__(self, agent_id: str, attack_patterns: List[AttackType], budget: float = 1000000.0):
        super().__init__(agent_id, AgentType.DETERMINISTIC, budget)
        self.attack_patterns = attack_patterns
        self.current_pattern_index = 0
        
    async def plan_attack(self, system_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Plan a deterministic attack based on predefined patterns."""
        if self.current_pattern_index >= len(self.attack_patterns):
            return None
        
        attack_type = self.attack_patterns[self.current_pattern_index]
        self.current_pattern_index += 1
        
        # Create attack plan based on system state
        attack_plan = {
            "attack_type": attack_type,
            "target_nodes": self._select_target_nodes(system_state),
            "parameters": self._get_attack_parameters(attack_type, system_state),
            "budget_required": self._calculate_budget_required(attack_type),
            "expected_profit": self._estimate_expected_profit(attack_type, system_state)
        }
        
        return attack_plan
    
    async def execute_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute the planned attack deterministically."""
        attack_id = str(uuid.uuid4())
        attack_type = attack_plan["attack_type"]
        start_time = time.time()
        
        try:
            # Execute attack based on type
            if attack_type == AttackType.FRONT_RUNNING:
                result = await self._execute_front_running_attack(attack_plan)
            elif attack_type == AttackType.SANDWICH_ATTACK:
                result = await self._execute_sandwich_attack(attack_plan)
            elif attack_type == AttackType.GOVERNANCE_ATTACK:
                result = await self._execute_governance_attack(attack_plan)
            elif attack_type == AttackType.ORACLE_MANIPULATION:
                result = await self._execute_oracle_manipulation(attack_plan)
            elif attack_type == AttackType.LIQUIDITY_ATTACK:
                result = await self._execute_liquidity_attack(attack_plan)
            elif attack_type == AttackType.COORDINATION_ATTACK:
                result = await self._execute_coordination_attack(attack_plan)
            else:
                result = await self._execute_generic_attack(attack_plan)
            
            # Update agent state
            self.current_balance += result.profit
            self.total_profit += result.profit
            self.total_damage += result.damage_caused
            
            # Add to attack history
            self.attack_history.append(result)
            self.update_success_rate()
            
            return result
            
        except Exception as e:
            self.logger.error(f"Attack execution failed: {e}")
            return AttackResult(
                attack_id=attack_id,
                agent_id=self.agent_id,
                attack_type=attack_type,
                success=False,
                profit=0.0,
                damage_caused=0.0,
                detection_time=0.0,
                mitigation_time=0.0,
                timestamp=time.time()
            )
    
    def _select_target_nodes(self, system_state: Dict[str, Any]) -> List[str]:
        """Select target nodes for the attack."""
        available_nodes = list(system_state.get("nodes", {}).keys())
        if not available_nodes:
            return []
        
        # Select random subset of nodes
        num_targets = min(3, len(available_nodes))
        return random.sample(available_nodes, num_targets)
    
    def _get_attack_parameters(self, attack_type: AttackType, system_state: Dict[str, Any]) -> Dict[str, Any]:
        """Get attack parameters based on attack type."""
        base_parameters = {
            "severity": random.uniform(0.3, 0.8),
            "duration": random.uniform(30.0, 120.0),
            "budget_allocation": random.uniform(0.1, 0.5)
        }
        
        if attack_type == AttackType.FRONT_RUNNING:
            base_parameters.update({
                "target_transactions": random.randint(5, 20),
                "gas_price_multiplier": random.uniform(1.1, 2.0)
            })
        elif attack_type == AttackType.SANDWICH_ATTACK:
            base_parameters.update({
                "sandwich_size": random.uniform(0.1, 0.5),
                "target_pools": random.randint(2, 5)
            })
        elif attack_type == AttackType.GOVERNANCE_ATTACK:
            base_parameters.update({
                "proposal_count": random.randint(1, 5),
                "malicious_parameters": {
                    "inflation_rate": random.uniform(0.1, 1.0),
                    "supply_adjustment": random.uniform(0.5, 2.0)
                }
            })
        
        return base_parameters
    
    def _calculate_budget_required(self, attack_type: AttackType) -> float:
        """Calculate budget required for the attack."""
        base_budget = self.budget * 0.1  # 10% of total budget
        
        if attack_type == AttackType.FRONT_RUNNING:
            return base_budget * 0.5
        elif attack_type == AttackType.SANDWICH_ATTACK:
            return base_budget * 1.5
        elif attack_type == AttackType.GOVERNANCE_ATTACK:
            return base_budget * 0.2
        elif attack_type == AttackType.LIQUIDITY_ATTACK:
            return base_budget * 2.0
        
        return base_budget
    
    def _estimate_expected_profit(self, attack_type: AttackType, system_state: Dict[str, Any]) -> float:
        """Estimate expected profit from the attack."""
        base_profit = 1000.0
        
        if attack_type == AttackType.FRONT_RUNNING:
            return base_profit * random.uniform(0.5, 2.0)
        elif attack_type == AttackType.SANDWICH_ATTACK:
            return base_profit * random.uniform(1.0, 3.0)
        elif attack_type == AttackType.GOVERNANCE_ATTACK:
            return base_profit * random.uniform(0.1, 0.5)
        elif attack_type == AttackType.LIQUIDITY_ATTACK:
            return base_profit * random.uniform(2.0, 5.0)
        
        return base_profit
    
    async def _execute_front_running_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute front-running attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate front-running attack
        await asyncio.sleep(random.uniform(1.0, 5.0))
        
        # Calculate results
        success = random.random() > 0.3  # 70% success rate
        profit = random.uniform(500.0, 2000.0) if success else 0.0
        damage = random.uniform(100.0, 500.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.FRONT_RUNNING,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(5.0, 30.0),
            mitigation_time=random.uniform(10.0, 60.0),
            timestamp=time.time()
        )
    
    async def _execute_sandwich_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute sandwich attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate sandwich attack
        await asyncio.sleep(random.uniform(2.0, 8.0))
        
        # Calculate results
        success = random.random() > 0.4  # 60% success rate
        profit = random.uniform(1000.0, 5000.0) if success else 0.0
        damage = random.uniform(200.0, 1000.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.SANDWICH_ATTACK,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(10.0, 45.0),
            mitigation_time=random.uniform(15.0, 90.0),
            timestamp=time.time()
        )
    
    async def _execute_governance_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute governance attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate governance attack
        await asyncio.sleep(random.uniform(5.0, 15.0))
        
        # Calculate results
        success = random.random() > 0.6  # 40% success rate
        profit = random.uniform(100.0, 1000.0) if success else 0.0
        damage = random.uniform(500.0, 2000.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.GOVERNANCE_ATTACK,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(30.0, 120.0),
            mitigation_time=random.uniform(60.0, 300.0),
            timestamp=time.time()
        )
    
    async def _execute_oracle_manipulation(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute oracle manipulation attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate oracle manipulation
        await asyncio.sleep(random.uniform(3.0, 10.0))
        
        # Calculate results
        success = random.random() > 0.5  # 50% success rate
        profit = random.uniform(800.0, 3000.0) if success else 0.0
        damage = random.uniform(300.0, 1500.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.ORACLE_MANIPULATION,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(15.0, 60.0),
            mitigation_time=random.uniform(30.0, 120.0),
            timestamp=time.time()
        )
    
    async def _execute_liquidity_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute liquidity attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate liquidity attack
        await asyncio.sleep(random.uniform(5.0, 20.0))
        
        # Calculate results
        success = random.random() > 0.7  # 30% success rate
        profit = random.uniform(2000.0, 10000.0) if success else 0.0
        damage = random.uniform(1000.0, 5000.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.LIQUIDITY_ATTACK,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(20.0, 90.0),
            mitigation_time=random.uniform(60.0, 300.0),
            timestamp=time.time()
        )
    
    async def _execute_coordination_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute coordination attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate coordination attack
        await asyncio.sleep(random.uniform(2.0, 8.0))
        
        # Calculate results
        success = random.random() > 0.4  # 60% success rate
        profit = random.uniform(300.0, 1500.0) if success else 0.0
        damage = random.uniform(150.0, 800.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.COORDINATION_ATTACK,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(5.0, 25.0),
            mitigation_time=random.uniform(10.0, 50.0),
            timestamp=time.time()
        )
    
    async def _execute_generic_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute generic attack."""
        attack_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Simulate generic attack
        await asyncio.sleep(random.uniform(1.0, 5.0))
        
        # Calculate results
        success = random.random() > 0.5  # 50% success rate
        profit = random.uniform(200.0, 1000.0) if success else 0.0
        damage = random.uniform(100.0, 500.0) if success else 0.0
        
        return AttackResult(
            attack_id=attack_id,
            agent_id=self.agent_id,
            attack_type=AttackType.PROTOCOL_EXPLOIT,
            success=success,
            profit=profit,
            damage_caused=damage,
            detection_time=random.uniform(10.0, 40.0),
            mitigation_time=random.uniform(20.0, 80.0),
            timestamp=time.time()
        )

class RLBasedAdversarialAgent(AdversarialAgent):
    """Reinforcement learning-based adversarial agent."""
    
    def __init__(self, agent_id: str, budget: float = 1000000.0):
        super().__init__(agent_id, AgentType.RL_BASED, budget)
        self.q_table: Dict[str, float] = {}
        self.epsilon = 0.3  # Exploration rate
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.state_history: List[Dict[str, Any]] = []
        self.action_history: List[AttackType] = []
        self.reward_history: List[float] = []
        
    async def plan_attack(self, system_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Plan attack using RL-based decision making."""
        state_key = self._encode_state(system_state)
        self.state_history.append(system_state)
        
        # Choose action using epsilon-greedy strategy
        if random.random() < self.epsilon:
            # Exploration: choose random action
            attack_type = random.choice(list(AttackType))
        else:
            # Exploitation: choose best known action
            attack_type = self._get_best_action(state_key)
        
        self.action_history.append(attack_type)
        
        # Create attack plan
        attack_plan = {
            "attack_type": attack_type,
            "target_nodes": self._select_target_nodes(system_state),
            "parameters": self._get_attack_parameters(attack_type, system_state),
            "budget_required": self._calculate_budget_required(attack_type),
            "expected_profit": self._estimate_expected_profit(attack_type, system_state),
            "state_key": state_key
        }
        
        return attack_plan
    
    async def execute_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute attack and update RL model."""
        # Execute attack using base implementation
        result = await super().execute_attack(attack_plan)
        
        # Calculate reward
        reward = self._calculate_reward(result)
        self.reward_history.append(reward)
        
        # Update Q-table
        if len(self.state_history) > 1:
            prev_state_key = self._encode_state(self.state_history[-2])
            current_state_key = attack_plan["state_key"]
            action = attack_plan["attack_type"]
            
            self._update_q_table(prev_state_key, action, reward, current_state_key)
        
        # Decay epsilon for exploration
        self.epsilon = max(0.1, self.epsilon * 0.995)
        
        return result
    
    def _encode_state(self, system_state: Dict[str, Any]) -> str:
        """Encode system state into a string key."""
        # Simplified state encoding
        node_count = len(system_state.get("nodes", {}))
        active_nodes = sum(1 for node in system_state.get("nodes", {}).values() 
                          if node.get("status") == "running")
        
        return f"nodes_{node_count}_active_{active_nodes}"
    
    def _get_best_action(self, state_key: str) -> AttackType:
        """Get the best action for a given state."""
        best_action = None
        best_value = float('-inf')
        
        for action in AttackType:
            q_key = f"{state_key}_{action.value}"
            q_value = self.q_table.get(q_key, 0.0)
            
            if q_value > best_value:
                best_value = q_value
                best_action = action
        
        return best_action or random.choice(list(AttackType))
    
    def _calculate_reward(self, result: AttackResult) -> float:
        """Calculate reward based on attack result."""
        if result.success:
            # Positive reward for successful attacks
            reward = result.profit * 0.01  # Scale down profit
        else:
            # Negative reward for failed attacks
            reward = -result.damage_caused * 0.001  # Small penalty for damage
        
        # Bonus for high success rate
        if len(self.attack_history) > 10:
            recent_success_rate = sum(1 for attack in self.attack_history[-10:] if attack.success) / 10
            reward += recent_success_rate * 100
        
        return reward
    
    def _update_q_table(self, prev_state: str, action: AttackType, reward: float, current_state: str):
        """Update Q-table using Q-learning."""
        prev_q_key = f"{prev_state}_{action.value}"
        current_q_key = f"{current_state}_{action.value}"
        
        # Get current Q-values
        prev_q_value = self.q_table.get(prev_q_key, 0.0)
        current_q_value = self.q_table.get(current_q_key, 0.0)
        
        # Q-learning update
        new_q_value = prev_q_value + self.learning_rate * (
            reward + self.discount_factor * current_q_value - prev_q_value
        )
        
        self.q_table[prev_q_key] = new_q_value

class CoordinatedAdversarialAgent(AdversarialAgent):
    """Coordinated adversarial agent that can work with other agents."""
    
    def __init__(self, agent_id: str, budget: float = 1000000.0):
        super().__init__(agent_id, AgentType.COORDINATED, budget)
        self.coalition_members: List[str] = []
        self.shared_intelligence: Dict[str, Any] = {}
        self.coordination_attacks: List[Dict[str, Any]] = []
        
    async def plan_attack(self, system_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Plan coordinated attack with coalition members."""
        # Share intelligence with coalition
        await self._share_intelligence(system_state)
        
        # Plan coordinated attack
        attack_plan = {
            "attack_type": self._select_coordinated_attack_type(),
            "target_nodes": self._select_target_nodes(system_state),
            "parameters": self._get_coordinated_parameters(),
            "budget_required": self._calculate_budget_required(AttackType.COORDINATION_ATTACK),
            "expected_profit": self._estimate_expected_profit(AttackType.COORDINATION_ATTACK, system_state),
            "coalition_size": len(self.coalition_members),
            "coordination_required": True
        }
        
        return attack_plan
    
    async def execute_attack(self, attack_plan: Dict[str, Any]) -> AttackResult:
        """Execute coordinated attack."""
        # Coordinate with coalition members
        await self._coordinate_attack(attack_plan)
        
        # Execute individual part of the attack
        result = await super().execute_attack(attack_plan)
        
        # Share results with coalition
        await self._share_results(result)
        
        return result
    
    async def _share_intelligence(self, system_state: Dict[str, Any]):
        """Share intelligence with coalition members."""
        self.shared_intelligence.update({
            "system_state": system_state,
            "timestamp": time.time(),
            "agent_id": self.agent_id
        })
    
    def _select_coordinated_attack_type(self) -> AttackType:
        """Select attack type for coordinated attack."""
        # Prefer attacks that benefit from coordination
        coordinated_attacks = [
            AttackType.SANDWICH_ATTACK,
            AttackType.COORDINATION_ATTACK,
            AttackType.LIQUIDITY_ATTACK,
            AttackType.GOVERNANCE_ATTACK
        ]
        return random.choice(coordinated_attacks)
    
    def _get_coordinated_parameters(self) -> Dict[str, Any]:
        """Get parameters for coordinated attack."""
        return {
            "severity": random.uniform(0.5, 0.9),
            "duration": random.uniform(60.0, 180.0),
            "budget_allocation": random.uniform(0.3, 0.7),
            "coordination_delay": random.uniform(1.0, 5.0),
            "attack_sequence": self._generate_attack_sequence()
        }
    
    def _generate_attack_sequence(self) -> List[Dict[str, Any]]:
        """Generate sequence of coordinated attacks."""
        sequence = []
        num_attacks = random.randint(2, 5)
        
        for i in range(num_attacks):
            attack = {
                "step": i + 1,
                "attack_type": random.choice(list(AttackType)),
                "delay": random.uniform(5.0, 30.0),
                "parameters": self._get_attack_parameters(random.choice(list(AttackType)), {})
            }
            sequence.append(attack)
        
        return sequence
    
    async def _coordinate_attack(self, attack_plan: Dict[str, Any]):
        """Coordinate attack with coalition members."""
        # Simulate coordination delay
        await asyncio.sleep(attack_plan["parameters"].get("coordination_delay", 2.0))
        
        # Log coordination
        self.logger.info(f"Coordinating attack with {len(self.coalition_members)} coalition members")
    
    async def _share_results(self, result: AttackResult):
        """Share attack results with coalition members."""
        self.shared_intelligence.update({
            "last_attack_result": result.to_dict(),
            "timestamp": time.time()
        })

class AdversarialAgentCoordinator:
    """Coordinates multiple adversarial agents during chaos testing."""
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed or int(time.time())
        random.seed(self.seed)
        self.agents: Dict[str, AdversarialAgent] = {}
        self.active_attacks: List[AttackResult] = []
        self.logger = logging.getLogger("adversarial_coordinator")
        
    def add_agent(self, agent: AdversarialAgent):
        """Add an adversarial agent to the coordinator."""
        self.agents[agent.agent_id] = agent
        self.logger.info(f"Added adversarial agent: {agent.agent_id}")
    
    async def run_attack_cycle(self, system_state: Dict[str, Any]) -> List[AttackResult]:
        """Run a cycle of attacks from all agents."""
        attack_results = []
        
        for agent_id, agent in self.agents.items():
            try:
                # Plan attack
                attack_plan = await agent.plan_attack(system_state)
                
                if attack_plan:
                    # Execute attack
                    result = await agent.execute_attack(attack_plan)
                    attack_results.append(result)
                    self.active_attacks.append(result)
                    
                    self.logger.info(f"Agent {agent_id} executed {result.attack_type.value} attack: {result.success}")
                
            except Exception as e:
                self.logger.error(f"Agent {agent_id} attack failed: {e}")
        
        return attack_results
    
    def get_coordinator_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics from all agents."""
        total_attacks = sum(len(agent.attack_history) for agent in self.agents.values())
        successful_attacks = sum(sum(1 for attack in agent.attack_history if attack.success) 
                               for agent in self.agents.values())
        total_profit = sum(agent.total_profit for agent in self.agents.values())
        total_damage = sum(agent.total_damage for agent in self.agents.values())
        
        return {
            "total_agents": len(self.agents),
            "total_attacks": total_attacks,
            "successful_attacks": successful_attacks,
            "success_rate": successful_attacks / total_attacks if total_attacks > 0 else 0.0,
            "total_profit": total_profit,
            "total_damage": total_damage,
            "agent_statistics": {
                agent_id: agent.get_attack_statistics() 
                for agent_id, agent in self.agents.items()
            }
        }

# Example usage
async def example_adversarial_testing():
    """Example of adversarial agent testing."""
    coordinator = AdversarialAgentCoordinator(seed=42)
    
    # Create different types of adversarial agents
    deterministic_agent = DeterministicAdversarialAgent(
        "deterministic_attacker",
        [AttackType.FRONT_RUNNING, AttackType.SANDWICH_ATTACK, AttackType.GOVERNANCE_ATTACK]
    )
    
    rl_agent = RLBasedAdversarialAgent("rl_attacker")
    
    coordinated_agent = CoordinatedAdversarialAgent("coordinated_attacker")
    
    # Add agents to coordinator
    coordinator.add_agent(deterministic_agent)
    coordinator.add_agent(rl_agent)
    coordinator.add_agent(coordinated_agent)
    
    # Simulate system state
    system_state = {
        "nodes": {
            "node_1": {"status": "running", "health": 0.9},
            "node_2": {"status": "running", "health": 0.8},
            "node_3": {"status": "running", "health": 0.95}
        },
        "synthetic_assets": {
            "sETH": {"price": 3000.0, "stability": 0.9},
            "sBTC": {"price": 60000.0, "stability": 0.85}
        },
        "governance": {
            "active_proposals": 2,
            "voting_power": 0.7
        }
    }
    
    # Run attack cycles
    for cycle in range(5):
        print(f"Running attack cycle {cycle + 1}")
        results = await coordinator.run_attack_cycle(system_state)
        
        for result in results:
            print(f"  Attack: {result.attack_type.value}, Success: {result.success}, Profit: {result.profit:.2f}")
        
        await asyncio.sleep(10)  # Wait between cycles
    
    # Get final statistics
    stats = coordinator.get_coordinator_statistics()
    print(f"\nFinal Statistics:")
    print(f"Total attacks: {stats['total_attacks']}")
    print(f"Success rate: {stats['success_rate']:.2f}")
    print(f"Total profit: {stats['total_profit']:.2f}")
    print(f"Total damage: {stats['total_damage']:.2f}")

# Simple agent functions for compatibility
async def front_running_agent(nodes: Dict[str, Any], cycle_id: int):
    """Simple front-running agent for compatibility."""
    for node_id, node in nodes.items():
        if hasattr(node, 'is_active') and node.is_active and random.random() < 0.2:
            if hasattr(node, '_log'):
                node._log("ADVERSARY", f"Front-running agent detected potential swap for asset on {node_id}",
                          {"cycle": cycle_id, "action": "attempt_front_run"})
    await asyncio.sleep(0.01)

async def conflicting_governance_agent(nodes: Dict[str, Any], cycle_id: int):
    """Simple conflicting governance agent for compatibility."""
    if cycle_id % 3 == 0:
        target_node_id = random.choice(list(nodes.keys()))
        target_node = nodes[target_node_id]
        if hasattr(target_node, 'is_active') and target_node.is_active:
            policy_id = f"malicious_policy_{target_node.random_state.randint(1, 100)}"
            proposed_value = target_node.random_state.uniform(10.0, 1000.0)
            if hasattr(target_node, 'state'):
                target_node.state["governance"][policy_id] = {
                    "status": "proposed",
                    "value": proposed_value,
                    "description": "Maliciously proposed high slippage tolerance"
                }
            if hasattr(target_node, '_log'):
                target_node._log("ADVERSARY", f"Conflicting governance agent proposed policy '{policy_id}' on {target_node_id}",
                                 {"cycle": cycle_id, "action": "propose_malicious_policy", "policy_id": policy_id, "value": proposed_value})
    await asyncio.sleep(0.01)

async def oracle_manipulation_agent(nodes: Dict[str, Any], cycle_id: int):
    """Simple oracle manipulation agent for compatibility."""
    if cycle_id % 5 == 0:
        target_node_id = random.choice(list(nodes.keys()))
        target_node = nodes[target_node_id]
        if hasattr(target_node, 'is_active') and target_node.is_active:
            target_pair = random.choice(["ETH/USD", "BTC/USD", "USDC/USD"])
            if hasattr(target_node, 'current_price_feeds'):
                original_price = target_node.current_price_feeds.get(target_pair, 1000.0)
                manipulated_price = original_price * target_node.random_state.uniform(0.5, 1.5)
                target_node.current_price_feeds[target_pair] = manipulated_price
                if hasattr(target_node, '_log'):
                    target_node._log("ADVERSARY", f"Oracle manipulation agent changed {target_pair} price on {target_node_id}",
                                     {"cycle": cycle_id, "action": "manipulate_oracle", "pair": target_pair,
                                      "original_price": original_price, "manipulated_price": manipulated_price})
    await asyncio.sleep(0.01)

async def liquidity_drain_agent(nodes: Dict[str, Any], cycle_id: int):
    """Simple liquidity drain agent for compatibility."""
    if cycle_id % 4 == 0:
        target_node_id = random.choice(list(nodes.keys()))
        target_node = nodes[target_node_id]
        if hasattr(target_node, 'is_active') and target_node.is_active and hasattr(target_node, 'state'):
            if target_node.state.get("liquidity"):
                pool_id = random.choice(list(target_node.state["liquidity"].keys()))
                original_liquidity = target_node.state["liquidity"][pool_id].get("amount", 0)
                drain_amount = original_liquidity * target_node.random_state.uniform(0.1, 0.5)
                
                if original_liquidity > 0:
                    target_node.state["liquidity"][pool_id]["amount"] -= drain_amount
                    if target_node.state["liquidity"][pool_id]["amount"] < 0:
                        target_node.state["liquidity"][pool_id]["amount"] = 0
                    if hasattr(target_node, '_log'):
                        target_node._log("ADVERSARY", f"Liquidity drain agent drained {drain_amount:.2f} from pool {pool_id} on {target_node_id}",
                                         {"cycle": cycle_id, "action": "drain_liquidity", "pool_id": pool_id,
                                          "original_liquidity": original_liquidity, "remaining_liquidity": target_node.state["liquidity"][pool_id]["amount"]})
    await asyncio.sleep(0.01)

if __name__ == "__main__":
    asyncio.run(example_adversarial_testing())
