# Agentic MCP Demo: FastMCP + Google ADK

All code consolidated in `src/` directory.

**Services:**
- Register API (port 8100): src/register_api.py
- FastMCP Server (port 8200): src/fastmcp_server.py  
- ADK Agent: src/agent.py (defines `root_agent`)

**Run from project root:**

Terminal 1:
```
conda run -n py313 python -m uvicorn src.register_api:app --host 127.0.0.1 --port 8100
```

Terminal 2:
```
conda run -n py313 python -m uvicorn src.fastmcp_server:app --host 127.0.0.1 --port 8200
```

Terminal 3:
```
conda run -n py313 adk web src.agent --port 8400
```

Then open the URL shown (typically http://localhost:8400).

**Configuration (.env):**
```
REGISTER_API_BASE_URL=http://127.0.0.1:8100
MCP_SERVER_BASE_URL=http://127.0.0.1:8200
GITHUB_TOKEN=your_token
LLM_API_KEY=your_key
LLM_API_BASE=
LLM_SUBSCRIPTION_KEY=your_key
```

**Agent tools available:**
- register_user(name, email, company)
- github_repo_info(owner, repo)

## Notes

- If `LLM_API_*` values are missing, the agent falls back to model name `gemini-2.0-flash`.
- To trace calls, logs are printed from `src/agent.py`, `src/mcp_client.py`, and `src/fastmcp_server.py`.
