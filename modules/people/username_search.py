"""
Username Search Across Platforms
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class UsernameSearchModule(IIntelligenceModule):
    """Search for username across 300+ platforms"""

    @property
    def name(self) -> str:
        return "username_search"

    @property
    def description(self) -> str:
        return "Search username across social media and platforms"

    @property
    def category(self) -> str:
        return "People & Social"

    PLATFORMS = {
        'GitHub': 'https://github.com/{}',
        'Twitter': 'https://twitter.com/{}',
        'Instagram': 'https://instagram.com/{}',
        'Reddit': 'https://reddit.com/user/{}',
        'Medium': 'https://medium.com/@{}',
        'Facebook': 'https://facebook.com/{}',
    }

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 10)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Note: target should be a username
        """
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=10) as client:
            for platform, url_template in self.PLATFORMS.items():
                if self.stop_flag:
                    break

                url = url_template.format(target)
                response = await client.head(url)

                if response and response.status == 200:
                    finding = Finding(
                        type="username",
                        target=target,
                        value=platform,
                        source=self.name,
                        severity="info",
                        metadata={
                            'platform': platform,
                            'url': url,
                            'username': target
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
