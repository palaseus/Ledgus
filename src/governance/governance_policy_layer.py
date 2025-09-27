#!/usr/bin/env python3
"""
Ledgus v3 - Governance & Policy Layer

Provides modular governance capabilities with dynamic configuration,
on-chain/off-chain voting, and automated policy enforcement.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import uuid
from collections import defaultdict
import aiohttp
import web3
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct


class GovernanceType(Enum):
    """Governance types"""
    ON_CHAIN = "on_chain"
    OFF_CHAIN = "off_chain"
    HYBRID = "hybrid"
    DAO = "dao"


class PolicyType(Enum):
    """Policy types"""
    CHAIN_CONFIG = "chain_config"
    TOKEN_CONFIG = "token_config"
    SWAP_STRATEGY = "swap_strategy"
    RISK_MANAGEMENT = "risk_management"
    FEE_STRUCTURE = "fee_structure"
    SECURITY_POLICY = "security_policy"


class VotingStatus(Enum):
    """Voting status"""
    PENDING = "pending"
    ACTIVE = "active"
    PASSED = "passed"
    REJECTED = "rejected"
    EXPIRED = "expired"
    EXECUTED = "executed"


class PolicyStatus(Enum):
    """Policy status"""
    DRAFT = "draft"
    PROPOSED = "proposed"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DEPRECATED = "deprecated"


@dataclass
class GovernanceProposal:
    """Governance proposal"""
    proposal_id: str
    title: str
    description: str
    proposal_type: PolicyType
    proposer: str
    content: Dict[str, Any]
    voting_period: int
    execution_delay: int
    quorum_threshold: float
    approval_threshold: float
    status: VotingStatus
    votes_for: int
    votes_against: int
    total_votes: int
    created_at: datetime
    voting_start: datetime
    voting_end: datetime
    executed_at: Optional[datetime]
    execution_tx_hash: Optional[str]
    metadata: Dict[str, Any]


@dataclass
class Policy:
    """Policy definition"""
    policy_id: str
    name: str
    policy_type: PolicyType
    version: str
    content: Dict[str, Any]
    status: PolicyStatus
    created_by: str
    created_at: datetime
    updated_at: datetime
    effective_from: datetime
    effective_until: Optional[datetime]
    dependencies: List[str]
    conflicts: List[str]
    metadata: Dict[str, Any]


@dataclass
class Vote:
    """Vote record"""
    vote_id: str
    proposal_id: str
    voter: str
    vote_type: str  # "for", "against", "abstain"
    weight: float
    signature: str
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class GovernanceConfig:
    """Governance configuration"""
    governance_type: GovernanceType
    voting_token: str
    voting_contract: str
    quorum_threshold: float
    approval_threshold: float
    voting_period: int
    execution_delay: int
    max_proposals: int
    proposal_deposit: int
    metadata: Dict[str, Any]


@dataclass
class ChainConfig:
    """Chain configuration"""
    chain_id: str
    name: str
    rpc_url: str
    enabled: bool
    priority: int
    max_gas_price: int
    max_slippage: float
    supported_tokens: List[str]
    bridge_contracts: List[str]
    governance_contract: Optional[str]
    metadata: Dict[str, Any]


@dataclass
class TokenConfig:
    """Token configuration"""
    token_id: str
    symbol: str
    chain_id: str
    address: str
    decimals: int
    enabled: bool
    min_amount: int
    max_amount: int
    fee_rate: float
    risk_level: str
    metadata: Dict[str, Any]


@dataclass
class SwapStrategy:
    """Swap strategy configuration"""
    strategy_id: str
    name: str
    description: str
    algorithm: str
    parameters: Dict[str, Any]
    enabled: bool
    priority: int
    risk_tolerance: float
    max_slippage: float
    max_fee: int
    metadata: Dict[str, Any]


@dataclass
class RiskManagementPolicy:
    """Risk management policy"""
    policy_id: str
    name: str
    max_risk_score: float
    risk_factors: Dict[str, float]
    mitigation_strategies: List[str]
    emergency_stop: bool
    auto_hedge: bool
    max_exposure: float
    metadata: Dict[str, Any]


@dataclass
class FeeStructure:
    """Fee structure configuration"""
    structure_id: str
    name: str
    base_fee: float
    fee_rate: float
    minimum_fee: int
    maximum_fee: int
    fee_recipients: List[str]
    fee_distribution: Dict[str, float]
    metadata: Dict[str, Any]


@dataclass
class SecurityPolicy:
    """Security policy configuration"""
    policy_id: str
    name: str
    security_level: str
    authentication_required: bool
    multi_sig_required: bool
    audit_required: bool
    whitelist_enabled: bool
    blacklist_enabled: bool
    rate_limiting: Dict[str, int]
    metadata: Dict[str, Any]


class GovernanceEngine:
    """Main governance engine"""
    
    def __init__(self, config: GovernanceConfig):
        self.config = config
        self.proposals: Dict[str, GovernanceProposal] = {}
        self.policies: Dict[str, Policy] = {}
        self.votes: Dict[str, List[Vote]] = defaultdict(list)
        self.logger = logging.getLogger("GovernanceEngine")
        
        # Initialize governance components
        self.policy_manager = PolicyManager()
        self.voting_system = VotingSystem(config)
        self.execution_engine = PolicyExecutionEngine()
        self.compliance_checker = ComplianceChecker()
        
        # Initialize on-chain integration if configured
        if config.governance_type in [GovernanceType.ON_CHAIN, GovernanceType.HYBRID]:
            self.on_chain_integration = OnChainIntegration(config)
        else:
            self.on_chain_integration = None
    
    async def create_proposal(self, 
                            title: str, 
                            description: str, 
                            proposal_type: PolicyType,
                            proposer: str,
                            content: Dict[str, Any]) -> str:
        """Create a new governance proposal"""
        proposal_id = str(uuid.uuid4())
        
        proposal = GovernanceProposal(
            proposal_id=proposal_id,
            title=title,
            description=description,
            proposal_type=proposal_type,
            proposer=proposer,
            content=content,
            voting_period=self.config.voting_period,
            execution_delay=self.config.execution_delay,
            quorum_threshold=self.config.quorum_threshold,
            approval_threshold=self.config.approval_threshold,
            status=VotingStatus.PENDING,
            votes_for=0,
            votes_against=0,
            total_votes=0,
            created_at=datetime.now(),
            voting_start=datetime.now() + timedelta(seconds=self.config.execution_delay),
            voting_end=datetime.now() + timedelta(seconds=self.config.execution_delay + self.config.voting_period),
            executed_at=None,
            execution_tx_hash=None,
            metadata={}
        )
        
        # Validate proposal
        validation_result = await self.validate_proposal(proposal)
        if not validation_result.valid:
            raise ValueError(f"Proposal validation failed: {validation_result.errors}")
        
        # Store proposal
        self.proposals[proposal_id] = proposal
        self.votes[proposal_id] = []
        
        # Submit to on-chain if configured
        if self.on_chain_integration:
            await self.on_chain_integration.submit_proposal(proposal)
        
        self.logger.info(f"Created proposal {proposal_id}: {title}")
        return proposal_id
    
    async def vote_on_proposal(self, 
                             proposal_id: str, 
                             voter: str, 
                             vote_type: str, 
                             weight: float,
                             signature: str) -> bool:
        """Vote on a proposal"""
        if proposal_id not in self.proposals:
            raise ValueError(f"Proposal {proposal_id} not found")
        
        proposal = self.proposals[proposal_id]
        
        # Check if voting is active
        if proposal.status != VotingStatus.ACTIVE:
            if proposal.status == VotingStatus.PENDING:
                # Activate voting if it's time
                if datetime.now() >= proposal.voting_start:
                    proposal.status = VotingStatus.ACTIVE
                else:
                    raise ValueError("Voting not yet started")
            else:
                raise ValueError(f"Voting not active, status: {proposal.status}")
        
        # Check if voting period has ended
        if datetime.now() > proposal.voting_end:
            proposal.status = VotingStatus.EXPIRED
            raise ValueError("Voting period has ended")
        
        # Validate vote
        vote_validation = await self.validate_vote(proposal_id, voter, vote_type, weight, signature)
        if not vote_validation.valid:
            raise ValueError(f"Vote validation failed: {vote_validation.errors}")
        
        # Create vote record
        vote = Vote(
            vote_id=str(uuid.uuid4()),
            proposal_id=proposal_id,
            voter=voter,
            vote_type=vote_type,
            weight=weight,
            signature=signature,
            timestamp=datetime.now(),
            metadata={}
        )
        
        # Store vote
        self.votes[proposal_id].append(vote)
        
        # Update proposal vote counts
        if vote_type == "for":
            proposal.votes_for += weight
        elif vote_type == "against":
            proposal.votes_against += weight
        
        proposal.total_votes += weight
        
        # Check if proposal has passed
        await self.check_proposal_status(proposal_id)
        
        self.logger.info(f"Vote recorded for proposal {proposal_id}: {vote_type} (weight: {weight})")
        return True
    
    async def check_proposal_status(self, proposal_id: str) -> VotingStatus:
        """Check and update proposal status"""
        proposal = self.proposals[proposal_id]
        
        # Check if voting period has ended
        if datetime.now() > proposal.voting_end and proposal.status == VotingStatus.ACTIVE:
            # Check if quorum is met
            quorum_met = proposal.total_votes >= (proposal.quorum_threshold * 100)  # Assuming 100 total possible votes
            
            # Check if approval threshold is met
            if proposal.total_votes > 0:
                approval_ratio = proposal.votes_for / proposal.total_votes
                approval_met = approval_ratio >= proposal.approval_threshold
            else:
                approval_met = False
            
            if quorum_met and approval_met:
                proposal.status = VotingStatus.PASSED
            else:
                proposal.status = VotingStatus.REJECTED
            
            self.logger.info(f"Proposal {proposal_id} status updated to {proposal.status}")
        
        return proposal.status
    
    async def execute_proposal(self, proposal_id: str, executor: str) -> bool:
        """Execute a passed proposal"""
        proposal = self.proposals[proposal_id]
        
        if proposal.status != VotingStatus.PASSED:
            raise ValueError(f"Proposal {proposal_id} has not passed, status: {proposal.status}")
        
        # Check execution delay
        if datetime.now() < proposal.voting_end + timedelta(seconds=proposal.execution_delay):
            raise ValueError("Execution delay not yet passed")
        
        try:
            # Execute the proposal
            execution_result = await self.execution_engine.execute_proposal(proposal)
            
            if execution_result.success:
                proposal.status = VotingStatus.EXECUTED
                proposal.executed_at = datetime.now()
                proposal.execution_tx_hash = execution_result.tx_hash
                
                # Update policies
                await self.update_policies_from_proposal(proposal)
                
                self.logger.info(f"Proposal {proposal_id} executed successfully")
                return True
            else:
                self.logger.error(f"Proposal {proposal_id} execution failed: {execution_result.error}")
                return False
                
        except Exception as e:
            self.logger.error(f"Proposal {proposal_id} execution error: {e}")
            return False
    
    async def validate_proposal(self, proposal: GovernanceProposal) -> ValidationResult:
        """Validate a proposal"""
        errors = []
        
        # Check proposal content
        if not proposal.title or len(proposal.title) < 10:
            errors.append("Title must be at least 10 characters")
        
        if not proposal.description or len(proposal.description) < 50:
            errors.append("Description must be at least 50 characters")
        
        # Check proposal type specific validation
        if proposal.proposal_type == PolicyType.CHAIN_CONFIG:
            if "chain_id" not in proposal.content:
                errors.append("Chain configuration must include chain_id")
        
        elif proposal.proposal_type == PolicyType.TOKEN_CONFIG:
            if "token_id" not in proposal.content:
                errors.append("Token configuration must include token_id")
        
        elif proposal.proposal_type == PolicyType.SWAP_STRATEGY:
            if "algorithm" not in proposal.content:
                errors.append("Swap strategy must include algorithm")
        
        # Check for conflicts with existing policies
        conflicts = await self.check_policy_conflicts(proposal)
        if conflicts:
            errors.extend([f"Conflicts with existing policies: {', '.join(conflicts)}"])
        
        return ValidationResult(valid=len(errors) == 0, errors=errors)
    
    async def validate_vote(self, proposal_id: str, voter: str, vote_type: str, weight: float, signature: str) -> ValidationResult:
        """Validate a vote"""
        errors = []
        
        # Check if voter has already voted
        existing_votes = [v for v in self.votes[proposal_id] if v.voter == voter]
        if existing_votes:
            errors.append("Voter has already voted on this proposal")
        
        # Validate vote type
        if vote_type not in ["for", "against", "abstain"]:
            errors.append("Invalid vote type")
        
        # Validate weight
        if weight <= 0:
            errors.append("Vote weight must be positive")
        
        # Validate signature
        if not await self.verify_vote_signature(proposal_id, voter, vote_type, weight, signature):
            errors.append("Invalid vote signature")
        
        return ValidationResult(valid=len(errors) == 0, errors=errors)
    
    async def verify_vote_signature(self, proposal_id: str, voter: str, vote_type: str, weight: float, signature: str) -> bool:
        """Verify vote signature"""
        try:
            # Create message to sign
            message = f"{proposal_id}:{voter}:{vote_type}:{weight}:{int(time.time())}"
            message_hash = encode_defunct(text=message)
            
            # Verify signature
            recovered_address = Account.recover_message(message_hash, signature=signature)
            return recovered_address.lower() == voter.lower()
        except Exception as e:
            self.logger.error(f"Signature verification failed: {e}")
            return False
    
    async def check_policy_conflicts(self, proposal: GovernanceProposal) -> List[str]:
        """Check for conflicts with existing policies"""
        conflicts = []
        
        # Check for conflicts based on proposal type
        if proposal.proposal_type == PolicyType.CHAIN_CONFIG:
            chain_id = proposal.content.get("chain_id")
            if chain_id:
                # Check if chain is already configured
                for policy in self.policies.values():
                    if (policy.policy_type == PolicyType.CHAIN_CONFIG and 
                        policy.content.get("chain_id") == chain_id and
                        policy.status == PolicyStatus.ACTIVE):
                        conflicts.append(f"Chain {chain_id} already configured in policy {policy.policy_id}")
        
        elif proposal.proposal_type == PolicyType.TOKEN_CONFIG:
            token_id = proposal.content.get("token_id")
            if token_id:
                # Check if token is already configured
                for policy in self.policies.values():
                    if (policy.policy_type == PolicyType.TOKEN_CONFIG and 
                        policy.content.get("token_id") == token_id and
                        policy.status == PolicyStatus.ACTIVE):
                        conflicts.append(f"Token {token_id} already configured in policy {policy.policy_id}")
        
        return conflicts
    
    async def update_policies_from_proposal(self, proposal: GovernanceProposal):
        """Update policies based on executed proposal"""
        policy_id = str(uuid.uuid4())
        
        policy = Policy(
            policy_id=policy_id,
            name=proposal.title,
            policy_type=proposal.proposal_type,
            version="1.0",
            content=proposal.content,
            status=PolicyStatus.ACTIVE,
            created_by=proposal.proposer,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            effective_from=datetime.now(),
            effective_until=None,
            dependencies=[],
            conflicts=[],
            metadata=proposal.metadata
        )
        
        # Deactivate conflicting policies
        await self.deactivate_conflicting_policies(policy)
        
        # Store new policy
        self.policies[policy_id] = policy
        
        # Apply policy to system
        await self.apply_policy(policy)
        
        self.logger.info(f"Policy {policy_id} created and applied from proposal {proposal.proposal_id}")
    
    async def deactivate_conflicting_policies(self, new_policy: Policy):
        """Deactivate policies that conflict with the new policy"""
        for policy in self.policies.values():
            if policy.status == PolicyStatus.ACTIVE:
                # Check for conflicts
                if self.policies_conflict(new_policy, policy):
                    policy.status = PolicyStatus.DEPRECATED
                    policy.updated_at = datetime.now()
                    self.logger.info(f"Deactivated conflicting policy {policy.policy_id}")
    
    def policies_conflict(self, policy1: Policy, policy2: Policy) -> bool:
        """Check if two policies conflict"""
        # Same type policies might conflict
        if policy1.policy_type == policy2.policy_type:
            if policy1.policy_type == PolicyType.CHAIN_CONFIG:
                return (policy1.content.get("chain_id") == policy2.content.get("chain_id"))
            elif policy1.policy_type == PolicyType.TOKEN_CONFIG:
                return (policy1.content.get("token_id") == policy2.content.get("token_id"))
        
        return False
    
    async def apply_policy(self, policy: Policy):
        """Apply a policy to the system"""
        if policy.policy_type == PolicyType.CHAIN_CONFIG:
            await self.apply_chain_config(policy)
        elif policy.policy_type == PolicyType.TOKEN_CONFIG:
            await self.apply_token_config(policy)
        elif policy.policy_type == PolicyType.SWAP_STRATEGY:
            await self.apply_swap_strategy(policy)
        elif policy.policy_type == PolicyType.RISK_MANAGEMENT:
            await self.apply_risk_management_policy(policy)
        elif policy.policy_type == PolicyType.FEE_STRUCTURE:
            await self.apply_fee_structure(policy)
        elif policy.policy_type == PolicyType.SECURITY_POLICY:
            await self.apply_security_policy(policy)
    
    async def apply_chain_config(self, policy: Policy):
        """Apply chain configuration policy"""
        # Implementation would update chain configurations
        self.logger.info(f"Applied chain configuration policy {policy.policy_id}")
    
    async def apply_token_config(self, policy: Policy):
        """Apply token configuration policy"""
        # Implementation would update token configurations
        self.logger.info(f"Applied token configuration policy {policy.policy_id}")
    
    async def apply_swap_strategy(self, policy: Policy):
        """Apply swap strategy policy"""
        # Implementation would update swap strategies
        self.logger.info(f"Applied swap strategy policy {policy.policy_id}")
    
    async def apply_risk_management_policy(self, policy: Policy):
        """Apply risk management policy"""
        # Implementation would update risk management settings
        self.logger.info(f"Applied risk management policy {policy.policy_id}")
    
    async def apply_fee_structure(self, policy: Policy):
        """Apply fee structure policy"""
        # Implementation would update fee structures
        self.logger.info(f"Applied fee structure policy {policy.policy_id}")
    
    async def apply_security_policy(self, policy: Policy):
        """Apply security policy"""
        # Implementation would update security settings
        self.logger.info(f"Applied security policy {policy.policy_id}")
    
    def get_proposal(self, proposal_id: str) -> Optional[GovernanceProposal]:
        """Get a proposal by ID"""
        return self.proposals.get(proposal_id)
    
    def get_policy(self, policy_id: str) -> Optional[Policy]:
        """Get a policy by ID"""
        return self.policies.get(policy_id)
    
    def get_active_policies(self) -> List[Policy]:
        """Get all active policies"""
        return [policy for policy in self.policies.values() if policy.status == PolicyStatus.ACTIVE]
    
    def get_policies_by_type(self, policy_type: PolicyType) -> List[Policy]:
        """Get policies by type"""
        return [policy for policy in self.policies.values() if policy.policy_type == policy_type]


class PolicyManager:
    """Manages policy lifecycle"""
    
    def __init__(self):
        self.policies: Dict[str, Policy] = {}
        self.logger = logging.getLogger("PolicyManager")
    
    async def create_policy(self, policy: Policy) -> str:
        """Create a new policy"""
        self.policies[policy.policy_id] = policy
        self.logger.info(f"Created policy {policy.policy_id}")
        return policy.policy_id
    
    async def update_policy(self, policy_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing policy"""
        if policy_id not in self.policies:
            return False
        
        policy = self.policies[policy_id]
        
        # Update policy fields
        for key, value in updates.items():
            if hasattr(policy, key):
                setattr(policy, key, value)
        
        policy.updated_at = datetime.now()
        self.logger.info(f"Updated policy {policy_id}")
        return True
    
    async def deactivate_policy(self, policy_id: str) -> bool:
        """Deactivate a policy"""
        if policy_id not in self.policies:
            return False
        
        policy = self.policies[policy_id]
        policy.status = PolicyStatus.SUSPENDED
        policy.updated_at = datetime.now()
        
        self.logger.info(f"Deactivated policy {policy_id}")
        return True


