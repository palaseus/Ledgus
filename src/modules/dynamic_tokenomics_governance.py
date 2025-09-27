import asyncio
import time
import uuid
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional, Deque, Tuple
import random
import json

class TokenomicsModel:
    def __init__(self, model_id: str, name: str, token_symbol: str, total_supply: float,
                 initial_distribution: Dict[str, float], inflation_rate: float = 0.0,
                 deflation_mechanisms: List[str] = None):
        self.model_id = model_id
        self.name = name
        self.token_symbol = token_symbol
        self.total_supply = total_supply
        self.current_supply = total_supply
        self.initial_distribution = initial_distribution
        self.inflation_rate = inflation_rate
        self.deflation_mechanisms = deflation_mechanisms or []
        self.created_at: int = int(time.time())
        self.last_updated_at: int = int(time.time())
        self.performance_metrics: Dict[str, Any] = defaultdict(float)

    def to_dict(self):
        return {
            "model_id": self.model_id,
            "name": self.name,
            "token_symbol": self.token_symbol,
            "total_supply": self.total_supply,
            "current_supply": self.current_supply,
            "initial_distribution": self.initial_distribution,
            "inflation_rate": self.inflation_rate,
            "deflation_mechanisms": self.deflation_mechanisms,
            "created_at": self.created_at,
            "last_updated_at": self.last_updated_at,
            "performance_metrics": dict(self.performance_metrics),
        }

class GovernanceProposal:
    def __init__(self, proposal_id: str, proposer: str, title: str, description: str,
                 proposal_type: str, parameters: Dict[str, Any], voting_power_required: float,
                 created_at: Optional[int] = None):
        self.proposal_id = proposal_id
        self.proposer = proposer
        self.title = title
        self.description = description
        self.proposal_type = proposal_type  # "tokenomics_change", "governance_update", "protocol_addition"
        self.parameters = parameters
        self.voting_power_required = voting_power_required
        self.created_at = created_at if created_at is not None else int(time.time())
        self.status: str = "pending"  # pending, active, passed, rejected, executed
        self.votes: Dict[str, float] = {}  # voter -> voting_power
        self.total_voting_power: float = 0.0
        self.execution_timestamp: Optional[int] = None

    def to_dict(self):
        return {
            "proposal_id": self.proposal_id,
            "proposer": self.proposer,
            "title": self.title,
            "description": self.description,
            "proposal_type": self.proposal_type,
            "parameters": self.parameters,
            "voting_power_required": self.voting_power_required,
            "created_at": self.created_at,
            "status": self.status,
            "votes": self.votes,
            "total_voting_power": self.total_voting_power,
            "execution_timestamp": self.execution_timestamp,
        }

class MultiAgentGovernance:
    def __init__(self):
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.voting_power: Dict[str, float] = {}
        self.governance_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        print("[MultiAgentGovernance] Initialized.")

    async def register_agent(self, agent_id: str, agent_type: str, voting_power: float,
                           capabilities: List[str]) -> bool:
        """Registers a new agent in the governance system."""
        self.agents[agent_id] = {
            "agent_id": agent_id,
            "agent_type": agent_type,
            "voting_power": voting_power,
            "capabilities": capabilities,
            "registered_at": int(time.time()),
            "last_activity": int(time.time())
        }
        self.voting_power[agent_id] = voting_power
        
        self._log("INFO", f"Registered agent {agent_id}", self.agents[agent_id])
        return True

    async def vote_on_proposal(self, agent_id: str, proposal_id: str, vote: bool, reasoning: str = "") -> bool:
        """Records a vote from an agent on a proposal."""
        if agent_id not in self.agents:
            self._log("ERROR", f"Agent {agent_id} not registered")
            return False
        
        voting_power = self.voting_power.get(agent_id, 0.0)
        if voting_power <= 0:
            self._log("WARN", f"Agent {agent_id} has no voting power")
            return False
        
        # Record the vote
        vote_record = {
            "agent_id": agent_id,
            "proposal_id": proposal_id,
            "vote": vote,
            "voting_power": voting_power,
            "reasoning": reasoning,
            "timestamp": int(time.time())
        }
        
        self._log("INFO", f"Agent {agent_id} voted on proposal {proposal_id}", vote_record)
        return True

    async def get_agent_consensus(self, proposal_id: str) -> Dict[str, Any]:
        """Gets consensus from all agents on a proposal."""
        # Simulate agent voting behavior
        total_voting_power = sum(self.voting_power.values())
        yes_power = 0.0
        no_power = 0.0
        
        for agent_id, power in self.voting_power.items():
            # Simulate voting decision based on agent type and capabilities
            agent = self.agents[agent_id]
            vote_probability = self._calculate_vote_probability(agent, proposal_id)
            
            if random.random() < vote_probability:
                yes_power += power
            else:
                no_power += power
        
        consensus = {
            "proposal_id": proposal_id,
            "total_voting_power": total_voting_power,
            "yes_power": yes_power,
            "no_power": no_power,
            "consensus_ratio": yes_power / total_voting_power if total_voting_power > 0 else 0,
            "consensus_reached": yes_power > no_power,
            "timestamp": int(time.time())
        }
        
        return consensus

    def _calculate_vote_probability(self, agent: Dict[str, Any], proposal_id: str) -> float:
        """Calculates the probability of an agent voting yes on a proposal."""
        agent_type = agent["agent_type"]
        capabilities = agent["capabilities"]
        
        # Different agent types have different voting tendencies
        if agent_type == "economic_optimizer":
            return 0.8  # High probability of voting yes for economic improvements
        elif agent_type == "risk_manager":
            return 0.3  # Low probability of voting yes for risky changes
        elif agent_type == "liquidity_provider":
            return 0.6  # Medium probability based on liquidity impact
        elif agent_type == "governance_agent":
            return 0.7  # High probability for governance improvements
        else:
            return 0.5  # Neutral probability

    def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "level": level,
            "message": message,
            "details": details if details else {}
        }
        self.governance_logs.append(log_entry)
        print(f"[MultiAgentGovernance][{level}] {message} {details if details else ''}")

