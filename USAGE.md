# Framework Usage Guide

This guide provides detailed documentation for using the OpenSearch MCP Server testing framework.

## Quick Start

### Option 1: Run Existing Tests

The `tests/` folder contains 9 ready-to-run test files:

```bash
# Basic auth with SSL
python tests/basic_with_ssl.py

# Basic auth without SSL
python tests/basic_no_ssl.py

# AWS credentials
python tests/aws_credentials.py

# AWS profile (CLI)
python tests/aws_profile_cli.py

# AWS profile (env var)
python tests/aws_profile_env.py

# IAM role
python tests/iam_role.py

# Header-based auth (single mode)
python tests/header_single.py

# Multi-mode (no headers)
python tests/multi_no_header.py

# Multi-mode (with headers)
python tests/multi_with_header.py
```

Or run all tests at once:
```bash
python run_all_tests.py
```

### Option 2: Write Your Own Tests

Create your own test file (e.g., `tests/my_custom_test.py`):

```python
"""Example: Custom test scenario."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from framework import load_clusters, get_cluster, create_server, stop_server, test_tools
from framework.logging import open_log_file, close_log_file, print_test_summary

async def main():
    test_name = "my_custom_test"
    open_log_file(test_name)
    
    try:
        # Load clusters from config
        load_clusters()
        
        # Get a cluster
        cluster = get_cluster("cluster1-basic-auth-ssl")
        
        # Build environment variables
        env_dict = {
            "OPENSEARCH_URL": cluster["opensearch_url"],
            "OPENSEARCH_USERNAME": cluster["opensearch_username"],
            "OPENSEARCH_PASSWORD": cluster["opensearch_password"],
        }
        
        # Start server
        server = create_server(
            env_dict=env_dict,
            command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"
        )
        
        try:
            # Run tests (note: test_tools is async, must use await)
            results = await test_tools(test_index=cluster["test_index"], verbose=True)
            
            # Print summary
            print_test_summary(results, test_name)
            
            return results
        finally:
            # Always cleanup!
            stop_server(server)
    finally:
        close_log_file()

if __name__ == "__main__":
    asyncio.run(main())
```

## Framework Functions

### `load_clusters(cluster_config_file="config/test_clusters.yml")`
Loads cluster configurations from YAML file.

### `get_cluster(cluster_name)`
Returns cluster configuration dict by name.

### `create_server(env_dict, command, aws_profile_config=None)`
Starts MCP server with given environment variables and command.

**Parameters:**
- `env_dict` (Dict[str, str], optional): Environment variables to set for the server
- `command` (str, required): Full server command string (e.g., `"python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"`)
- `aws_profile_config` (Dict, optional): AWS profile configuration dict with `{"profiles": [...]}` format

**Returns:**
- `Popen`: Server process handle (use with `stop_server()`)

**Example:**
```python
server = create_server(
    env_dict={"OPENSEARCH_URL": "https://..."},
    command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"
)
```

### `stop_server(process)`
Stops/kills the server process. **Always call this in a `finally` block!**

**Parameters:**
- `process` (Popen): Server process handle from `create_server()`

**Example:**
```python
try:
    # ... run tests ...
finally:
    stop_server(server)  # Always cleanup!
```

### `test_tools(test_index, cluster_name=None, headers=None, verbose=True)`
Tests all 19 tools against the server. **This is an async function - use `await`!**

**Parameters:**
- `test_index` (str, required): Index name for index-specific tools
- `cluster_name` (str, optional): Cluster name (for multi-mode testing)
- `headers` (Dict[str, str], optional): Headers dict (for header-based authentication)
- `verbose` (bool, default True): Whether to print detailed logs

**Returns:**
- `Dict[str, Dict]`: Results dict with format `{tool_name: {"status": "...", "content": "..."}}`

**Example:**
```python
results = await test_tools(test_index="my-index", verbose=True)
```

### `create_aws_profile_config(profiles)`
Helper to create AWS profile configuration dict for use with `create_server()`.

