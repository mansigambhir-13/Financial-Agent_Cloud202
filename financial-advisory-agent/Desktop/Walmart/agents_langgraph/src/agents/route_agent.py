# agents/route_agent.py
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from models.schemas import Route, Address
from typing import Dict, Any
import random

class RouteAgent:
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.name = "route_agent"
    
    async def optimize_route(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate optimal delivery route"""
        
        order = state.get("order")
        store = state.get("assigned_store")
        
        if not order or not store:
            return {
                **state,
                "error_occurred": True,
                "error_message": "Missing order or store information for route optimization"
            }
        
        # Use LLM for route analysis
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a route optimization agent. Calculate the best delivery route considering:
            1. Distance and travel time
            2. Traffic conditions
            3. Multiple delivery efficiency
            
            Provide estimated delivery time and route recommendations."""),
            ("human", """
            From: {store_address}
            To: {delivery_address}
            Order priority: {priority}
            """)
        ])
        
        # Simulate route calculation
        estimated_duration = random.randint(20, 45)  # 20-45 minutes
        distance = random.uniform(2.0, 8.0)  # 2-8 miles
        
        route = Route(
            id=f"route_{order.id}",
            start_address=store.address,
            end_address=order.delivery_address,
            estimated_duration=estimated_duration,
            distance=distance
        )
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                store_address=str(store.address),
                delivery_address=str(order.delivery_address),
                priority="standard"
            )
        )
        
        return {
            **state,
            "optimized_route": route,
            "current_agent": self.name,
            "next_agent": "delivery_agent",
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "route_optimized", "duration": estimated_duration}
            ]
        }
    
    async def calculate_delivery_time(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate estimated delivery time"""
        
        route = state.get("optimized_route")
        if not route:
            return state
        
        # Add preparation time + delivery time
        prep_time = 15  # 15 minutes prep
        total_time = prep_time + route.estimated_duration
        
        return {
            **state,
            "estimated_total_time": total_time,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "delivery_time_calculated", "total_minutes": total_time}
            ]
        }
