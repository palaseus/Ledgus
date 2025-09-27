import asyncio
import time
import uuid
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional, Deque
import random

class GovernancePolicy:
    def __init__(self, policy_id: str, name: str, description: str,
                 rules: List[str], priority: int, status: str = "active",
                 created_at: Optional[int] = None, updated_at: Optional[int] = None):
        self.policy_id = policy_id
        self.name = name
        self.description = description
        self.rules = rules
        self.priority = priority
        self.status = status
        self.created_at = created_at if created_at is not None else int(time.time())
        self.updated_at = updated_at if updated_at is not None else int(time.time())
        self.performance_metrics: Dict[str, Any] = defaultdict(float)

    def to_dict(self):
        return {
            "policy_id": self.policy_id,
            "name": self.name,
            "description": self.description,
            "rules": self.rules,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "performance_metrics": dict(self.performance_metrics),
        }

class PolicyProposal:
    def __init__(self, proposal_id: str, proposer: str, title: str, description: str,
                 changes: Dict[str, Any], proposal_type: str, status: str = "pending",
                 created_at: Optional[int] = None):
        self.proposal_id = proposal_id
        self.proposer = proposer
        self.title = title
        self.description = description
        self.changes = changes
        self.proposal_type = proposal_type
        self.status = status
        self.created_at = created_at if created_at is not None else int(time.time())
        self.votes: Dict[str, bool] = {}
        self.voting_deadline: int = int(time.time()) + 7 * 24 * 3600

    def to_dict(self):
        return {
            "proposal_id": self.proposal_id,
            "proposer": self.proposer,
            "title": self.title,
            "description": self.description,
            "changes": self.changes,
            "proposal_type": self.proposal_type,
            "status": self.status,
            "created_at": self.created_at,
            "votes": self.votes,
            "voting_deadline": self.voting_deadline,
        }

class AgentVote:
    def __init__(self, agent_id: str, proposal_id: str, vote: bool, reasoning: str,
                 confidence: float, timestamp: int):
        self.agent_id = agent_id
        self.proposal_id = proposal_id
        self.vote = vote
        self.reasoning = reasoning
        self.confidence = confidence
        self.timestamp = timestamp

    def to_dict(self):
        return {
            "agent_id": self.agent_id,
            "proposal_id": self.proposal_id,
            "vote": self.vote,
            "reasoning": self.reasoning,
            "confidence": self.confidence,
            "timestamp": self.timestamp,
        }

class GovernanceLog:
    def __init__(self, log_id: str, timestamp: int, level: str, message: str, details: Dict[str, Any]):
        self.log_id = log_id
        self.timestamp = timestamp
        self.level = level
        self.message = message
        self.details = details

    def to_dict(self):
        return {
            "log_id": self.log_id,
            "timestamp": self.timestamp,
            "level": self.level,
            "message": self.message,
            "details": self.details,
        }
