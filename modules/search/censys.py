"""
Censys Search Integration
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio
import base64


class CensysModule(IIntelligenceModule):
    """Censys API for certificate and host data"""

    @property
    def name(self) -> str:
        return "censys"

    @property
    def description(self) -> str:
        return "Censys certificate and host intelligence"

    @property
    def category(self) -> str:
        return "Search Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_id = config.get('api_id', '')
        self.api_secret = config.get('api_secret', '')
        self.rate_limit = config.get('rate_limit', 0.5)
        return bool(self.api_id and self.api_secret)

    def get_required_config(self) -> list:
        return ['api_id', 'api_secret']

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        if not (self.api_id and self.api_secret):
            return

        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Search certificates
            async for finding in self._search_certificates(client, target, callback):
                yield finding

            # Search hosts
            async for finding in self._search_hosts(client, target, callback):
                yield finding

        self.status = ModuleStatus.COMPLETED

    async def _search_certificates(self, client: HTTPClient, target: str, callback):
        """Search Censys certificates"""
        url = "https://search.censys.io/api/v2/certificates/search"

        # Create basic auth header
        auth_str = f"{self.api_id}:{self.api_secret}"
        auth_bytes = auth_str.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')

        headers = {
            'Authorization': f'Basic {auth_b64}'
        }

        params = {
            'q': f'names: {target}',
            'per_page': 100
        }

        data = await client.get_json(url, headers=headers, params=params)

        if data and 'result' in data:
            for cert in data['result'].get('hits', []):
                finding = Finding(
                    type="censys_certificate",
                    target=target,
                    value=cert.get('fingerprint_sha256', ''),
                    source=self.name,
                    severity="info",
                    metadata={
                        'names': cert.get('names', []),
                        'issuer': cert.get('issuer', {}),
                        'validity': cert.get('validity', {}),
                    }
                )

                if callback:
                    callback(finding)
                yield finding

        await asyncio.sleep(1.0 / self.rate_limit)

    async def _search_hosts(self, client: HTTPClient, target: str, callback):
        """Search Censys hosts"""
        url = "https://search.censys.io/api/v2/hosts/search"

        auth_str = f"{self.api_id}:{self.api_secret}"
        auth_bytes = auth_str.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')

        headers = {
            'Authorization': f'Basic {auth_b64}'
        }

        params = {
            'q': target,
            'per_page': 100
        }

        data = await client.get_json(url, headers=headers, params=params)

        if data and 'result' in data:
            for host in data['result'].get('hits', []):
                finding = Finding(
                    type="censys_host",
                    target=target,
                    value=host.get('ip', ''),
                    source=self.name,
                    severity="info",
                    metadata={
                        'services': host.get('services', []),
                        'location': host.get('location', {}),
                        'autonomous_system': host.get('autonomous_system', {})
                    }
                )

                if callback:
                    callback(finding)
                yield finding

        await asyncio.sleep(1.0 / self.rate_limit)

    def stop(self) -> None:
        self.stop_flag = True
