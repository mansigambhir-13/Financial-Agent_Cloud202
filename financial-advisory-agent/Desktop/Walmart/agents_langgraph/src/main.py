# main.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import json
import os
from datetime import datetime

from orchestrator.workflow import MultiAgentOrchestrator
from orchestrator.state import AgentState
from models.schemas import Order, OrderItem, Address

app = FastAPI(title="Multi-Agent Delivery Platform", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = MultiAgentOrchestrator(openai_api_key=os.getenv("OPENAI_API_KEY"))

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                pass

manager = ConnectionManager()

# Request models
class OrderRequest(BaseModel):
    customer_id: str
    items: list[dict]
    delivery_address: dict
    
@app.post("/api/orders")
async def create_order(order_request: OrderRequest):
    """Create a new order and start workflow"""
    
    try:
        # Convert to Order model
        order = Order(
            id=f"order_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            customer_id=order_request.customer_id,
            items=[OrderItem(**item) for item in order_request.items],
            delivery_address=Address(**order_request.delivery_address),
            total_amount=sum(item["price"] * item["quantity"] for item in order_request.items)
        )
        
        # Initialize workflow state
        initial_state: AgentState = {
            "order": order,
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
        
        # Start workflow in background
        asyncio.create_task(run_workflow_with_updates(initial_state))
        
        return {
            "status": "success",
            "order_id": order.id,
            "message": "Order created and workflow started"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

async def run_workflow_with_updates(initial_state: AgentState):
    """Run workflow and send updates via WebSocket"""
    
    try:
        final_state = await orchestrator.run_workflow(initial_state)
        
        # Send completion update
        await manager.broadcast({
            "type": "workflow_complete",
            "order_id": final_state.get("order", {}).get("id"),
            "status": "completed" if not final_state.get("error_occurred") else "error",
            "final_state": final_state
        })
        
    except Exception as e:
        await manager.broadcast({
            "type": "workflow_error",
            "error": str(e)
        })

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
