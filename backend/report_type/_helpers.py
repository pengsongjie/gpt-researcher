"""Shared helpers for report type classes."""

from typing import Any, Optional

from gpt_researcher import GPTResearcher


def create_researcher(
    *,
    query: str,
    query_domains: list,
    report_type: str,
    report_source: str,
    source_urls: Any,
    document_urls: Any,
    tone: Any,
    config_path: str,
    websocket: Any,
    headers: dict,
    mcp_configs: Optional[list] = None,
    mcp_strategy: Optional[str] = None,
    max_search_results: Optional[int] = None,
    complement_source_urls: bool = False,
) -> GPTResearcher:
    """Build a :class:`GPTResearcher` with common parameter handling.

    This centralises the duplicated init logic shared by
    :class:`BasicReport` and :class:`DetailedReport`.
    """
    params: dict[str, Any] = {
        "query": query,
        "query_domains": query_domains,
        "report_type": report_type,
        "report_source": report_source,
        "source_urls": source_urls,
        "document_urls": document_urls,
        "tone": tone,
        "config_path": config_path,
        "websocket": websocket,
        "headers": headers,
    }

    if complement_source_urls:
        params["complement_source_urls"] = complement_source_urls

    if mcp_configs is not None:
        params["mcp_configs"] = mcp_configs
    if mcp_strategy is not None:
        params["mcp_strategy"] = mcp_strategy

    researcher = GPTResearcher(**params)

    if max_search_results is not None:
        researcher.cfg.max_search_results_per_query = int(max_search_results)

    return researcher
