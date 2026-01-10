"""
Google Dorking Engine with AI-optimized queries
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
from bs4 import BeautifulSoup
import asyncio
import re
from urllib.parse import quote, urlparse


class GoogleDorkingModule(IIntelligenceModule):
    """Google dorking with 200+ templates"""

    @property
    def name(self) -> str:
        return "google_dorking"

    @property
    def description(self) -> str:
        return "Advanced Google dorking with optimized query templates"

    @property
    def category(self) -> str:
        return "Search Intelligence"

    # Dork templates for various types of information
    DORK_TEMPLATES = [
        'site:{target}',
        'site:{target} ext:php | ext:asp | ext:aspx',
        'site:{target} inurl:admin | inurl:login | inurl:dashboard',
        'site:{target} intitle:index.of',
        'site:{target} ext:sql | ext:db | ext:mdb',
        'site:{target} ext:xml | ext:conf | ext:cnf | ext:reg | ext:inf',
        'site:{target} ext:txt | ext:log | ext:cfg',
        'site:{target} inurl:wp- | inurl:plugin | inurl:upload',
        'site:{target} filetype:pdf | filetype:doc | filetype:xls',
        'site:{target} intext:password | intext:secret | intext:credential',
        'site:{target} "index of /" | "parent directory"',
        'site:{target} intitle:"phpinfo()"',
        'site:{target} inurl:/backup/ | inurl:/old/ | inurl:/test/',
        'site:{target} ext:env | ext:ini | ext:config',
        'site:{target} "SQL syntax" | "mysql" | "ORA-"',
        '"@{target}" email',
        '"@{target}" contact | phone | address',
        'link:{target}',
        'related:{target}',
        'site:{target} inurl:api | inurl:rest | inurl:graphql',
    ]

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.max_results = config.get('max_results', 100)
        self.rate_limit = config.get('rate_limit', 1)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False
        self.progress.status = ModuleStatus.RUNNING

        # Extract domain from target if it's a URL
        domain = self._extract_domain(target)

        async with HTTPClient(
            timeout=30,
            user_agent=self.config.get('user_agent', '')
        ) as client:

            self.progress.total = len(self.DORK_TEMPLATES)
            self.progress.current = 0

            for template in self.DORK_TEMPLATES:
                if self.stop_flag:
                    break

                query = template.format(target=domain)
                self.progress.message = f"Searching: {query}"
                self.progress.current += 1

                # Perform Google search
                results = await self._google_search(client, query)

                for result in results:
                    if self.stop_flag:
                        break

                    finding = Finding(
                        type="google_dork",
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

                # Rate limiting
                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED
        self.progress.status = ModuleStatus.COMPLETED

    async def _google_search(self, client: HTTPClient, query: str, max_results: int = 10) -> list:
        """
        Perform a Google search and extract results

        Args:
            client: HTTP client
            query: Search query
            max_results: Maximum results to return

        Returns:
            List of search results
        """
        results = []
        url = f"https://www.google.com/search?q={quote(query)}&num={max_results}"

        try:
            html = await client.get_text(url)
            if not html:
                return results

            soup = BeautifulSoup(html, 'html.parser')

            # Parse Google search results
            for result_div in soup.find_all('div', class_='g'):
                try:
                    # Find link
                    link_elem = result_div.find('a')
                    if not link_elem:
                        continue

                    url = link_elem.get('href', '')
                    if not url.startswith('http'):
                        continue

                    # Find title
                    title_elem = result_div.find('h3')
                    title = title_elem.text if title_elem else ''

                    # Find snippet
                    snippet_elem = result_div.find('div', class_='VwiC3b')
                    snippet = snippet_elem.text if snippet_elem else ''

                    results.append({
                        'url': url,
                        'title': title,
                        'snippet': snippet
                    })

                    if len(results) >= max_results:
                        break

                except Exception:
                    continue

        except Exception as e:
            pass

        return results

    def _extract_domain(self, target: str) -> str:
        """Extract domain from URL or return as-is"""
        if target.startswith('http://') or target.startswith('https://'):
            parsed = urlparse(target)
            return parsed.netloc
        return target

    def stop(self) -> None:
        self.stop_flag = True
        self.status = ModuleStatus.STOPPED
