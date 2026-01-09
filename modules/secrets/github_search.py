"""
GitHub Code Search Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class GitHubSearchModule(IIntelligenceModule):
    """GitHub code search with advanced queries"""

    @property
    def name(self) -> str:
        return "github_search"

    @property
    def description(self) -> str:
        return "GitHub code search for exposed secrets and sensitive data"

    @property
    def category(self) -> str:
        return "Code & Secrets"

    # Search queries for common secrets
    SEARCH_QUERIES = [
        'org:{target} password',
        'org:{target} api_key OR apikey',
        'org:{target} secret',
        'org:{target} token',
        'org:{target} aws_access_key_id',
        'org:{target} private_key',
        'org:{target} db_password',
        '{target} extension:env',
        '{target} filename:.npmrc',
        '{target} filename:credentials',
        '{target} AKIA',  # AWS keys start with AKIA
    ]

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_key = config.get('api_key', '')
        self.rate_limit = config.get('rate_limit', 10)
        self.max_results = config.get('max_results', 1000)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        if not self.api_key:
            self.progress.message = "No API key configured"
            self.status = ModuleStatus.COMPLETED
            return

        async with HTTPClient(timeout=30) as client:
            for query_template in self.SEARCH_QUERIES:
                if self.stop_flag:
                    break

                query = query_template.format(target=target)

                # GitHub API search
                url = "https://api.github.com/search/code"
                headers = {
                    'Authorization': f'token {self.api_key}',
                    'Accept': 'application/vnd.github.v3+json'
                }
                params = {'q': query, 'per_page': 100}

                data = await client.get_json(url, headers=headers, params=params)

                if data and 'items' in data:
                    for item in data['items']:
                        finding = Finding(
                            type="github_code",
                            target=target,
                            value=item.get('path', ''),
                            source=self.name,
                            severity="high",
                            metadata={
                                'repository': item.get('repository', {}).get('full_name', ''),
                                'path': item.get('path', ''),
                                'url': item.get('html_url', ''),
                                'query': query,
                                'sha': item.get('sha', '')
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
