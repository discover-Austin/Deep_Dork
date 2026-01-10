"""
Serverless Function Discovery
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class ServerlessModule(IIntelligenceModule):
    """Discover Lambda, Azure Functions, Cloud Functions"""

    @property
    def name(self) -> str:
        return "serverless_discovery"

    @property
    def description(self) -> str:
        return "Serverless function discovery (Lambda, Azure Functions, etc.)"

    @property
    def category(self) -> str:
        return "Cloud Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 5)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        # Look for common serverless endpoint patterns
        common_paths = [
            '/.netlify/functions/',
            '/.vercel/functions/',
            '/api/',
            '/lambda/',
            '/function/',
        ]

        async with HTTPClient(timeout=10) as client:
            for path in common_paths:
                if self.stop_flag:
                    break

                url = f"https://{target}{path}"
                response = await client.get(url)

                if response and response.status in [200, 403, 404]:
                    finding = Finding(
                        type="serverless",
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
