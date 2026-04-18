from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


# Ensure runtime settings are read from .env when services are launched via uvicorn.
load_dotenv()


@dataclass(frozen=True)
class Settings:
    register_api_base_url: str | None = os.getenv("REGISTER_API_BASE_URL")
    mcp_server_base_url: str | None = os.getenv("MCP_SERVER_BASE_URL")
    github_token: str | None = os.getenv("GITHUB_TOKEN")
    llm_api_key: str | None = os.getenv("LLM_API_KEY")
    llm_api_base: str | None = os.getenv("LLM_API_BASE")
    llm_subscription_key: str | None = os.getenv("LLM_SUBSCRIPTION_KEY")


settings = Settings()
