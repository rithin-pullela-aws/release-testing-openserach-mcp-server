"""Default configuration constants."""

# Server configuration
MCP_SERVER_URL = "http://localhost:9900/mcp"
MCP_SERVER_PORT = 9900

# Log directory
LOG_DIR = "test_logs"

# Config file paths
CONFIG_TOOL_FILTER = "config/tool_filter.yml"
CONFIG_MULTI_MODE = "config/mcp_server_multi_mode.yml"
TEST_CLUSTERS_CONFIG = "config/test_clusters.yml"

# All OpenSearch environment variables
ENV_VARIABLES = [
    "OPENSEARCH_URL",
    "OPENSEARCH_USERNAME",
    "OPENSEARCH_PASSWORD",
    "AWS_IAM_ARN",
    "AWS_REGION",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN",
    "AWS_PROFILE",
    "AWS_OPENSEARCH_SERVERLESS",
    "OPENSEARCH_NO_AUTH",
    "OPENSEARCH_HEADER_AUTH",
    "OPENSEARCH_TIMEOUT",
    "OPENSEARCH_SSL_VERIFY"
]

