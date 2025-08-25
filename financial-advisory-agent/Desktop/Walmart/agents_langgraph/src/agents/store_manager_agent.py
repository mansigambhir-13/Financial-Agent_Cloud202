# agents/store_manager_agent.py
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from models.schemas import Store, Address
from typing import Dict, Any, List
import random

class StoreManagerAgent:
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.name = "store_manager_agent"
        # Mock store data
        self.stores = [
            Store(
                id="store_1",
                name="Downtown Kitchen",
                address=Address(street="123 Main St", city="New York", state="NY", zip_code="10001", country="USA")
            ),
            Store(
                id="store_2", 
                name="Uptown Bistro",
                address=Address(street="456 Broadway", city="New York", state="NY", zip_code="10002", country="USA")
            ),
        ]
    
    async def assign_store(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Assign the best store for order fulfillment"""
        
        order = state.get("order")
        if not order:
            return {
                **state,
                "error_occurred": True,
                "error_message": "No order to assign store for"
            }
        
        # Use LLM to help with store selection logic
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a store manager coordinating order fulfillment.
            Select the best store based on:
            1. Distance to customer
            2. Store capacity
            3. Current workload
            
            Provide reasoning for your choice."""),
            ("human", """
            Customer delivery address: {delivery_address}
            Available stores: {stores}
            Order details: {order_summary}
            """)
        ])
        
        # For demo, select first available store
        selected_store = self.stores[0]  # In real implementation, use distance calculation
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                delivery_address=str(order.delivery_address),
                stores=str([s.dict() for s in self.stores]),
                order_summary=f"{len(order.items)} items, Total: ${order.total_amount}"
            )
        )
        
        return {
            **state,
            "assigned_store": selected_store,
            "current_agent": self.name,
            "next_agent": "route_agent",
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "store_assigned", "store_id": selected_store.id}
            ]
        }
    
    async def prepare_order(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Coordinate order preparation"""
        
        order = state.get("order")
        store = state.get("assigned_store")
        
        # Simulate preparation time calculation
        prep_time = len(order.items) * 5  # 5 minutes per item
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are coordinating order preparation. Estimate preparation time and assign kitchen staff."),
            ("human", "Order: {items}, Store: {store_name}")
        ])
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                items=str([item.name for item in order.items]),
                store_name=store.name
            )
        )
        
        return {
            **state,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "order_preparation_started", "estimated_time": prep_time}
            ]
        }
