"""
Common tools and utilities for agents
"""

import asyncio
from typing import Dict, Any, List
import random
from datetime import datetime, timedelta

class AgentTools:
    """Common tools used by multiple agents"""
    
    @staticmethod
    def generate_id(prefix: str = "id") -> str:
        """Generate a unique ID with prefix"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = random.randint(1000, 9999)
        return f"{prefix}_{timestamp}_{random_suffix}"
    
    @staticmethod
    def calculate_distance(addr1: Dict, addr2: Dict) -> float:
        """Calculate approximate distance between two addresses"""
        # Mock implementation - in real world, use Google Maps API or similar
        return random.uniform(2.0, 15.0)  # Miles
    
    @staticmethod
    def calculate_delivery_time(distance: float, traffic_factor: float = 1.2) -> int:
        """Calculate estimated delivery time in minutes"""
        # Base time: 3 minutes per mile + traffic factor
        base_time = distance * 3 * traffic_factor
        return int(base_time + random.randint(5, 15))  # Add buffer time
    
    @staticmethod
    async def simulate_processing_time(min_seconds: int = 1, max_seconds: int = 3):
        """Simulate processing time for demo purposes"""
        wait_time = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(wait_time)
    
    @staticmethod
    def format_address(address: Dict) -> str:
        """Format address for display"""
        return f"{address.get('street', '')}, {address.get('city', '')}, {address.get('state', '')} {address.get('zip_code', '')}"
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format"""
        # Simple validation - in real world, use proper regex
        return len(phone.replace("-", "").replace(" ", "")) == 10
    
    @staticmethod
    def get_business_hours() -> Dict[str, str]:
        """Get current business hours"""
        return {
            "open": "08:00",
            "close": "22:00",
            "timezone": "EST"
        }
    
    @staticmethod
    def is_during_business_hours() -> bool:
        """Check if current time is during business hours"""
        now = datetime.now()
        current_hour = now.hour
        return 8 <= current_hour <= 22
