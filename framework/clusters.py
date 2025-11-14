"""Cluster configuration management."""

import yaml
from typing import Dict

# Global clusters dict (loaded once)
clusters = {}


def load_clusters(cluster_config_file: str = "config/test_clusters.yml") -> None:
    """Load clusters from YAML file into global dict.
    
    Args:
        cluster_config_file: Path to cluster configuration YAML file
    """
    global clusters
    with open(cluster_config_file, "r") as f:
        config = yaml.safe_load(f)
        clusters = config.get('clusters', {})


def get_cluster(cluster_name: str) -> Dict:
    """Get cluster configuration by name.
    
    Args:
        cluster_name: Name of the cluster to retrieve
        
    Returns:
        Cluster configuration dictionary
        
    Raises:
        ValueError: If cluster not found
    """
    if cluster_name not in clusters:
        raise ValueError(f"Cluster '{cluster_name}' not found")
    return clusters[cluster_name]

