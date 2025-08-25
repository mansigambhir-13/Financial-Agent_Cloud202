# orchestrator/state.py
from typing import TypedDict, List, Optional, Dict, Any
from models.schemas import Order, Store, Route, Driver

class AgentState(TypedDict):
    """The state of our multi-agent workflow"""
    # Core data
    order: Optional[Order]
    messages: List[Dict[str, Any]]
    
    # Agent results
    inventory_available: Optional[bool]
    inventory_details: Optional[Dict[str, Any]]
    assigned_store: Optional[Store]
    optimized_route: Optional[Route]
    assigned_driver: Optional[Driver]
    notifications_sent: List[str]
    
    # Workflow control
    current_agent: str
    next_agent: Optional[str]
    workflow_complete: bool
    error_occurred: bool
    error_message: Optional[str]
    
    # Additional context
    customer_preferences: Optional[Dict[str, Any]]
    delivery_instructions: Optional[str]