**Parameters:**
- `profiles` (List[Dict]): List of profile configs, each with `"profile_name"` and `"credentials"`

**Returns:**
- `Dict`: Config dict with `{"profiles": [...]}` format

**Example:**
```python
from framework import create_aws_profile_config

aws_profile_config = create_aws_profile_config([
    {
        "profile_name": "my-profile",
        "credentials": {
            "aws_access_key_id": "...",
            "aws_secret_access_key": "...",
            "aws_session_token": "...",
            "region": "us-east-1"
        }
    }
])
```

## Example Patterns

### Basic Auth
```python
env_dict = {
    "OPENSEARCH_URL": cluster["opensearch_url"],
    "OPENSEARCH_USERNAME": cluster["opensearch_username"],
    "OPENSEARCH_PASSWORD": cluster["opensearch_password"],
}
```

### AWS Credentials
```python
env_dict = {
    "OPENSEARCH_URL": cluster["opensearch_url"],
    "AWS_REGION": cluster["aws_region"],
    "AWS_ACCESS_KEY_ID": cluster["aws_access_key_id"],
    "AWS_SECRET_ACCESS_KEY": cluster["aws_secret_access_key"],
    "AWS_SESSION_TOKEN": cluster["aws_session_token"],
}
```

### AWS Profile (with CLI)
```python
from framework import create_aws_profile_config

aws_profile_config = create_aws_profile_config([
    {
        "profile_name": "my-profile",
        "credentials": {
            "aws_access_key_id": cluster["aws_access_key_id"],
            "aws_secret_access_key": cluster["aws_secret_access_key"],
            "aws_session_token": cluster["aws_session_token"],
            "region": cluster["aws_region"],
        }
    }
])

server = create_server(
    env_dict={
        "OPENSEARCH_URL": cluster["opensearch_url"],
        "AWS_REGION": cluster["aws_region"],
        "AWS_PROFILE": "my-profile"
    },
    command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml --profile my-profile",
    aws_profile_config=aws_profile_config
)
```

### Header-Based Auth
```python
# Only set the header auth flag, no credentials in env
env_dict = {"OPENSEARCH_HEADER_AUTH": "true"}

server = create_server(
    env_dict=env_dict,
    command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"
)

# Pass credentials via headers
headers = {
    "opensearch-url": cluster["opensearch_url"],
    "aws-region": cluster["aws_region"],
    "aws-access-key-id": cluster["aws_access_key_id"],
    "aws-secret-access-key": cluster["aws_secret_access_key"],
    "aws-session-token": cluster["aws_session_token"],
    "aws-service-name": "es",
}

results = await test_tools(
    test_index=cluster["test_index"],
    headers=headers,
    verbose=True
)
```

### Multi-Mode
```python
from framework.logging import set_console_output, log_print

# Setup AWS profiles if needed (for IAM role clusters)
iam_cluster = get_cluster("cluster4-iam-role")
aws_profile_config = create_aws_profile_config([
    {
        "profile_name": "mcp-server-role",
        "credentials": {
            "aws_access_key_id": iam_cluster["aws_access_key_id"],
            "aws_secret_access_key": iam_cluster["aws_secret_access_key"],
            "aws_session_token": iam_cluster["aws_session_token"],
            "region": iam_cluster["aws_region"],
        }
    }
])

server = create_server(
    env_dict=None,  # No env vars needed in multi-mode
    command="python -m mcp_server_opensearch --transport stream --mode multi --config config/mcp_server_multi_mode.yml",
    aws_profile_config=aws_profile_config
)

# Disable console output for cleaner multi-mode logs
set_console_output(False)

try:
    clusters_dict = {
        "cluster1-basic-auth-ssl": "tmdb",
        "cluster4-iam-role": "tmdb",
    }
    
    all_results = {}
    for cluster_name, test_index in clusters_dict.items():
        cluster_results = await test_tools(
            test_index=test_index,
            cluster_name=cluster_name,
            verbose=True
        )
        all_results.update(cluster_results)
finally:
    set_console_output(True)  # Restore console output
    stop_server(server)
```

