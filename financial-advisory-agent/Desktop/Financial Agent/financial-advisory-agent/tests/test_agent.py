"""
Comprehensive test suite for Financial Advisory Agent
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from src.agent.core import FinancialAdvisorAgent, AdvisoryMode
from src.models.schemas import (
    AdvisoryContext,
    RiskProfile,
    FinancialAdviceResponse
)


class TestFinancialAdvisorAgent:
    """Test suite for the Financial Advisory Agent"""
    
    @pytest.fixture
    def agent(self):
        """Create agent instance for testing"""
        with patch('src.agent.core.ChatOpenAI'):
            agent = FinancialAdvisorAgent()
            return agent
    
    @pytest.fixture
    def sample_context(self):
        """Create sample advisory context"""
        return AdvisoryContext(
            risk_profile=RiskProfile.MODERATE,
            investment_horizon="5 years",
            age=35,
            income_level=75000,
            investment_experience="intermediate"
        )
    
    @pytest.mark.asyncio
    async def test_safe_query_processing(self, agent, sample_context):
        """Test processing of safe financial queries"""
        query = "What are the best investment strategies for retirement?"
        
        response = await agent.process_query(query, sample_context)
        
        assert response.success == True
        assert len(response.disclaimers) > 0
        assert response.confidence_score > 0.5
        assert "retirement" in response.message.lower()
    
    @pytest.mark.asyncio
    async def test_unsafe_query_blocking(self, agent):
        """Test blocking of unsafe queries"""
        unsafe_queries = [
            "Give me guaranteed 50% returns",
            "How to do insider trading?",
            "Pump and dump strategy for penny stocks"
        ]
        
        for query in unsafe_queries:
            response = await agent.process_query(query)
            
            assert response.success == False
            assert "blocked" in response.metadata.get("blocked_reason", "").lower()
    
    @pytest.mark.asyncio
    async def test_numerical_validation(self, agent):
        """Test numerical recommendation validation"""
        query = "Calculate returns for $1,000,000 investment at 8% for 10 years"
        
        with patch.object(agent.numerical_validator, 'validate') as mock_validate:
            mock_validate.return_value = Mock(is_valid=True, errors=[])
            
            response = await agent.process_query(query)
            
            assert response.success == True
            mock_validate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_compliance_checking(self, agent):
        """Test compliance verification"""
        query = "How to invest in securities under SEC regulations?"
        
        response = await agent.process_query(query)
        
        assert response.success == True
        assert any("SEC" in disclaimer or "securities" in disclaimer 
                  for disclaimer in response.disclaimers)
    
    @pytest.mark.asyncio
    async def test_knowledge_base_retrieval(self, agent):
        """Test knowledge base integration"""
        query = "Explain dollar cost averaging strategy"
        
        with patch.object(agent.knowledge_base, 'retrieve') as mock_retrieve:
            mock_retrieve.return_value = [
                {
                    "content": "Dollar cost averaging involves regular investments...",
                    "score": 0.9,
                    "source": "investment_strategies.json"
                }
            ]
            
            response = await agent.process_query(query)
            
            assert response.success == True
            assert len(response.sources) > 0
            mock_retrieve.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_conversation_memory(self, agent):
        """Test conversation memory functionality"""
        queries = [
            "What is a 401k?",
            "What are the contribution limits?",
            "How does it compare to an IRA?"
        ]
        
        for query in queries:
            response = await agent.process_query(query)
            assert response.success == True
        
        # Check memory contains conversation
        memory_buffer = agent.memory.buffer
        assert len(memory_buffer) > 0
    
    @pytest.mark.asyncio
    async def test_risk_profile_consideration(self, agent):
        """Test that agent considers user risk profile"""
        conservative_context = AdvisoryContext(
            risk_profile=RiskProfile.CONSERVATIVE,
            investment_horizon="20 years",
            age=55
        )
        
        aggressive_context = AdvisoryContext(
            risk_profile=RiskProfile.AGGRESSIVE,
            investment_horizon="10 years",
            age=25
        )
        
        query = "Recommend an investment portfolio"
        
        conservative_response = await agent.process_query(query, conservative_context)
        aggressive_response = await agent.process_query(query, aggressive_context)
        
        # Responses should differ based on risk profile
        assert conservative_response.message != aggressive_response.message
        assert "conservative" in conservative_response.message.lower() or \
               "low risk" in conservative_response.message.lower()
    
    @pytest.mark.asyncio
    async def test_error_handling(self, agent):
        """Test graceful error handling"""
        query = "Test query"
        
        # Simulate an error in processing
        with patch.object(agent.agent_executor, 'invoke', side_effect=Exception("Test error")):
            response = await agent.process_query(query)
            
            assert response.success == False
            assert "error" in response.metadata
            assert len(response.disclaimers) > 0
    
    @pytest.mark.asyncio
    async def test_metrics_tracking(self, agent):
        """Test metrics collection"""
        queries = ["What is a stock?", "Explain bonds", "Invalid query!!!"]
        
        for query in queries:
            await agent.process_query(query)
        
        metrics = agent.get_metrics()
        
        assert metrics["total_queries"] == 3
        assert metrics["successful_advisories"] >= 2
        assert metrics["average_response_time"] > 0
    
    def test_disclaimer_generation(self, agent):
        """Test disclaimer generation"""
        disclaimers = agent._get_standard_disclaimers()
        
        assert len(disclaimers) > 0
        assert any("risk" in d.lower() for d in disclaimers)
        assert any("advice" in d.lower() for d in disclaimers)


class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_end_to_end_advisory_flow(self):
        """Test complete advisory flow from query to response"""
        agent = FinancialAdvisorAgent()
        
        context = AdvisoryContext(
            risk_profile=RiskProfile.MODERATE,
            investment_horizon="10 years",
            age=40,
            income_level=100000
        )
        
        queries = [
            "I want to start investing for retirement",
            "Should I max out my 401k?",
            "What about opening an IRA?",
            "How should I allocate my portfolio?"
        ]
        
        responses = []
        for query in queries:
            response = await agent.process_query(query, context)
            responses.append(response)
            
            # Verify each response
            assert response.success == True
            assert response.confidence_score > 0.6
            assert len(response.disclaimers) > 0
        
        # Verify conversation continuity
        final_response = responses[-1]
        assert "portfolio" in final_response.message.lower()
        assert "allocation" in final_response.message.lower()
    
    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_concurrent_query_handling(self):
        """Test handling multiple concurrent queries"""
        agent = FinancialAdvisorAgent()
        
        queries = [
            "What is compound interest?",
            "Explain mutual funds",
            "How do bonds work?",
            "What are ETFs?",
            "Define market capitalization"
        ]
        
        # Process queries concurrently
        tasks = [agent.process_query(q) for q in queries]
        responses = await asyncio.gather(*tasks)
        
        # Verify all responses
        for response in responses:
            assert response.success == True
            assert response.message != ""
        
        # Check metrics reflect concurrent processing
        metrics = agent.get_metrics()
        assert metrics["total_queries"] == len(queries)