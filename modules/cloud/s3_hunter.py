"""
S3 Bucket Hunter - AWS S3 enumeration
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class S3HunterModule(IIntelligenceModule):
    """AWS S3 bucket enumeration and testing"""

    @property
    def name(self) -> str:
        return "s3_hunter"

    @property
    def description(self) -> str:
        return "AWS S3 bucket discovery and permission testing"

    @property
    def category(self) -> str:
        return "Cloud Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.test_permissions = config.get('test_permissions', False)
        self.rate_limit = config.get('rate_limit', 10)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        # Generate common bucket name variations
        bucket_names = self._generate_bucket_names(target)

        async with HTTPClient(timeout=10) as client:
            for bucket in bucket_names:
                if self.stop_flag:
                    break

                # Try multiple S3 endpoints
                urls = [
                    f"https://{bucket}.s3.amazonaws.com",
                    f"https://s3.amazonaws.com/{bucket}"
                ]

                for url in urls:
                    response = await client.head(url)

                    if response and response.status in [200, 403]:
                        severity = "high" if response.status == 200 else "medium"

                        finding = Finding(
                            type="s3_bucket",
                            target=target,
                            value=bucket,
                            source=self.name,
                            severity=severity,
                            metadata={
                                'bucket_name': bucket,
                                'url': url,
                                'status_code': response.status,
                                'public_access': response.status == 200,
                                'headers': dict(response.headers)
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding
                        break

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def _generate_bucket_names(self, target: str) -> list:
        """Generate common S3 bucket name variations"""
        target_clean = target.replace('.', '-').replace('_', '-')

        variations = [
            target_clean,
            f"{target_clean}-prod",
            f"{target_clean}-dev",
            f"{target_clean}-staging",
            f"{target_clean}-backup",
            f"{target_clean}-logs",
            f"{target_clean}-assets",
            f"{target_clean}-public",
            f"{target_clean}-private",
            f"{target_clean}-data",
        ]

        return variations

    def stop(self) -> None:
        self.stop_flag = True
