#!/usr/bin/env python3
"""
Ledgus v5 - Autonomous Governance & Policy Adaptation

Extends governance layer to allow self-adjusting strategies based on performance metrics,
multi-agent policy voting for new market strategies, and DAO or multisig control 
integration for real-world deployment.
"""

import asyncio
import json
import logging
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import numpy as np
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import aiohttp
import websockets
from collections import defaultdict, deque
import heapq
import math
import random


class GovernanceType(Enum):
    """Types of governance"""
    DAO = "dao"
    MULTISIG = "multisig"
    HYBRID = "hybrid"
    AUTONOMOUS = "autonomous"
    ADAPTIVE = "adaptive"


class PolicyType(Enum):
    """Types of policies"""
    STRATEGY_ADJUSTMENT = "strategy_adjustment"
    RISK_MANAGEMENT = "risk_management"
    PARAMETER_OPTIMIZATION = "parameter_optimization"
    MARKET_STRATEGY = "market_strategy"
    EMERGENCY_RESPONSE = "emergency_response"
    PERFORMANCE_OPTIMIZATION = "performance_optimization"


class VotingMechanism(Enum):
    """Voting mechanisms"""
    SIMPLE_MAJORITY = "simple_majority"
    SUPER_MAJORITY = "super_majority"
    CONSENSUS = "consensus"
    QUADRATIC = "quadratic"
    WEIGHTED = "weighted"
    DELEGATED = "delegated"
    ADAPTIVE = "adaptive"


class AgentType(Enum):
    """Types of governance agents"""
    HUMAN = "human"
    AI = "ai"
    BOT = "bot"
    DELEGATE = "delegate"
    MULTISIG = "multisig"
    AUTONOMOUS = "autonomous"


class PolicyStatus(Enum):
    """Policy status"""
    DRAFT = "draft"
    PROPOSED = "proposed"
    VOTING = "voting"
    APPROVED = "approved"
    IMPLEMENTED = "implemented"
    REJECTED = "rejected"
    EXPIRED = "expired"
    DEPRECATED = "deprecated"


@dataclass
class GovernanceAgent:
    """Governance agent"""
    agent_id: str
    agent_type: AgentType
    name: str
    voting_power: float
    delegation_power: float
    reputation_score: float
    performance_metrics: Dict[str, float]
    is_active: bool
    created_at: datetime
    last_updated: datetime


@dataclass
class Policy:
    """Governance policy"""
    policy_id: str
    policy_type: PolicyType
    title: str
    description: str
    proposer: str
    parameters: Dict[str, Any]
    performance_metrics: Dict[str, float]
    risk_assessment: Dict[str, float]
    voting_mechanism: VotingMechanism
    quorum_threshold: float
    approval_threshold: float
    voting_duration: int  # hours
    status: PolicyStatus
    votes_for: float
    votes_against: float
    total_votes: float
    created_at: datetime
    voting_start: datetime
    voting_end: datetime
    implemented_at: Optional[datetime]
    performance_impact: Optional[float] = None


@dataclass
class Vote:
    """Vote on a policy"""
    vote_id: str
    policy_id: str
    voter: str
    vote_type: str  # "for", "against", "abstain"
    voting_power: float
    delegation_chain: List[str]
    reasoning: str
    created_at: datetime


@dataclass
class PerformanceMetrics:
    """Performance metrics for policy evaluation"""
    metrics_id: str
    policy_id: str
    timestamp: datetime
    apy: float
    tvl: float
    volume: float
    fees_earned: float
    risk_score: float
    efficiency: float
    utilization: float
    slippage: float
    success_rate: float


@dataclass
class AdaptiveRule:
    """Adaptive governance rule"""
    rule_id: str
    name: str
    description: str
    condition: str
    action: str
    priority: int
    is_active: bool
    trigger_count: int
    last_triggered: Optional[datetime]
    created_at: datetime
    performance_impact: float


