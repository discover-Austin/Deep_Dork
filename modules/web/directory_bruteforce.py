"""
Directory Bruteforce Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class DirectoryBruteforceModule(IIntelligenceModule):
    """Bruteforce common directories"""

    @property
    def name(self) -> str:
        return "directory_bruteforce"

    @property
    def description(self) -> str:
        return "Bruteforce common directory paths"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    COMMON_DIRS = [
        'admin', 'login', 'dashboard', 'api', 'backup', 'config',
        'uploads', 'files', 'download', 'test', 'dev', 'staging',
        '.git', '.env', '.ssh', 'private', 'secret', 'keys'
    ]

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 20)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=10) as client:
            for directory in self.COMMON_DIRS:
                if self.stop_flag:
                    break

                url = f"https://{target}/{directory}"
                response = await client.head(url)

                if response and response.status in [200, 301, 302, 403]:
                    severity = "high" if response.status == 200 else "medium"

                    finding = Finding(
                        type="directory",
                        target=target,
                        value=f"/{directory}",
                        source=self.name,
                        severity=severity,
                        metadata={
                            'path': f"/{directory}",
                            'url': url,
                            'status_code': response.status
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
