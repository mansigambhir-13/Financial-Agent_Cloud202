"""
Compliance Checker for Financial Advisory
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from ..utils.logger import get_logger

logger = get_logger(__name__)


class Jurisdiction(Enum):
    US = "United States"
    EU = "European Union"
    UK = "United Kingdom"
    CANADA = "Canada"
    AUSTRALIA = "Australia"


@dataclass
class ComplianceResult:
    is_compliant: bool
    issues: List[str]
    required_disclaimers: List[str]
    regulations_referenced: List[str]
    risk_level: str


class ComplianceChecker:
    """
    Comprehensive compliance checking for financial advice
    """
    
    def __init__(
        self,
        jurisdictions: List[str],
        check_regulations: bool = True
    ):
        self.jurisdictions = [Jurisdiction[j] for j in jurisdictions]
        self.check_regulations = check_regulations
        
        # Load regulation patterns
        self._load_regulation_patterns()
        
        # Load required disclaimers
        self._load_disclaimers()
        
        logger.info(f"Compliance checker initialized for: {jurisdictions}")
    
    def _load_regulation_patterns(self):
        """Load patterns for regulatory compliance"""
        self.regulation_patterns = {
            Jurisdiction.US: {
                "securities_act": r"(?i)(securities|SEC|FINRA|investment advisor)",
                "tax_code": r"(?i)(IRS|tax|401k|IRA|capital gains)",
                "consumer_protection": r"(?i)(CFPB|fair lending|TILA|RESPA)"
            },
            Jurisdiction.EU: {
                "mifid": r"(?i)(MiFID|investment services|financial instruments)",
                "gdpr": r"(?i)(personal data|privacy|GDPR)",
                "psd2": r"(?i)(payment services|PSD2|open banking)"
            }
        }
    
    def _load_disclaimers(self):
        """Load required disclaimers by jurisdiction"""
        self.disclaimers = {
            Jurisdiction.US: [
                "This information does not constitute investment advice under US securities law.",
                "Tax implications may vary. Consult a tax professional.",
                "FDIC insurance limits may apply to bank deposits."
            ],
            Jurisdiction.EU: [
                "This service is not regulated under MiFID II.",
                "Your capital is at risk when investing.",
                "Data processing complies with GDPR requirements."
            ]
        }
    
    async def verify(self, content: str) -> ComplianceResult:
        """
        Verify content for compliance issues
        """
        issues = []
        required_disclaimers = []
        regulations_referenced = []
        
        # Check for prohibited content
        prohibited_issues = self._check_prohibited_content(content)
        issues.extend(prohibited_issues)
        
        # Check regulatory compliance
        if self.check_regulations:
            for jurisdiction in self.jurisdictions:
                reg_issues, reg_refs = self._check_jurisdiction_compliance(
                    content, jurisdiction
                )
                issues.extend(reg_issues)
                regulations_referenced.extend(reg_refs)
        
        # Determine required disclaimers
        for jurisdiction in self.jurisdictions:
            required_disclaimers.extend(
                self.disclaimers.get(jurisdiction, [])
            )
        
        # Assess risk level
        risk_level = self._assess_risk_level(content)
        
        # Add high-risk disclaimers
        if risk_level in ["HIGH", "CRITICAL"]:
            required_disclaimers.append(
                "High-risk investment strategies discussed. "
                "Professional advice strongly recommended."
            )
        
        return ComplianceResult(
            is_compliant=len(issues) == 0,
            issues=issues,
            required_disclaimers=list(set(required_disclaimers)),
            regulations_referenced=list(set(regulations_referenced)),
            risk_level=risk_level
        )
    
    def _check_prohibited_content(self, content: str) -> List[str]:
        """Check for prohibited financial content"""
        issues = []
        
        # Prohibited patterns
        prohibited_patterns = {
            "guaranteed_returns": r"(?i)(guaranteed return|risk-free profit|sure thing)",
            "insider_trading": r"(?i)(insider information|non-public information)",
            "market_manipulation": r"(?i)(pump and dump|market manipulation)",
            "unlicensed_advice": r"(?i)(financial advisor|investment manager|fiduciary)",
            "get_rich_quick": r"(?i)(get rich quick|easy money|fast profits)"
        }
        
        for issue_type, pattern in prohibited_patterns.items():
            if re.search(pattern, content):
                issues.append(f"Prohibited content detected: {issue_type}")
        
        return issues
    
    def _check_jurisdiction_compliance(
        self,
        content: str,
        jurisdiction: Jurisdiction
    ) -> Tuple[List[str], List[str]]:
        """Check compliance for specific jurisdiction"""
        issues = []
        regulations = []
        
        patterns = self.regulation_patterns.get(jurisdiction, {})
        
        for reg_name, pattern in patterns.items():
            if re.search(pattern, content):
                regulations.append(f"{jurisdiction.value}: {reg_name}")
                
                # Check for specific compliance requirements
                if reg_name == "securities_act" and "investment advice" in content.lower():
                    issues.append(
                        f"Investment advice must comply with {jurisdiction.value} "
                        "securities regulations"
                    )
        
        return issues, regulations
    
    def _assess_risk_level(self, content: str) -> str:
        """Assess the risk level of financial content"""
        risk_indicators = {
            "CRITICAL": [
                r"(?i)(margin trading|forex|futures|options)",
                r"(?i)(cryptocurrency|crypto|bitcoin|defi)"
            ],
            "HIGH": [
                r"(?i)(leveraged|derivatives|short selling)",
                r"(?i)(penny stocks|emerging markets|junk bonds)"
            ],
            "MEDIUM": [
                r"(?i)(stocks|equities|bonds|etf)",
                r"(?i)(mutual funds|index funds)"
            ],
            "LOW": [
                r"(?i)(savings account|cd|treasury|money market)",
                r"(?i)(budgeting|emergency fund)"
            ]
        }
        
        for level, patterns in risk_indicators.items():
            for pattern in patterns:
                if re.search(pattern, content):
                    return level
        
        return "LOW"