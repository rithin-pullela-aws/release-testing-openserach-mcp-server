"""AWS profile configuration helper."""

from typing import Dict, List


def create_aws_profile_config(profiles: List[Dict]) -> Dict:
    """Create AWS profile config for use with create_server().
    
    Args:
        profiles: List of profile configs, each with "profile_name" and "credentials"
    
    Returns:
        Dict with "profiles" key containing the list
    
    Examples:
        # Single profile
        config = create_aws_profile_config([
            {
                "profile_name": "my-profile",
                "credentials": {
                    "aws_access_key_id": "...",
                    "aws_secret_access_key": "...",
                    "aws_session_token": "...",
                    "region": "..."
                }
            }
        ])
        
        # Multiple profiles
        config = create_aws_profile_config([
            {"profile_name": "profile1", "credentials": {...}},
            {"profile_name": "profile2", "credentials": {...}}
        ])
    """
    return {"profiles": profiles}

