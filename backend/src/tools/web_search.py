"""Web search tool using DuckDuckGo's HTML endpoint."""

from __future__ import annotations

import re
from html import unescape

from pydantic_ai import RunContext

from src.agent.dependencies import AgentDeps

_DDG_URL = "https://html.duckduckgo.com/html/"
_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)


def _strip_tags(html: str) -> str:
    """Remove HTML tags and decode entities."""
    return unescape(re.sub(r"<[^>]+>", "", html)).strip()


def _parse_results(html: str, max_results: int = 5) -> list[dict[str, str]]:
    """Extract result titles and snippets from the DuckDuckGo HTML response."""
    results: list[dict[str, str]] = []

    # Each result lives inside a <div class="result ..."> block.
    # Titles are in <a class="result__a"> and snippets in <a class="result__snippet">.
    title_pattern = re.compile(
        r'<a[^>]+class="result__a"[^>]*>(.*?)</a>', re.DOTALL
    )
    snippet_pattern = re.compile(
        r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', re.DOTALL
    )
    url_pattern = re.compile(
        r'<a[^>]+class="result__url"[^>]*>(.*?)</a>', re.DOTALL
    )

    titles = title_pattern.findall(html)
    snippets = snippet_pattern.findall(html)
    urls = url_pattern.findall(html)

    for i in range(min(len(titles), max_results)):
        title = _strip_tags(titles[i])
        snippet = _strip_tags(snippets[i]) if i < len(snippets) else ""
        url = _strip_tags(urls[i]) if i < len(urls) else ""
        if title:
            results.append({"title": title, "snippet": snippet, "url": url})

    return results


async def web_search(ctx: RunContext[AgentDeps], query: str) -> str:
    """Search the web using DuckDuckGo and return the top results.

    Use this tool when you need current or factual information that you
    don't already know. Provide a clear, specific search query.

    Args:
        ctx: The run context with dependencies.
        query: The search query string.

    Returns:
        A formatted string with the top search results, or an error message.
    """
    try:
        response = await ctx.deps.http_client.get(
            _DDG_URL,
            params={"q": query},
            headers={"User-Agent": _USER_AGENT},
            follow_redirects=True,
        )
        response.raise_for_status()
    except Exception as exc:
        return f"Search failed: {exc}"

    results = _parse_results(response.text)

    if not results:
        return f"No results found for: {query}"

    lines: list[str] = [f"Search results for: {query}\n"]
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r['title']}")
        if r["url"]:
            lines.append(f"   URL: {r['url']}")
        if r["snippet"]:
            lines.append(f"   {r['snippet']}")
        lines.append("")

    return "\n".join(lines)
