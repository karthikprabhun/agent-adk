"""
fastmcp_server.py
=================
MCP Server using FastMCP library (async-native).

This replaces the manual JSON-RPC server and uses FastMCP to handle
protocol details automatically.
"""
from __future__ import annotations

import os
import sys

if __package__ is None or __package__ == "":
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import httpx
from fastapi import FastAPI
from fastapi import HTTPException
from fastmcp import FastMCP
from pydantic import BaseModel

from src.config import settings

# Initialize FastMCP server
server = FastMCP("mcp_demo_fastmcp")


class JsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = None
    method: str
    params: dict = {}


fastmcp_app = server.http_app()
app = FastAPI(title="FastMCP Compatibility Server", version="1.0.0")
app.mount("/mcp", fastmcp_app)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "fastmcp_server"}


@app.post("/rpc")
async def rpc_endpoint(payload: JsonRpcRequest) -> dict:
    print(
        f"[FastMCP Compat] /rpc method={payload.method} id={payload.id} params={payload.params}",
        flush=True,
    )
    try:
        if payload.method == "register_user":
            result = await register_user(**payload.params)
        elif payload.method == "github_repo_info":
            result = await github_repo_info(**payload.params)
        else:
            return {
                "jsonrpc": "2.0",
                "id": payload.id,
                "error": {"code": -32601, "message": f"Method not found: {payload.method}"},
            }

        return {"jsonrpc": "2.0", "id": payload.id, "result": result}
    except HTTPException:
        raise
    except Exception as exc:
        print(f"[FastMCP Compat] /rpc error={exc}", flush=True)
        return {
            "jsonrpc": "2.0",
            "id": payload.id,
            "error": {"code": -32000, "message": str(exc)},
        }


# Register tools
@server.tool()
async def register_user(name: str, email: str, company: str = "") -> dict:
    """Register a new user via the internally hosted Register API service.

    Args:
        name: User's full name
        email: User's email address
        company: Optional company name
    """
    print(
        f"[FastMCP] register_user called name={name} email={email} company={company}",
        flush=True,
    )
    if not settings.register_api_base_url:
        raise RuntimeError("REGISTER_API_BASE_URL is not set")
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(
            f"{settings.register_api_base_url}/register",
            json={"name": name, "email": email, "company": company},
        )
    print(
        f"[FastMCP] register_user upstream status={response.status_code} url={settings.register_api_base_url}/register",
        flush=True,
    )
    response.raise_for_status()
    return response.json()


@server.tool()
async def github_repo_info(owner: str, repo: str) -> dict:
    """Fetch public GitHub repository information.

    Args:
        owner: GitHub organization or username
        repo: Repository name
    """
    print(f"[FastMCP] github_repo_info called owner={owner} repo={repo}", flush=True)
    headers = {"Accept": "application/vnd.github+json"}
    token = settings.github_token
    if token:
        print(f"[DEBUG] Using GitHub token: {token[:4]}...{token[-4:]}", flush=True)
        headers["Authorization"] = f"Bearer {token}"
    else:
        print("[DEBUG] No GitHub token configured - using unauthenticated access", flush=True)

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(
            f"https://api.github.com/repos/{owner}/{repo}",
            headers=headers,
        )
    print(
        f"[FastMCP] github_repo_info upstream status={response.status_code} repo={owner}/{repo}",
        flush=True,
    )
    response.raise_for_status()
    data = response.json()

    return {
        "full_name": data.get("full_name"),
        "description": data.get("description"),
        "stars": data.get("stargazers_count"),
        "open_issues": data.get("open_issues_count"),
        "url": data.get("html_url"),
        "default_branch": data.get("default_branch"),
    }


if __name__ == "__main__":
    import asyncio

    async def main():
        print("FastMCP Server running on stdio...")
        await server.run_stdio_async()

    asyncio.run(main())
