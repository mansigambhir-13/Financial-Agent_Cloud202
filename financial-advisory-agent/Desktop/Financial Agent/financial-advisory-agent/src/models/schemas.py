"""
Pydantic models and schemas for the Financial Advisory Agent
"""

from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, validator
from decimal import Decimal


class RiskProfile(str, Enum):
    """Risk tolerance levels"""
    CONSERVATIVE = "conservative"
    MODERATE_CONSERVATIVE = "moderate_conservative"
    MODERATE = "moderate"
    MODERATE_AGGRESSIVE = "moderate_aggressive"
    AGGRESSIVE = "aggressive"
    SPECULATIVE = "speculative"


class InvestmentObjective(str, Enum):
    """Primary investment objectives"""
    CAPITAL_PRESERVATION = "capital_preservation"
    INCOME = "income"
    BALANCED = "balanced"
    GROWTH = "growth"
    AGGRESSIVE_GROWTH = "aggressive_growth"
    SPECULATION = "speculation"


class AccountType(str, Enum):
    """Types of investment accounts"""
    TAXABLE = "taxable"
    IRA_TRADITIONAL = "ira_traditional"
    IRA_ROTH = "ira_roth"
    SEP_IRA = "sep_ira"
    SIMPLE_IRA = "simple_ira"
    SOLO_401K = "solo_401k"
    EMPLOYER_401K = "employer_401k"
    EMPLOYER_403B = "employer_403b"
    HSA = "hsa"
    EDUCATION_529 = "education_529"
    CUSTODIAL = "custodial"


class AssetClass(str, Enum):
    """Asset classification"""
    EQUITY = "equity"
    FIXED_INCOME = "fixed_income"
    CASH = "cash"
    COMMODITY = "commodity"
    REAL_ESTATE = "real_estate"
    ALTERNATIVE = "alternative"
    CRYPTOCURRENCY = "cryptocurrency"


class UserProfile(BaseModel):
    """User financial profile"""
    user_id: str = Field(..., description="Unique user identifier")
    age: int = Field(..., ge=18, le=120, description="User age")
    income: float = Field(..., ge=0, description="Annual income")
    net_worth: Optional[float] = Field(None, description="Total net worth")
    liquid_assets: Optional[float] = Field(None, description="Liquid assets available")
    risk_profile: RiskProfile = Field(..., description="Risk tolerance level")
    investment_objective: InvestmentObjective = Field(..., description="Primary investment goal")
    investment_horizon: int = Field(..., ge=0, le=50, description="Investment horizon in years")
    tax_bracket: Optional[float] = Field(None, ge=0, le=100, description="Tax bracket percentage")
    state: Optional[str] = Field(None, description="State of residence")
    has_emergency_fund: bool = Field(False, description="Has 3-6 months emergency fund")
    debt_to_income: Optional[float] = Field(None, ge=0, description="Debt-to-income ratio")
    investment_experience: str = Field("beginner", description="Investment experience level")
    
    @validator('income')
    def validate_income(cls, v):
        if v < 0:
            raise ValueError("Income must be non-negative")
        return v
    
    @validator('investment_horizon')
    def validate_horizon(cls, v):
        if v < 0:
            raise ValueError("Investment horizon must be positive")
        return v


class FinancialGoal(BaseModel):
    """Financial goal specification"""
    goal_id: str = Field(..., description="Unique goal identifier")
    name: str = Field(..., description="Goal name")
    target_amount: float = Field(..., gt=0, description="Target amount")
    target_date: datetime = Field(..., description="Target achievement date")
    priority: int = Field(..., ge=1, le=10, description="Priority level (1-10)")
    current_progress: float = Field(default=0, ge=0, description="Current saved amount")
    monthly_contribution: Optional[float] = Field(None, ge=0, description="Monthly contribution")
    goal_type: str = Field(..., description="Type of goal (retirement, education, etc.)")
    notes: Optional[str] = Field(None, description="Additional notes")


