"""
Shodan Scanner Integration
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class ShodanModule(IIntelligenceModule):
    """Shodan API integration for infrastructure intelligence"""

    @property
    def name(self) -> str:
        return "shodan"

    @property
    def description(self) -> str:
        return "Shodan search for exposed infrastructure and services"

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
            self.status = ModuleStatus.ERROR
            self.progress.message = "API key not configured"
            return

        self.status = ModuleStatus.RUNNING
        self.stop_flag = False
        self.progress.status = ModuleStatus.RUNNING

        async with HTTPClient(timeout=30) as client:
            # Search Shodan for the target
            await self._search_host(client, target, callback)

        self.status = ModuleStatus.COMPLETED
        self.progress.status = ModuleStatus.COMPLETED

    async def _search_host(self, client: HTTPClient, target: str, callback: Optional[Callable]):
        """Search Shodan for a host"""
        url = f"https://api.shodan.io/shodan/host/{target}"
        params = {'key': self.api_key}

        data = await client.get_json(url, params=params)

        if not data:
            return

        # Extract information from Shodan response
        for service in data.get('data', []):
            finding = Finding(
                type="shodan_service",
                target=target,
                value=f"{service.get('port', 'unknown')}/{service.get('transport', 'tcp')}",
                source=self.name,
                severity="medium",
                metadata={
                    'port': service.get('port'),
                    'transport': service.get('transport'),
                    'product': service.get('product', ''),
                    'version': service.get('version', ''),
                    'banner': service.get('data', '')[:500],  # Truncate banner
                    'org': data.get('org', ''),
                    'isp': data.get('isp', ''),
                    'asn': data.get('asn', ''),
                    'country': data.get('country_name', ''),
                    'city': data.get('city', ''),
                    'hostnames': data.get('hostnames', []),
                    'domains': data.get('domains', []),
                    'tags': data.get('tags', []),
                    'vulns': service.get('vulns', [])
                }
            )

            # Increase severity if vulnerabilities found
            if service.get('vulns'):
                finding.severity = "high"

            if callback:
                callback(finding)
            yield finding

        await asyncio.sleep(1.0 / self.rate_limit)

    def stop(self) -> None:
        self.stop_flag = True
        self.status = ModuleStatus.STOPPED
