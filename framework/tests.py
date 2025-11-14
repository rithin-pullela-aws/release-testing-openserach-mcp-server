"""Test execution functions."""

import asyncio
import json
import sys
import os
from typing import Dict, Optional
from .client import MCPClient
from .logging import log_print
import time

# Import tool definitions using importlib to avoid path issues
import importlib.util
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tool_defs_path = os.path.join(project_root, "tool_definitions", "definitions.py")
spec = importlib.util.spec_from_file_location("tool_definitions", tool_defs_path)
tool_definitions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool_definitions)
TOOLS = tool_definitions.TOOLS


def is_error_response(response) -> bool:
    """Check if a response indicates an error."""
    # Check if it's an exception dict
    if isinstance(response, dict) and response.get("exception"):
        return True
    
    # Check content for error messages
    has_valid_content = False
    if hasattr(response, 'content'):
        for item in response.content:
            if hasattr(item, 'text'):
                text = item.text
                text_lower = text.lower()
                
                # Check for clear error messages
                if text_lower.startswith(("error", "exception", "failed")) or "unknown or disabled tool" in text_lower:
                    return True
                
                # Check if content contains valid JSON structures
                text_stripped = text.strip()
                if text_stripped.startswith(("{", "[")):
                    has_valid_content = True
                elif "{" in text and "}" in text:
                    if '"' in text and ("{" in text or "[" in text):
                        if not text_lower.startswith(("error", "exception", "failed")):
                            has_valid_content = True
                elif text_stripped.startswith(("Cluster", "cluster", "Query insights", "query insights")):
                    has_valid_content = True
    
    # If we have valid content, don't treat as error
    if has_valid_content:
        return False
    
    # Check if call_result has isError flag
    if hasattr(response, 'is_error') and response.is_error:
        return True
    
    return False


def format_response(response) -> str:
    """Format response for logging (truncate to 200 chars)."""
    if isinstance(response, dict) and response.get("exception"):
        return f"Error: {response.get('error', 'Unknown error')}"
    
    if hasattr(response, 'content'):
        content_text = ""
        for item in response.content:
            if hasattr(item, 'text'):
                content_text += item.text
        
        if len(content_text) > 200:
            content_text = content_text[:200] + "..."
        return content_text
    
    return str(response)


def build_tool_args(tool_name: str, tool_def: Dict, index_name: str = None, cluster_name: str = None) -> Dict:
    """Build tool arguments from definition.
    
    Args:
        tool_name: Name of the tool
        tool_def: Tool definition from TOOLS
        index_name: Index name to use (if tool requires index)
        cluster_name: Cluster name (for multi-mode)
    
    Returns:
        Tool arguments dict
    """
    args = tool_def.get("default_args", {}).copy()
    
    # Add index if tool requires it
    if tool_def.get("requires_index") and index_name:
        args["index"] = index_name
    
    # Add cluster name for multi-mode
    if cluster_name:
        args["opensearch_cluster_name"] = cluster_name
    
    # Handle MsearchTool special case
    if tool_name == "MsearchTool" and "body" in args:
        if args["body"] and isinstance(args["body"], list) and len(args["body"]) > 0:
            if "index" in args["body"][0] and args["body"][0]["index"] is None:
                args["body"][0]["index"] = index_name
    
    return args


