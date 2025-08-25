# test_workflow.py
import asyncio
import json
import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from models.schemas import Order, OrderItem, Address
from orchestrator.workflow import MultiAgentOrchestrator
from orchestrator.state import AgentState

async def test_complete_workflow():
    """Test the complete order workflow"""
    
    # Initialize orchestrator
    orchestrator = MultiAgentOrchestrator("your-openai-api-key")
    
    # Create test order
    test_order = Order(
        id="test_order_001",
        customer_id="customer_123",
        items=[
            OrderItem(product_id="pizza_margherita", name="Margherita Pizza", quantity=2, price=12.99),
            OrderItem(product_id="salad_caesar", name="Caesar Salad", quantity=1, price=8.99)
        ],
        delivery_address=Address(
            street="123 Test St",
            city="New York",
            state="NY", 
            zip_code="10001"
        ),
        total_amount=34.97
    )
    
    # Initialize state
    initial_state: AgentState = {
        "order": test_order,
        "messages": [],
        "inventory_available": None,
        "inventory_details": None,
        "assigned_store": None,
        "optimized_route": None,
        "assigned_driver": None,
        "notifications_sent": [],
        "current_agent": "start",
        "next_agent": "customer_agent",
        "workflow_complete": False,
        "error_occurred": False,
        "error_message": None,
        "customer_preferences": None,
        "delivery_instructions": None
    }
    
    print("🚀 Starting multi-agent workflow...")
    print(f"Order: {test_order.id}")
    print(f"Items: {[item.name for item in test_order.items]}")
    print(f"Delivery: {test_order.delivery_address.street}")
    print("-" * 50)
    
    # Run workflow
    final_state = await orchestrator.run_workflow(initial_state)
    
    # Print results
    print("✅ Workflow completed!")
    print(f"Success: {not final_state.get('error_occurred', True)}")
    print(f"Final agent: {final_state.get('current_agent', 'unknown')}")
    
    if final_state.get("assigned_store"):
        print(f"Assigned store: {final_state['assigned_store'].name}")
    
    if final_state.get("assigned_driver"):
        print(f"Assigned driver: {final_state['assigned_driver'].name}")
    
    if final_state.get("optimized_route"):
        print(f"Delivery time: {final_state['optimized_route'].estimated_duration} minutes")
    
    print(f"Notifications sent: {final_state.get('notifications_sent', [])}")
    
    print("\n📋 Workflow Messages:")
    for msg in final_state.get("messages", []):
        print(f"  {msg['agent']}: {msg['action']}")
    
    return final_state

if __name__ == "__main__":
    asyncio.run(test_complete_workflow())