@dataclass
class GovernanceMetrics:
    """Governance metrics"""
    total_policies: int
    active_policies: int
    approved_policies: int
    rejected_policies: int
    implementation_rate: float
    average_voting_participation: float
    governance_efficiency: float
    performance_improvement: float
    last_updated: datetime


class AutonomousGovernancePolicyAdaptation:
    """Autonomous governance and policy adaptation system"""
    
    def __init__(self):
        self.logger = logging.getLogger("AutonomousGovernancePolicyAdaptation")
        self.agents: Dict[str, GovernanceAgent] = {}
        self.policies: Dict[str, Policy] = {}
        self.votes: Dict[str, Vote] = {}
        self.performance_metrics: Dict[str, List[PerformanceMetrics]] = defaultdict(list)
        self.adaptive_rules: Dict[str, AdaptiveRule] = {}
        self.metrics: GovernanceMetrics = GovernanceMetrics(
            total_policies=0,
            active_policies=0,
            approved_policies=0,
            rejected_policies=0,
            implementation_rate=0.0,
            average_voting_participation=0.0,
            governance_efficiency=0.0,
            performance_improvement=0.0,
            last_updated=datetime.now()
        )
        
        # Initialize components
        self.policy_engine = PolicyEngine()
        self.voting_engine = VotingEngine()
        self.performance_analyzer = PerformanceAnalyzer()
        self.adaptive_engine = AdaptiveEngine()
        self.dao_integration = DAOIntegration()
        
        # Start background tasks
        asyncio.create_task(self.process_policies())
        asyncio.create_task(self.analyze_performance())
        asyncio.create_task(self.execute_adaptive_rules())
        asyncio.create_task(self.optimize_governance())
        asyncio.create_task(self.update_metrics())
    
    async def register_agent(self, 
                           agent_type: AgentType,
                           name: str,
                           voting_power: float = 1.0,
                           delegation_power: float = 0.0) -> str:
        """Register a governance agent"""
        agent_id = str(uuid.uuid4())
        
        agent = GovernanceAgent(
            agent_id=agent_id,
            agent_type=agent_type,
            name=name,
            voting_power=voting_power,
            delegation_power=delegation_power,
            reputation_score=1.0,
            performance_metrics={},
            is_active=True,
            created_at=datetime.now(),
            last_updated=datetime.now()
        )
        
        self.agents[agent_id] = agent
        self.logger.info(f"Registered agent {agent_id}: {name} ({agent_type.value})")
        return agent_id
    
    async def create_policy(self, 
                          proposer: str,
                          policy_type: PolicyType,
                          title: str,
                          description: str,
                          parameters: Dict[str, Any],
                          voting_mechanism: VotingMechanism = VotingMechanism.SIMPLE_MAJORITY,
                          quorum_threshold: float = 0.5,
                          approval_threshold: float = 0.5,
                          voting_duration: int = 24) -> str:
        """Create a governance policy"""
        policy_id = str(uuid.uuid4())
        
        policy = Policy(
            policy_id=policy_id,
            policy_type=policy_type,
            title=title,
            description=description,
            proposer=proposer,
            parameters=parameters,
            performance_metrics={},
            risk_assessment={},
            voting_mechanism=voting_mechanism,
            quorum_threshold=quorum_threshold,
            approval_threshold=approval_threshold,
            voting_duration=voting_duration,
            status=PolicyStatus.DRAFT,
            votes_for=0.0,
            votes_against=0.0,
            total_votes=0.0,
            created_at=datetime.now(),
            voting_start=datetime.now() + timedelta(minutes=5),
            voting_end=datetime.now() + timedelta(hours=voting_duration),
            implemented_at=None
        )
        
        self.policies[policy_id] = policy
        self.metrics.total_policies += 1
        self.metrics.active_policies += 1
        
        self.logger.info(f"Created policy {policy_id}: {title}")
        return policy_id
    
    async def submit_vote(self, 
                         policy_id: str,
                         voter: str,
                         vote_type: str,
                         reasoning: str = "",
                         delegation_chain: List[str] = None) -> str:
        """Submit a vote on a policy"""
        if policy_id not in self.policies:
            raise ValueError(f"Policy {policy_id} not found")
        
        if voter not in self.agents:
            raise ValueError(f"Agent {voter} not found")
        
        policy = self.policies[policy_id]
        agent = self.agents[voter]
        
        # Check if voting is active
        if policy.status != PolicyStatus.VOTING:
            raise ValueError(f"Policy {policy_id} is not active for voting")
        
        if datetime.now() > policy.voting_end:
            raise ValueError(f"Voting period has ended for policy {policy_id}")
        
        vote_id = str(uuid.uuid4())
        
        vote = Vote(
            vote_id=vote_id,
            policy_id=policy_id,
            voter=voter,
            vote_type=vote_type,
            voting_power=agent.voting_power,
            delegation_chain=delegation_chain or [],
            reasoning=reasoning,
            created_at=datetime.now()
        )
        
        self.votes[vote_id] = vote
        
        # Update policy vote counts
        if vote_type == "for":
            policy.votes_for += agent.voting_power
        elif vote_type == "against":
            policy.votes_against += agent.voting_power
        
        policy.total_votes += agent.voting_power
        
        self.logger.info(f"Vote submitted: {voter} voted {vote_type} on {policy_id}")
        return vote_id
    
    async def activate_policy(self, policy_id: str) -> bool:
        """Activate a policy for voting"""
        if policy_id not in self.policies:
            return False
        
        policy = self.policies[policy_id]
        if policy.status != PolicyStatus.DRAFT:
            return False
        
        policy.status = PolicyStatus.VOTING
        policy.voting_start = datetime.now()
        policy.voting_end = datetime.now() + timedelta(hours=policy.voting_duration)
        
        self.logger.info(f"Activated policy {policy_id} for voting")
        return True
    
    async def process_policies(self):
        """Process active policies"""
        while True:
            try:
                for policy in self.policies.values():
                    if policy.status == PolicyStatus.VOTING:
                        # Check if voting period has ended
                        if datetime.now() > policy.voting_end:
                            await self.finalize_policy(policy.policy_id)
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                self.logger.error(f"Error processing policies: {e}")
                await asyncio.sleep(60)
    
    async def finalize_policy(self, policy_id: str):
        """Finalize a policy after voting"""
        policy = self.policies[policy_id]
        
        # Calculate voting results
        total_voting_power = sum(agent.voting_power for agent in self.agents.values() if agent.is_active)
        participation_rate = policy.total_votes / total_voting_power if total_voting_power > 0 else 0
        
        # Check quorum
        if participation_rate < policy.quorum_threshold:
            policy.status = PolicyStatus.REJECTED
            self.metrics.rejected_policies += 1
            self.logger.info(f"Policy {policy_id} rejected: insufficient quorum")
            return
        
        # Check approval threshold
        approval_rate = policy.votes_for / policy.total_votes if policy.total_votes > 0 else 0
        
        if approval_rate >= policy.approval_threshold:
            policy.status = PolicyStatus.APPROVED
            self.metrics.approved_policies += 1
            
            # Implement policy
            await self.implement_policy(policy_id)
        else:
            policy.status = PolicyStatus.REJECTED
            self.metrics.rejected_policies += 1
        
        self.metrics.active_policies -= 1
        self.logger.info(f"Finalized policy {policy_id}: {policy.status.value}")
    
    async def implement_policy(self, policy_id: str):
        """Implement an approved policy"""
        policy = self.policies[policy_id]
        
        try:
            if policy.policy_type == PolicyType.STRATEGY_ADJUSTMENT:
                await self.implement_strategy_adjustment(policy)
            elif policy.policy_type == PolicyType.RISK_MANAGEMENT:
                await self.implement_risk_management(policy)
            elif policy.policy_type == PolicyType.PARAMETER_OPTIMIZATION:
                await self.implement_parameter_optimization(policy)
            elif policy.policy_type == PolicyType.MARKET_STRATEGY:
                await self.implement_market_strategy(policy)
            elif policy.policy_type == PolicyType.EMERGENCY_RESPONSE:
                await self.implement_emergency_response(policy)
            elif policy.policy_type == PolicyType.PERFORMANCE_OPTIMIZATION:
                await self.implement_performance_optimization(policy)
            
            policy.status = PolicyStatus.IMPLEMENTED
            policy.implemented_at = datetime.now()
            
            self.logger.info(f"Implemented policy {policy_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to implement policy {policy_id}: {e}")
            policy.status = PolicyStatus.REJECTED
    
    async def implement_strategy_adjustment(self, policy: Policy):
        """Implement strategy adjustment policy"""
        strategy_id = policy.parameters.get("strategy_id")
        new_parameters = policy.parameters.get("new_parameters", {})
        
        self.logger.info(f"Implementing strategy adjustment for {strategy_id}: {new_parameters}")
    
    async def implement_risk_management(self, policy: Policy):
        """Implement risk management policy"""
        risk_thresholds = policy.parameters.get("risk_thresholds", {})
        
        self.logger.info(f"Implementing risk management: {risk_thresholds}")
    
    async def implement_parameter_optimization(self, policy: Policy):
        """Implement parameter optimization policy"""
        optimized_parameters = policy.parameters.get("optimized_parameters", {})
        
        self.logger.info(f"Implementing parameter optimization: {optimized_parameters}")
    
    async def implement_market_strategy(self, policy: Policy):
        """Implement market strategy policy"""
        strategy_config = policy.parameters.get("strategy_config", {})
        
        self.logger.info(f"Implementing market strategy: {strategy_config}")
    
    async def implement_emergency_response(self, policy: Policy):
        """Implement emergency response policy"""
        emergency_actions = policy.parameters.get("emergency_actions", [])
        
        self.logger.info(f"Implementing emergency response: {emergency_actions}")
    
    async def implement_performance_optimization(self, policy: Policy):
        """Implement performance optimization policy"""
        optimization_config = policy.parameters.get("optimization_config", {})
        
        self.logger.info(f"Implementing performance optimization: {optimization_config}")
    
    async def analyze_performance(self):
        """Analyze policy performance"""
        while True:
            try:
                for policy in self.policies.values():
                    if policy.status == PolicyStatus.IMPLEMENTED:
                        # Collect performance metrics
                        metrics = await self.performance_analyzer.collect_metrics(policy.policy_id)
                        
                        if metrics:
                            self.performance_metrics[policy.policy_id].append(metrics)
                            
                            # Keep only last 1000 metrics
                            if len(self.performance_metrics[policy.policy_id]) > 1000:
                                self.performance_metrics[policy.policy_id] = self.performance_metrics[policy.policy_id][-1000:]
                            
                            # Calculate performance impact
                            if len(self.performance_metrics[policy.policy_id]) > 10:
                                recent_metrics = self.performance_metrics[policy.policy_id][-10:]
                                avg_apy = np.mean([m.apy for m in recent_metrics])
                                policy.performance_impact = avg_apy
                
                await asyncio.sleep(300)  # Analyze every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Error analyzing performance: {e}")
                await asyncio.sleep(300)
    
    async def execute_adaptive_rules(self):
        """Execute adaptive governance rules"""
        while True:
            try:
                for rule in self.adaptive_rules.values():
                    if rule.is_active:
                        # Check if rule condition is met
                        if await self.adaptive_engine.evaluate_condition(rule):
                            await self.adaptive_engine.execute_action(rule)
                            rule.last_triggered = datetime.now()
                            rule.trigger_count += 1
                            
                            self.logger.info(f"Executed adaptive rule {rule.rule_id}: {rule.name}")
                
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Error executing adaptive rules: {e}")
                await asyncio.sleep(300)
    
    async def optimize_governance(self):
        """Optimize governance parameters"""
        while True:
            try:
                # Analyze governance efficiency
                efficiency = await self.performance_analyzer.calculate_governance_efficiency()
                
                if efficiency < 0.8:  # Low efficiency threshold
                    # Generate optimization policy
                    optimization_policy = await self.policy_engine.create_optimization_policy(efficiency)
                    
                    if optimization_policy:
                        policy_id = await self.create_policy(
                            proposer="autonomous_engine",
                            policy_type=PolicyType.PERFORMANCE_OPTIMIZATION,
                            title="Governance Optimization",
                            description="Automatically generated governance optimization",
                            parameters=optimization_policy
                        )
                        await self.activate_policy(policy_id)
                
                await asyncio.sleep(3600)  # Optimize every hour
                
            except Exception as e:
                self.logger.error(f"Error optimizing governance: {e}")
                await asyncio.sleep(3600)
    
    async def update_metrics(self):
        """Update governance metrics"""
        while True:
            try:
                # Calculate implementation rate
                implemented_policies = sum(1 for p in self.policies.values() if p.status == PolicyStatus.IMPLEMENTED)
                total_policies = len(self.policies)
                self.metrics.implementation_rate = implemented_policies / total_policies if total_policies > 0 else 0
                
                # Calculate average voting participation
                if self.policies:
                    total_participation = sum(p.total_votes for p in self.policies.values())
                    total_voting_power = sum(agent.voting_power for agent in self.agents.values() if agent.is_active)
                    self.metrics.average_voting_participation = total_participation / (total_voting_power * len(self.policies)) if total_voting_power > 0 else 0
                
                # Calculate governance efficiency
                self.metrics.governance_efficiency = self.metrics.implementation_rate * self.metrics.average_voting_participation
                
                # Calculate performance improvement
                if self.performance_metrics:
                    all_metrics = []
                    for metrics_list in self.performance_metrics.values():
                        all_metrics.extend(metrics_list)
                    
                    if all_metrics:
                        avg_apy = np.mean([m.apy for m in all_metrics])
                        self.metrics.performance_improvement = avg_apy
                
                self.metrics.last_updated = datetime.now()
                
                await asyncio.sleep(600)  # Update every 10 minutes
                
            except Exception as e:
                self.logger.error(f"Error updating metrics: {e}")
                await asyncio.sleep(600)
    
    async def create_adaptive_rule(self, 
                                 name: str,
                                 description: str,
                                 condition: str,
                                 action: str,
                                 priority: int = 1) -> str:
        """Create an adaptive governance rule"""
        rule_id = str(uuid.uuid4())
        
        rule = AdaptiveRule(
            rule_id=rule_id,
            name=name,
            description=description,
            condition=condition,
            action=action,
            priority=priority,
            is_active=True,
            trigger_count=0,
            last_triggered=None,
            created_at=datetime.now(),
            performance_impact=0.0
        )
        
        self.adaptive_rules[rule_id] = rule
        self.logger.info(f"Created adaptive rule {rule_id}: {name}")
        return rule_id
    
    async def get_governance_summary(self) -> Dict[str, Any]:
        """Get governance summary"""
        return {
            "total_agents": len(self.agents),
            "active_agents": sum(1 for a in self.agents.values() if a.is_active),
            "total_policies": len(self.policies),
            "active_policies": sum(1 for p in self.policies.values() if p.status == PolicyStatus.VOTING),
            "approved_policies": sum(1 for p in self.policies.values() if p.status == PolicyStatus.APPROVED),
            "implemented_policies": sum(1 for p in self.policies.values() if p.status == PolicyStatus.IMPLEMENTED),
            "implementation_rate": self.metrics.implementation_rate,
            "average_participation": self.metrics.average_voting_participation,
            "governance_efficiency": self.metrics.governance_efficiency,
            "performance_improvement": self.metrics.performance_improvement,
            "adaptive_rules": len(self.adaptive_rules),
            "active_rules": sum(1 for r in self.adaptive_rules.values() if r.is_active)
        }
    
    async def get_policies(self, status: Optional[PolicyStatus] = None) -> List[Policy]:
        """Get policies"""
        if status:
            return [p for p in self.policies.values() if p.status == status]
        return list(self.policies.values())
    
    async def get_agents(self) -> List[GovernanceAgent]:
        """Get all agents"""
        return list(self.agents.values())
    
    async def get_adaptive_rules(self) -> List[AdaptiveRule]:
        """Get all adaptive rules"""
        return list(self.adaptive_rules.values())


