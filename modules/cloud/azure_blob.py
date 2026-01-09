"""
Azure Blob Storage Scanner
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class AzureBlobModule(IIntelligenceModule):
    """Azure Blob Storage enumeration"""

    @property
    def name(self) -> str:
        return "azure_blob"

    @property
    def description(self) -> str:
        return "Azure Blob Storage account discovery"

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

        account_names = self._generate_account_names(target)

        async with HTTPClient(timeout=10) as client:
            for account in account_names:
                if self.stop_flag:
                    break

                url = f"https://{account}.blob.core.windows.net"
                response = await client.head(url)

                if response and response.status in [200, 400, 403]:
                    finding = Finding(
                        type="azure_storage",
                        target=target,
                        value=account,
                        source=self.name,
                        severity="medium",
                        metadata={
                            'account_name': account,
                            'url': url,
                            'status_code': response.status
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def _generate_account_names(self, target: str) -> list:
        """Generate Azure storage account name variations"""
        target_clean = target.replace('.', '').replace('-', '').replace('_', '')[:24]

        return [
            target_clean,
            f"{target_clean}prod",
            f"{target_clean}dev",
            f"{target_clean}data",
        ]

    def stop(self) -> None:
        self.stop_flag = True
