"""
scholar.py

AITEE HUB Research Intelligence Tool

Searches scholarly literature, research papers,
preprints and academic publications.

Use whenever users request:

- literature reviews
- research papers
- journal articles
- systematic reviews
- theses
- citations
- academic references
- state of the art
"""

import os
from typing import Annotated

from tavily import TavilyClient

tavily = TavilyClient(os.getenv("TAVILY_API_KEY"))
from langchain_core.tools import tool

@tool

def scholar_search(
    query: Annotated[
        str,
        "Research topic or academic search query."
    ],
    max_results: Annotated[
        int,
        "Maximum number of search results."
    ] = 10,
):
    """
    Search scholarly resources.

    Always use this tool instead of a normal web search
    whenever academic evidence is requested.
    """

    search_queries = [

        f"{query} Google Scholar",

        f"{query} research paper",

        f"{query} journal article",

        f"{query} literature review",

        f"{query} systematic review",

        f"site:scholar.google.com {query}",

        f"site:semanticscholar.org {query}",

        f"site:arxiv.org {query}",

        f"site:pubmed.ncbi.nlm.nih.gov {query}",

        f"site:ssrn.com {query}",

        f"site:crossref.org {query}",

        f"site:doaj.org {query}",
    ]

    all_results = []

    for q in search_queries:

        try:

            response = tavily.search(
                query=q,
                search_depth="advanced",
                max_results=max_results,
                include_answer=True,
                include_raw_content=True,
            )

            all_results.append({
                "query": q,
                "results": response,
            })

        except Exception as e:

            all_results.append({
                "query": q,
                "error": str(e),
            })
   
    return {
        "topic": query,
        "sources": all_results,
    }