# agents/customer_agent.py
from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import BaseMessage
from typing import Dict, Any
from models.schemas import Order, OrderItem, Address, OrderStatus
import json

class CustomerAgent:
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.name = "customer_agent"
        
    async def process_order_request(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming customer order"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a customer service agent for a delivery platform.
            Your job is to process customer orders and validate them.
            
            Validate the order for:
            1. Required fields (items, delivery address, customer info)
            2. Reasonable quantities
            3. Valid address format
            
            Return a JSON response with validation results."""),
            ("human", "Process this order: {order_data}")
        ])
        
        # Extract order from state
        order_data = state.get("order")
        if not order_data:
            return {
                **state,
                "error_occurred": True,
                "error_message": "No order data provided",
                "current_agent": self.name
            }
        
        # Validate order using LLM
        response = await self.llm.ainvoke(
            prompt.format_messages(order_data=json.dumps(order_data.dict()))
        )
        
        # Update state
        new_state = {
            **state,
            "current_agent": self.name,
            "next_agent": "inventory_agent",
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "order_validated", "timestamp": "now"}
            ]
        }
        
        return new_state
    
    async def handle_customer_query(self, state: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Handle general customer inquiries"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful customer service agent. Provide helpful responses to customer queries."),
            ("human", "{query}")
        ])
        
        response = await self.llm.ainvoke(prompt.format_messages(query=query))
        
        return {
            **state,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "customer_query_handled", "response": response.content}
            ]
        }
