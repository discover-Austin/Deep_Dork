"""
GCP Bucket Finder
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class GCPBucketModule(IIntelligenceModule):
    """Google Cloud Storage bucket enumeration"""

    @property
    def name(self) -> str:
        return "gcp_bucket"

    @property
    def description(self) -> str:
        return "Google Cloud Storage bucket discovery"

    @property
    def category(self) -> str:
        return "Cloud Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 10)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        bucket_names = self._generate_bucket_names(target)

        async with HTTPClient(timeout=10) as client:
            for bucket in bucket_names:
                if self.stop_flag:
                    break

                url = f"https://storage.googleapis.com/{bucket}"
                response = await client.head(url)

                if response and response.status in [200, 403]:
                    finding = Finding(
                        type="gcp_bucket",
                        target=target,
                        value=bucket,
                        source=self.name,
                        severity="high" if response.status == 200 else "medium",
                        metadata={
                            'bucket_name': bucket,
                            'url': url,
                            'status_code': response.status,
                            'public_access': response.status == 200
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def _generate_bucket_names(self, target: str) -> list:
        """Generate GCS bucket name variations"""
        target_clean = target.replace('_', '-')

        return [
            target_clean,
            f"{target_clean}-prod",
            f"{target_clean}-dev",
            f"{target_clean}-backup",
            f"{target_clean}-data",
        ]

    def stop(self) -> None:
        self.stop_flag = True