class DynamicTokenomicsEngine:
    def __init__(self):
        self.tokenomics_models: Dict[str, TokenomicsModel] = {}
        self.governance_proposals: Dict[str, GovernanceProposal] = {}
        self.multi_agent_governance = MultiAgentGovernance()
        self.tokenomics_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        self.mu = asyncio.Lock()
        print("[DynamicTokenomicsEngine] Initialized.")

        self._seed_initial_models()
        self._seed_initial_agents()

    def _seed_initial_models(self):
        # Ledgus Governance Token
        ledgus_token = TokenomicsModel(
            model_id="ledgus_gov_v1",
            name="Ledgus Governance Token",
            token_symbol="LEDGUS",
            total_supply=1000000000.0,  # 1 billion tokens
            initial_distribution={
                "community": 0.4,
                "development": 0.2,
                "liquidity_mining": 0.2,
                "treasury": 0.1,
                "team": 0.1
            },
            inflation_rate=0.05,  # 5% annual inflation
            deflation_mechanisms=["burn_on_transaction", "staking_rewards"]
        )
        self.tokenomics_models[ledgus_token.model_id] = ledgus_token

        # Synthetic Asset Token
        synth_token = TokenomicsModel(
            model_id="synth_token_v1",
            name="Synthetic Asset Token",
            token_symbol="SYNTH",
            total_supply=500000000.0,  # 500 million tokens
            initial_distribution={
                "synthetic_assets": 0.5,
                "liquidity_providers": 0.3,
                "governance": 0.2
            },
            inflation_rate=0.02,  # 2% annual inflation
            deflation_mechanisms=["collateral_burn", "fee_burn"]
        )
        self.tokenomics_models[synth_token.model_id] = synth_token

        self._log("INFO", "Initial tokenomics models seeded.")

    def _seed_initial_agents(self):
        # Register various types of governance agents
        agents = [
            ("economic_optimizer_001", "economic_optimizer", 100.0, ["tokenomics", "inflation", "deflation"]),
            ("risk_manager_001", "risk_manager", 80.0, ["risk_assessment", "safety", "collateral"]),
            ("liquidity_provider_001", "liquidity_provider", 120.0, ["liquidity", "trading", "arbitrage"]),
            ("governance_agent_001", "governance_agent", 90.0, ["governance", "voting", "proposals"]),
            ("synthetic_agent_001", "synthetic_agent", 70.0, ["synthetic_assets", "collateral", "minting"])
        ]
        
        for agent_id, agent_type, voting_power, capabilities in agents:
            asyncio.create_task(self.multi_agent_governance.register_agent(
                agent_id, agent_type, voting_power, capabilities
            ))

    def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "level": level,
            "message": message,
            "details": details if details else {}
        }
        self.tokenomics_logs.append(log_entry)
        print(f"[DynamicTokenomicsEngine][{level}] {message} {details if details else ''}")

    async def create_governance_proposal(self, proposer: str, title: str, description: str,
                                       proposal_type: str, parameters: Dict[str, Any]) -> str:
        """Creates a new governance proposal."""
        async with self.mu:
            proposal_id = str(uuid.uuid4())
            voting_power_required = random.uniform(0.3, 0.7)  # 30-70% of total voting power required
            
            proposal = GovernanceProposal(
                proposal_id=proposal_id,
                proposer=proposer,
                title=title,
                description=description,
                proposal_type=proposal_type,
                parameters=parameters,
                voting_power_required=voting_power_required
            )
            
            self.governance_proposals[proposal_id] = proposal
            
            self._log("INFO", f"Created governance proposal: {title}", proposal.to_dict())
            return proposal_id

    async def execute_proposal(self, proposal_id: str) -> bool:
        """Executes a governance proposal."""
        async with self.mu:
            proposal = self.governance_proposals.get(proposal_id)
            if not proposal:
                self._log("ERROR", f"Proposal {proposal_id} not found")
                return False
            
            if proposal.status != "passed":
                self._log("WARN", f"Proposal {proposal_id} is not in passed status")
                return False
            
            # Execute the proposal based on type
            if proposal.proposal_type == "tokenomics_change":
                await self._execute_tokenomics_change(proposal)
            elif proposal.proposal_type == "governance_update":
                await self._execute_governance_update(proposal)
            elif proposal.proposal_type == "protocol_addition":
                await self._execute_protocol_addition(proposal)
            
            proposal.status = "executed"
            proposal.execution_timestamp = int(time.time())
            
            self._log("INFO", f"Executed proposal {proposal_id}", proposal.to_dict())
            return True

    async def _execute_tokenomics_change(self, proposal: GovernanceProposal):
        """Executes a tokenomics change proposal."""
        parameters = proposal.parameters
        
        if "model_id" in parameters:
            model_id = parameters["model_id"]
            model = self.tokenomics_models.get(model_id)
            if model:
                # Update tokenomics parameters
                if "inflation_rate" in parameters:
                    model.inflation_rate = parameters["inflation_rate"]
                if "deflation_mechanisms" in parameters:
                    model.deflation_mechanisms = parameters["deflation_mechanisms"]
                
                model.last_updated_at = int(time.time())
                self._log("INFO", f"Updated tokenomics for model {model_id}")

    async def _execute_governance_update(self, proposal: GovernanceProposal):
        """Executes a governance update proposal."""
        parameters = proposal.parameters
        
        if "voting_threshold" in parameters:
            # Update voting thresholds
            self._log("INFO", f"Updated voting threshold to {parameters['voting_threshold']}")
        
        if "new_agent_type" in parameters:
            # Add new agent type
            self._log("INFO", f"Added new agent type: {parameters['new_agent_type']}")

    async def _execute_protocol_addition(self, proposal: GovernanceProposal):
        """Executes a protocol addition proposal."""
        parameters = proposal.parameters
        
        if "protocol_type" in parameters:
            # Add new protocol type
            self._log("INFO", f"Added new protocol type: {parameters['protocol_type']}")

    async def adjust_tokenomics_parameters(self, model_id: str, market_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """Dynamically adjusts tokenomics parameters based on market conditions."""
        async with self.mu:
            model = self.tokenomics_models.get(model_id)
            if not model:
                return {"success": False, "error": "Model not found"}
            
            # Analyze market conditions
            inflation_pressure = market_conditions.get("inflation_pressure", 0.5)
            demand_supply_ratio = market_conditions.get("demand_supply_ratio", 1.0)
            volatility = market_conditions.get("volatility", 0.1)
            
            # Adjust inflation rate based on market conditions
            new_inflation_rate = model.inflation_rate
            
            if inflation_pressure > 0.7:  # High inflation pressure
                new_inflation_rate *= 0.8  # Reduce inflation
            elif inflation_pressure < 0.3:  # Low inflation pressure
                new_inflation_rate *= 1.2  # Increase inflation
            
            # Adjust based on demand/supply ratio
            if demand_supply_ratio > 1.2:  # High demand
                new_inflation_rate *= 1.1
            elif demand_supply_ratio < 0.8:  # Low demand
                new_inflation_rate *= 0.9
            
            # Clamp inflation rate
            new_inflation_rate = max(0.0, min(0.2, new_inflation_rate))
            
            # Update model
            old_rate = model.inflation_rate
            model.inflation_rate = new_inflation_rate
            model.last_updated_at = int(time.time())
            
            adjustment_result = {
                "model_id": model_id,
                "old_inflation_rate": old_rate,
                "new_inflation_rate": new_inflation_rate,
                "market_conditions": market_conditions,
                "adjustment_timestamp": int(time.time())
            }
            
            self._log("INFO", f"Adjusted tokenomics for {model_id}", adjustment_result)
            return adjustment_result

    async def run_governance_cycle(self):
        """Runs a complete governance cycle."""
        self._log("INFO", "Starting governance cycle...")
        
        # 1. Process pending proposals
        for proposal_id, proposal in self.governance_proposals.items():
            if proposal.status == "pending":
                # Get consensus from agents
                consensus = await self.multi_agent_governance.get_agent_consensus(proposal_id)
                
                if consensus["consensus_reached"] and consensus["consensus_ratio"] >= proposal.voting_power_required:
                    proposal.status = "passed"
                    self._log("INFO", f"Proposal {proposal_id} passed with {consensus['consensus_ratio']:.2%} support")
                else:
                    proposal.status = "rejected"
                    self._log("INFO", f"Proposal {proposal_id} rejected with {consensus['consensus_ratio']:.2%} support")
        
        # 2. Execute passed proposals
        for proposal_id, proposal in self.governance_proposals.items():
            if proposal.status == "passed":
                await self.execute_proposal(proposal_id)
        
        # 3. Generate new proposals based on market conditions
        await self._generate_autonomous_proposals()
        
        self._log("INFO", "Governance cycle completed.")

    async def _generate_autonomous_proposals(self):
        """Generates new proposals autonomously based on system conditions."""
        # Simulate proposal generation based on system metrics
        if random.random() < 0.3:  # 30% chance of generating a proposal
            proposal_id = await self.create_governance_proposal(
                proposer="autonomous_governance_engine",
                title="Adjust Inflation Rate",
                description="Automatically adjust inflation rate based on market conditions",
                proposal_type="tokenomics_change",
                parameters={
                    "model_id": "ledgus_gov_v1",
                    "inflation_rate": random.uniform(0.02, 0.08),
                    "reason": "Market condition adjustment"
                }
            )
            self._log("INFO", f"Generated autonomous proposal: {proposal_id}")

    def get_tokenomics_status(self) -> Dict[str, Any]:
        """Returns the current status of tokenomics and governance."""
        return {
            "tokenomics_models": {mid: model.to_dict() for mid, model in self.tokenomics_models.items()},
            "governance_proposals": {pid: proposal.to_dict() for pid, proposal in self.governance_proposals.items()},
            "agents": self.multi_agent_governance.agents,
            "voting_power": self.multi_agent_governance.voting_power,
            "logs": list(self.tokenomics_logs),
        }

async def main():
    tokenomics_engine = DynamicTokenomicsEngine()
    
    print("\n--- Initial Tokenomics Status ---")
    status = tokenomics_engine.get_tokenomics_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Creating Governance Proposal ---")
    proposal_id = await tokenomics_engine.create_governance_proposal(
        proposer="0xProposer123",
        title="Increase Inflation Rate",
        description="Increase inflation rate to 7% to incentivize participation",
        proposal_type="tokenomics_change",
        parameters={
            "model_id": "ledgus_gov_v1",
            "inflation_rate": 0.07,
            "reason": "Incentivize participation"
        }
    )
    print(f"Created proposal: {proposal_id}")
    
    print("\n--- Running Governance Cycle ---")
    await tokenomics_engine.run_governance_cycle()
    
    print("\n--- Tokenomics Status After Governance Cycle ---")
    status = tokenomics_engine.get_tokenomics_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Adjusting Tokenomics Parameters ---")
    market_conditions = {
        "inflation_pressure": 0.8,
        "demand_supply_ratio": 1.3,
        "volatility": 0.15
    }
    adjustment_result = await tokenomics_engine.adjust_tokenomics_parameters("ledgus_gov_v1", market_conditions)
    print(json.dumps(adjustment_result, indent=2))
    
    print("\n--- Final Tokenomics Status ---")
    status = tokenomics_engine.get_tokenomics_status()
    print(json.dumps(status, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