async def test_tools(
    test_index: str,
    cluster_name: str = None,
    headers: Dict[str, str] = None,
    verbose: bool = True
) -> Dict[str, Dict]:
    """Test all tools.
    
    Args:
        test_index: Index name for index-specific tools
        cluster_name: Cluster name (for multi-mode, adds to tool args)
        headers: Headers dict (for header-based auth)
        verbose: Whether to print detailed logs
    
    Returns:
        Dict of {tool_name: {"status": "...", "content": "..."}}
    """
    results = {}
    
    if verbose:
        log_print(f"\n{'='*60}")
        log_print(f"Testing {len(TOOLS)} tools")
        if cluster_name:
            log_print(f"Cluster: {cluster_name}")
        log_print(f"Test Index: {test_index}")
        if headers:
            log_print(f"Using header-based authentication")
        log_print(f"{'='*60}\n")
    
    # For multi-mode, disable console output to reduce noise (only log to file)
    from .logging import set_console_output, print_to_console
    was_console_enabled = print_to_console
    if cluster_name:
        set_console_output(False)  # Multi-mode: quiet console, verbose logs
    
    # Create client (with headers if provided)
    client = MCPClient(headers=headers)
    
    # Add connection timeout wrapper (use wait_for for Python 3.10 compatibility)
    async def connect_and_test():
        log_print("Connecting to MCP server...")
        async with client:
            log_print("Connected successfully, starting tool tests...")
            tool_count = 0
            total_tools = len(TOOLS)
            
            for tool_name, tool_def in TOOLS.items():
                tool_count += 1
                
                # Build arguments
                args = build_tool_args(tool_name, tool_def, test_index, cluster_name)
                
                if verbose:
                    # Show progress for multi-mode (less verbose per-tool output)
                    if cluster_name:
                        log_print(f"[{tool_count}/{total_tools}] Testing {tool_name} on {cluster_name}")
                    else:
                        log_print(f"\n{'='*60}")
                        log_print(f"Testing {tool_name}")
                        log_print(f"Arguments: {json.dumps(args, indent=2)}")
                
                # Invoke tool with timeout protection
                try:
                    # Add small delay for header-based auth to prevent connection issues
                    if headers:
                        await asyncio.sleep(0.1)  # 100ms delay between requests
                    
                    # Add timeout wrapper to prevent hanging
                    response = await asyncio.wait_for(
                        client.invoke_tool(tool_name, args),
                        timeout=30.0  # 30 second timeout per tool
                    )
                    
                    # Check if error
                    is_error = is_error_response(response)
                    
                    # Format response
                    content = format_response(response)
                    
                    status = "error" if is_error else "success"
                    results[tool_name] = {
                        "status": status,
                        "content": content
                    }
                    
                    if verbose:
                        status_symbol = "✓" if status == "success" else "✗"
                        if cluster_name:
                            # Multi-mode: compact output
                            log_print(f"  {status_symbol} {tool_name}: {status.upper()}")
                        else:
                            # Single mode: detailed output
                            log_print(f"Status: {status_symbol} {status.upper()}")
                            log_print(f"Content: {content}")
                except asyncio.TimeoutError:
                    error_msg = "Tool invocation timed out after 30 seconds"
                    results[tool_name] = {
                        "status": "exception",
                        "error": error_msg
                    }
                    if verbose:
                        if cluster_name:
                            log_print(f"  ✗ {tool_name}: TIMEOUT")
                        else:
                            log_print(f"Status: ✗ TIMEOUT")
                            log_print(f"Error: {error_msg}")
                except Exception as e:
                    error_msg = str(e)[:200] + "..." if len(str(e)) > 200 else str(e)
                    results[tool_name] = {
                        "status": "exception",
                        "error": error_msg
                    }
                    if verbose:
                        if cluster_name:
                            log_print(f"  ✗ {tool_name}: EXCEPTION - {error_msg}")
                        else:
                            log_print(f"Status: ✗ EXCEPTION")
                            log_print(f"Error: {error_msg}")
    
    # Run with timeout (longer timeout for multi-mode)
    timeout_seconds = 600.0 if cluster_name else 300.0  # 10 min for multi-mode, 5 min for single
    try:
        await asyncio.wait_for(connect_and_test(), timeout=timeout_seconds)
    except asyncio.TimeoutError:
        timeout_minutes = int(timeout_seconds / 60)
        error_msg = f"Test execution timed out after {timeout_minutes} minutes"
        log_print(f"ERROR: {error_msg}")
        # Only mark tools that haven't been tested yet as failed
        for tool_name in TOOLS.keys():
            if tool_name not in results:
                results[tool_name] = {
                    "status": "exception",
                    "error": error_msg
                }
    except Exception as e:
        error_msg = str(e)[:200] + "..." if len(str(e)) > 200 else str(e)
        log_print(f"ERROR: Client connection failed: {error_msg}")
        # Mark all tools as failed
        for tool_name in TOOLS.keys():
            results[tool_name] = {
                "status": "exception",
                "error": f"Connection error: {error_msg}"
            }
    
    # Restore console output setting
    if cluster_name:
        set_console_output(was_console_enabled)
    
    return results

