"""Example: Multi-mode with header-based cluster."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from framework import load_clusters, get_cluster, create_server, stop_server, test_tools
from framework.logging import open_log_file, close_log_file, print_test_summary, log_print, set_console_output


async def main():
    test_name = "multi_with_header"
    open_log_file(test_name)
    
    # Disable console output for multi-mode (only log to file)
    set_console_output(False)
    log_print("Console output disabled - all logs written to file only")
    
    try:
        load_clusters()
        
        # Setup AWS profiles for IAM role cluster
        iam_cluster = get_cluster("cluster4-iam-role")
        aws_profile_config = {
            "profiles": [
                {
                    "profile_name": "mcp-server-role",
                    "credentials": {
                        "aws_access_key_id": iam_cluster["aws_access_key_id"],
                        "aws_secret_access_key": iam_cluster["aws_secret_access_key"],
                        "aws_session_token": iam_cluster["aws_session_token"],
                        "region": iam_cluster["aws_region"],
                    }
                }
            ]
        }
        
        server = create_server(
            env_dict=None,
            command="python -m mcp_server_opensearch --transport stream --mode multi --config config/mcp_server_multi_mode.yml",
            aws_profile_config=aws_profile_config
        )
        
        try:
            # Regular clusters (no headers)
            clusters_dict = {
                "cluster4-iam-role": "tmdb",
            }
            
            all_results = {}
            cluster_count = 0
            total_clusters = len(clusters_dict) + 1  # +1 for header cluster
            
            for cluster_name, test_index in clusters_dict.items():
                cluster_count += 1
                log_print(f"\n{'='*80}")
                log_print(f"CLUSTER {cluster_count}/{total_clusters}: {cluster_name}")
                log_print(f"{'='*80}")
                
                cluster_results = await test_tools(
                    test_index=test_index,
                    cluster_name=cluster_name,
                    verbose=True
                )
                all_results.update(cluster_results)
                
                # Show progress
                success = sum(1 for r in cluster_results.values() if r["status"] == "success")
                total = len(cluster_results)
                log_print(f"\n✓ {cluster_name}: {success}/{total} tools passed")
            
            # Header-based cluster
            cluster_count += 1
            log_print(f"\n{'='*80}")
            log_print(f"CLUSTER {cluster_count}/{total_clusters}: header-auth-cluster (header-based)")
            log_print(f"{'='*80}")
            
            header_cluster = get_cluster("cluster3-aws")
            headers_to_send = {
                "opensearch-url": header_cluster["opensearch_url"],
                "aws-region": header_cluster["aws_region"],
                "aws-access-key-id": header_cluster["aws_access_key_id"],
                "aws-secret-access-key": header_cluster["aws_secret_access_key"],
                "aws-session-token": header_cluster["aws_session_token"],
                "aws-service-name": "es",
            }
            
            header_results = await test_tools(
                test_index=header_cluster["test_index"],
                cluster_name="header-auth-cluster",
                headers=headers_to_send,
                verbose=True
            )
            all_results.update(header_results)
            
            # Show progress for header cluster
            success = sum(1 for r in header_results.values() if r["status"] == "success")
            total = len(header_results)
            log_print(f"\n✓ header-auth-cluster: {success}/{total} tools passed")
            
            # Re-enable console for summary
            set_console_output(True)
            print_test_summary(all_results, test_name)
            return all_results
        finally:
            pass
            stop_server(server)
    finally:
        set_console_output(True)  # Restore console output
        close_log_file()


if __name__ == "__main__":
    asyncio.run(main())
