"""
Advanced financial tools for the advisory agent
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from langchain.tools import tool
import yfinance as yf
from scipy.optimize import minimize
import json

from ..utils.logger import get_logger

logger = get_logger(__name__)


@tool
def calculate_compound_interest(
    principal: float,
    rate: float,
    time: float,
    frequency: int = 12
) -> Dict[str, Any]:
    """
    Calculate compound interest with detailed breakdown
    
    Args:
        principal: Initial investment amount
        rate: Annual interest rate (as percentage)
        time: Investment period in years
        frequency: Compounding frequency per year
    
    Returns:
        Dictionary with calculation results
    """
    try:
        rate_decimal = rate / 100
        amount = principal * (1 + rate_decimal/frequency) ** (frequency * time)
        interest_earned = amount - principal
        
        # Calculate monthly payment for regular contributions
        monthly_payment = principal / (time * 12)
        
        # Year-by-year breakdown
        yearly_breakdown = []
        for year in range(1, int(time) + 1):
            year_amount = principal * (1 + rate_decimal/frequency) ** (frequency * year)
            yearly_breakdown.append({
                "year": year,
                "amount": round(year_amount, 2),
                "interest": round(year_amount - principal, 2)
            })
        
        return {
            "final_amount": round(amount, 2),
            "principal": principal,
            "interest_earned": round(interest_earned, 2),
            "effective_rate": round((amount/principal) ** (1/time) - 1, 4) * 100,
            "yearly_breakdown": yearly_breakdown,
            "monthly_equivalent": round(amount / (time * 12), 2)
        }
    except Exception as e:
        logger.error(f"Error calculating compound interest: {str(e)}")
        return {"error": str(e)}


@tool
def analyze_risk_profile(
    age: int,
    income: float,
    savings: float,
    debt: float,
    investment_experience: str,
    risk_tolerance: str
) -> Dict[str, Any]:
    """
    Comprehensive risk profile analysis
    
    Returns:
        Risk profile with recommendations
    """
    try:
        # Calculate basic metrics
        debt_to_income = debt / income if income > 0 else 0
        savings_rate = savings / income if income > 0 else 0
        years_to_retirement = max(65 - age, 0)
        
        # Risk scoring
        risk_score = 0
        
        # Age factor (younger = higher risk capacity)
        if age < 30:
            risk_score += 30
        elif age < 40:
            risk_score += 25
        elif age < 50:
            risk_score += 20
        elif age < 60:
            risk_score += 10
        else:
            risk_score += 5
        
        # Financial stability factor
        if debt_to_income < 0.2:
            risk_score += 20
        elif debt_to_income < 0.4:
            risk_score += 10
        else:
            risk_score += 0
        
        # Savings factor
        if savings_rate > 0.2:
            risk_score += 20
        elif savings_rate > 0.1:
            risk_score += 10
        else:
            risk_score += 5
        
        # Experience factor
        experience_scores = {
            "none": 0,
            "beginner": 5,
            "intermediate": 15,
            "advanced": 25
        }
        risk_score += experience_scores.get(investment_experience.lower(), 0)
        
        # Determine profile
        if risk_score >= 70:
            profile = "AGGRESSIVE"
            allocation = {"stocks": 80, "bonds": 15, "cash": 5}
        elif risk_score >= 50:
            profile = "MODERATE_AGGRESSIVE"
            allocation = {"stocks": 70, "bonds": 20, "cash": 10}
        elif risk_score >= 30:
            profile = "MODERATE"
            allocation = {"stocks": 50, "bonds": 35, "cash": 15}
        else:
            profile = "CONSERVATIVE"
            allocation = {"stocks": 30, "bonds": 50, "cash": 20}
        
        return {
            "risk_profile": profile,
            "risk_score": risk_score,
            "recommended_allocation": allocation,
            "metrics": {
                "debt_to_income_ratio": round(debt_to_income, 2),
                "savings_rate": round(savings_rate, 2),
                "years_to_retirement": years_to_retirement
            },
            "recommendations": [
                f"Based on your profile, consider a {allocation['stocks']}% equity allocation",
                f"Maintain an emergency fund of {3 if profile == 'AGGRESSIVE' else 6} months expenses",
                f"Review and rebalance portfolio {'quarterly' if 'AGGRESSIVE' in profile else 'annually'}"
            ]
        }
    except Exception as e:
        logger.error(f"Error analyzing risk profile: {str(e)}")
        return {"error": str(e)}


@tool
def get_market_data(
    symbols: List[str],
    period: str = "1mo",
    metrics: List[str] = None
) -> Dict[str, Any]:
    """
    Fetch real-time market data for given symbols
    
    Args:
        symbols: List of stock/ETF symbols
        period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        metrics: Specific metrics to retrieve
    
    Returns:
        Market data dictionary
    """
    try:
        if metrics is None:
            metrics = ["price", "change", "volume", "pe_ratio", "market_cap"]
        
        market_data = {}
        
        for symbol in symbols:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            history = ticker.history(period=period)
            
            if not history.empty:
                current_price = history['Close'].iloc[-1]
                price_change = current_price - history['Close'].iloc[0]
                price_change_pct = (price_change / history['Close'].iloc[0]) * 100
                
                market_data[symbol] = {
                    "current_price": round(current_price, 2),
                    "price_change": round(price_change, 2),
                    "price_change_percent": round(price_change_pct, 2),
                    "volume": int(history['Volume'].iloc[-1]),
                    "52_week_high": round(info.get('fiftyTwoWeekHigh', 0), 2),
                    "52_week_low": round(info.get('fiftyTwoWeekLow', 0), 2),
                    "pe_ratio": round(info.get('trailingPE', 0), 2),
                    "market_cap": info.get('marketCap', 0),
                    "dividend_yield": round(info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0, 2)
                }
        
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "data": market_data,
            "period": period
        }
    except Exception as e:
        logger.error(f"Error fetching market data: {str(e)}")
        return {"status": "error", "error": str(e)}


@tool
def portfolio_optimizer(
    assets: List[str],
    investment_amount: float,
    risk_tolerance: str = "moderate",
    constraints: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    Optimize portfolio allocation using Modern Portfolio Theory
    
    Args:
        assets: List of asset symbols
        investment_amount: Total amount to invest
        risk_tolerance: Risk level (conservative, moderate, aggressive)
        constraints: Optional constraints (min/max allocations)
    
    Returns:
        Optimized portfolio allocation
    """
    try:
        # Fetch historical data
        data = pd.DataFrame()
        for asset in assets:
            ticker = yf.Ticker(asset)
            hist = ticker.history(period="1y")['Close']
            data[asset] = hist
        
        # Calculate returns and covariance
        returns = data.pct_change().dropna()
        mean_returns = returns.mean() * 252  # Annualized
        cov_matrix = returns.cov() * 252  # Annualized
        
        # Define optimization parameters
        risk_params = {
            "conservative": 0.5,
            "moderate": 1.0,
            "aggressive": 2.0
        }
        risk_param = risk_params.get(risk_tolerance.lower(), 1.0)
        
        # Optimization function
        def objective(weights):
            portfolio_return = np.dot(weights, mean_returns)
            portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            # Maximize Sharpe Ratio (assuming risk-free rate of 2%)
            sharpe = (portfolio_return - 0.02) / portfolio_std
            return -sharpe * risk_param  # Negative for minimization
        
        # Constraints
        n_assets = len(assets)
        initial_weights = np.array([1/n_assets] * n_assets)
        
        bounds = tuple((0.05, 0.40) for _ in range(n_assets))  # 5-40% per asset
        constraints_opt = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        
        # Optimize
        result = minimize(
            objective,
            initial_weights,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints_opt
        )
        
        # Prepare results
        optimal_weights = result.x
        allocation = {}
        for i, asset in enumerate(assets):
            allocation[asset] = {
                "weight": round(optimal_weights[i] * 100, 2),
                "amount": round(investment_amount * optimal_weights[i], 2)
            }
        
        # Calculate portfolio metrics
        portfolio_return = np.dot(optimal_weights, mean_returns)
        portfolio_std = np.sqrt(np.dot(optimal_weights.T, np.dot(cov_matrix, optimal_weights)))
        
        return {
            "status": "success",
            "allocation": allocation,
            "metrics": {
                "expected_return": round(portfolio_return * 100, 2),
                "volatility": round(portfolio_std * 100, 2),
                "sharpe_ratio": round((portfolio_return - 0.02) / portfolio_std, 2)
            },
            "investment_amount": investment_amount,
            "recommendation": "Rebalance quarterly to maintain optimal allocation"
        }
    except Exception as e:
        logger.error(f"Error optimizing portfolio: {str(e)}")
        return {"status": "error", "error": str(e)}


