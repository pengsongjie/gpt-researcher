"""Shared helper utilities used across the GPT Researcher codebase."""

import hashlib
import time


def generate_research_id(query: str, prefix: str = "research") -> str:
    """Generate a unique research ID from a query and timestamp.

    Args:
        query: The research query string.
        prefix: A short label prepended to the ID (e.g. ``"research"``,
            ``"detailed"``).

    Returns:
        A unique string identifier such as ``"research_1718412345_a1b2c3d4"``.
    """
    timestamp = str(int(time.time()))
    query_hash = hashlib.md5(query.encode()).hexdigest()[:8]
    return f"{prefix}_{timestamp}_{query_hash}"
