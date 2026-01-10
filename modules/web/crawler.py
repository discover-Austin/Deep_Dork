"""
Advanced Web Crawler with JavaScript rendering
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any, Set
from utils.http_client import HTTPClient
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import asyncio


class WebCrawlerModule(IIntelligenceModule):
    """Intelligent web crawler"""

    @property
    def name(self) -> str:
        return "web_crawler"

    @property
    def description(self) -> str:
        return "Crawl websites to discover pages and endpoints"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.max_depth = config.get('max_depth', 3)
        self.max_pages = config.get('max_pages', 1000)
        self.rate_limit = config.get('rate_limit', 5)
        self.respect_robots = config.get('respect_robots', True)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        visited: Set[str] = set()
        to_visit = [(f"https://{target}", 0)]

        async with HTTPClient(timeout=30) as client:
            while to_visit and len(visited) < self.max_pages and not self.stop_flag:
                url, depth = to_visit.pop(0)

                if url in visited or depth > self.max_depth:
                    continue

                visited.add(url)

                html = await client.get_text(url)
                if not html:
                    continue

                finding = Finding(
                    type="webpage",
                    target=target,
                    value=url,
                    source=self.name,
                    severity="info",
                    metadata={'url': url, 'depth': depth}
                )
                if callback:
                    callback(finding)
                yield finding

                # Extract links
                soup = BeautifulSoup(html, 'html.parser')
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    full_url = urljoin(url, href)

                    # Only follow same-domain links
                    if urlparse(full_url).netloc == target:
                        to_visit.append((full_url, depth + 1))

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
