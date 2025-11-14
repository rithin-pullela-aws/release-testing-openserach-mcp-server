"""Example: Basic auth without SSL."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from framework import load_clusters, get_cluster, create_server, stop_server, test_tools
from framework.logging import open_log_file, close_log_file, print_test_summary


async def main():
    # Open log file
    test_name = "basic_no_ssl"
    open_log_file(test_name)
    
    try:
        # Load clusters
        load_clusters()
        
        # Get cluster
        cluster = get_cluster("cluster2-basic-auth-no-ssl")
        
        # Build environment dict
        env_dict = {
            "OPENSEARCH_URL": cluster["opensearch_url"],
            "OPENSEARCH_USERNAME": cluster["opensearch_username"],
            "OPENSEARCH_PASSWORD": cluster["opensearch_password"],
            "OPENSEARCH_SSL_VERIFY": "false",
        }
        
        # Start server
        server = create_server(
            env_dict=env_dict,
            command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml"
        )
        
        try:
            # Run tests
            results = await test_tools(test_index=cluster["test_index"], verbose=True)
            
            # Print summary
            print_test_summary(results, test_name)
            
            return results
        finally:
            stop_server(server)
    finally:
        close_log_file()


if __name__ == "__main__":
    asyncio.run(main())

