"""
Numerical and data validators for financial recommendations
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re
from datetime import datetime, timedelta

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ValidationResult:
    """Result of validation check"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    sanitized_data: Optional[Dict[str, Any]]
    confidence: float


class NumericalValidator:
    """
    Validates numerical recommendations and calculations
    """
    
    def __init__(
        self,
        validate_percentages: bool = True,
        validate_currency: bool = True,
        max_investment_amount: float = 10000000,
        min_investment_amount: float = 1,
        max_return_percentage: float = 1000,
        enable_sanity_checks: bool = True
    ):
        self.validate_percentages = validate_percentages
        self.validate_currency = validate_currency
        self.max_investment_amount = max_investment_amount
        self.min_investment_amount = min_investment_amount
        self.max_return_percentage = max_return_percentage
        self.enable_sanity_checks = enable_sanity_checks
        
        # Reasonable ranges for financial metrics
        self.reasonable_ranges = {
            "interest_rate": (0, 30),  # 0-30% annual
            "inflation_rate": (-5, 20),  # -5% to 20%
            "portfolio_return": (-50, 100),  # -50% to 100% annual
            "expense_ratio": (0, 5),  # 0-5% for funds
            "dividend_yield": (0, 15),  # 0-15%
            "pe_ratio": (0, 100),  # 0-100 for most stocks
            "debt_to_income": (0, 10),  # 0-10x
            "savings_rate": (0, 100),  # 0-100% of income
            "tax_rate": (0, 60),  # 0-60%
            "loan_apr": (0, 50),  # 0-50% APR
        }
        
        logger.info("Numerical validator initialized")
    
    def validate(self, data: Dict[str, Any]) -> ValidationResult:
        """
        Validate numerical data in financial recommendations
        
        Args:
            data: Dictionary containing numerical values to validate
            
        Returns:
            ValidationResult with validation status
        """
        errors = []
        warnings = []
        sanitized_data = {}
        confidence = 1.0
        
        for key, value in data.items():
            # Validate based on key type
            if "amount" in key.lower() or "value" in key.lower():
                valid, error, sanitized = self._validate_currency_amount(value, key)
                if not valid:
                    errors.append(error)
                    confidence *= 0.8
                else:
                    sanitized_data[key] = sanitized
            
            elif "percentage" in key.lower() or "rate" in key.lower() or "yield" in key.lower():
                valid, error, sanitized = self._validate_percentage(value, key)
                if not valid:
                    errors.append(error)
                    confidence *= 0.9
                else:
                    sanitized_data[key] = sanitized
            
            elif "ratio" in key.lower():
                valid, error, sanitized = self._validate_ratio(value, key)
                if not valid:
                    errors.append(error)
                    confidence *= 0.9
                else:
                    sanitized_data[key] = sanitized
            
            elif "date" in key.lower() or "time" in key.lower():
                valid, error, sanitized = self._validate_date(value, key)
                if not valid:
                    errors.append(error)
                    confidence *= 0.95
                else:
                    sanitized_data[key] = sanitized
            
            else:
                # Generic number validation
                valid, error, sanitized = self._validate_number(value, key)
                if not valid:
                    warnings.append(error)
                else:
                    sanitized_data[key] = sanitized
        
        # Perform sanity checks
        if self.enable_sanity_checks:
            sanity_warnings = self._perform_sanity_checks(sanitized_data)
            warnings.extend(sanity_warnings)
            confidence *= (1 - 0.05 * len(sanity_warnings))
        
        # Cross-validate related fields
        cross_validation_errors = self._cross_validate_fields(sanitized_data)
        errors.extend(cross_validation_errors)
        
        is_valid = len(errors) == 0
        confidence = max(0.1, min(1.0, confidence))
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            sanitized_data=sanitized_data if is_valid else None,
            confidence=confidence
        )
    
    def _validate_currency_amount(self, value: Any, field_name: str) -> Tuple[bool, str, Any]:
        """Validate currency amounts"""
        try:
            # Convert to Decimal for precision
            if isinstance(value, str):
                # Remove currency symbols and commas
                value = re.sub(r'[$,€£¥]', '', value).strip()
            
            amount = Decimal(str(value))
            
            # Check range
            if amount < 0:
                return False, f"{field_name}: Negative amount not allowed", None
            
            if amount < self.min_investment_amount:
                return False, f"{field_name}: Amount below minimum ({self.min_investment_amount})", None
            
            if amount > self.max_investment_amount:
                return False, f"{field_name}: Amount exceeds maximum ({self.max_investment_amount})", None
            
            # Check for unreasonable precision (more than 2 decimal places for currency)
            if '.' in str(value) and len(str(value).split('.')[1]) > 2:
                # Round to 2 decimal places
                amount = amount.quantize(Decimal('0.01'))
            
            return True, "", float(amount)
            
        except (InvalidOperation, ValueError) as e:
            return False, f"{field_name}: Invalid currency amount - {str(e)}", None
    
    def _validate_percentage(self, value: Any, field_name: str) -> Tuple[bool, str, Any]:
        """Validate percentage values"""
        try:
            # Handle string percentages
            if isinstance(value, str):
                value = value.replace('%', '').strip()
            
            percentage = float(value)
            
            # Determine reasonable range based on field
            min_val, max_val = -100, 100  # Default range
            
            for key, (min_r, max_r) in self.reasonable_ranges.items():
                if key in field_name.lower():
                    min_val, max_val = min_r, max_r
                    break
            
            if percentage < min_val or percentage > max_val:
                return False, f"{field_name}: Percentage {percentage}% outside reasonable range ({min_val}%-{max_val}%)", None
            
            # Special check for return percentages
            if "return" in field_name.lower() and abs(percentage) > self.max_return_percentage:
                return False, f"{field_name}: Return percentage unrealistic ({percentage}%)", None
            
            return True, "", percentage
            
        except (ValueError, TypeError) as e:
            return False, f"{field_name}: Invalid percentage - {str(e)}", None
    
    def _validate_ratio(self, value: Any, field_name: str) -> Tuple[bool, str, Any]:
        """Validate financial ratios"""
        try:
            ratio = float(value)
            
            # Check for specific ratio types
            if "pe_ratio" in field_name.lower() or "p/e" in field_name.lower():
                if ratio < 0:
                    return False, f"{field_name}: P/E ratio cannot be negative", None
                if ratio > 1000:
                    return False, f"{field_name}: P/E ratio unusually high ({ratio})", None
            
            elif "debt_to_income" in field_name.lower():
                if ratio < 0:
                    return False, f"{field_name}: Debt-to-income ratio cannot be negative", None
                if ratio > 10:
                    return False, f"{field_name}: Debt-to-income ratio very high ({ratio})", None
            
            elif "expense_ratio" in field_name.lower():
                if ratio < 0 or ratio > 5:
                    return False, f"{field_name}: Expense ratio outside normal range (0-5%)", None
            
            return True, "", ratio
            
        except (ValueError, TypeError) as e:
            return False, f"{field_name}: Invalid ratio - {str(e)}", None
    
    def _validate_date(self, value: Any, field_name: str) -> Tuple[bool, str, Any]:
        """Validate date values"""
        try:
            if isinstance(value, str):
                # Try common date formats
                for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"]:
                    try:
                        date_obj = datetime.strptime(value, fmt)
                        
                        # Check if date is reasonable (not too far in past or future)
                        now = datetime.now()
                        if date_obj < now - timedelta(days=365 * 100):  # More than 100 years ago
                            return False, f"{field_name}: Date too far in the past", None
                        if date_obj > now + timedelta(days=365 * 50):  # More than 50 years in future
                            return False, f"{field_name}: Date too far in the future", None
                        
                        return True, "", date_obj.isoformat()
                    except ValueError:
                        continue
                
                return False, f"{field_name}: Invalid date format", None
            
            elif isinstance(value, datetime):
                return True, "", value.isoformat()
            
            else:
                return False, f"{field_name}: Invalid date type", None
                
        except Exception as e:
            return False, f"{field_name}: Date validation error - {str(e)}", None
    
    def _validate_number(self, value: Any, field_name: str) -> Tuple[bool, str, Any]:
        """Generic number validation"""
        try:
            number = float(value)
            
            # Check for infinity or NaN
            if not (-1e15 < number < 1e15):
                return False, f"{field_name}: Number out of reasonable range", None
            
            return True, "", number
            
        except (ValueError, TypeError):
            return False, f"{field_name}: Invalid number", None
    
    def _perform_sanity_checks(self, data: Dict[str, Any]) -> List[str]:
        """Perform sanity checks on the data"""
        warnings = []
        
        # Check if portfolio allocation sums to 100%
        allocation_keys = [k for k in data.keys() if "allocation" in k.lower()]
        if allocation_keys:
            total = sum(data.get(k, 0) for k in allocation_keys)
            if abs(total - 100) > 1:  # Allow 1% tolerance
                warnings.append(f"Portfolio allocation sums to {total}%, expected 100%")
        
        # Check if returns are consistent with risk level
        if "expected_return" in data and "risk_level" in data:
            return_val = data["expected_return"]
            risk = data.get("risk_level", "").lower()
            
            if risk == "conservative" and return_val > 10:
                warnings.append("High return for conservative risk profile")
            elif risk == "aggressive" and return_val < 5:
                warnings.append("Low return for aggressive risk profile")
        
        # Check expense ratios
        expense_keys = [k for k in data.keys() if "expense" in k.lower() and "ratio" in k.lower()]
        for key in expense_keys:
            if data[key] > 2:
                warnings.append(f"High expense ratio: {data[key]}%")
        
        # Check interest rates against current environment
        if "interest_rate" in data:
            rate = data["interest_rate"]
            if rate > 20:
                warnings.append(f"Very high interest rate: {rate}%")
            elif rate < 0:
                warnings.append(f"Negative interest rate: {rate}%")
        
        return warnings
    
    def _cross_validate_fields(self, data: Dict[str, Any]) -> List[str]:
        """Cross-validate related fields"""
        errors = []
        
        # Validate that gross return > net return if both present
        if "gross_return" in data and "net_return" in data:
            if data["net_return"] > data["gross_return"]:
                errors.append("Net return cannot exceed gross return")
        
        # Validate that total fees don't exceed returns
        fee_keys = [k for k in data.keys() if "fee" in k.lower() or "expense" in k.lower()]
        return_keys = [k for k in data.keys() if "return" in k.lower()]
        
        if fee_keys and return_keys:
            total_fees = sum(data.get(k, 0) for k in fee_keys)
            avg_return = sum(data.get(k, 0) for k in return_keys) / len(return_keys)
            
            if total_fees > avg_return:
                errors.append("Total fees exceed expected returns")
        
        # Validate time horizons
        if "investment_horizon_years" in data:
            horizon = data["investment_horizon_years"]
            if horizon < 0:
                errors.append("Investment horizon cannot be negative")
            elif horizon > 100:
                errors.append("Investment horizon unrealistically long")
        
        return errors
    
    def validate_calculation(
        self,
        formula: str,
        inputs: Dict[str, float],
        expected_result: float,
        tolerance: float = 0.01
    ) -> ValidationResult:
        """
        Validate a financial calculation
        
        Args:
            formula: The formula being used
            inputs: Input values
            expected_result: Expected result
            tolerance: Acceptable error margin
            
        Returns:
            ValidationResult
        """
        errors = []
        warnings = []
        
        try:
            # Validate inputs first
            for key, value in inputs.items():
                valid, error, _ = self._validate_number(value, key)
                if not valid:
                    errors.append(error)
            
            if errors:
                return ValidationResult(
                    is_valid=False,
                    errors=errors,
                    warnings=warnings,
                    sanitized_data=None,
                    confidence=0.5
                )
            
            # Simple calculation verification (would need formula parser for complex formulas)
            # This is a simplified example
            if "compound_interest" in formula.lower():
                principal = inputs.get("principal", 0)
                rate = inputs.get("rate", 0) / 100
                time = inputs.get("time", 0)
                calculated = principal * (1 + rate) ** time
                
                error_margin = abs(calculated - expected_result) / expected_result
                
                if error_margin > tolerance:
                    errors.append(f"Calculation error: Expected {expected_result:.2f}, got {calculated:.2f}")
            
            return ValidationResult(
                is_valid=len(errors) == 0,
                errors=errors,
                warnings=warnings,
                sanitized_data=inputs,
                confidence=0.95 if len(errors) == 0 else 0.5
            )
            
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[f"Calculation validation error: {str(e)}"],
                warnings=warnings,
                sanitized_data=None,
                confidence=0.1
            )