class VotingSystem:
    """Handles voting operations"""
    
    def __init__(self, config: GovernanceConfig):
        self.config = config
        self.logger = logging.getLogger("VotingSystem")
    
    async def calculate_voting_power(self, voter: str) -> float:
        """Calculate voting power for a voter"""
        # Implementation would calculate voting power based on token holdings
        # For now, return a default value
        return 1.0
    
    async def check_quorum(self, proposal_id: str, total_votes: float) -> bool:
        """Check if quorum is met"""
        # Implementation would check quorum requirements
        return total_votes >= (self.config.quorum_threshold * 100)


class PolicyExecutionEngine:
    """Executes policy changes"""
    
    def __init__(self):
        self.logger = logging.getLogger("PolicyExecutionEngine")
    
    async def execute_proposal(self, proposal: GovernanceProposal) -> ExecutionResult:
        """Execute a proposal"""
        try:
            # Implementation would execute the proposal
            # For now, simulate execution
            await asyncio.sleep(1)  # Simulate execution time
            
            return ExecutionResult(
                success=True,
                tx_hash="0x" + hashlib.sha256(proposal.proposal_id.encode()).hexdigest()[:64],
                error=None
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                tx_hash=None,
                error=str(e)
            )


class ComplianceChecker:
    """Checks policy compliance"""
    
    def __init__(self):
        self.logger = logging.getLogger("ComplianceChecker")
    
    async def check_compliance(self, action: str, context: Dict[str, Any]) -> ComplianceResult:
        """Check if an action complies with policies"""
        # Implementation would check compliance
        return ComplianceResult(compliant=True, violations=[])


