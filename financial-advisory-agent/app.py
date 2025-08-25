"""
Streamlit UI for Financial Advisory Agent
Production-ready interface with advanced features
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import asyncio
import json
from typing import Dict, List, Optional, Any
import uuid

# Import agent components
from src.agent.core import FinancialAdvisorAgent
from src.models.schemas import (
    UserProfile, RiskProfile, InvestmentObjective,
    FinancialAdviceRequest, AdvisoryContext
)
from src.utils.config import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Page configuration
st.set_page_config(
    page_title="AI Financial Advisor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Main app background */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Main header styling */
    .main-header {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        padding: 2rem 0;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Subtitle styling */
    .subtitle {
        font-size: 1.3rem;
        color: #4a5568;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
        border: 1px solid rgba(102, 126, 234, 0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.15);
    }
    
    /* Advice cards */
    .advice-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    
    /* Disclaimer box */
    .disclaimer-box {
        background: linear-gradient(135deg, #fff9e6 0%, #fff3cd 100%);
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        margin-top: 1rem;
        box-shadow: 0 2px 6px rgba(255, 193, 7, 0.2);
    }
    
    /* Chat messages */
    .chat-message {
        padding: 1.2rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        animation: slideIn 0.3s ease;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 3rem;
        margin-right: 0;
        border-bottom-right-radius: 5px;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #ffffff 0%, #f5f5f5 100%);
        color: #2d3748;
        margin-right: 3rem;
        margin-left: 0;
        border-bottom-left-radius: 5px;
        border: 1px solid #e2e8f0;
    }
    
    /* Animation */
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Streamlit specific overrides */
    .stTabs [data-baseweb="tab-list"] {
        background: white;
        border-radius: 10px;
        padding: 0.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #ffffff 0%, #f8f9ff 100%);
    }
    
    /* Metric styling */
    [data-testid="metric-container"] {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
        border: 1px solid rgba(102, 126, 234, 0.1);
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
        border-radius: 8px;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div {
        border-radius: 8px;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
    }
</style>
""", unsafe_allow_html=True)


