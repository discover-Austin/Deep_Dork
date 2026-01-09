"""
API Endpoint Discovery
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import re


class APIDiscoveryModule(IIntelligenceModule):
    """Discover API endpoints"""

    @property
    def name(self) -> str:
        return "api_discovery"

    @property
    def description(self) -> str:
        return "Discover REST/GraphQL API endpoints"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        # Common API paths
        api_paths = [
            '/api',
            '/api/v1',
            '/api/v2',
            '/rest',
            '/graphql',
            '/v1',
            '/v2',
            '/swagger.json',
            '/openapi.json',
            '/api-docs',
        ]

        async with HTTPClient(timeout=10) as client:
            for path in api_paths:
                if self.stop_flag:
                    break

                url = f"https://{target}{path}"
                response = await client.get(url)

                if response and response.status in [200, 301, 302]:
                    finding = Finding(
                        type="api_endpoint",
                        target=target,
                        value=path,
                        source=self.name,
                        severity="info",
                        metadata={
                            'path': path,
                            'url': url,
                            'status_code': response.status
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
