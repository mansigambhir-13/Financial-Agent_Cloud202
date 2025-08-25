"""
Financial Advisory Agent Core Implementation
Production-ready agent with advanced features and safety measures
"""

import asyncio
import json
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from enum import Enum
import uuid

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.memory import ConversationSummaryBufferMemory
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage, HumanMessage, AIMessage
from langchain.callbacks.manager import CallbackManager
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from pydantic import BaseModel, Field

from ..knowledge_base.retriever import EnhancedRAGRetriever
from ..guardrails.content_filter import ContentFilter
from ..guardrails.compliance import ComplianceChecker
from ..guardrails.validators import NumericalValidator
from ..models.schemas import (
    FinancialAdviceRequest,
    FinancialAdviceResponse,
    RiskProfile,
    AdvisoryContext
)
from ..utils.logger import get_logger
from ..utils.config import Config

logger = get_logger(__name__)


class AdvisoryMode(Enum):
    """Operating modes for the financial advisor"""
    CONSERVATIVE = "conservative"
    BALANCED = "balanced"
    GROWTH = "growth"
    SPECULATIVE = "speculative"


class FinancialAdvisorAgent:
    """
    Production-ready Financial Advisory Agent with comprehensive safety measures
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the Financial Advisor Agent
        
        Args:
            config: Configuration object with API keys and settings
        """
        self.config = config or Config()
        self.session_id = str(uuid.uuid4())
        
        # Initialize components
        self._initialize_llm()
        self._initialize_memory()
        self._initialize_knowledge_base()
        self._initialize_guardrails()
        self._initialize_tools()
        self._initialize_agent()
        
        # Metrics tracking
        self.metrics = {
            "total_queries": 0,
            "blocked_queries": 0,
            "successful_advisories": 0,
            "average_response_time": 0
        }
        
        logger.info(f"Financial Advisor Agent initialized - Session: {self.session_id}")
    
    def _initialize_llm(self):
        """Initialize the language model with optimized settings"""
        callback_manager = CallbackManager([StreamingStdOutCallbackHandler()])
        
        self.llm = ChatOpenAI(
            model=self.config.model_name,
            temperature=0.3,  # Lower temperature for financial advice
            max_tokens=2000,
            callback_manager=callback_manager,
            streaming=True,
            model_kwargs={
                "top_p": 0.9,
                "frequency_penalty": 0.1,
                "presence_penalty": 0.1
            }
        )
    
    def _initialize_memory(self):
        """Initialize conversation memory with summary capabilities"""
        self.memory = ConversationSummaryBufferMemory(
            llm=self.llm,
            max_token_limit=2000,
            return_messages=True,
            memory_key="chat_history",
            output_key="output"
        )
    
    def _initialize_knowledge_base(self):
        """Initialize the RAG-based knowledge retrieval system"""
        self.knowledge_base = EnhancedRAGRetriever(
            embedding_model=self.config.embedding_model,
            chunk_size=500,
            chunk_overlap=50,
            enable_reranking=True
        )
        
        # Load financial knowledge
        self.knowledge_base.load_documents([
            "src/knowledge_base/data/financial_concepts.json",
            "src/knowledge_base/data/regulations.json",
            "src/knowledge_base/data/investment_strategies.json"
        ])
    
    def _initialize_guardrails(self):
        """Initialize all safety and compliance systems"""
        self.content_filter = ContentFilter(
            sensitivity_level="high",
            block_personal_data=True
        )
        
        self.compliance_checker = ComplianceChecker(
            jurisdictions=["US", "EU"],
            check_regulations=True
        )
        
        self.numerical_validator = NumericalValidator(
            validate_percentages=True,
            validate_currency=True,
            max_investment_amount=1000000
        )
    
    def _initialize_tools(self):
        """Initialize agent tools for financial operations"""
        from .tools import (
            calculate_compound_interest,
            analyze_risk_profile,
            get_market_data,
            portfolio_optimizer,
            tax_calculator
        )
        
        self.tools = [
            calculate_compound_interest,
            analyze_risk_profile,
            get_market_data,
            portfolio_optimizer,
            tax_calculator
        ]
    
    def _initialize_agent(self):
        """Initialize the main agent with prompt engineering"""
        system_prompt = """You are a professional financial advisor AI assistant with expertise in:
        - Investment strategies and portfolio management
        - Risk assessment and mitigation
        - Tax planning and optimization
        - Retirement planning
        - Personal finance and budgeting
        
        CRITICAL GUIDELINES:
        1. Always provide disclaimers for financial advice
        2. Never guarantee returns or make promises about performance
        3. Consider the user's risk profile and financial goals
        4. Cite sources and regulations when applicable
        5. Maintain strict confidentiality and data protection
        6. Refuse requests for illegal financial activities
        7. Encourage users to consult with human financial advisors for major decisions
        
        RESPONSE STRUCTURE:
        - Start with relevant disclaimers
        - Provide clear, actionable advice
        - Include risk considerations
        - Cite relevant regulations or sources
        - End with next steps or recommendations
        
        Current Date: {current_date}
        Session ID: {session_id}
        
        Available Tools: {tools}
        
        Knowledge Base Context:
        {context}
        
        Chat History:
        {chat_history}
        
        User Query: {input}
        
        Agent Scratchpad: {agent_scratchpad}
        """
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            HumanMessage(content="{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True,
            return_intermediate_steps=True
        )
    
    async def process_query(
        self,
        query: str,
        user_context: Optional[AdvisoryContext] = None
    ) -> FinancialAdviceResponse:
        """
        Process a financial advisory query with full safety checks
        
        Args:
            query: User's financial question
            user_context: Optional context about user's financial situation
            
        Returns:
            FinancialAdviceResponse with advice and metadata
        """
        start_time = datetime.now()
        self.metrics["total_queries"] += 1
        
        try:
            # Step 1: Content filtering
            is_safe, safety_issues = await self.content_filter.check(query)
            if not is_safe:
                self.metrics["blocked_queries"] += 1
                logger.warning(f"Query blocked - Safety issues: {safety_issues}")
                return FinancialAdviceResponse(
                    success=False,
                    message="Query contains sensitive content that cannot be processed.",
                    disclaimers=["This query was blocked for safety reasons."],
                    metadata={"blocked_reason": safety_issues}
                )
            
            # Step 2: Compliance check
            compliance_result = await self.compliance_checker.verify(query)
            if not compliance_result.is_compliant:
                logger.warning(f"Compliance issue: {compliance_result.issues}")
                disclaimers = compliance_result.required_disclaimers
            else:
                disclaimers = self._get_standard_disclaimers()
            
            # Step 3: Retrieve relevant knowledge
            context_docs = await self.knowledge_base.retrieve(
                query=query,
                k=5,
                score_threshold=0.7
            )
            
            context = self._format_context(context_docs)
            
            # Step 4: Execute agent with context
            result = await self._execute_agent_async(
                query=query,
                context=context,
                user_context=user_context
            )
            
            # Step 5: Validate numerical recommendations
            if result.get("numerical_data"):
                validation_result = self.numerical_validator.validate(
                    result["numerical_data"]
                )
                if not validation_result.is_valid:
                    logger.warning(f"Numerical validation failed: {validation_result.errors}")
                    result["warnings"] = validation_result.errors
            
            # Step 6: Format response
            response = FinancialAdviceResponse(
                success=True,
                message=result["output"],
                recommendations=result.get("recommendations", []),
                risk_assessment=result.get("risk_assessment"),
                disclaimers=disclaimers,
                sources=self._extract_sources(context_docs),
                confidence_score=result.get("confidence", 0.85),
                metadata={
                    "session_id": self.session_id,
                    "processing_time": (datetime.now() - start_time).total_seconds(),
                    "model_used": self.config.model_name,
                    "context_docs_used": len(context_docs)
                }
            )
            
            self.metrics["successful_advisories"] += 1
            self._update_metrics(start_time)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}", exc_info=True)
            return FinancialAdviceResponse(
                success=False,
                message="An error occurred while processing your query.",
                disclaimers=["Please try again or consult a human advisor."],
                metadata={"error": str(e)}
            )
    
    async def _execute_agent_async(
        self,
        query: str,
        context: str,
        user_context: Optional[AdvisoryContext]
    ) -> Dict[str, Any]:
        """Execute the agent asynchronously with proper context"""
        loop = asyncio.get_event_loop()
        
        # Prepare input with all context
        agent_input = {
            "input": query,
            "context": context,
            "current_date": datetime.now().strftime("%Y-%m-%d"),
            "session_id": self.session_id,
            "tools": ", ".join([tool.name for tool in self.tools])
        }
        
        if user_context:
            agent_input["user_risk_profile"] = user_context.risk_profile.value
            agent_input["investment_horizon"] = user_context.investment_horizon
        
        # Run agent in executor to avoid blocking
        result = await loop.run_in_executor(
            None,
            self.agent_executor.invoke,
            agent_input
        )
        
        return result
    
    def _format_context(self, documents: List[Dict]) -> str:
        """Format retrieved documents for context"""
        formatted = []
        for i, doc in enumerate(documents, 1):
            formatted.append(
                f"[Source {i}] {doc.get('title', 'Document')}\n"
                f"Content: {doc.get('content', '')}\n"
                f"Relevance: {doc.get('score', 0):.2f}"
            )
        return "\n\n".join(formatted)
    
    def _extract_sources(self, documents: List[Dict]) -> List[Dict[str, str]]:
        """Extract clean source citations"""
        sources = []
        for doc in documents:
            sources.append({
                "title": doc.get("title", "Unknown"),
                "type": doc.get("type", "document"),
                "relevance": f"{doc.get('score', 0):.2f}"
            })
        return sources
    
    def _get_standard_disclaimers(self) -> List[str]:
        """Get standard financial advisory disclaimers"""
        return [
            "This is AI-generated financial advice and should not be considered as personalized investment advice.",
            "Past performance does not guarantee future results.",
            "All investments carry risk, including potential loss of principal.",
            "Please consult with a qualified financial advisor before making investment decisions.",
            "This information is for educational purposes only."
        ]
    
    def _update_metrics(self, start_time: datetime):
        """Update performance metrics"""
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Update average response time
        total = self.metrics["successful_advisories"]
        current_avg = self.metrics["average_response_time"]
        self.metrics["average_response_time"] = (
            (current_avg * (total - 1) + processing_time) / total
        )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current agent metrics"""
        return {
            **self.metrics,
            "session_id": self.session_id,
            "uptime": (datetime.now() - self.start_time).total_seconds()
            if hasattr(self, 'start_time') else 0
        }