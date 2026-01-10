"""
Container Registry Scanner - Docker Hub, ECR, GCR
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class ContainerRegistryModule(IIntelligenceModule):
    """Scan container registries for exposed images"""

    @property
    def name(self) -> str:
        return "container_registry"

    @property
    def description(self) -> str:
        return "Scan Docker Hub and public container registries"

    @property
    def category(self) -> str:
        return "Code & Secrets"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 5)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Search Docker Hub
            url = f"https://hub.docker.com/v2/search/repositories/?query={target}"

            data = await client.get_json(url)

            if data and 'results' in data:
                for repo in data['results']:
                    finding = Finding(
                        type="docker_image",
                        target=target,
                        value=repo.get('repo_name', ''),
                        source=self.name,
                        severity="info",
                        metadata={
                            'repo_name': repo.get('repo_name'),
                            'short_description': repo.get('short_description'),
                            'star_count': repo.get('star_count'),
                            'pull_count': repo.get('pull_count'),
                            'is_official': repo.get('is_official'),
                            'is_automated': repo.get('is_automated')
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
