"""
ZoomEye Integration - China-focused infrastructure search
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class ZoomEyeModule(IIntelligenceModule):
    """ZoomEye search engine integration"""

    @property
    def name(self) -> str:
        return "zoomeye"

    @property
    def description(self) -> str:
        return "ZoomEye infrastructure search (China-focused)"

    @property
    def category(self) -> str:
        return "Search Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_key = config.get('api_key', '')
        self.rate_limit = config.get('rate_limit', 1)
        return bool(self.api_key)

    def get_required_config(self) -> list:
        return ['api_key']

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        if not self.api_key:
            return

        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Search web
            async for finding in self._search_web(client, target, callback):
                yield finding

            # Search host
            async for finding in self._search_host(client, target, callback):
                yield finding

        self.status = ModuleStatus.COMPLETED

    async def _search_web(self, client: HTTPClient, target: str, callback):
        """Search ZoomEye web database"""
        url = "https://api.zoomeye.org/web/search"
        headers = {'API-KEY': self.api_key}
        params = {'query': f'site:{target}', 'page': 1}

        data = await client.get_json(url, headers=headers, params=params)

        if data and 'matches' in data:
            for match in data['matches']:
                finding = Finding(
                    type="zoomeye_web",
                    target=target,
                    value=match.get('site', ''),
                    source=self.name,
                    severity="info",
                    metadata={
                        'title': match.get('title', ''),
                        'ip': match.get('ip', []),
                        'headers': match.get('headers', {}),
                        'webapp': match.get('webapp', [])
                    }
                )

                if callback:
                    callback(finding)
                yield finding

        await asyncio.sleep(1.0 / self.rate_limit)

    async def _search_host(self, client: HTTPClient, target: str, callback):
        """Search ZoomEye host database"""
        url = "https://api.zoomeye.org/host/search"
        headers = {'API-KEY': self.api_key}
        params = {'query': target, 'page': 1}

        data = await client.get_json(url, headers=headers, params=params)

        if data and 'matches' in data:
            for match in data['matches']:
                finding = Finding(
                    type="zoomeye_host",
                    target=target,
                    value=match.get('ip', ''),
                    source=self.name,
                    severity="info",
                    metadata={
                        'portinfo': match.get('portinfo', {}),
                        'protocol': match.get('protocol', {}),
                        'geoinfo': match.get('geoinfo', {})
                    }
                )

                if callback:
                    callback(finding)
                yield finding

        await asyncio.sleep(1.0 / self.rate_limit)

    def stop(self) -> None:
        self.stop_flag = True
