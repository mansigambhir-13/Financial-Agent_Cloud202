# orchestrator/workflow.py
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor
from langchain_openai import ChatOpenAI
from typing import Dict, Any

from orchestrator.state import AgentState
from agents.customer_agent import CustomerAgent
from agents.inventory_agent import InventoryAgent
from agents.store_manager_agent import StoreManagerAgent
from agents.route_agent import RouteAgent
from agents.delivery_agent import DeliveryAgent
from agents.notification_agent import NotificationAgent

class MultiAgentOrchestrator:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(api_key=openai_api_key, model="gpt-4")
        
        # Initialize agents
        self.customer_agent = CustomerAgent(self.llm)
        self.inventory_agent = InventoryAgent(self.llm)
        self.store_manager_agent = StoreManagerAgent(self.llm)
        self.route_agent = RouteAgent(self.llm)
        self.delivery_agent = DeliveryAgent(self.llm)
        self.notification_agent = NotificationAgent(self.llm)
        
        # Build the workflow graph
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow"""
        
        workflow = StateGraph(AgentState)
        
        # Add nodes (agents)
        workflow.add_node("customer_agent", self._customer_node)
        workflow.add_node("inventory_agent", self._inventory_node)
        workflow.add_node("store_manager_agent", self._store_manager_node)
        workflow.add_node("route_agent", self._route_node)
        workflow.add_node("delivery_agent", self._delivery_node)
        workflow.add_node("notification_agent", self._notification_node)
        workflow.add_node("error_handler", self._error_handler_node)
        
        # Define edges (workflow flow)
        workflow.set_entry_point("customer_agent")
        
        # Happy path flow
        workflow.add_edge("customer_agent", "inventory_agent")
        workflow.add_conditional_edges(
            "inventory_agent",
            self._inventory_router,
            {
                "store_manager": "store_manager_agent",
                "error": "error_handler"
            }
        )
        workflow.add_edge("store_manager_agent", "route_agent")
        workflow.add_edge("route_agent", "delivery_agent")
        workflow.add_edge("delivery_agent", "notification_agent")
        workflow.add_edge("notification_agent", END)
        workflow.add_edge("error_handler", END)
        
        return workflow.compile()
    
    # Node functions (these call the actual agents)
    async def _customer_node(self, state: AgentState) -> AgentState:
        """Customer agent node"""
        return await self.customer_agent.process_order_request(state)
    
    async def _inventory_node(self, state: AgentState) -> AgentState:
        """Inventory agent node"""
        return await self.inventory_agent.check_availability(state)
    
    async def _store_manager_node(self, state: AgentState) -> AgentState:
        """Store manager agent node"""
        return await self.store_manager_agent.assign_store(state)
    
    async def _route_node(self, state: AgentState) -> AgentState:
        """Route agent node"""
        return await self.route_agent.optimize_route(state)
    
    async def _delivery_node(self, state: AgentState) -> AgentState:
        """Delivery agent node"""
        return await self.delivery_agent.assign_driver(state)
    
    async def _notification_node(self, state: AgentState) -> AgentState:
        """Notification agent node"""
        result = await self.notification_agent.send_order_confirmation(state)
        result["workflow_complete"] = True
        return result
    
    async def _error_handler_node(self, state: AgentState) -> AgentState:
        """Error handler node"""
        return await self.notification_agent.handle_error_notification(state)
    
    # Conditional routing functions
    def _inventory_router(self, state: AgentState) -> str:
        """Route based on inventory availability"""
        if state.get("inventory_available", False):
            return "store_manager"
        else:
            return "error"
    
    async def run_workflow(self, initial_state: AgentState) -> Dict[str, Any]:
        """Run the complete workflow"""
        
        try:
            # Execute the workflow
            final_state = await self.workflow.ainvoke(initial_state)
            return final_state
        except Exception as e:
            return {
                **initial_state,
                "error_occurred": True,
                "error_message": str(e),
                "workflow_complete": True
            }
    
    async def get_workflow_status(self, state: AgentState) -> Dict[str, Any]:
        """Get current workflow status"""
        return {
            "current_agent": state.get("current_agent", "unknown"),
            "workflow_complete": state.get("workflow_complete", False),
            "error_occurred": state.get("error_occurred", False),
            "messages": state.get("messages", [])
        }
