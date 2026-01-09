"""
Robots.txt Harvester
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class RobotsHarvesterModule(IIntelligenceModule):
    """Extract disallowed paths from robots.txt"""

    @property
    def name(self) -> str:
        return "robots_harvester"

    @property
    def description(self) -> str:
        return "Extract disallowed paths from robots.txt"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=10) as client:
            url = f"https://{target}/robots.txt"
            text = await client.get_text(url)

            if text:
                for line in text.split('\n'):
                    line = line.strip()

                    if line.startswith('Disallow:') or line.startswith('Allow:'):
                        path = line.split(':', 1)[1].strip()

                        if path:
                            finding = Finding(
                                type="robots_path",
                                target=target,
                                value=path,
                                source=self.name,
                                severity="info",
                                metadata={
                                    'path': path,
                                    'directive': 'Disallow' if 'Disallow' in line else 'Allow'
                                }
                            )
                            if callback:
                                callback(finding)
                            yield finding

                    elif line.startswith('Sitemap:'):
                        sitemap = line.split(':', 1)[1].strip()
                        finding = Finding(
                            type="sitemap",
                            target=target,
                            value=sitemap,
                            source=self.name,
                            severity="info",
                            metadata={'sitemap_url': sitemap}
                        )
                        if callback:
                            callback(finding)
                        yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
