# agents/delivery_agent.py
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from models.schemas import Driver
from typing import Dict, Any
import random

class DeliveryAgent:
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.name = "delivery_agent"
        # Mock driver data
        self.drivers = [
            Driver(id="driver_1", name="John Smith", phone="555-0101", is_available=True),
            Driver(id="driver_2", name="Maria Garcia", phone="555-0102", is_available=True),
            Driver(id="driver_3", name="David Johnson", phone="555-0103", is_available=False),
        ]
    
    async def assign_driver(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Assign available driver to delivery"""
        
        route = state.get("optimized_route")
        order = state.get("order")
        
        if not route or not order:
            return {
                **state,
                "error_occurred": True,
                "error_message": "Missing route or order information for driver assignment"
            }
        
        # Find available driver
        available_drivers = [d for d in self.drivers if d.is_available]
        
        if not available_drivers:
            return {
                **state,
                "error_occurred": True,
                "error_message": "No drivers available"
            }
        
        # Use LLM to help with driver selection
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are managing driver assignments. Consider:
            1. Driver availability
            2. Location proximity
            3. Driver ratings and experience
            4. Current workload
            
            Select the best driver and explain your choice."""),
            ("human", """
            Available drivers: {drivers}
            Delivery route: {route_info}
            Order priority: {priority}
            """)
        ])
        
        selected_driver = available_drivers[0]  # For demo, select first available
        selected_driver.is_available = False  # Mark as busy
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                drivers=str([d.dict() for d in available_drivers]),
                route_info=f"Distance: {route.distance} miles, Duration: {route.estimated_duration} min",
                priority="standard"
            )
        )
        
        return {
            **state,
            "assigned_driver": selected_driver,
            "current_agent": self.name,
            "next_agent": "notification_agent",
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "driver_assigned", "driver_id": selected_driver.id}
            ]
        }
    
    async def update_delivery_status(self, state: Dict[str, Any], status: str) -> Dict[str, Any]:
        """Update delivery status"""
        
        order = state.get("order")
        if order:
            order.status = status
        
        return {
            **state,
            "order": order,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "status_updated", "new_status": status}
            ]
        }
