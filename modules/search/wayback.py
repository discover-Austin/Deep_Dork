"""
Wayback Machine - Internet Archive temporal analysis
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio
from datetime import datetime
import re


class WaybackModule(IIntelligenceModule):
    """Wayback Machine for historical URL discovery"""

    @property
    def name(self) -> str:
        return "wayback"

    @property
    def description(self) -> str:
        return "Internet Archive Wayback Machine for historical snapshots"

    @property
    def category(self) -> str:
        return "Search Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.max_snapshots = config.get('max_snapshots', 1000)
        self.rate_limit = config.get('rate_limit', 3)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False
        self.progress.status = ModuleStatus.RUNNING

        async with HTTPClient(timeout=30) as client:
            # Get all URLs from Wayback Machine
            urls = await self._get_wayback_urls(client, target)

            self.progress.total = len(urls)
            self.progress.current = 0

            unique_urls = set()
            for url in urls:
                if self.stop_flag:
                    break

                self.progress.current += 1

                # Skip duplicates
                if url in unique_urls:
                    continue
                unique_urls.add(url)

                finding = Finding(
                    type="wayback_url",
                    target=target,
                    value=url,
                    source=self.name,
                    severity="info",
                    metadata={
                        'endpoints_found': self._extract_endpoints(url)
                    }
                )

                if callback:
                    callback(finding)
                yield finding

        self.status = ModuleStatus.COMPLETED
        self.progress.status = ModuleStatus.COMPLETED

    async def _get_wayback_urls(self, client: HTTPClient, domain: str) -> list:
        """
        Get all URLs from Wayback Machine CDX API

        Args:
            client: HTTP client
            domain: Domain to search

        Returns:
            List of URLs
        """
        url = "https://web.archive.org/cdx/search/cdx"
        params = {
            'url': f'{domain}/*',
            'output': 'json',
            'fl': 'original',
            'collapse': 'urlkey',
            'limit': self.max_snapshots
        }

        try:
            data = await client.get_json(url, params=params)
            if data and len(data) > 1:
                # First row is headers, rest are URLs
                return [row[0] for row in data[1:]]
        except Exception:
            pass

        return []

    def _extract_endpoints(self, url: str) -> list:
        """Extract API-like endpoints from URL"""
        endpoints = []

        # Match patterns like /api/*, /v1/*, etc.
        patterns = [
            r'/api/[\w-]+',
            r'/v\d+/[\w-]+',
            r'/rest/[\w-]+',
            r'/graphql',
            r'/webhook',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, url, re.IGNORECASE)
            endpoints.extend(matches)

        return list(set(endpoints))

    def stop(self) -> None:
        self.stop_flag = True
        self.status = ModuleStatus.STOPPED