class OnChainIntegration:
    """On-chain governance integration"""
    
    def __init__(self, config: GovernanceConfig):
        self.config = config
        self.w3 = Web3(Web3.HTTPProvider(config.voting_contract))
        self.logger = logging.getLogger("OnChainIntegration")
    
    async def submit_proposal(self, proposal: GovernanceProposal):
        """Submit proposal to on-chain governance"""
        # Implementation would submit to on-chain governance contract
        self.logger.info(f"Submitted proposal {proposal.proposal_id} to on-chain governance")


# Data classes for results
@dataclass
class ValidationResult:
    valid: bool
    errors: List[str]


@dataclass
class ExecutionResult:
    success: bool
    tx_hash: Optional[str]
    error: Optional[str]


@dataclass
class ComplianceResult:
    compliant: bool
    violations: List[str]


# Example usage
async def main():
    """Example usage of governance system"""
    # Create governance configuration
    config = GovernanceConfig(
        governance_type=GovernanceType.HYBRID,
        voting_token="LEDGUS",
        voting_contract="0x1234567890123456789012345678901234567890",
        quorum_threshold=0.1,  # 10%
        approval_threshold=0.5,  # 50%
        voting_period=7 * 24 * 3600,  # 7 days
        execution_delay=24 * 3600,  # 1 day
        max_proposals=100,
        proposal_deposit=1000,
        metadata={}
    )
    
    # Create governance engine
    governance = GovernanceEngine(config)
    
    # Create a proposal
    proposal_id = await governance.create_proposal(
        title="Add Ethereum Mainnet Support",
        description="This proposal adds support for Ethereum mainnet with USDC and ETH tokens",
        proposal_type=PolicyType.CHAIN_CONFIG,
        proposer="0x1234567890123456789012345678901234567890",
        content={
            "chain_id": "ethereum_mainnet",
            "name": "Ethereum Mainnet",
            "rpc_url": "https://mainnet.infura.io/v3/YOUR_PROJECT_ID",
            "enabled": True,
            "priority": 1,
            "max_gas_price": 100000000000,  # 100 gwei
            "max_slippage": 0.01,
            "supported_tokens": ["USDC", "ETH"],
            "bridge_contracts": ["0x1234567890123456789012345678901234567890"]
        }
    )
    
    print(f"Created proposal: {proposal_id}")
    
    # Vote on proposal
    await governance.vote_on_proposal(
        proposal_id=proposal_id,
        voter="0x1234567890123456789012345678901234567890",
        vote_type="for",
        weight=1.0,
        signature="0x1234567890123456789012345678901234567890"
    )
    
    print("Vote recorded")
    
    # Check proposal status
    status = await governance.check_proposal_status(proposal_id)
    print(f"Proposal status: {status}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
