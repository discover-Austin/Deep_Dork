"""
GitLab Search Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class GitLabSearchModule(IIntelligenceModule):
    """GitLab code search"""

    @property
    def name(self) -> str:
        return "gitlab_search"

    @property
    def description(self) -> str:
        return "GitLab code search for exposed data"

    @property
    def category(self) -> str:
        return "Code & Secrets"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_key = config.get('api_key', '')
        self.rate_limit = config.get('rate_limit', 10)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        if not self.api_key:
            self.status = ModuleStatus.COMPLETED
            return

        async with HTTPClient(timeout=30) as client:
            url = "https://gitlab.com/api/v4/search"
            headers = {'PRIVATE-TOKEN': self.api_key}
            params = {'scope': 'blobs', 'search': target}

            data = await client.get_json(url, headers=headers, params=params)

            if data:
                for item in data:
                    finding = Finding(
                        type="gitlab_code",
                        target=target,
                        value=item.get('filename', ''),
                        source=self.name,
                        severity="high",
                        metadata={
                            'project_id': item.get('project_id'),
                            'filename': item.get('filename'),
                            'path': item.get('path'),
                            'data': item.get('data', '')[:500]
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
