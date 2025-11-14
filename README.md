# OpenSearch MCP Server - Release Testing Framework

A comprehensive, extensible testing framework for validating the OpenSearch MCP (Model Context Protocol) server across different authentication methods and deployment scenarios.

## 🎯 Purpose

This framework is designed for **release testing** of the OpenSearch MCP server. It provides:

- ✅ **Comprehensive test coverage** for all authentication methods
- ✅ **Multi-cluster testing** support
- ✅ **Extensible architecture** for adding custom test scenarios
- ✅ **Detailed logging** with organized output
- ✅ **Simple, composable interface** for writing custom tests

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- `mcp_server_opensearch` package installed
- Access to OpenSearch clusters for testing

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd sanity_test_release
   ```

2. **Set up virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install mcp-server-opensearch pyyaml
   ```

4. **Configure your clusters:**
   ```bash
   # Copy example config files
   cp config/test_clusters.yml.example config/test_clusters.yml
   cp config/mcp_server_multi_mode.yml.example config/mcp_server_multi_mode.yml
   
   # Edit with your actual credentials
   nano config/test_clusters.yml
   nano config/mcp_server_multi_mode.yml
   ```

## 📋 Configuration

### Cluster Configuration (`config/test_clusters.yml`)

Define your test clusters with authentication details:

```yaml
clusters:
  cluster1-basic-auth-ssl:
    opensearch_url: "https://your-cluster.es.amazonaws.com"
    opensearch_username: "admin"
    opensearch_password: "your-password"
    test_index: "your-index-name"
  
  cluster3-aws:
    opensearch_url: "https://your-cluster.es.amazonaws.com"
    aws_region: "us-east-1"
    aws_access_key_id: "YOUR_KEY"
    aws_secret_access_key: "YOUR_SECRET"
    aws_session_token: "YOUR_TOKEN"  # Optional
    test_index: "your-index-name"
```

See `config/test_clusters.yml.example` for all supported cluster types.

### Multi-Mode Configuration (`config/mcp_server_multi_mode.yml`)

Configure clusters for multi-mode testing:

```yaml
clusters:
  cluster1-basic-auth-ssl:
    opensearch_url: https://your-cluster.es.amazonaws.com
    opensearch_username: admin
    opensearch_password: your-password
```

## 🧪 Running Tests

### Option 1: Run All Tests

```bash
python run_all_tests.py
```

This runs all 9 test scenarios sequentially:
- Basic auth (with/without SSL)
- AWS credentials
- AWS profile (CLI and env var)
- IAM role
- Header-based auth
- Multi-mode (with/without headers)

### Option 2: Run Individual Tests

```bash
# Basic authentication
python tests/basic_with_ssl.py
python tests/basic_no_ssl.py

# AWS authentication
python tests/aws_credentials.py
python tests/aws_profile_cli.py
python tests/aws_profile_env.py
python tests/iam_role.py

# Header-based authentication
python tests/header_single.py

# Multi-mode testing
python tests/multi_no_header.py
python tests/multi_with_header.py
```

### Option 3: Write Custom Tests

See [USAGE.md](USAGE.md) for detailed examples and API documentation.

## 📊 Test Results

### Log Files

Test results are automatically logged to:
```
test_logs/
  ├── basic_with_ssl/
  │   └── basic_with_ssl_YYYYMMDD_HHMMSS.log
  ├── aws_credentials/
  │   └── aws_credentials_YYYYMMDD_HHMMSS.log
  └── ...
```

Each log file contains:
- Tool invocation details
- Response content (truncated to 200 chars)
- Success/error status
- Summary statistics

### Console Output

- **Single-mode tests**: Detailed output with tool-by-tool results
- **Multi-mode tests**: Quiet console (all details in log files), summary at end

## 🏗️ Framework Architecture

```
.
├── config/                    # Configuration files
│   ├── test_clusters.yml     # Cluster definitions (create from .example)
│   ├── mcp_server_multi_mode.yml  # Multi-mode config (create from .example)
│   └── tool_filter.yml       # Tool enablement config
│
├── framework/                # Core framework code
│   ├── clusters.py          # Cluster loading/access
│   ├── server.py            # Server lifecycle management
│   ├── tests.py             # Test execution logic
│   ├── client.py            # MCP client wrapper
│   ├── logging.py           # Logging utilities
│   └── aws_profile.py       # AWS profile helpers
│
├── tests/                    # Test files
│   ├── basic_with_ssl.py
│   ├── aws_credentials.py
│   └── ...
│
├── tool_definitions/        # Tool definitions
│   └── definitions.py       # All 19 OpenSearch tools
│
└── test_logs/               # Generated log files (gitignored)
```

