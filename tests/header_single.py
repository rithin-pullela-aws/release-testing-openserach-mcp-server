"""Example: Header-based authentication (single mode)."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from framework import load_clusters, get_cluster, create_server, stop_server, test_tools
from framework.logging import open_log_file, close_log_file, print_test_summary


async def main():
    test_name = "header_single"
    open_log_file(test_name)
    
    try:
        load_clusters()
        cluster = get_cluster("cluster3-aws")
        
        # Header auth only needs the flag
        env_dict = {
            "OPENSEARCH_HEADER_AUTH": "true",
        }
        
        server = create_server(
            env_dict=env_dict,
            command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"
        )
        
        try:
            # Build headers from cluster config
            headers_to_send = {
                "opensearch-url": cluster["opensearch_url"],
                "aws-region": cluster["aws_region"],
                "aws-access-key-id": cluster["aws_access_key_id"],
                "aws-secret-access-key": cluster["aws_secret_access_key"],
                "aws-session-token": cluster["aws_session_token"],
                "aws-service-name": "es",
            }
            
            results = await test_tools(
                test_index=cluster["test_index"],
                headers=headers_to_send,
                verbose=True
            )
            print_test_summary(results, test_name)
            return results
        finally:
            stop_server(server)
    finally:
        close_log_file()


if __name__ == "__main__":
    asyncio.run(main())