class PolicyEngine:
    """Policy management engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("PolicyEngine")
    
    async def create_optimization_policy(self, efficiency: float) -> Optional[Dict[str, Any]]:
        """Create an optimization policy based on efficiency"""
        if efficiency < 0.8:
            return {
                "optimization_config": {
                    "target_efficiency": 0.9,
                    "adjustment_factors": {
                        "voting_duration": 0.8,
                        "quorum_threshold": 0.7,
                        "approval_threshold": 0.6
                    }
                }
            }
        return None


class VotingEngine:
    """Voting management engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("VotingEngine")
    
    async def calculate_voting_result(self, policy: Policy) -> Dict[str, Any]:
        """Calculate voting result for a policy"""
        return {
            "participation_rate": policy.total_votes / sum(agent.voting_power for agent in []),  # Would need agents
            "approval_rate": policy.votes_for / policy.total_votes if policy.total_votes > 0 else 0,
            "quorum_met": policy.total_votes >= policy.quorum_threshold,
            "approved": policy.votes_for / policy.total_votes >= policy.approval_threshold if policy.total_votes > 0 else False
        }


class PerformanceAnalyzer:
    """Performance analysis engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("PerformanceAnalyzer")
    
    async def collect_metrics(self, policy_id: str) -> Optional[PerformanceMetrics]:
        """Collect performance metrics for a policy"""
        # Simulate metrics collection
        metrics = PerformanceMetrics(
            metrics_id=str(uuid.uuid4()),
            policy_id=policy_id,
            timestamp=datetime.now(),
            apy=random.uniform(0.01, 0.5),
            tvl=random.uniform(100000, 10000000),
            volume=random.uniform(10000, 1000000),
            fees_earned=random.uniform(100, 10000),
            risk_score=random.uniform(0.1, 0.5),
            efficiency=random.uniform(0.7, 0.95),
            utilization=random.uniform(0.3, 0.9),
            slippage=random.uniform(0.001, 0.01),
            success_rate=random.uniform(0.8, 0.99)
        )
        
        return metrics
    
    async def calculate_governance_efficiency(self) -> float:
        """Calculate governance efficiency"""
        # Simulate efficiency calculation
        return random.uniform(0.7, 0.95)


class AdaptiveEngine:
    """Adaptive governance engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("AdaptiveEngine")
    
    async def evaluate_condition(self, rule: AdaptiveRule) -> bool:
        """Evaluate if a rule condition is met"""
        # Simulate condition evaluation
        if "performance" in rule.condition:
            return random.random() < 0.1  # 10% chance of triggering
        elif "efficiency" in rule.condition:
            return random.random() < 0.05  # 5% chance of triggering
        else:
            return random.random() < 0.02  # 2% chance of triggering
    
    async def execute_action(self, rule: AdaptiveRule):
        """Execute a rule action"""
        self.logger.info(f"Executing adaptive rule {rule.rule_id}: {rule.action}")