@tool
def tax_calculator(
    income: float,
    filing_status: str,
    state: str,
    deductions: Optional[Dict] = None,
    credits: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    Calculate estimated taxes with optimization suggestions
    
    Args:
        income: Annual gross income
        filing_status: single, married_joint, married_separate, head_of_household
        state: US state for state tax calculation
        deductions: Dictionary of deductions
        credits: Dictionary of tax credits
    
    Returns:
        Tax calculation with optimization suggestions
    """
    try:
        # 2024 Federal tax brackets (simplified)
        federal_brackets = {
            "single": [
                (11000, 0.10),
                (44725, 0.12),
                (95375, 0.22),
                (182050, 0.24),
                (231250, 0.32),
                (578125, 0.35),
                (float('inf'), 0.37)
            ],
            "married_joint": [
                (22000, 0.10),
                (89450, 0.12),
                (190750, 0.22),
                (364200, 0.24),
                (462500, 0.32),
                (693750, 0.35),
                (float('inf'), 0.37)
            ]
        }
        
        # Standard deductions (2024)
        standard_deductions = {
            "single": 13850,
            "married_joint": 27700,
            "married_separate": 13850,
            "head_of_household": 20800
        }
        
        # Calculate federal tax
        brackets = federal_brackets.get(filing_status, federal_brackets["single"])
        standard_deduction = standard_deductions.get(filing_status, 13850)
        
        # Apply deductions
        total_deductions = standard_deduction
        if deductions:
            itemized = sum(deductions.values())
            total_deductions = max(standard_deduction, itemized)
        
        taxable_income = max(0, income - total_deductions)
        
        # Calculate tax
        federal_tax = 0
        prev_bracket = 0
        for bracket_limit, rate in brackets:
            if taxable_income <= prev_bracket:
                break
            taxable_in_bracket = min(taxable_income - prev_bracket, bracket_limit - prev_bracket)
            federal_tax += taxable_in_bracket * rate
            prev_bracket = bracket_limit
        
        # Apply credits
        total_credits = sum(credits.values()) if credits else 0
        federal_tax = max(0, federal_tax - total_credits)
        
        # Simplified state tax calculation (rough estimates)
        state_tax_rates = {
            "CA": 0.093, "NY": 0.0685, "TX": 0, "FL": 0,
            "IL": 0.0495, "PA": 0.0307, "OH": 0.0399
        }
        state_rate = state_tax_rates.get(state, 0.05)
        state_tax = taxable_income * state_rate
        
        # Calculate effective rate and after-tax income
        total_tax = federal_tax + state_tax
        effective_rate = (total_tax / income) * 100 if income > 0 else 0
        after_tax_income = income - total_tax
        
        # Tax optimization suggestions
        suggestions = []
        if total_deductions == standard_deduction and income > 100000:
            suggestions.append("Consider itemizing deductions if you have significant mortgage interest or charitable contributions")
        
        if income > 50000 and not deductions.get("401k"):
            suggestions.append("Maximize 401(k) contributions to reduce taxable income (2024 limit: $23,000)")
        
        if income > 75000:
            suggestions.append("Consider contributing to an HSA for triple tax benefits (2024 limit: $4,150 single, $8,300 family)")
        
        return {
            "gross_income": income,
            "total_deductions": round(total_deductions, 2),
            "taxable_income": round(taxable_income, 2),
            "federal_tax": round(federal_tax, 2),
            "state_tax": round(state_tax, 2),
            "total_tax": round(total_tax, 2),
            "effective_rate": round(effective_rate, 2),
            "after_tax_income": round(after_tax_income, 2),
            "marginal_rate": round(brackets[-2][1] * 100, 2),
            "optimization_suggestions": suggestions
        }
    except Exception as e:
        logger.error(f"Error calculating taxes: {str(e)}")
        return {"error": str(e)}