"""Tool definitions with metadata."""

TOOLS = {
    "ListIndexTool": {
        "requires_index": False,
        "default_args": {}
    },
    "ClusterHealthTool": {
        "requires_index": False,
        "default_args": {}
    },
    "CountTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GenericOpenSearchApiTool": {
        "requires_index": False,
        "default_args": {
            "path": "/_cluster/health"
        }
    },
    "IndexMappingTool": {
        "requires_index": True,
        "default_args": {}
    },
    "SearchIndexTool": {
        "requires_index": True,
        "default_args": {
            "query": {"query": {"match_all": {}}}
        }
    },
    "GetShardsTool": {
        "requires_index": True,
        "default_args": {}
    },
    "ExplainTool": {
        "requires_index": True,
        "default_args": {
            "id": "doc123",
            "body": {"query": {"match_all": {}}}
        }
    },
    "GetIndexInfoTool": {
        "requires_index": True,
        "default_args": {}
    },
    "GetIndexStatsTool": {
        "requires_index": True,
        "default_args": {}
    },
    "MsearchTool": {
        "requires_index": True,
        "default_args": {
            "body": [{"index": None}, {"query": {"match_all": {}}}]
        }
    },
    "GetClusterStateTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GetSegmentsTool": {
        "requires_index": False,
        "default_args": {}
    },
    "CatNodesTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GetQueryInsightsTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GetNodesHotThreadsTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GetAllocationTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GetNodesTool": {
        "requires_index": False,
        "default_args": {}
    },
    "GetLongRunningTasksTool": {
        "requires_index": False,
        "default_args": {}
    },
}
