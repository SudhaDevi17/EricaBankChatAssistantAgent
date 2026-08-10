# ERICA — Bank Chat Assistant Agent

**ERICA** is an AI-powered conversational banking assistant built on **Amazon Bedrock AgentCore**, using **LangChain/LangGraph** with **Google Gemini 2.5 Flash** as the underlying LLM. It answers customer queries conversationally while maintaining per-customer chat history across sessions.

## What It Does

- Acts as a banking chat assistant ("You are ERICA, a helpful banking assistant") that responds briefly and remembers prior turns in the conversation.
- Persists conversation history in **Redis**, keyed by `thread_id`/`session_id`, so a customer's context survives across separate invocations.
- Supports tool use via a **ReAct agent** (`langgraph.prebuilt.create_react_agent`), combining local Python tools (e.g. a sample `add_numbers` tool) with tools fetched dynamically from an **MCP (Model Context Protocol) server** over streamable HTTP.
- Bounds in-memory session state to 128 active threads with LRU eviction to keep long-running deployments from growing unbounded.
- Instrumented with **OpenTelemetry** (`LangchainInstrumentor`) for observability/tracing.

## Architecture

- **`app/EricaAgent/`** — the deployable agent (`main.py` is the AgentCore entrypoint using `BedrockAgentCoreApp`; `agent.py`/`model/load.py` wrap the Gemini chat chain; `mcp_client/` wires up MCP tool discovery).
- **Root `agent.py` / `agentcore_app.py`** — an earlier/simpler standalone version of the same chat agent (no tools, no MCP, direct LangChain runnable), likely a prototype prior to the AgentCore-managed version in `app/EricaAgent/`.
- **`agentcore/`** — the AgentCore CLI's declarative project model: `agentcore.json` (runtime, env vars, memories, gateways, evaluators config), `aws-targets.json` (AWS account/region for deployment), and `cdk/` (generated CDK infrastructure-as-code used to deploy to AWS).
- **`iam/`** — IAM policy JSON for CDK deployment permissions.
- **`locustfile.py`** — Locust load-testing script for the agent endpoint.

## Stack

Python, LangChain / LangGraph, Google Gemini (`gemini-2.5-flash`), Redis (chat history), Bedrock AgentCore Runtime, AWS CDK, MCP for external tool integration.

This project was created with the [AgentCore CLI](https://github.com/aws/agentcore-cli).

## Project Structure

```
my-project/
├── AGENTS.md               # AI coding assistant context
├── agentcore/
│   ├── agentcore.json      # Project config (agents, memories, credentials, gateways, evaluators)
│   ├── aws-targets.json    # Deployment targets (account + region)
│   ├── .env.local          # Secrets — API keys (gitignored)
│   ├── .llm-context/       # TypeScript type definitions for AI assistants
│   │   ├── agentcore.ts    # AgentCoreProjectSpec types
│   │   ├── aws-targets.ts  # Deployment target types
│   │   └── mcp.ts          # Gateway and MCP tool types
│   └── cdk/                # CDK infrastructure (@aws/agentcore-cdk)
├── app/                    # Agent application code
└── evaluators/             # Custom evaluator code (if any)
```

## Getting Started

### Prerequisites

- **Node.js** 20.x or later
- **Python 3.10+** and **uv** for Python agents ([install uv](https://docs.astral.sh/uv/getting-started/installation/))
- **AWS credentials** configured (`aws configure` or environment variables)
- **Docker** (only for Container build agents)

### Development

Run your agent locally:

```bash
agentcore dev
```

### Deployment

Deploy to AWS:

```bash
agentcore deploy
```

## Commands

| Command | Description |
| --- | --- |
| `agentcore create` | Create a new AgentCore project |
| `agentcore add` | Add resources (agent, memory, credential, gateway, evaluator, policy) |
| `agentcore remove` | Remove resources |
| `agentcore dev` | Run agent locally with hot-reload |
| `agentcore deploy` | Deploy to AWS via CDK |
| `agentcore status` | Show deployment status |
| `agentcore invoke` | Invoke agent (local or deployed) |
| `agentcore logs` | View agent logs |
| `agentcore traces` | View agent traces |
| `agentcore eval` | Run evaluations |
| `agentcore package` | Package agent artifacts |
| `agentcore validate` | Validate configuration |
| `agentcore pause` | Pause a deployed agent |
| `agentcore resume` | Resume a paused agent |
| `agentcore fetch` | Fetch remote resource definitions |
| `agentcore import` | Import existing resources |
| `agentcore update` | Check for CLI updates |

## Configuration

Edit the JSON files in `agentcore/` to configure your project. See `agentcore/.llm-context/` for type definitions and validation constraints.

The project uses a **flat resource model** — agents, memories, credentials, gateways, evaluators, and policies are top-level arrays in `agentcore.json`. Resources are independent; agents discover memories and credentials at runtime via environment variables or SDK calls.

## Resources

| Resource | Purpose |
| --- | --- |
| Agent (runtime) | HTTP, MCP, or A2A agent deployed to AgentCore Runtime |
| Memory | Persistent context storage with configurable strategies |
| Credential | API key or OAuth credential providers |
| Gateway | MCP gateway that routes tool calls to targets |
| Gateway Target | Tool implementation (Lambda, MCP server, OpenAPI, Smithy, API Gateway) |
| Evaluator | Custom LLM-as-a-Judge or code-based evaluation |
| Online Eval Config | Continuous evaluation pipeline for deployed agents |
| Policy | Cedar authorization policies for gateway tools |

### Agent Types

- **Template agents**: Created from framework templates (Strands, LangChain/LangGraph, GoogleADK, OpenAI Agents, Autogen)
- **BYO agents**: Bring your own code with `agentcore add agent --type byo`
- **Import agents**: Import existing Bedrock agents with `agentcore import`

### Build Types

- **CodeZip**: Python source packaged as a zip and deployed directly to AgentCore Runtime
- **Container**: Docker image built via CodeBuild (ARM64), pushed to ECR, and deployed to AgentCore Runtime

## Documentation

- [AgentCore CLI](https://github.com/aws/agentcore-cli)
- [AgentCore CDK Constructs](https://github.com/aws/agentcore-l3-cdk-constructs)
- [Amazon Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore/)
