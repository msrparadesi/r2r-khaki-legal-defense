# Tech Stack

## Languages & Frameworks

- Python 3.13+
- Strands Agents SDK (`strands-agents`)
- Strands Tools (`strands-agents-tools`)
- Agent SOPs (`agent-sop`) - bundled in agent code
- MCP SDK (`mcp`)

## AWS Services

- **Amazon Bedrock AgentCore Runtime**: Agent/MCP server deployment
- **Amazon Bedrock AgentCore Memory**: STM (events) + LTM (semantic search)
- **Amazon Cognito**: User Pool for JWT auth (single pool, per-tenant config)
- **Amazon CloudWatch**: Logging and monitoring
- **OpenTelemetry**: Optional observability

## Model Selection

### Primary Models (Anthropic Claude Family) ⭐ Recommended
| Model | Model ID | Use Case |
|-------|----------|----------|
| Claude Sonnet 4 | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Best balance of speed and quality |
| Claude Opus 4 | `us.anthropic.claude-opus-4-20250514-v1:0` | Complex reasoning, highest quality |
| Claude Haiku 3.5 | `us.anthropic.claude-3-5-haiku-20241022-v1:0` | Fast, cost-effective tasks |

### Model Features Support
| Feature | Claude Sonnet 4 | Claude Opus 4 | Claude Haiku 3.5 |
|---------|-----------------|---------------|------------------|
| System Prompts | ✅ | ✅ | ✅ |
| Tool Use | ✅ | ✅ | ✅ |
| Streaming Tool Use | ✅ | ✅ | ✅ |
| Vision | ✅ | ✅ | ✅ |
| Document Chat | ✅ | ✅ | ✅ |
| Extended Thinking | ✅ | ✅ | ❌ |

### Model Configuration in Strands

```python
from strands import Agent
from strands.models import BedrockModel

# Claude Sonnet 4 - best balance (recommended default)
sonnet_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    region_name="us-east-1",
    temperature=0.3,
)

# Claude Opus 4 - complex tasks
opus_model = BedrockModel(
    model_id="us.anthropic.claude-opus-4-20250514-v1:0",
    region_name="us-east-1",
    temperature=0.3,
)

# Claude Haiku 3.5 - fast tasks
haiku_model = BedrockModel(
    model_id="us.anthropic.claude-3-5-haiku-20241022-v1:0",
    region_name="us-east-1",
    temperature=0.5,
)

# Create agent with specific model
agent = Agent(model=sonnet_model)
```

### Model Selection Strategy
- **Development/Testing**: Haiku 3.5 (fast, cheap)
- **Production - Complex**: Opus 4 (best reasoning)
- **Production - Balanced**: Sonnet 4 (recommended default)
- **Vision/Multimodal**: Any Claude model (all support vision)

## Key Dependencies

```txt
strands-agents
strands-agents-tools
bedrock-agentcore
bedrock-agentcore-starter-toolkit
mcp
agent-sop
```

## Common Commands

```bash
# Install CLI
pip install bedrock-agentcore-starter-toolkit

# Configure agent for deployment
agentcore configure -e agent.py --non-interactive

# Deploy to AgentCore Runtime
agentcore launch

# Test deployed agent
agentcore invoke '{"prompt": "Hello"}'

# Check status
agentcore status

# Deploy MCP server
agentcore configure -e mcp_server.py --protocol MCP
agentcore launch

# Memory management
agentcore memory create my_memory --strategies '[{"semanticMemoryStrategy": {"name": "Facts"}}]' --wait
agentcore memory list
agentcore memory get <memory_id>
agentcore memory delete <memory_id>

# Cleanup
agentcore destroy
```

## Agent Code Pattern (Required)

```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent

app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload, context):
    user_message = payload.get("prompt", "Hello")
    agent = Agent()
    response = agent(user_message)
    return {"result": str(response)}

if __name__ == "__main__":
    app.run()
```

## MCP Server Pattern

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(host="0.0.0.0", stateless_http=True)

@mcp.tool()
def my_tool(param: str) -> str:
    """Tool description"""
    return result

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

## Consuming Remote MCP in Strands

```python
from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.tools.mcp import MCPClient

mcp_client = MCPClient(
    lambda: streamablehttp_client(
        url="https://<agentcore-mcp-endpoint>/mcp",
        headers={"Authorization": f"Bearer {jwt_token}"}
    )
)

with mcp_client:
    tools = mcp_client.list_tools_sync()
    agent = Agent(tools=tools)
    response = agent("prompt")
```

## Inbound Auth (JWT via Cognito)

- Discovery URL: `https://cognito-idp.{region}.amazonaws.com/{pool_id}/.well-known/openid-configuration`
- Configure dynamically per-tenant
- MCP servers trust agent's JWT

## Memory Integration

```python
from bedrock_agentcore.memory.session import MemorySessionManager
from bedrock_agentcore.memory.constants import ConversationalMessage, MessageRole

session_manager = MemorySessionManager(memory_id="<id>", region_name="us-east-1")
session = session_manager.create_memory_session(actor_id="user1", session_id="sess1")

# Add conversation turns
session.add_turns(messages=[ConversationalMessage("Hello", MessageRole.USER)])

# Semantic search
results = session.search_long_term_memories(query="...", namespace_prefix="/", top_k=3)
```
