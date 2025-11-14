"""MCP client wrapper."""

from typing import Dict, Optional
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


class MCPClient:
    """MCP client wrapper for tool invocation."""
    
    def __init__(self, url: str = "http://localhost:9900/mcp", headers: Dict = None):
        """Initialize MCP client.
        
        Args:
            url: MCP server URL
            headers: Optional headers for header-based authentication
        """
        self.url = url
        self.headers = headers
        self._client = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        import asyncio
        if self.headers:
            transport = StreamableHttpTransport(self.url, headers=self.headers)
            self._client = Client(transport=transport)
        else:
            self._client = Client(self.url)
        # Add timeout for connection
        try:
            await asyncio.wait_for(self._client.__aenter__(), timeout=10.0)
        except asyncio.TimeoutError:
            raise RuntimeError(f"Client connection to {self.url} timed out after 10 seconds")
        return self
    
    async def __aexit__(self, *args):
        """Async context manager exit."""
        await self._client.__aexit__(*args)
    
    async def invoke_tool(self, tool_name: str, arguments: Dict):
        """Invoke a tool.
        
        Args:
            tool_name: Name of the tool to invoke
            arguments: Tool arguments
            
        Returns:
            Tool response
        """
        try:
            response = await self._client.call_tool(tool_name, arguments or {})
            return response
        except Exception as e:
            # Return exception info
            return {"error": str(e), "exception": True}