class Portfolio(BaseModel):
    """Investment portfolio"""
    portfolio_id: str = Field(..., description="Unique portfolio identifier")
    user_id: str = Field(..., description="Owner user ID")
    name: str = Field(..., description="Portfolio name")
    account_type: AccountType = Field(..., description="Account type")
    total_value: float = Field(..., ge=0, description="Total portfolio value")
    cash_balance: float = Field(default=0, ge=0, description="Cash balance")
    positions: List[Dict[str, Any]] = Field(default_factory=list, description="Portfolio positions")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    performance: Optional[Dict[str, float]] = Field(None, description="Performance metrics")


class Position(BaseModel):
    """Individual investment position"""
    symbol: str = Field(..., description="Security symbol")
    name: str = Field(..., description="Security name")
    asset_class: AssetClass = Field(..., description="Asset class")
    quantity: float = Field(..., gt=0, description="Number of shares/units")
    cost_basis: float = Field(..., ge=0, description="Total cost basis")
    current_value: float = Field(..., ge=0, description="Current market value")
    purchase_date: datetime = Field(..., description="Purchase date")
    account_id: str = Field(..., description="Account holding the position")
    
    @property
    def unrealized_gain_loss(self) -> float:
        return self.current_value - self.cost_basis
    
    @property
    def return_percentage(self) -> float:
        if self.cost_basis == 0:
            return 0
        return ((self.current_value - self.cost_basis) / self.cost_basis) * 100


class Transaction(BaseModel):
    """Financial transaction"""
    transaction_id: str = Field(..., description="Unique transaction ID")
    account_id: str = Field(..., description="Account ID")
    transaction_type: str = Field(..., description="Type (buy, sell, dividend, etc.)")
    symbol: Optional[str] = Field(None, description="Security symbol if applicable")
    quantity: Optional[float] = Field(None, description="Quantity if applicable")
    amount: float = Field(..., description="Transaction amount")
    fee: float = Field(default=0, ge=0, description="Transaction fee")
    date: datetime = Field(..., description="Transaction date")
    description: str = Field(..., description="Transaction description")
    status: str = Field(default="completed", description="Transaction status")


class AdvisoryContext(BaseModel):
    """Context for advisory session"""
    session_id: str = Field(..., description="Session identifier")
    user_profile: UserProfile = Field(..., description="User profile")
    goals: List[FinancialGoal] = Field(default_factory=list, description="Financial goals")
    portfolios: List[Portfolio] = Field(default_factory=list, description="User portfolios")
    risk_profile: RiskProfile = Field(..., description="Risk tolerance")
    investment_horizon: int = Field(..., description="Investment horizon in years")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    constraints: Dict[str, Any] = Field(default_factory=dict, description="Investment constraints")


class FinancialAdviceRequest(BaseModel):
    """Request for financial advice"""
    query: str = Field(..., description="User query")
    context: Optional[AdvisoryContext] = Field(None, description="Advisory context")
    include_calculations: bool = Field(True, description="Include calculations")
    include_charts: bool = Field(False, description="Include visualizations")
    detail_level: str = Field("medium", description="Detail level (low, medium, high)")
    compliance_check: bool = Field(True, description="Perform compliance checks")


class Recommendation(BaseModel):
    """Financial recommendation"""
    recommendation_id: str = Field(..., description="Unique recommendation ID")
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed description")
    action_items: List[str] = Field(..., description="Specific action items")
    priority: str = Field(..., description="Priority level")
    timeframe: str = Field(..., description="Recommended timeframe")
    expected_impact: Optional[str] = Field(None, description="Expected impact")
    risks: List[str] = Field(default_factory=list, description="Associated risks")
    prerequisites: List[str] = Field(default_factory=list, description="Prerequisites")


class RiskAssessment(BaseModel):
    """Risk assessment results"""
    overall_risk: str = Field(..., description="Overall risk level")
    risk_score: float = Field(..., ge=0, le=100, description="Risk score (0-100)")
    risk_factors: List[Dict[str, Any]] = Field(..., description="Individual risk factors")
    mitigation_strategies: List[str] = Field(..., description="Risk mitigation strategies")
    portfolio_volatility: Optional[float] = Field(None, description="Portfolio volatility")
    max_drawdown: Optional[float] = Field(None, description="Maximum drawdown")
    var_95: Optional[float] = Field(None, description="Value at Risk (95% confidence)")


