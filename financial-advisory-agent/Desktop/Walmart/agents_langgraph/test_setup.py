"""
Simple test to verify project setup
"""

import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all modules can be imported"""
    try:
        from models.schemas import OrderStatus, Order, Address
        from tools.agent_tools import AgentTools
        print("✅ All imports successful!")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_agent_tools():
    """Test basic agent tools functionality"""
    try:
        from tools.agent_tools import AgentTools
        
        # Test ID generation
        test_id = AgentTools.generate_id("test")
        print(f"✅ Generated ID: {test_id}")
        
        # Test distance calculation
        addr1 = {"street": "123 Main St", "city": "New York", "state": "NY"}
        addr2 = {"street": "456 Broadway", "city": "New York", "state": "NY"}
        distance = AgentTools.calculate_distance(addr1, addr2)
        print(f"✅ Distance calculation: {distance:.2f} miles")
        
        # Test delivery time
        delivery_time = AgentTools.calculate_delivery_time(distance)
        print(f"✅ Delivery time: {delivery_time} minutes")
        
        return True
    except Exception as e:
        print(f"❌ Agent tools test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing project setup...")
    print("-" * 40)
    
    success = True
    success &= test_imports()
    success &= test_agent_tools()
    
    print("-" * 40)
    if success:
        print("🎉 All tests passed! Project setup is complete.")
    else:
        print("❌ Some tests failed. Check the setup.")
