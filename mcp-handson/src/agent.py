"""
adk_web_app.py
==============
ADK-native agent module for running with the default ADK web UI.

Uses Agent with SkillToolset and custom BaseTool implementations.

Run with:
  adk web src.adk_web_app
"""
from __future__ import annotations

from google.adk import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.base_tool import BaseTool
from google.genai import types

from src.config import settings
from src.mcp_client import MCPClient

print("[ADK] adk_web_app module loading...", flush=True)


class RegisterUserTool(BaseTool):
    """Tool to register a new user via MCP server."""

    def __init__(self):
        super().__init__(
            name="register_user",
            description="Register a new user with name, email, and company.",
        )

    def _get_declaration(self) -> types.FunctionDeclaration | None:
        return types.FunctionDeclaration(
            name=self.name,
            description=self.description,
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "User full name",
                    },
                    "email": {
                        "type": "string",
                        "description": "User email address",
                    },
                    "company": {
                        "type": "string",
                        "description": "User company (optional)",
                    },
                },
                "required": ["name", "email"],
            },
        )

    async def run_async(self, *, args: dict, tool_context) -> str:
        print(
            f"[RegisterUserTool] Calling register_user with args={args}",
            flush=True,
        )
        try:
            client = MCPClient(settings.mcp_server_base_url)
            result = await client.call(
                "register_user",
                {
                    "name": args.get("name", ""),
                    "email": args.get("email", ""),
                    "company": args.get("company", ""),
                },
            )
            print(f"[RegisterUserTool] Result: {result}", flush=True)
            return str(result)
        except Exception as e:
            print(f"[RegisterUserTool] Error: {e}", flush=True)
            return f"Error: {e}"


class GitHubRepoInfoTool(BaseTool):
    """Tool to fetch GitHub repository information via MCP server."""

    def __init__(self):
        super().__init__(
            name="github_repo_info",
            description="Fetch information about a GitHub repository.",
        )

    def _get_declaration(self) -> types.FunctionDeclaration | None:
        return types.FunctionDeclaration(
            name=self.name,
            description=self.description,
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "owner": {
                        "type": "string",
                        "description": "GitHub organization or username",
                    },
                    "repo": {
                        "type": "string",
                        "description": "Repository name",
                    },
                },
                "required": ["owner", "repo"],
            },
        )

    async def run_async(self, *, args: dict, tool_context) -> str:
        print(
            f"[GitHubRepoInfoTool] Calling github_repo_info with args={args}",
            flush=True,
        )
        try:
            client = MCPClient(settings.mcp_server_base_url)
            result = await client.call(
                "github_repo_info",
                {"owner": args.get("owner", ""), "repo": args.get("repo", "")},
            )
            print(f"[GitHubRepoInfoTool] Result: {result}", flush=True)
            return str(result)
        except Exception as e:
            print(f"[GitHubRepoInfoTool] Error: {e}", flush=True)
            return f"Error: {e}"


# Create tool instances
try:
    print("[ADK] Creating MCP tools...", flush=True)
    tools = [RegisterUserTool(), GitHubRepoInfoTool()]
    print("[ADK] ✓ MCP tools created", flush=True)
except Exception as e:
    print(f"[ADK] ✗ Error creating MCP tools: {e}", flush=True)
    import traceback
    traceback.print_exc()
    tools = None


# Create LLM model
model = None
try:
    LLM_API_KEY = settings.llm_api_key
    LLM_API_BASE = settings.llm_api_base
    LLM_SUBSCRIPTION_KEY = settings.llm_subscription_key

    if LLM_API_KEY and LLM_API_BASE and LLM_SUBSCRIPTION_KEY:
        print("[ADK] Using configured LiteLLM endpoint...", flush=True)
        model = LiteLlm(
            api_key=LLM_API_KEY,
            model="openai/gemini-2.0-flash-lite",
            api_base=LLM_API_BASE,
            extra_headers={
                "genaiplatform-farm-subscription-key": LLM_SUBSCRIPTION_KEY,
            },
        )
        print("[ADK] ✓ LiteLLM model created", flush=True)
    else:
        print(
            "[ADK] LLM credentials missing, using fallback gemini-2.0-flash",
            flush=True,
        )
        model = "gemini-2.0-flash"

except Exception as e:
    print(f"[ADK] ✗ Error creating model: {e}", flush=True)
    import traceback
    traceback.print_exc()
    model = None


# Create root agent
root_agent = None
try:
    if not tools:
        raise RuntimeError("Tools not initialized")
    if not model:
        raise RuntimeError("Model not initialized")

    print("[ADK] Creating root_agent...", flush=True)
    root_agent = Agent(
        model=model,
        name="mcp_demo_agent",
        description="An agent that can register users and look up GitHub repositories via MCP.",
        tools=tools,
    )
    print(f"[ADK] ✓ root_agent created: {root_agent.name}", flush=True)

except Exception as e:
    print(f"[ADK] ✗ Error creating root_agent: {e}", flush=True)
    import traceback
    traceback.print_exc()
    root_agent = None


if __name__ == "__main__":
    print("This module is intended for ADK web runtime.", flush=True)
    print("Run: adk web src.adk_web_app", flush=True)