class FinancialAdvisorApp:
    """Main Streamlit application"""
    
    def __init__(self):
        self.config = get_config()
        self.initialize_session_state()
        self.agent = None
        
    def initialize_session_state(self):
        """Initialize Streamlit session state"""
        if 'session_id' not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
        
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        if 'user_profile' not in st.session_state:
            st.session_state.user_profile = None
        
        if 'portfolio_data' not in st.session_state:
            st.session_state.portfolio_data = {}
        
        if 'agent_initialized' not in st.session_state:
            st.session_state.agent_initialized = False
    
    async def initialize_agent(self):
        """Initialize the financial advisor agent"""
        if not st.session_state.agent_initialized:
            with st.spinner("Initializing AI Financial Advisor..."):
                try:
                    self.agent = FinancialAdvisorAgent(self.config)
                    st.session_state.agent_initialized = True
                    st.success("✅ AI Advisor ready!")
                except Exception as e:
                    st.error(f"Failed to initialize agent: {str(e)}")
                    logger.error(f"Agent initialization failed: {str(e)}")
    
    def render_header(self):
        """Render application header"""
        # Create a container for the header
        header_container = st.container()
        with header_container:
            # Add spacing
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Main title with icon
            st.markdown('''
                <div style="text-align: center;">
                    <h1 class="main-header">
                        💎 AI Financial Advisor
                    </h1>
                    <p class="subtitle">
                        Your Intelligent Wealth Management & Financial Planning Assistant
                    </p>
                </div>
            ''', unsafe_allow_html=True)
            
            # Add a subtle divider
            st.markdown("""
                <div style="
                    height: 2px;
                    background: linear-gradient(90deg, transparent, #667eea, #764ba2, transparent);
                    margin: 2rem auto;
                    width: 50%;
                "></div>
            """, unsafe_allow_html=True)
        
        # Display session info in a more elegant way
        metrics_container = st.container()
        with metrics_container:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(
                    label="📊 Session ID", 
                    value=st.session_state.session_id[:8],
                    help="Your unique session identifier"
                )
            with col2:
                mode_emoji = "🚀" if self.config.agent_mode == "production" else "🔧"
                st.metric(
                    label=f"{mode_emoji} Mode", 
                    value=self.config.agent_mode.title(),
                    help="Current operating mode"
                )
            with col3:
                st.metric(
                    label="🧠 AI Model", 
                    value=self.config.model_name.split('-')[0].upper(),
                    help=f"Full model: {self.config.model_name}"
                )
            with col4:
                if st.session_state.agent_initialized:
                    status = "Active"
                    status_emoji = "🟢"
                    delta = "Ready"
                else:
                    status = "Initializing"
                    status_emoji = "🟡"
                    delta = "Starting..."
                st.metric(
                    label=f"{status_emoji} Status", 
                    value=status,
                    delta=delta,
                    help="Agent operational status"
                )
    
    def render_sidebar(self):
        """Render sidebar with user profile and settings"""
        with st.sidebar:
            # Add a logo/branding section
            st.markdown("""
                <div style="text-align: center; padding: 1rem 0;">
                    <h2 style="
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        -webkit-background-clip: text;
                        -webkit-text-fill-color: transparent;
                        font-weight: 700;
                    ">💼 Control Panel</h2>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown("## 👤 User Profile")
            
            # Profile Setup
            with st.expander("Setup Your Profile", expanded=not bool(st.session_state.user_profile)):
                age = st.number_input("Age", min_value=18, max_value=100, value=35)
                income = st.number_input("Annual Income ($)", min_value=0, value=75000, step=5000)
                net_worth = st.number_input("Net Worth ($)", min_value=0, value=150000, step=10000)
                
                risk_profile = st.selectbox(
                    "Risk Tolerance",
                    options=[r.value for r in RiskProfile],
                    index=2
                )
                
                investment_objective = st.selectbox(
                    "Investment Objective",
                    options=[o.value for o in InvestmentObjective],
                    index=2
                )
                
                investment_horizon = st.slider(
                    "Investment Horizon (years)",
                    min_value=1, max_value=40, value=10
                )
                
                has_emergency_fund = st.checkbox("I have an emergency fund (3-6 months expenses)")
                
                investment_experience = st.selectbox(
                    "Investment Experience",
                    options=["beginner", "intermediate", "advanced", "expert"],
                    index=1
                )
                
                if st.button("Save Profile", type="primary"):
                    st.session_state.user_profile = UserProfile(
                        user_id=st.session_state.session_id,
                        age=age,
                        income=income,
                        net_worth=net_worth,
                        risk_profile=RiskProfile(risk_profile),
                        investment_objective=InvestmentObjective(investment_objective),
                        investment_horizon=investment_horizon,
                        has_emergency_fund=has_emergency_fund,
                        investment_experience=investment_experience
                    )
                    st.success("✅ Profile saved successfully!")
            
            # Display current profile
            if st.session_state.user_profile:
                st.markdown("### Current Profile")
                profile = st.session_state.user_profile
                st.info(f"""
                **Age:** {profile.age}  
                **Income:** ${profile.income:,.0f}  
                **Risk Profile:** {profile.risk_profile.value.replace('_', ' ').title()}  
                **Objective:** {profile.investment_objective.value.replace('_', ' ').title()}  
                **Horizon:** {profile.investment_horizon} years
                """)
            
            # Quick Actions
            st.markdown("### ⚡ Quick Actions")
            
            if st.button("📊 Portfolio Analysis"):
                st.session_state.current_tab = "portfolio"
            
            if st.button("💰 Investment Calculator"):
                st.session_state.current_tab = "calculator"
            
            if st.button("📈 Market Overview"):
                st.session_state.current_tab = "market"
            
            if st.button("🎯 Goal Planning"):
                st.session_state.current_tab = "goals"
            
            # Settings
            with st.expander("⚙️ Settings"):
                st.checkbox("Enable detailed explanations", value=True, key="detailed_mode")
                st.checkbox("Show calculations", value=True, key="show_calculations")
                st.checkbox("Include charts", value=True, key="include_charts")
                st.selectbox(
                    "Response Detail Level",
                    options=["low", "medium", "high"],
                    index=1,
                    key="detail_level"
                )
    
    def render_chat_interface(self):
        """Render the main chat interface"""
        # Add a welcome section if no chat history
        if not st.session_state.chat_history:
            st.markdown("""
                <div style="
                    background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
                    border-radius: 15px;
                    padding: 2rem;
                    margin-bottom: 2rem;
                    border: 1px solid rgba(102, 126, 234, 0.2);
                ">
                    <h2 style="color: #667eea; margin-bottom: 1rem;">👋 Welcome to Your AI Financial Advisor!</h2>
                    <p style="color: #4a5568; font-size: 1.1rem;">
                        I'm here to help you with personalized financial guidance, investment strategies, 
                        and wealth management advice. Feel free to ask me anything about:
                    </p>
                    <ul style="color: #4a5568; font-size: 1rem; margin-top: 1rem;">
                        <li>📈 Investment portfolio optimization</li>
                        <li>🎯 Retirement planning strategies</li>
                        <li>💰 Tax-efficient investing</li>
                        <li>🏦 Savings and budgeting advice</li>
                        <li>📊 Risk assessment and management</li>
                        <li>🏠 Real estate investment guidance</li>
                    </ul>
                    <p style="color: #718096; font-size: 0.9rem; margin-top: 1rem; font-style: italic;">
                        💡 Tip: Set up your profile in the sidebar for personalized recommendations!
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("### 💬 Financial Advisory Chat")
        
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.markdown(
                        f'<div class="chat-message user-message">👤 {message["content"]}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="chat-message assistant-message">🤖 {message["content"]}</div>',
                        unsafe_allow_html=True
                    )
                    
                    # Display recommendations if present
                    if "recommendations" in message:
                        self.render_recommendations(message["recommendations"])
                    
                    # Display disclaimers
                    if "disclaimers" in message:
                        self.render_disclaimers(message["disclaimers"])
        
        # Query input
        col1, col2 = st.columns([5, 1])
        with col1:
            query = st.text_area(
                "Ask your financial question:",
                placeholder="E.g., How should I allocate my 401k? What's the best way to save for retirement? Should I invest in index funds?",
                key="query_input",
                height=100
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            submit_button = st.button("Send 📤", type="primary", use_container_width=True)
        
        # Example queries
        st.markdown("#### 💡 Example Questions")
        example_cols = st.columns(3)
        
        examples = [
            "How should I allocate my portfolio based on my risk profile?",
            "What's the impact of compound interest on my retirement savings?",
            "Should I prioritize paying off debt or investing?",
            "How much do I need to save for retirement?",
            "What are the tax implications of selling stocks?",
            "How can I build an emergency fund?"
        ]
        
        for i, example in enumerate(examples):
            with example_cols[i % 3]:
                if st.button(example, key=f"example_{i}"):
                    st.session_state.query_input = example
                    st.rerun()
        
        # Process query
        if submit_button and query:
            asyncio.run(self.process_query(query))
    
    async def process_query(self, query: str):
        """Process user query through the agent"""
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": query,
            "timestamp": datetime.now().isoformat()
        })
        
        # Create advisory context
        context = None
        if st.session_state.user_profile:
            context = AdvisoryContext(
                session_id=st.session_state.session_id,
                user_profile=st.session_state.user_profile,
                risk_profile=st.session_state.user_profile.risk_profile,
                investment_horizon=st.session_state.user_profile.investment_horizon
            )
        
        # Create request
        request = FinancialAdviceRequest(
            query=query,
            context=context,
            include_calculations=st.session_state.get("show_calculations", True),
            include_charts=st.session_state.get("include_charts", True),
            detail_level=st.session_state.get("detail_level", "medium")
        )
        
        # Process with spinner
        with st.spinner("🤔 Analyzing your question..."):
            try:
                # Initialize agent if needed
                if not st.session_state.agent_initialized:
                    await self.initialize_agent()
                
                # Get response
                response = await self.agent.process_query(query, context)
                
                # Add to chat history
                assistant_message = {
                    "role": "assistant",
                    "content": response.message,
                    "timestamp": datetime.now().isoformat(),
                    "recommendations": response.recommendations,
                    "disclaimers": response.disclaimers,
                    "confidence": response.confidence_score,
                    "sources": response.sources
                }
                
                st.session_state.chat_history.append(assistant_message)
                
                # Display metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Confidence", f"{response.confidence_score:.0%}")
                with col2:
                    st.metric("Sources Used", len(response.sources))
                with col3:
                    processing_time = response.metadata.get("processing_time", 0)
                    st.metric("Response Time", f"{processing_time:.2f}s")
                
                st.rerun()
                
            except Exception as e:
                st.error(f"Error processing query: {str(e)}")
                logger.error(f"Query processing failed: {str(e)}", exc_info=True)
    
    def render_recommendations(self, recommendations: List[Dict]):
        """Render recommendations in a structured format"""
        if recommendations:
            st.markdown("#### 📋 Recommendations")
            for i, rec in enumerate(recommendations, 1):
                with st.expander(f"{i}. {rec.get('title', 'Recommendation')}", expanded=i==1):
                    st.markdown(rec.get('description', ''))
                    
                    if 'action_items' in rec:
                        st.markdown("**Action Items:**")
                        for item in rec['action_items']:
                            st.markdown(f"- {item}")
                    
                    if 'risks' in rec:
                        st.warning("**Risks:** " + ", ".join(rec['risks']))
                    
                    if 'timeframe' in rec:
                        st.info(f"**Timeframe:** {rec['timeframe']}")
    
    def render_disclaimers(self, disclaimers: List[str]):
        """Render legal disclaimers"""
        if disclaimers:
            with st.expander("⚠️ Important Disclaimers", expanded=False):
                for disclaimer in disclaimers:
                    st.warning(disclaimer)
    
    def render_portfolio_analysis(self):
        """Render portfolio analysis tab"""
        st.markdown("### 📊 Portfolio Analysis")
        
        # Sample portfolio data (would be loaded from user data in production)
        portfolio_data = {
            "Asset Class": ["Stocks", "Bonds", "Real Estate", "Cash", "Commodities"],
            "Allocation (%)": [60, 25, 10, 3, 2],
            "Value ($)": [90000, 37500, 15000, 4500, 3000]
        }
        
        df = pd.DataFrame(portfolio_data)
        
        col1, col2 = st.columns([2, 3])
        
        with col1:
            st.markdown("#### Current Allocation")
            st.dataframe(df, use_container_width=True)
            
            total_value = df["Value ($)"].sum()
            st.metric("Total Portfolio Value", f"${total_value:,.0f}")
        
        with col2:
            # Pie chart
            fig = px.pie(
                df, 
                values='Allocation (%)', 
                names='Asset Class',
                title="Portfolio Allocation",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Performance metrics
        st.markdown("#### Performance Metrics")
        perf_cols = st.columns(4)
        
        metrics = {
            "YTD Return": "+12.5%",
            "1Y Return": "+15.2%",
            "Volatility": "14.3%",
            "Sharpe Ratio": "1.24"
        }
        
        for i, (metric, value) in enumerate(metrics.items()):
            with perf_cols[i]:
                st.metric(metric, value)
        
        # Risk assessment
        st.markdown("#### Risk Assessment")
        risk_score = 65
        st.progress(risk_score / 100)
        st.markdown(f"**Risk Score:** {risk_score}/100 (Moderate)")
        
        # Recommendations
        st.markdown("#### Optimization Suggestions")
        st.info("""
        Based on your profile and current allocation:
        - Consider increasing international equity exposure for diversification
        - Your bond allocation aligns well with your moderate risk profile
        - Emergency fund allocation (cash) could be increased to 5-6%
        - Review and rebalance quarterly to maintain target allocation
        """)
    
    def render_calculator(self):
        """Render financial calculators"""
        st.markdown("### 💰 Financial Calculators")
        
        calc_type = st.selectbox(
            "Select Calculator",
            ["Compound Interest", "Retirement Savings", "Loan Amortization", "Investment Returns"]
        )
        
        if calc_type == "Compound Interest":
            col1, col2 = st.columns(2)
            
            with col1:
                principal = st.number_input("Initial Investment ($)", value=10000, step=1000)
                rate = st.number_input("Annual Interest Rate (%)", value=7.0, step=0.1)
                time = st.number_input("Investment Period (years)", value=10, step=1)
                frequency = st.selectbox("Compounding Frequency", [1, 2, 4, 12, 365], index=3)
                monthly_contribution = st.number_input("Monthly Contribution ($)", value=500, step=50)
            
            with col2:
                # Calculate
                rate_decimal = rate / 100
                if monthly_contribution > 0:
                    # With regular contributions
                    months = time * 12
                    monthly_rate = rate_decimal / 12
                    future_value = principal * (1 + rate_decimal/frequency) ** (frequency * time)
                    contribution_value = monthly_contribution * ((1 + monthly_rate) ** months - 1) / monthly_rate
                    total = future_value + contribution_value
                else:
                    total = principal * (1 + rate_decimal/frequency) ** (frequency * time)
                
                interest_earned = total - principal - (monthly_contribution * time * 12)
                
                st.metric("Future Value", f"${total:,.2f}")
                st.metric("Total Contributions", f"${principal + monthly_contribution * time * 12:,.2f}")
                st.metric("Interest Earned", f"${interest_earned:,.2f}")
                st.metric("Effective Return", f"{(total/(principal + monthly_contribution * time * 12) - 1) * 100:.2f}%")
            
            # Growth chart
            years = list(range(time + 1))
            values = []
            contributions = []
            
            for year in years:
                if monthly_contribution > 0:
                    months = year * 12
                    fv = principal * (1 + rate_decimal/frequency) ** (frequency * year)
                    cv = monthly_contribution * ((1 + monthly_rate) ** months - 1) / monthly_rate if months > 0 else 0
                    values.append(fv + cv)
                    contributions.append(principal + monthly_contribution * year * 12)
                else:
                    values.append(principal * (1 + rate_decimal/frequency) ** (frequency * year))
                    contributions.append(principal)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=years, y=values, name="Total Value", line=dict(width=3)))
            fig.add_trace(go.Scatter(x=years, y=contributions, name="Total Contributions", line=dict(width=2, dash='dash')))
            fig.update_layout(
                title="Investment Growth Over Time",
                xaxis_title="Years",
                yaxis_title="Value ($)",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_market_overview(self):
        """Render market overview"""
        st.markdown("### 📈 Market Overview")
        
        # Market indices
        st.markdown("#### Major Indices")
        indices_cols = st.columns(4)
        
        indices = {
            "S&P 500": {"value": "4,521.32", "change": "+1.2%", "color": "green"},
            "Dow Jones": {"value": "35,123.45", "change": "+0.8%", "color": "green"},
            "NASDAQ": {"value": "14,234.56", "change": "-0.3%", "color": "red"},
            "Russell 2000": {"value": "1,923.45", "change": "+1.5%", "color": "green"}
        }
        
        for i, (index, data) in enumerate(indices.items()):
            with indices_cols[i]:
                st.metric(
                    index, 
                    data["value"], 
                    data["change"],
                    delta_color="normal" if data["color"] == "green" else "inverse"
                )
        
        # Sector performance
        st.markdown("#### Sector Performance")
        
        sectors = {
            "Technology": 2.3,
            "Healthcare": 1.5,
            "Finance": 0.8,
            "Energy": -1.2,
            "Consumer": 0.5,
            "Industrials": 1.1,
            "Real Estate": -0.3,
            "Utilities": 0.2
        }
        
        sector_df = pd.DataFrame(list(sectors.items()), columns=["Sector", "Performance (%)"])
        
        fig = px.bar(
            sector_df,
            x="Performance (%)",
            y="Sector",
            orientation='h',
            color="Performance (%)",
            color_continuous_scale=["red", "yellow", "green"],
            title="Today's Sector Performance"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Economic indicators
        st.markdown("#### Economic Indicators")
        econ_cols = st.columns(4)
        
        indicators = {
            "Fed Rate": "5.25%",
            "Inflation": "3.2%",
            "Unemployment": "3.7%",
            "GDP Growth": "2.1%"
        }
        
        for i, (indicator, value) in enumerate(indicators.items()):
            with econ_cols[i]:
                st.metric(indicator, value)
    
    def run(self):
        """Run the Streamlit application"""
        # Initialize agent
        if not st.session_state.agent_initialized:
            asyncio.run(self.initialize_agent())
        
        # Render header
        self.render_header()
        
        # Render sidebar
        self.render_sidebar()
        
        # Main content tabs
        tabs = st.tabs(["💬 Chat", "📊 Portfolio", "💰 Calculator", "📈 Market", "🎯 Goals"])
        
        with tabs[0]:
            self.render_chat_interface()
        
        with tabs[1]:
            self.render_portfolio_analysis()
        
        with tabs[2]:
            self.render_calculator()
        
        with tabs[3]:
            self.render_market_overview()
        
        with tabs[4]:
            st.markdown("### 🎯 Financial Goals")
            st.info("Goal planning feature coming soon!")
        
        # Footer
        st.markdown("---")
        st.markdown(
            """
            <div style='text-align: center; color: #666;'>
                <p>AI Financial Advisor v1.0 | Powered by Advanced LLM Technology</p>
                <p>⚠️ This is an AI assistant. Always consult with qualified financial professionals for important decisions.</p>
            </div>
            """,
            unsafe_allow_html=True
        )


# Main execution
if __name__ == "__main__":
    app = FinancialAdvisorApp()
    app.run()