## 🔧 Framework API

### Core Functions

```python
from framework import (
    load_clusters,      # Load cluster configs
    get_cluster,        # Get cluster by name
    create_server,      # Start MCP server
    stop_server,        # Stop MCP server
    test_tools,         # Run tool tests
    create_aws_profile_config  # AWS profile helper
)
```

### Example: Basic Test

```python
import asyncio
from framework import load_clusters, get_cluster, create_server, stop_server, test_tools
from framework.logging import open_log_file, close_log_file, print_test_summary

async def main():
    open_log_file("my_test")
    try:
        load_clusters()
        cluster = get_cluster("cluster1-basic-auth-ssl")
        
        server = create_server(
            env_dict={
                "OPENSEARCH_URL": cluster["opensearch_url"],
                "OPENSEARCH_USERNAME": cluster["opensearch_username"],
                "OPENSEARCH_PASSWORD": cluster["opensearch_password"],
            },
            command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"
        )
        
        try:
            results = await test_tools(test_index=cluster["test_index"], verbose=True)
            print_test_summary(results, "my_test")
        finally:
            stop_server(server)
    finally:
        close_log_file()

asyncio.run(main())
```

See [USAGE.md](USAGE.md) for more examples.

## 🔐 Security

### Credential Management

- **Config files** (`config/test_clusters.yml`, `config/mcp_server_multi_mode.yml`) are gitignored
- **Example files** (`.example`) are provided as templates
- **Log files** do not contain credentials (only API responses)
- **Temporary credentials** are written to `~/.aws/credentials` during tests (backed up automatically)

### Best Practices

1. **Never commit** actual config files with credentials
2. **Use example files** as templates
3. **Review log files** before sharing (they may contain cluster names)
4. **Rotate credentials** regularly
5. **Use temporary credentials** when possible (session tokens)

## 📝 Supported Test Scenarios

| Scenario | Description | Test File |
|----------|-------------|-----------|
| Basic Auth (SSL) | Username/password with SSL verification | `basic_with_ssl.py` |
| Basic Auth (No SSL) | Username/password with SSL disabled | `basic_no_ssl.py` |
| AWS Credentials | Direct AWS credentials via env vars | `aws_credentials.py` |
| AWS Profile (CLI) | AWS profile via `--profile` flag | `aws_profile_cli.py` |
| AWS Profile (Env) | AWS profile via `AWS_PROFILE` env var | `aws_profile_env.py` |
| IAM Role | IAM role assumption with temporary credentials | `iam_role.py` |
| Header Auth | Credentials passed via HTTP headers | `header_single.py` |
| Multi-Mode (No Headers) | Multiple clusters, no header auth | `multi_no_header.py` |
| Multi-Mode (With Headers) | Multiple clusters including header auth | `multi_with_header.py` |

## 🛠️ Troubleshooting

### Server Won't Start

- Check if port 9900 is already in use: `lsof -i :9900`
- Verify `mcp_server_opensearch` is installed: `pip list | grep mcp`
- Check server command syntax in test file

### Tests Timeout

- Increase timeout in `framework/tests.py` (default: 30s per tool, 5-10 min total)
- Check network connectivity to OpenSearch cluster
- Verify credentials are valid and not expired

### Index Not Found Errors

- Ensure `test_index` is set correctly in `config/test_clusters.yml`
- Verify the index exists in your OpenSearch cluster
- Check index name spelling

### AWS Credential Errors

- Verify credentials are not expired (especially session tokens)
- Check IAM permissions for the role/user
- Ensure `AWS_REGION` is set correctly

## 📚 Additional Resources

- [USAGE.md](USAGE.md) - Detailed usage guide and API documentation
- `config/*.example` - Configuration file templates
- `tests/*.py` - Example test implementations

## 🤝 Contributing

When adding new test scenarios:

1. Create a new test file in `tests/`
2. Follow the pattern from existing tests
3. Use `open_log_file()` and `close_log_file()` for logging
4. Always use `try/finally` to ensure `stop_server()` is called
5. Update this README if adding new test types

## 📄 License

[Add your license here]

## 🙋 Support

For issues or questions:
- Check existing test logs in `test_logs/`
- Review [USAGE.md](USAGE.md) for API details
- Check OpenSearch MCP server documentation

---

**Note**: This framework is designed for release testing. Always use test/staging clusters, never production.

