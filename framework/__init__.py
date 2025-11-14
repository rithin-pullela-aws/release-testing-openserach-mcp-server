"""Simple, composable test framework.

Usage:
    from framework import load_clusters, get_cluster, create_server, stop_server, test_tools, create_aws_profile_config

    load_clusters()
    cluster = get_cluster("cluster-name")
    server = create_server(env_dict, command)
    try:
        results = test_tools(test_index)
    finally:
        stop_server(server)  # Always cleanup!
"""

from .clusters import load_clusters, get_cluster
from .server import create_server, stop_server
from .tests import test_tools
from .aws_profile import create_aws_profile_config

__all__ = [
    'load_clusters',
    'get_cluster',
    'create_server',
    'stop_server',
    'test_tools',
    'create_aws_profile_config',
]