class DAOIntegration:
    """DAO integration engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("DAOIntegration")
    
    async def integrate_with_dao(self, dao_address: str, rpc_url: str):
        """Integrate with external DAO"""
        self.logger.info(f"Integrating with DAO at {dao_address} via {rpc_url}")
    
    async def fetch_dao_proposals(self) -> List[Dict[str, Any]]:
        """Fetch proposals from external DAO"""
        # Simulate fetching DAO proposals
        return [
            {"id": "dao_prop_001", "title": "Increase liquidity limits", "status": "active"},
            {"id": "dao_prop_002", "title": "Adjust risk parameters", "status": "pending"}
        ]


# Example usage
async def main():
    """Example usage of autonomous governance and policy adaptation"""
    governance = AutonomousGovernancePolicyAdaptation()
    
    # Register agents
    agent1 = await governance.register_agent(AgentType.HUMAN, "Alice", 1.0, 0.0)
    agent2 = await governance.register_agent(AgentType.HUMAN, "Bob", 1.0, 0.0)
    agent3 = await governance.register_agent(AgentType.AI, "AI Agent", 0.5, 0.0)
    agent4 = await governance.register_agent(AgentType.AUTONOMOUS, "Autonomous Agent", 0.8, 0.0)
    
    # Create policies
    policy1 = await governance.create_policy(
        proposer=agent1,
        policy_type=PolicyType.STRATEGY_ADJUSTMENT,
        title="Optimize Arbitrage Strategy",
        description="Adjust arbitrage parameters for better performance",
        parameters={
            "strategy_id": "arbitrage_001",
            "new_parameters": {
                "confidence_threshold": 0.8,
                "profit_threshold": 1000,
                "max_slippage": 0.01
            }
        }
    )
    
    policy2 = await governance.create_policy(
        proposer=agent2,
        policy_type=PolicyType.RISK_MANAGEMENT,
        title="Update Risk Thresholds",
        description="Adjust risk management parameters",
        parameters={
            "risk_thresholds": {
                "max_drawdown": 0.1,
                "var_95": 0.05,
                "concentration_limit": 0.3
            }
        }
    )
    
    # Activate policies
    await governance.activate_policy(policy1)
    await governance.activate_policy(policy2)
    
    # Submit votes
    await governance.submit_vote(policy1, agent1, "for", "Improves performance")
    await governance.submit_vote(policy1, agent2, "for", "Good optimization")
    await governance.submit_vote(policy1, agent3, "against", "Too aggressive")
    await governance.submit_vote(policy1, agent4, "for", "AI recommendation")
    
    await governance.submit_vote(policy2, agent1, "for", "Better risk management")
    await governance.submit_vote(policy2, agent2, "for", "Necessary adjustment")
    await governance.submit_vote(policy2, agent3, "for", "Risk reduction needed")
    await governance.submit_vote(policy2, agent4, "abstain", "Neutral on risk")
    
    # Create adaptive rules
    rule1 = await governance.create_adaptive_rule(
        name="Performance Monitor",
        description="Monitor performance and create optimization policies",
        condition="performance < 0.8",
        action="create_optimization_policy",
        priority=1
    )
    
    rule2 = await governance.create_adaptive_rule(
        name="Efficiency Monitor",
        description="Monitor governance efficiency and adjust parameters",
        condition="efficiency < 0.7",
        action="adjust_governance_parameters",
        priority=2
    )
    
    # Wait for processing
    await asyncio.sleep(120)
    
    # Get governance summary
    summary = await governance.get_governance_summary()
    print(f"Governance Summary: {json.dumps(summary, indent=2)}")
    
    # Get policies
    policies = await governance.get_policies()
    print(f"Total Policies: {len(policies)}")
    for policy in policies:
        print(f"  - {policy.title} ({policy.policy_id}): {policy.status.value}")
    
    # Get agents
    agents = await governance.get_agents()
    print(f"Total Agents: {len(agents)}")
    for agent in agents:
        print(f"  - {agent.name} ({agent.agent_type.value}): {agent.voting_power} voting power")
    
    # Get adaptive rules
    rules = await governance.get_adaptive_rules()
    print(f"Adaptive Rules: {len(rules)}")
    for rule in rules:
        print(f"  - {rule.name} ({rule.rule_id}): triggered {rule.trigger_count} times")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