class FinancialAdviceResponse(BaseModel):
    """Response containing financial advice"""
    success: bool = Field(..., description="Success status")
    message: str = Field(..., description="Main advice message")
    recommendations: List[Recommendation] = Field(default_factory=list, description="Specific recommendations")
    risk_assessment: Optional[RiskAssessment] = Field(None, description="Risk assessment")
    calculations: Optional[Dict[str, Any]] = Field(None, description="Financial calculations")
    disclaimers: List[str] = Field(..., description="Legal disclaimers")
    sources: List[Dict[str, str]] = Field(default_factory=list, description="Information sources")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence in advice")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class MarketData(BaseModel):
    """Market data snapshot"""
    symbol: str = Field(..., description="Security symbol")
    name: str = Field(..., description="Security name")
    current_price: float = Field(..., gt=0, description="Current price")
    change: float = Field(..., description="Price change")
    change_percent: float = Field(..., description="Percentage change")
    volume: int = Field(..., ge=0, description="Trading volume")
    market_cap: Optional[float] = Field(None, description="Market capitalization")
    pe_ratio: Optional[float] = Field(None, description="P/E ratio")
    dividend_yield: Optional[float] = Field(None, description="Dividend yield")
    week_52_high: Optional[float] = Field(None, description="52-week high")
    week_52_low: Optional[float] = Field(None, description="52-week low")
    timestamp: datetime = Field(default_factory=datetime.now)


class TaxCalculation(BaseModel):
    """Tax calculation results"""
    gross_income: float = Field(..., ge=0, description="Gross income")
    adjusted_gross_income: float = Field(..., ge=0, description="AGI")
    taxable_income: float = Field(..., ge=0, description="Taxable income")
    federal_tax: float = Field(..., ge=0, description="Federal tax")
    state_tax: float = Field(..., ge=0, description="State tax")
    fica_tax: float = Field(..., ge=0, description="FICA tax")
    total_tax: float = Field(..., ge=0, description="Total tax")
    effective_rate: float = Field(..., ge=0, le=100, description="Effective tax rate")
    marginal_rate: float = Field(..., ge=0, le=100, description="Marginal tax rate")
    after_tax_income: float = Field(..., ge=0, description="After-tax income")
    deductions: Dict[str, float] = Field(default_factory=dict, description="Deductions")
    credits: Dict[str, float] = Field(default_factory=dict, description="Tax credits")


class AllocationRecommendation(BaseModel):
    """Asset allocation recommendation"""
    asset_class: AssetClass = Field(..., description="Asset class")
    current_allocation: float = Field(..., ge=0, le=100, description="Current allocation %")
    recommended_allocation: float = Field(..., ge=0, le=100, description="Recommended allocation %")
    difference: float = Field(..., description="Difference in allocation")
    rationale: str = Field(..., description="Rationale for recommendation")
    specific_investments: List[str] = Field(default_factory=list, description="Specific investment suggestions")
    rebalancing_actions: List[str] = Field(default_factory=list, description="Actions to rebalance")


class PerformanceMetrics(BaseModel):
    """Portfolio performance metrics"""
    total_return: float = Field(..., description="Total return")
    annualized_return: float = Field(..., description="Annualized return")
    volatility: float = Field(..., ge=0, description="Volatility (standard deviation)")
    sharpe_ratio: float = Field(..., description="Sharpe ratio")
    sortino_ratio: Optional[float] = Field(None, description="Sortino ratio")
    max_drawdown: float = Field(..., description="Maximum drawdown")
    beta: Optional[float] = Field(None, description="Beta vs benchmark")
    alpha: Optional[float] = Field(None, description="Alpha vs benchmark")
    tracking_error: Optional[float] = Field(None, description="Tracking error")
    information_ratio: Optional[float] = Field(None, description="Information ratio")