# agents/inventory_agent.py
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from typing import Dict, Any
import asyncio

class InventoryAgent:
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.name = "inventory_agent"
        # Mock inventory database
        self.inventory = {
            "pizza_margherita": {"stock": 50, "price": 12.99},
            "burger_classic": {"stock": 30, "price": 9.99},
            "pasta_carbonara": {"stock": 25, "price": 14.99},
            "salad_caesar": {"stock": 40, "price": 8.99},
        }
    
    async def check_availability(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Check if all items in the order are available"""
        
        order = state.get("order")
        if not order:
            return {
                **state,
                "error_occurred": True,
                "error_message": "No order to check inventory for"
            }
        
        availability_results = {}
        total_available = True
        
        for item in order.items:
            product_stock = self.inventory.get(item.product_id, {}).get("stock", 0)
            is_available = product_stock >= item.quantity
            availability_results[item.product_id] = {
                "available": is_available,
                "requested": item.quantity,
                "in_stock": product_stock
            }
            if not is_available:
                total_available = False
        
        # Use LLM to generate inventory report
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an inventory management agent. 
            Analyze the inventory check results and provide a summary.
            If items are unavailable, suggest alternatives or partial fulfillment."""),
            ("human", "Inventory check results: {results}")
        ])
        
        response = await self.llm.ainvoke(
            prompt.format_messages(results=str(availability_results))
        )
        
        # Reserve items if available
        if total_available:
            await self._reserve_items(order.items)
        
        next_agent = "store_manager_agent" if total_available else "notification_agent"
        
        return {
            **state,
            "inventory_available": total_available,
            "inventory_details": availability_results,
            "current_agent": self.name,
            "next_agent": next_agent,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "inventory_checked", "available": total_available}
            ]
        }
    
    async def _reserve_items(self, items):
        """Reserve items in inventory"""
        for item in items:
            if item.product_id in self.inventory:
                self.inventory[item.product_id]["stock"] -= item.quantity
