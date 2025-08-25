# agents/notification_agent.py
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from typing import Dict, Any, List

class NotificationAgent:
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.name = "notification_agent"
    
    async def send_order_confirmation(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Send order confirmation to customer"""
        
        order = state.get("order")
        if not order:
            return state
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are creating customer notifications. 
            Generate a friendly, professional order confirmation message.
            Include order details, estimated delivery time, and tracking info."""),
            ("human", """
            Order ID: {order_id}
            Items: {items}
            Total: ${total}
            Delivery Address: {address}
            Estimated Delivery: {estimated_time}
            """)
        ])
        
        estimated_time = state.get("estimated_total_time", "30-45 minutes")
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                order_id=order.id,
                items=", ".join([item.name for item in order.items]),
                total=order.total_amount,
                address=str(order.delivery_address),
                estimated_time=estimated_time
            )
        )
        
        notification_message = response.content
        
        return {
            **state,
            "notifications_sent": state.get("notifications_sent", []) + ["order_confirmation"],
            "current_agent": self.name,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "order_confirmation_sent", "message": notification_message}
            ]
        }
    
    async def send_delivery_updates(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Send delivery status updates"""
        
        order = state.get("order")
        driver = state.get("assigned_driver")
        route = state.get("optimized_route")
        
        if not all([order, driver, route]):
            return state
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Create delivery update notifications for customers. Be informative and reassuring."),
            ("human", """
            Order {order_id} is now out for delivery!
            Driver: {driver_name}
            Estimated arrival: {estimated_time} minutes
            """)
        ])
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                order_id=order.id,
                driver_name=driver.name,
                estimated_time=route.estimated_duration
            )
        )
        
        return {
            **state,
            "notifications_sent": state.get("notifications_sent", []) + ["delivery_update"],
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "delivery_update_sent", "message": response.content}
            ]
        }
    
    async def handle_error_notification(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Send error notifications"""
        
        error_message = state.get("error_message", "An error occurred")
        order = state.get("order")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Create a professional apology message for order issues. Offer solutions and next steps."),
            ("human", "Error occurred: {error}. Order ID: {order_id}")
        ])
        
        response = await self.llm.ainvoke(
            prompt.format_messages(
                error=error_message,
                order_id=order.id if order else "Unknown"
            )
        )
        
        return {
            **state,
            "notifications_sent": state.get("notifications_sent", []) + ["error_notification"],
            "workflow_complete": True,
            "messages": state.get("messages", []) + [
                {"agent": self.name, "action": "error_notification_sent", "message": response.content}
            ]
        }
