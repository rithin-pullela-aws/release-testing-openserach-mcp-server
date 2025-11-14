"""Example: IAM role authentication."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from framework import load_clusters, get_cluster, create_server, stop_server, test_tools
from framework.logging import open_log_file, close_log_file, print_test_summary


async def main():
    test_name = "iam_role"
    open_log_file(test_name)
    
    try:
        load_clusters()
        cluster = get_cluster("cluster4-iam-role")
        
        env_dict = {
            "OPENSEARCH_URL": cluster["opensearch_url"],
            "AWS_REGION": cluster["aws_region"],
            "AWS_IAM_ARN": cluster["aws_iam_arn"],
            "AWS_ACCESS_KEY_ID": cluster["aws_access_key_id"],
            "AWS_SECRET_ACCESS_KEY": cluster["aws_secret_access_key"],
            "AWS_SESSION_TOKEN": cluster["aws_session_token"],
        }
        
        aws_profile_config = {
            "profiles": [
                {
                    "profile_name": "test-profile-iam",
                    "credentials": {
                        "aws_access_key_id": cluster["aws_access_key_id"],
                        "aws_secret_access_key": cluster["aws_secret_access_key"],
                        "aws_session_token": cluster["aws_session_token"],
                        "region": cluster["aws_region"],
                    }
                }
            ]
        }
        
        server = create_server(
            env_dict=env_dict,
            command="python -m mcp_server_opensearch --transport stream --config config/tool_filter.yml --profile test-profile-iam",
            aws_profile_config=aws_profile_config
        )
        
        try:
            results = await test_tools(test_index=cluster["test_index"], verbose=True)
            print_test_summary(results, test_name)
            return results
        finally:
            stop_server(server)
    finally:
        close_log_file()


if __name__ == "__main__":
    asyncio.run(main())
