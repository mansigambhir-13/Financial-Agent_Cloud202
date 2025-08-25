# models/schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class Address(BaseModel):
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "USA"

class OrderItem(BaseModel):
    product_id: str
    name: str
    quantity: int
    price: float

class Order(BaseModel):
    id: str
    customer_id: str
    items: List[OrderItem]
    delivery_address: Address
    status: OrderStatus = OrderStatus.PENDING
    total_amount: float
    created_at: datetime = Field(default_factory=datetime.now)
    estimated_delivery: Optional[datetime] = None

class Store(BaseModel):
    id: str
    name: str
    address: Address
    is_open: bool = True

class Driver(BaseModel):
    id: str
    name: str
    phone: str
    is_available: bool = True
    current_location: Optional[Address] = None

class Route(BaseModel):
    id: str
    start_address: Address
    end_address: Address
    estimated_duration: int  # minutes
    distance: float  # miles

class WorkflowState(BaseModel):
    order: Optional[Order] = None
    inventory_check: Optional[Dict[str, bool]] = None
    assigned_store: Optional[Store] = None
    route: Optional[Route] = None
    assigned_driver: Optional[Driver] = None
    notifications_sent: List[str] = Field(default_factory=list)
    current_step: str = "start"
    error_message: Optional[str] = None
    workflow_complete: bool = False
