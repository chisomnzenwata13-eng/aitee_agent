# funding tool................................................................
from langchain_core.tools import tool
from tavily import TavilyClient
import os
tavily = TavilyClient(os.getenv("TAVILY_API_KEY"))

@tool
def grant_search(query: str):
    """
    Search for grants, funding opportunities,
    competitions, fellowships and startup support.

    Use whenever users ask about

    - grants
    - funding
    - loans
    - startup capital
    - competitions
    - fellowships
    - accelerators
    - incubators
    """

    search_queries = [
        query,

        f"{query} site:gov.ng",

        f"{query} site:.gov",

        f"{query} site:org",

        f"{query} grant",

        f"{query} funding",

        f"{query} startup",

        f"{query} SME",

        f"{query} programme",

        f"{query} opportunity",

        f"{query} application",
    ]

    results = []

    for q in search_queries:
        try:
            results.append(
                tavily.search(
                    query=q,
                    search_depth="advanced",
                    max_results=5,
                    include_answer=True,
                    include_raw_content=True,
                )
            )
        except Exception as e:
            results.append({"query": q, "error": str(e)})

    return results
