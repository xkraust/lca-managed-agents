"""Create short-lived download links for the current thread's outputs."""

import asyncio
import os
import re

import httpx
from langchain.tools import tool
from langsmith.sandbox import ResourceNotFoundError, SandboxClientError, Sandboxes
from managed_deepagents import ManagedDeepAgentRuntime


def _download_url(sandbox_name: str, path: str, preview: bool) -> str:
    workspace_id = os.environ.get("LANGSMITH_WORKSPACE_ID")
    headers = {"X-Tenant-Id": workspace_id} if workspace_id else None
    with Sandboxes(
        api_endpoint=os.environ.get("MDA_SANDBOX_API_ENDPOINT"),
        headers=headers,
        max_retries=0,
    ) as client:
        sandbox = client.get_sandbox(sandbox_name)
        sandbox.stat(path, timeout=10)
        return sandbox.generate_download_url(
            path,
            expires_in_seconds=300,
            content_type="image/png" if preview else None,
            content_disposition="inline" if preview else "attachment",
        ).download_url


@tool
async def download_output(
    filename: str, runtime: ManagedDeepAgentRuntime, preview: bool = False
) -> str:
    """Provide a five-minute link for a PNG or XLSX in /workspace/out when asked.

    Pass only the filename. Set preview=True to embed a PNG in the chat.
    """
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,119}\.(?:png|xlsx)", filename):
        return "Use the filename of a PNG or XLSX in /workspace/out."
    if preview and not filename.endswith(".png"):
        return "Only PNG files support previews. Request a download for an XLSX."

    backend = runtime.backend
    if backend is None:
        return "Download links require a LangSmith sandbox."

    path = f"/workspace/out/{filename}"
    try:
        sandbox_name = await backend.aopen()
        # The SDK reads the local LangSmith profile during client initialization.
        url = await asyncio.to_thread(_download_url, sandbox_name, path, preview)
    except ResourceNotFoundError:
        return f"File or sandbox no longer available: {path}"
    except (httpx.RequestError, SandboxClientError):
        return f"LangSmith could not create a link for {path}. Try again."

    if preview:
        return f"![{filename}]({url})\n\n[Open {filename}]({url}) (expires in five minutes)"
    return f"[{filename}]({url}) (expires in five minutes)"
