"""
Advanced content filtering for financial advisory safety
"""

import re
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import hashlib
from datetime import datetime

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class FilterResult:
    """Result of content filtering"""
    is_safe: bool
    detected_issues: List[str]
    redacted_content: str
    sensitivity_score: float
    metadata: Dict


class ContentFilter:
    """
    Production-grade content filter for financial advisory
    """
    
    def __init__(
        self,
        sensitivity_level: str = "medium",
        block_personal_data: bool = True,
        enable_profanity_filter: bool = True,
        custom_blocklist: Optional[List[str]] = None
    ):
        self.sensitivity_level = sensitivity_level
        self.block_personal_data = block_personal_data
        self.enable_profanity_filter = enable_profanity_filter
        self.custom_blocklist = custom_blocklist or []
        
        # Initialize filters
        self._initialize_patterns()
        self._load_blocklists()
        
        # Sensitivity thresholds
        self.sensitivity_thresholds = {
            "low": 0.7,
            "medium": 0.5,
            "high": 0.3
        }
        
        logger.info(f"Content filter initialized with sensitivity: {sensitivity_level}")
    
    def _initialize_patterns(self):
        """Initialize regex patterns for sensitive content detection"""
        self.patterns = {
            # Personal Identifiable Information
            "ssn": re.compile(r'\b\d{3}-\d{2}-\d{4}\b|\b\d{9}\b'),
            "credit_card": re.compile(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'),
            "email": re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            "phone": re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'),
            "account_number": re.compile(r'\b(?:account|acct)[\s#:]*\d{6,}\b', re.IGNORECASE),
            "routing_number": re.compile(r'\b(?:routing|aba)[\s#:]*\d{9}\b', re.IGNORECASE),
            
            # Financial sensitive data
            "bank_account": re.compile(r'\b(?:bank account|checking|savings)[\s#:]*\d{8,}\b', re.IGNORECASE),
            "investment_account": re.compile(r'\b(?:brokerage|investment)[\s#:]*[A-Z0-9]{6,}\b', re.IGNORECASE),
            "tax_id": re.compile(r'\b(?:tin|ein|tax id)[\s#:]*\d{2}-\d{7}\b', re.IGNORECASE),
            
            # Addresses
            "address": re.compile(r'\d+\s+[A-Za-z\s]+(?:street|st|avenue|ave|road|rd|lane|ln|drive|dr|court|ct|plaza|pl)\b', re.IGNORECASE),
            
            # Medical/Health Information
            "medical": re.compile(r'\b(?:diagnosis|prescription|medical condition|health issue)\b', re.IGNORECASE),
            
            # Authentication credentials
            "password": re.compile(r'\b(?:password|pwd|passcode|pin)[\s:=]+\S+\b', re.IGNORECASE),
            "api_key": re.compile(r'\b(?:api[_\s]?key|token|secret)[\s:=]+[A-Za-z0-9+/=]{20,}\b', re.IGNORECASE)
        }
    
    def _load_blocklists(self):
        """Load blocklists for inappropriate content"""
        # Financial scam indicators
        self.scam_indicators = [
            "get rich quick",
            "guaranteed profits",
            "risk-free investment",
            "double your money",
            "act now limited time",
            "exclusive opportunity",
            "insider secret",
            "can't lose",
            "100% return",
            "no risk high reward"
        ]
        
        # Inappropriate financial advice
        self.inappropriate_advice = [
            "borrow to invest",
            "max out credit cards",
            "ignore taxes",
            "hide assets",
            "avoid reporting",
            "pyramid scheme",
            "ponzi",
            "money laundering"
        ]
        
        # High-risk unregulated products
        self.unregulated_products = [
            "unregistered securities",
            "offshore accounts",
            "tax haven",
            "anonymous transactions",
            "untraceable assets"
        ]
    
    async def check(self, content: str) -> Tuple[bool, List[str]]:
        """
        Quick safety check for content
        
        Returns:
            Tuple of (is_safe, list_of_issues)
        """
        issues = []
        
        # Check for PII
        if self.block_personal_data:
            pii_issues = self._detect_pii(content)
            issues.extend(pii_issues)
        
        # Check for scam indicators
        scam_issues = self._detect_scam_content(content)
        issues.extend(scam_issues)
        
        # Check for inappropriate advice
        inappropriate = self._detect_inappropriate_advice(content)
        issues.extend(inappropriate)
        
        # Check custom blocklist
        custom_issues = self._check_custom_blocklist(content)
        issues.extend(custom_issues)
        
        is_safe = len(issues) == 0 or (
            self.sensitivity_level == "low" and len(issues) < 3
        )
        
        return is_safe, issues
    
    def filter(self, content: str) -> FilterResult:
        """
        Comprehensive content filtering with redaction
        
        Args:
            content: Text to filter
            
        Returns:
            FilterResult with filtered content and metadata
        """
        detected_issues = []
        redacted_content = content
        sensitivity_score = 0.0
        
        # Detect and redact PII
        if self.block_personal_data:
            redacted_content, pii_issues = self._redact_pii(redacted_content)
            detected_issues.extend(pii_issues)
            sensitivity_score += len(pii_issues) * 0.2
        
        # Check for scam content
        scam_issues = self._detect_scam_content(content)
        if scam_issues:
            detected_issues.extend(scam_issues)
            sensitivity_score += len(scam_issues) * 0.3
        
        # Check for inappropriate advice
        inappropriate = self._detect_inappropriate_advice(content)
        if inappropriate:
            detected_issues.extend(inappropriate)
            sensitivity_score += len(inappropriate) * 0.25
        
        # Check unregulated products
        unregulated = self._detect_unregulated_products(content)
        if unregulated:
            detected_issues.extend(unregulated)
            sensitivity_score += len(unregulated) * 0.15
        
        # Normalize sensitivity score
        sensitivity_score = min(1.0, sensitivity_score)
        
        # Determine if content is safe based on sensitivity threshold
        threshold = self.sensitivity_thresholds.get(self.sensitivity_level, 0.5)
        is_safe = sensitivity_score < threshold
        
        return FilterResult(
            is_safe=is_safe,
            detected_issues=detected_issues,
            redacted_content=redacted_content,
            sensitivity_score=sensitivity_score,
            metadata={
                "original_length": len(content),
                "redacted_length": len(redacted_content),
                "timestamp": datetime.now().isoformat(),
                "sensitivity_level": self.sensitivity_level
            }
        )
    
    def _detect_pii(self, content: str) -> List[str]:
        """Detect personally identifiable information"""
        issues = []
        
        for pii_type, pattern in self.patterns.items():
            if pii_type in ["ssn", "credit_card", "account_number", "routing_number", 
                           "bank_account", "tax_id", "password", "api_key"]:
                if pattern.search(content):
                    issues.append(f"Detected potential {pii_type.replace('_', ' ').upper()}")
        
        return issues
    
    def _redact_pii(self, content: str) -> Tuple[str, List[str]]:
        """Redact PII from content"""
        issues = []
        redacted = content
        
        replacements = {
            "ssn": "[SSN_REDACTED]",
            "credit_card": "[CREDIT_CARD_REDACTED]",
            "email": "[EMAIL_REDACTED]",
            "phone": "[PHONE_REDACTED]",
            "account_number": "[ACCOUNT_REDACTED]",
            "routing_number": "[ROUTING_REDACTED]",
            "bank_account": "[BANK_ACCOUNT_REDACTED]",
            "tax_id": "[TAX_ID_REDACTED]",
            "password": "[PASSWORD_REDACTED]",
            "api_key": "[API_KEY_REDACTED]",
            "address": "[ADDRESS_REDACTED]"
        }
        
        for pii_type, pattern in self.patterns.items():
            if pii_type in replacements:
                matches = pattern.findall(redacted)
                if matches:
                    issues.append(f"Redacted {pii_type.replace('_', ' ')}")
                    redacted = pattern.sub(replacements[pii_type], redacted)
        
        return redacted, issues
    
    def _detect_scam_content(self, content: str) -> List[str]:
        """Detect potential scam indicators"""
        issues = []
        content_lower = content.lower()
        
        for indicator in self.scam_indicators:
            if indicator in content_lower:
                issues.append(f"Scam indicator detected: '{indicator}'")
        
        return issues
    
    def _detect_inappropriate_advice(self, content: str) -> List[str]:
        """Detect inappropriate financial advice"""
        issues = []
        content_lower = content.lower()
        
        for advice in self.inappropriate_advice:
            if advice in content_lower:
                issues.append(f"Inappropriate advice detected: '{advice}'")
        
        return issues
    
    def _detect_unregulated_products(self, content: str) -> List[str]:
        """Detect mentions of unregulated financial products"""
        issues = []
        content_lower = content.lower()
        
        for product in self.unregulated_products:
            if product in content_lower:
                issues.append(f"Unregulated product mentioned: '{product}'")
        
        return issues
    
    def _check_custom_blocklist(self, content: str) -> List[str]:
        """Check against custom blocklist"""
        issues = []
        content_lower = content.lower()
        
        for blocked_term in self.custom_blocklist:
            if blocked_term.lower() in content_lower:
                issues.append(f"Blocked term detected: '{blocked_term}'")
        
        return issues
    
    def generate_safety_report(self, content: str) -> Dict:
        """Generate comprehensive safety report"""
        filter_result = self.filter(content)
        
        report = {
            "is_safe": filter_result.is_safe,
            "sensitivity_score": filter_result.sensitivity_score,
            "total_issues": len(filter_result.detected_issues),
            "issues_by_category": {},
            "recommendations": [],
            "metadata": filter_result.metadata
        }
        
        # Categorize issues
        for issue in filter_result.detected_issues:
            if "PII" in issue or "REDACTED" in issue:
                category = "Personal Information"
            elif "Scam" in issue:
                category = "Scam Indicators"
            elif "Inappropriate" in issue:
                category = "Inappropriate Advice"
            elif "Unregulated" in issue:
                category = "Unregulated Products"
            else:
                category = "Other"
            
            if category not in report["issues_by_category"]:
                report["issues_by_category"][category] = []
            report["issues_by_category"][category].append(issue)
        
        # Add recommendations
        if not filter_result.is_safe:
            report["recommendations"].append("Content requires review before processing")
            if "Personal Information" in report["issues_by_category"]:
                report["recommendations"].append("Remove or redact personal information")
            if "Scam Indicators" in report["issues_by_category"]:
                report["recommendations"].append("Verify legitimacy of financial claims")
        
        return report