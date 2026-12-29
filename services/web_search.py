import os

from tavily import TavilyClient

from services.api_usage import record_api_usage


def search_web(
    query: str,
    max_results: int = 3,
    request_id: int | None = None,
) -> list[dict]:
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is not set")

    client = TavilyClient(api_key=api_key)

    response = client.search(
        query=query,
        max_results=max_results,
        search_depth="basic",
        include_domains=[
            "placidway.com",
            "immunitytherapycenter.com",
        ],
    )

    # Record the successful Tavily search call.
    if request_id is not None:
        record_api_usage(
            request_id=request_id,
            provider="tavily",
            operation="web_search",
        )

    return [
        {
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "content": result.get("content", ""),
        }
        for result in response.get("results", [])
    ]