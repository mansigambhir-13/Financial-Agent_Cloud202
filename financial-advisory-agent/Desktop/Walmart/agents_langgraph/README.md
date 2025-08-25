# LangGraph Multi-Agent Delivery System

A sophisticated multi-agent system built with LangGraph for managing delivery operations through coordinated AI agents.

## 🚀 Quick Start

1. **Install Dependencies**
   `ash
   pip install -r requirements.txt
   `

2. **Set Environment Variables**
   `ash
   # Copy .env.example to .env and update with your values
   cp .env .env.local
   `

3. **Run the Application**
   `ash
   python src/main.py
   `

4. **Test the Workflow**
   `ash
   python test_workflow.py
   `

## 🏗️ Architecture

The system consists of 6 specialized agents:

- **Customer Agent**: Handles order processing and customer queries
- **Inventory Agent**: Manages stock checking and reservations
- **Store Manager Agent**: Coordinates store operations and assignments
- **Route Agent**: Optimizes delivery routes and calculates timing
- **Delivery Agent**: Assigns drivers and manages delivery scheduling
- **Notification Agent**: Sends updates and notifications to customers

## 📊 Agent Workflow

`
Customer Agent → Inventory Check → Store Assignment → Route Optimization → Driver Assignment → Notifications
`

## 🛠️ Development

### Project Structure
`
agents_langgraph/
├── src/
│   ├── agents/          # Individual agent implementations
│   ├── orchestrator/    # LangGraph workflow orchestration
│   ├── models/          # Pydantic data models
│   ├── tools/           # Agent tools and utilities
│   └── main.py          # FastAPI application entry point
├── requirements.txt     # Python dependencies
└── test_workflow.py     # Test scripts
`

### Adding New Agents

1. Create new agent file in src/agents/
2. Implement the agent class with required methods
3. Add agent to workflow in src/orchestrator/workflow.py
4. Update state schema if needed

## 🔧 Configuration

Environment variables in .env:
- OPENAI_API_KEY: Your OpenAI API key
- REDIS_URL: Redis connection URL
- API_HOST: API server host
- API_PORT: API server port

## 📝 API Endpoints

- POST /api/orders - Create new order
- GET /api/health - Health check
- WS /ws - WebSocket for real-time updates

## 🧪 Testing

Run tests with:
`ash
python test_workflow.py
`

## 🎯 Hackathon Focus

This project is optimized for hackathon development with:
- Modular agent architecture
- Real-time WebSocket updates
- LLM-powered decision making
- Visual workflow monitoring
- Quick demo scenarios

---

Built with ❤️ using LangGraph and FastAPI
