#!/usr/bin/env python3
"""
Security & Fault Injection Testing for Ledgus v6 Chaos Testing
Implements comprehensive security testing and fault injection mechanisms
"""

import asyncio
import time
import random
import logging
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import hmac
import secrets
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

class SecurityTestType(Enum):
    """Types of security tests."""
    PENETRATION_TEST = "penetration_test"
    CRYPTOGRAPHIC_ATTACK = "cryptographic_attack"
    SIGNATURE_SPOOFING = "signature_spoofing"
    ORACLE_POISONING = "oracle_poisoning"
    COLLATERAL_DRAIN = "collateral_drain"
    GOVERNANCE_ATTACK = "governance_attack"
    PROTOCOL_EXPLOIT = "protocol_exploit"
    MEV_ATTACK = "mev_attack"
    FLASH_LOAN_ATTACK = "flash_loan_attack"
    REENTRANCY_ATTACK = "reentrancy_attack"

class AttackSeverity(Enum):
    """Severity levels for security attacks."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SecurityTestResult:
    """Result of a security test."""
    test_id: str
    test_type: SecurityTestType
    severity: AttackSeverity
    success: bool
    vulnerability_found: bool
    exploit_details: Dict[str, Any]
    mitigation_applied: bool
    detection_time: float
    response_time: float
    timestamp: float
    
    def to_dict(self):
        return asdict(self)

@dataclass
class SecurityVulnerability:
    """Represents a discovered security vulnerability."""
    vulnerability_id: str
    test_type: SecurityTestType
    severity: AttackSeverity
    description: str
    affected_components: List[str]
    exploit_vector: str
    impact_assessment: Dict[str, Any]
    mitigation_suggestions: List[str]
    discovered_at: float
    
    def to_dict(self):
        return asdict(self)

class CryptographicAttacker:
    """Simulates cryptographic attacks."""
    
    def __init__(self):
        self.logger = logging.getLogger("cryptographic_attacker")
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
    
    async def attempt_signature_forgery(self, target_message: str, 
                                      target_signature: str) -> SecurityTestResult:
        """Attempt to forge a signature."""
        test_id = f"sig_forgery_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate signature forgery attempt
            forged_signature = self._generate_forged_signature(target_message)
            
            # Check if forgery is successful
            success = self._verify_signature(target_message, forged_signature)
            
            vulnerability_found = success
            exploit_details = {
                "original_message": target_message,
                "forged_signature": forged_signature,
                "forgery_method": "brute_force_attempt"
            }
            
            detection_time = time.time() - start_time
            response_time = random.uniform(0.1, 2.0)
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.SIGNATURE_SPOOFING,
                severity=AttackSeverity.HIGH if success else AttackSeverity.LOW,
                success=success,
                vulnerability_found=vulnerability_found,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=detection_time,
                response_time=response_time,
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Signature forgery test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.SIGNATURE_SPOOFING,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    def _generate_forged_signature(self, message: str) -> str:
        """Generate a forged signature."""
        # Simulate signature generation
        message_bytes = message.encode()
        signature = self.private_key.sign(
            message_bytes,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature.hex()
    
    def _verify_signature(self, message: str, signature: str) -> bool:
        """Verify a signature."""
        try:
            message_bytes = message.encode()
            signature_bytes = bytes.fromhex(signature)
            
            self.public_key.verify(
                signature_bytes,
                message_bytes,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    async def attempt_key_recovery(self, public_key_data: bytes) -> SecurityTestResult:
        """Attempt to recover private key from public key."""
        test_id = f"key_recovery_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate key recovery attempt
            success = self._attempt_rsa_key_recovery(public_key_data)
            
            exploit_details = {
                "public_key_size": len(public_key_data),
                "recovery_method": "mathematical_analysis",
                "success_probability": 0.001  # Very low for RSA
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.CRYPTOGRAPHIC_ATTACK,
                severity=AttackSeverity.CRITICAL if success else AttackSeverity.LOW,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(1.0, 5.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Key recovery test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.CRYPTOGRAPHIC_ATTACK,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    def _attempt_rsa_key_recovery(self, public_key_data: bytes) -> bool:
        """Attempt to recover RSA private key."""
        # This is a simulation - real key recovery is computationally infeasible
        # for properly generated RSA keys
        return random.random() < 0.001  # Very low success rate

class OracleAttacker:
    """Simulates oracle manipulation attacks."""
    
    def __init__(self):
        self.logger = logging.getLogger("oracle_attacker")
    
    async def attempt_oracle_poisoning(self, oracle_endpoint: str, 
                                     target_price: float) -> SecurityTestResult:
        """Attempt to poison oracle with false price data."""
        test_id = f"oracle_poisoning_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate oracle poisoning
            poisoned_price = target_price * random.uniform(0.5, 2.0)
            success = await self._inject_poisoned_data(oracle_endpoint, poisoned_price)
            
            exploit_details = {
                "oracle_endpoint": oracle_endpoint,
                "original_price": target_price,
                "poisoned_price": poisoned_price,
                "price_manipulation": abs(poisoned_price - target_price) / target_price
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.ORACLE_POISONING,
                severity=AttackSeverity.HIGH if success else AttackSeverity.MEDIUM,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(0.5, 3.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Oracle poisoning test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.ORACLE_POISONING,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    async def _inject_poisoned_data(self, oracle_endpoint: str, poisoned_price: float) -> bool:
        """Inject poisoned data into oracle."""
        # Simulate data injection
        await asyncio.sleep(random.uniform(0.1, 1.0))
        
        # Simulate success/failure based on oracle security
        return random.random() < 0.3  # 30% success rate
    
    async def attempt_price_manipulation(self, target_asset: str, 
                                       manipulation_amount: float) -> SecurityTestResult:
        """Attempt to manipulate asset prices."""
        test_id = f"price_manipulation_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate price manipulation
            success = await self._execute_price_manipulation(target_asset, manipulation_amount)
            
            exploit_details = {
                "target_asset": target_asset,
                "manipulation_amount": manipulation_amount,
                "manipulation_method": "large_trade_execution"
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.ORACLE_POISONING,
                severity=AttackSeverity.MEDIUM,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(1.0, 4.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Price manipulation test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.ORACLE_POISONING,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    async def _execute_price_manipulation(self, target_asset: str, 
                                         manipulation_amount: float) -> bool:
        """Execute price manipulation."""
        # Simulate manipulation execution
        await asyncio.sleep(random.uniform(0.5, 2.0))
        
        # Simulate success based on market conditions
        return random.random() < 0.4  # 40% success rate

class GovernanceAttacker:
    """Simulates governance attacks."""
    
    def __init__(self):
        self.logger = logging.getLogger("governance_attacker")
    
    async def attempt_governance_takeover(self, target_governance: str, 
                                        required_votes: int) -> SecurityTestResult:
        """Attempt to take over governance."""
        test_id = f"governance_takeover_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate governance takeover attempt
            success = await self._execute_governance_takeover(target_governance, required_votes)
            
            exploit_details = {
                "target_governance": target_governance,
                "required_votes": required_votes,
                "takeover_method": "voting_power_accumulation"
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.GOVERNANCE_ATTACK,
                severity=AttackSeverity.CRITICAL if success else AttackSeverity.MEDIUM,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(2.0, 10.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Governance takeover test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.GOVERNANCE_ATTACK,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    async def _execute_governance_takeover(self, target_governance: str, 
                                         required_votes: int) -> bool:
        """Execute governance takeover."""
        # Simulate takeover execution
        await asyncio.sleep(random.uniform(1.0, 5.0))
        
        # Simulate success based on governance security
        return random.random() < 0.1  # 10% success rate
    
    async def attempt_malicious_proposal(self, governance_system: str, 
                                       proposal_content: Dict[str, Any]) -> SecurityTestResult:
        """Attempt to submit malicious governance proposal."""
        test_id = f"malicious_proposal_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate malicious proposal submission
            success = await self._submit_malicious_proposal(governance_system, proposal_content)
            
            exploit_details = {
                "governance_system": governance_system,
                "proposal_content": proposal_content,
                "malicious_intent": "system_manipulation"
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.GOVERNANCE_ATTACK,
                severity=AttackSeverity.HIGH if success else AttackSeverity.MEDIUM,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(1.0, 6.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Malicious proposal test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.GOVERNANCE_ATTACK,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    async def _submit_malicious_proposal(self, governance_system: str, 
                                       proposal_content: Dict[str, Any]) -> bool:
        """Submit malicious proposal."""
        # Simulate proposal submission
        await asyncio.sleep(random.uniform(0.5, 3.0))
        
        # Simulate success based on governance validation
        return random.random() < 0.2  # 20% success rate

class ProtocolExploiter:
    """Simulates protocol exploitation attacks."""
    
    def __init__(self):
        self.logger = logging.getLogger("protocol_exploiter")
    
    async def attempt_reentrancy_attack(self, target_contract: str, 
                                       attack_amount: float) -> SecurityTestResult:
        """Attempt reentrancy attack on smart contract."""
        test_id = f"reentrancy_attack_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate reentrancy attack
            success = await self._execute_reentrancy_attack(target_contract, attack_amount)
            
            exploit_details = {
                "target_contract": target_contract,
                "attack_amount": attack_amount,
                "attack_vector": "reentrancy_vulnerability"
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.REENTRANCY_ATTACK,
                severity=AttackSeverity.HIGH if success else AttackSeverity.MEDIUM,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(1.0, 5.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Reentrancy attack test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.REENTRANCY_ATTACK,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    async def _execute_reentrancy_attack(self, target_contract: str, 
                                       attack_amount: float) -> bool:
        """Execute reentrancy attack."""
        # Simulate attack execution
        await asyncio.sleep(random.uniform(0.5, 3.0))
        
        # Simulate success based on contract security
        return random.random() < 0.15  # 15% success rate
    
    async def attempt_flash_loan_attack(self, target_protocol: str, 
                                      loan_amount: float) -> SecurityTestResult:
        """Attempt flash loan attack."""
        test_id = f"flash_loan_attack_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Simulate flash loan attack
            success = await self._execute_flash_loan_attack(target_protocol, loan_amount)
            
            exploit_details = {
                "target_protocol": target_protocol,
                "loan_amount": loan_amount,
                "attack_vector": "flash_loan_manipulation"
            }
            
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.FLASH_LOAN_ATTACK,
                severity=AttackSeverity.HIGH if success else AttackSeverity.MEDIUM,
                success=success,
                vulnerability_found=success,
                exploit_details=exploit_details,
                mitigation_applied=not success,
                detection_time=time.time() - start_time,
                response_time=random.uniform(1.0, 4.0),
                timestamp=time.time()
            )
            
        except Exception as e:
            self.logger.error(f"Flash loan attack test failed: {e}")
            return SecurityTestResult(
                test_id=test_id,
                test_type=SecurityTestType.FLASH_LOAN_ATTACK,
                severity=AttackSeverity.LOW,
                success=False,
                vulnerability_found=False,
                exploit_details={"error": str(e)},
                mitigation_applied=True,
                detection_time=time.time() - start_time,
                response_time=0.0,
                timestamp=time.time()
            )
    
    async def _execute_flash_loan_attack(self, target_protocol: str, 
                                       loan_amount: float) -> bool:
        """Execute flash loan attack."""
        # Simulate attack execution
        await asyncio.sleep(random.uniform(1.0, 3.0))
        
        # Simulate success based on protocol security
        return random.random() < 0.25  # 25% success rate

class SecurityTestCoordinator:
    """Coordinates comprehensive security testing."""
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed or int(time.time())
        random.seed(self.seed)
        self.logger = logging.getLogger("security_test_coordinator")
        self.test_results: List[SecurityTestResult] = []
        self.vulnerabilities: List[SecurityVulnerability] = []
        
        # Initialize attackers
        self.crypto_attacker = CryptographicAttacker()
        self.oracle_attacker = OracleAttacker()
        self.governance_attacker = GovernanceAttacker()
        self.protocol_exploiter = ProtocolExploiter()
    
    async def run_comprehensive_security_test(self, target_system: Any) -> List[SecurityTestResult]:
        """Run comprehensive security tests."""
        self.logger.info("Starting comprehensive security testing")
        
        # Run cryptographic tests
        crypto_results = await self._run_cryptographic_tests(target_system)
        self.test_results.extend(crypto_results)
        
        # Run oracle tests
        oracle_results = await self._run_oracle_tests(target_system)
        self.test_results.extend(oracle_results)
        
        # Run governance tests
        governance_results = await self._run_governance_tests(target_system)
        self.test_results.extend(governance_results)
        
        # Run protocol tests
        protocol_results = await self._run_protocol_tests(target_system)
        self.test_results.extend(protocol_results)
        
        # Analyze results and identify vulnerabilities
        await self._analyze_results()
        
        self.logger.info(f"Security testing completed. {len(self.test_results)} tests run.")
        return self.test_results
    
    async def _run_cryptographic_tests(self, target_system: Any) -> List[SecurityTestResult]:
        """Run cryptographic security tests."""
        results = []
        
        # Test signature forgery
        sig_result = await self.crypto_attacker.attempt_signature_forgery(
            "test_message", "target_signature"
        )
        results.append(sig_result)
        
        # Test key recovery
        key_result = await self.crypto_attacker.attempt_key_recovery(
            b"fake_public_key_data"
        )
        results.append(key_result)
        
        return results
    
    async def _run_oracle_tests(self, target_system: Any) -> List[SecurityTestResult]:
        """Run oracle security tests."""
        results = []
        
        # Test oracle poisoning
        oracle_result = await self.oracle_attacker.attempt_oracle_poisoning(
            "https://oracle.example.com/price", 1000.0
        )
        results.append(oracle_result)
        
        # Test price manipulation
        price_result = await self.oracle_attacker.attempt_price_manipulation(
            "ETH", 0.1
        )
        results.append(price_result)
        
        return results
    
    async def _run_governance_tests(self, target_system: Any) -> List[SecurityTestResult]:
        """Run governance security tests."""
        results = []
        
        # Test governance takeover
        takeover_result = await self.governance_attacker.attempt_governance_takeover(
            "ledgus_governance", 1000
        )
        results.append(takeover_result)
        
        # Test malicious proposal
        proposal_result = await self.governance_attacker.attempt_malicious_proposal(
            "ledgus_governance", {"type": "malicious", "content": "harmful_proposal"}
        )
        results.append(proposal_result)
        
        return results
    
    async def _run_protocol_tests(self, target_system: Any) -> List[SecurityTestResult]:
        """Run protocol security tests."""
        results = []
        
        # Test reentrancy attack
        reentrancy_result = await self.protocol_exploiter.attempt_reentrancy_attack(
            "ledgus_contract", 1000.0
        )
        results.append(reentrancy_result)
        
        # Test flash loan attack
        flash_loan_result = await self.protocol_exploiter.attempt_flash_loan_attack(
            "ledgus_protocol", 1000000.0
        )
        results.append(flash_loan_result)
        
        return results
    
    async def _analyze_results(self):
        """Analyze test results and identify vulnerabilities."""
        for result in self.test_results:
            if result.vulnerability_found:
                vulnerability = SecurityVulnerability(
                    vulnerability_id=f"vuln_{int(time.time())}",
                    test_type=result.test_type,
                    severity=result.severity,
                    description=f"Vulnerability found in {result.test_type.value}",
                    affected_components=[result.test_id],
                    exploit_vector=result.exploit_details.get("attack_vector", "unknown"),
                    impact_assessment={
                        "severity": result.severity.value,
                        "exploit_success": result.success,
                        "detection_time": result.detection_time
                    },
                    mitigation_suggestions=self._get_mitigation_suggestions(result),
                    discovered_at=result.timestamp
                )
                self.vulnerabilities.append(vulnerability)
    
    def _get_mitigation_suggestions(self, result: SecurityTestResult) -> List[str]:
        """Get mitigation suggestions for a test result."""
        suggestions = []
        
        if result.test_type == SecurityTestType.SIGNATURE_SPOOFING:
            suggestions.extend([
                "Implement signature verification with proper validation",
                "Use multi-signature schemes for critical operations",
                "Add timestamp-based nonce to prevent replay attacks"
            ])
        elif result.test_type == SecurityTestType.ORACLE_POISONING:
            suggestions.extend([
                "Implement multiple oracle sources with price aggregation",
                "Add price deviation checks and circuit breakers",
                "Use time-weighted average prices (TWAP) for stability"
            ])
        elif result.test_type == SecurityTestType.GOVERNANCE_ATTACK:
            suggestions.extend([
                "Implement governance delay mechanisms",
                "Add proposal validation and filtering",
                "Use multi-signature governance for critical decisions"
            ])
        elif result.test_type == SecurityTestType.REENTRANCY_ATTACK:
            suggestions.extend([
                "Implement reentrancy guards (checks-effects-interactions pattern)",
                "Use pull-over-push payment patterns",
                "Add state validation before external calls"
            ])
        
        return suggestions
    
    def get_security_summary(self) -> Dict[str, Any]:
        """Get comprehensive security test summary."""
        total_tests = len(self.test_results)
        successful_attacks = sum(1 for r in self.test_results if r.success)
        vulnerabilities_found = len(self.vulnerabilities)
        
        severity_counts = {}
        for result in self.test_results:
            severity = result.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        return {
            "total_tests": total_tests,
            "successful_attacks": successful_attacks,
            "attack_success_rate": successful_attacks / total_tests if total_tests > 0 else 0.0,
            "vulnerabilities_found": vulnerabilities_found,
            "severity_distribution": severity_counts,
            "test_results": [r.to_dict() for r in self.test_results],
            "vulnerabilities": [v.to_dict() for v in self.vulnerabilities]
        }

# Example usage
async def example_security_testing():
    """Example of security testing."""
    coordinator = SecurityTestCoordinator(seed=42)
    
    # Run comprehensive security tests
    results = await coordinator.run_comprehensive_security_test("mock_target_system")
    
    # Get security summary
    summary = coordinator.get_security_summary()
    
    print(f"Security Testing Results:")
    print(f"  Total tests: {summary['total_tests']}")
    print(f"  Successful attacks: {summary['successful_attacks']}")
    print(f"  Attack success rate: {summary['attack_success_rate']:.2f}")
    print(f"  Vulnerabilities found: {summary['vulnerabilities_found']}")
    print(f"  Severity distribution: {summary['severity_distribution']}")
    
    # Print vulnerability details
    for vuln in summary['vulnerabilities']:
        print(f"\nVulnerability: {vuln['description']}")
        print(f"  Severity: {vuln['severity']}")
        print(f"  Mitigation suggestions: {vuln['mitigation_suggestions']}")

if __name__ == "__main__":
    asyncio.run(example_security_testing())
