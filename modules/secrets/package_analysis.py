"""
Package Analysis Module - NPM/PyPI
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class PackageAnalysisModule(IIntelligenceModule):
    """Analyze packages in NPM/PyPI registries"""

    @property
    def name(self) -> str:
        return "package_analysis"

    @property
    def description(self) -> str:
        return "Analyze NPM/PyPI packages for security issues"

    @property
    def category(self) -> str:
        return "Code & Secrets"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.registries = config.get('registries', ['npm', 'pypi'])
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Search NPM registry
            if 'npm' in self.registries:
                url = f"https://registry.npmjs.org/-/v1/search?text={target}"
                data = await client.get_json(url)

                if data and 'objects' in data:
                    for obj in data['objects']:
                        package = obj.get('package', {})
                        finding = Finding(
                            type="npm_package",
                            target=target,
                            value=package.get('name', ''),
                            source=self.name,
                            severity="info",
                            metadata={
                                'name': package.get('name'),
                                'version': package.get('version'),
                                'description': package.get('description'),
                                'maintainers': package.get('maintainers', [])
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding

            # Search PyPI
            if 'pypi' in self.registries:
                url = f"https://pypi.org/pypi/{target}/json"
                data = await client.get_json(url)

                if data:
                    info = data.get('info', {})
                    finding = Finding(
                        type="pypi_package",
                        target=target,
                        value=info.get('name', ''),
                        source=self.name,
                        severity="info",
                        metadata={
                            'name': info.get('name'),
                            'version': info.get('version'),
                            'description': info.get('summary'),
                            'author': info.get('author')
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
