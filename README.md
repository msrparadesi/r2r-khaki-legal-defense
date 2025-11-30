# Road to re:Invent Hackathon - Agentic Solutions

Hackathon preparation workspace for AWS agentic solutions.

## Tech Stack

- **Strands Agents** - Python AI agent framework
- **AgentCore Runtime** - Serverless agent deployment
- **AgentCore Memory** - Persistent STM/LTM
- **Cognito** - JWT authentication
- **MCP** - Model Context Protocol servers

## Quick Start

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Deploy agent
agentcore configure -e agents/main/agent.py --non-interactive
agentcore launch
```

## Structure

See `.kiro/steering/` for detailed documentation:
- `product.md` - Product overview
- `structure.md` - Project organization
- `tech.md` - Tech stack and commands

## Status

🚧 Awaiting hackathon prompt
