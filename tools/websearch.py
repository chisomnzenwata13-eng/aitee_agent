import os
from tavily import TavilyClient
from langchain_core.tools import tool

tavily_client = TavilyClient(os.getenv("TAVILY_API_KEY"))


@tool
def websearch(
    query: str,
    maximum_result: int = 3,
    include_raw_content: bool = True,
):
    """
    Perform a general web search using Tavily.
    """
    return tavily_client.search(
        query=query,
        max_results=maximum_result,
        include_raw_content=include_raw_content,
    )