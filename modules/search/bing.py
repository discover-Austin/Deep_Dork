"""
Bing Advanced Search Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
from bs4 import BeautifulSoup
import asyncio
from urllib.parse import quote


class BingSearchModule(IIntelligenceModule):
    """Bing search with advanced operators"""

    @property
    def name(self) -> str:
        return "bing_search"

    @property
    def description(self) -> str:
        return "Bing search engine with advanced search operators"

    @property
    def category(self) -> str:
        return "Search Intelligence"

    SEARCH_QUERIES = [
        'site:{target}',
        'site:{target} (url:login OR url:admin)',
        'site:{target} (ext:php OR ext:asp)',
        'site:{target} filetype:pdf',
        'site:{target} contains:password',
        'ip:{target}',
    ]

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.max_results = config.get('max_results', 100)
        self.rate_limit = config.get('rate_limit', 1)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            for query_template in self.SEARCH_QUERIES:
                if self.stop_flag:
                    break

                query = query_template.format(target=target)
                results = await self._bing_search(client, query)

                for result in results:
                    finding = Finding(
                        type="bing_result",
                        target=target,
                        value=result['url'],
                        source=self.name,
                        severity="info",
                        metadata={
                            'query': query,
                            'title': result.get('title', ''),
                            'snippet': result.get('snippet', '')
                        }
                    )

                    if callback:
                        callback(finding)
                    yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    async def _bing_search(self, client: HTTPClient, query: str) -> list:
        """Perform Bing search"""
        results = []
        url = f"https://www.bing.com/search?q={quote(query)}"

        html = await client.get_text(url)
        if not html:
            return results

        soup = BeautifulSoup(html, 'html.parser')

        for result in soup.find_all('li', class_='b_algo'):
            try:
                link_elem = result.find('a')
                if not link_elem:
                    continue

                url = link_elem.get('href', '')
                title = link_elem.get_text(strip=True)

                snippet_elem = result.find('p')
                snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''

                results.append({
                    'url': url,
                    'title': title,
                    'snippet': snippet
                })

            except Exception:
                continue

        return results

    def stop(self) -> None:
        self.stop_flag = True
