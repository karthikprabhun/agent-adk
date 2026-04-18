from __future__ import annotations

import asyncio
import json
from typing import Any

import httpx


class MCPClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self._request_id = 0

    async def call(self, method: str, params: dict[str, Any] | None = None) -> Any:
        self._request_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._request_id,
            "method": method,
            "params": params or {},
        }
        rpc_url = f"{self.base_url}/rpc"
        print(
            f"[MCPClient] -> POST {rpc_url} id={self._request_id} method={method} params={payload['params']}",
            flush=True,
        )

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(rpc_url, json=payload)

        print(
            f"[MCPClient] <- status={response.status_code} content-type={response.headers.get('content-type', '')}",
            flush=True,
        )

        try:
            body = response.json()
        except Exception:
            print(f"[MCPClient] Non-JSON response body: {response.text[:500]}", flush=True)
            raise

        print(f"[MCPClient] <- body keys={list(body.keys())}", flush=True)
        if "error" in body:
            raise RuntimeError(f"MCP error: {body['error']}")

        response.raise_for_status()
        return body.get("result")


class MCPEventClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    async def consume_events(self, on_event, duration_seconds: int = 12) -> None:
        timeout = httpx.Timeout(connect=5.0, read=None, write=5.0, pool=5.0)
        start = asyncio.get_running_loop().time()

        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("GET", f"{self.base_url}/sse") as response:
                response.raise_for_status()

                event_type: str | None = None
                data_chunks: list[str] = []

                async for line in response.aiter_lines():
                    if asyncio.get_running_loop().time() - start > duration_seconds:
                        return

                    if line.startswith("event:"):
                        event_type = line.split(":", 1)[1].strip()
                    elif line.startswith("data:"):
                        data_chunks.append(line.split(":", 1)[1].strip())
                    elif line == "":
                        if event_type and data_chunks:
                            raw_data = "\n".join(data_chunks)
                            parsed = json.loads(raw_data)
                            on_event(event_type, parsed)
                        event_type = None
                        data_chunks = []
