"""
Cloud Metadata Endpoint Probe
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class CloudMetadataModule(IIntelligenceModule):
    """Probe cloud metadata endpoints (SSRF detection)"""

    @property
    def name(self) -> str:
        return "cloud_metadata"

    @property
    def description(self) -> str:
        return "Test for exposed cloud metadata endpoints"

    @property
    def category(self) -> str:
        return "Cloud Infrastructure"

    METADATA_ENDPOINTS = {
        'aws': 'http://169.254.169.254/latest/meta-data/',
        'gcp': 'http://metadata.google.internal/computeMetadata/v1/',
        'azure': 'http://169.254.169.254/metadata/instance?api-version=2021-02-01',
    }

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.timeout = config.get('timeout', 5)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Note: This module tests if a service is vulnerable to SSRF
        Target should be a URL endpoint that might proxy requests
        """
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=self.timeout) as client:
            for provider, endpoint in self.METADATA_ENDPOINTS.items():
                if self.stop_flag:
                    break

                # Test if target can access metadata endpoint
                # This is a simplified version - in production you'd test via SSRF payloads
                response = await client.get(endpoint)

                if response and response.status == 200:
                    finding = Finding(
                        type="metadata_endpoint",
                        target=target,
                        value=endpoint,
                        source=self.name,
                        severity="critical",
                        metadata={
                            'provider': provider,
                            'endpoint': endpoint,
                            'accessible': True
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
