import asyncio
import re
import tiktoken
from typing import List, Union, Dict, Any
from langchain_community.utilities.tavily_search import TavilySearchAPIWrapper
from schema import SearchQuery

async def run_search_queries(
    search_queries: List[Union[str, SearchQuery]],
    num_results: int = 4,
    include_raw_content: bool = False
) -> List[Dict]:
    search_tasks = []
    try:
        tavily_search = TavilySearchAPIWrapper()
    except Exception as e:
        print(f"Error initializing Tavily API: {e}")
        return []
    
    for query in search_queries:
        query_str = query.search_query if isinstance(query, SearchQuery) else str(query)
        try:
            search_tasks.append(
                tavily_search.raw_results_async(
                    query=query_str,
                    max_results=num_results,
                    search_depth='advanced',
                    include_answer=False,
                    include_raw_content=include_raw_content
                )
            )
        except Exception as e:
            print(f"Error creating search task for query '{query_str}': {e}")
            continue

    try:
        if not search_tasks:
            return []
        search_docs = await asyncio.gather(*search_tasks, return_exceptions=True)
        valid_results = [
            doc for doc in search_docs
            if not isinstance(doc, Exception)
        ]
        return valid_results
    except Exception as e:
        print(f"Error during search queries: {e}")
        return []

def format_search_query_results(
    search_response: Union[Dict[str, Any], List[Any]],
    max_tokens: int = 2500,
    include_raw_content: bool = False
) -> str:
    encoding = tiktoken.encoding_for_model("gpt-4o")
    sources_list = []
    
    if isinstance(search_response, dict):
        if 'results' in search_response:
            sources_list.extend(search_response['results'])
        else:
            sources_list.append(search_response)
    elif isinstance(search_response, list):
        for response in search_response:
            if isinstance(response, dict):
                if 'results' in response:
                    sources_list.extend(response['results'])
                else:
                    sources_list.append(response)
            elif isinstance(response, list):
                sources_list.extend(response)
                
    if not sources_list:
        return "No search results found."
        
    unique_sources = {}
    for source in sources_list:
        if isinstance(source, dict) and 'url' in source:
            if source['url'] not in unique_sources:
                unique_sources[source['url']] = source
                
    formatted_text = "Content from web search:\n\n"
    for source in unique_sources.values():
        formatted_text += f"Source {source.get('title', 'Untitled')}:\n===\n"
        formatted_text += f"URL: {source['url']}\n===\n"
        formatted_text += f"Most relevant content from source: {source.get('content', 'No content available')}\n===\n"
        if include_raw_content:
            raw_content = source.get("raw_content", "")
            if raw_content:
                tokens = encoding.encode(raw_content, disallowed_special=())
                truncated_tokens = tokens[:max_tokens]
                truncated_content = encoding.decode(truncated_tokens)
                formatted_text += f"Raw Content: {truncated_content}\n\n"
    return formatted_text.strip()

def escape_markdown_dollars(text: str) -> str:
    """Escapes dollar signs robustly without touching already escaped ones."""
    # Matches a $ that is NOT preceded by a backslash
    return re.sub(r'(?<!\\)\$', r'\$', text)

from schema import Section
def format_sections(sections: list[Section]) -> str:
    formatted_str = ""
    for idx, section in enumerate(sections, 1):
        formatted_str += f"""
{'='*60}
Section {idx}: {section.name}
{'='*60}
Description:
{section.description}
Requires Research:
{section.research}
Content:
{section.content if section.content else '[Not yet written]'}
"""
    return formatted_str
