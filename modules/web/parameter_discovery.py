"""
Parameter Discovery Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
from bs4 import BeautifulSoup


class ParameterDiscoveryModule(IIntelligenceModule):
    """Discover hidden parameters in forms and APIs"""

    @property
    def name(self) -> str:
        return "parameter_discovery"

    @property
    def description(self) -> str:
        return "Discover hidden form fields and API parameters"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            url = f"https://{target}"
            html = await client.get_text(url)

            if html:
                soup = BeautifulSoup(html, 'html.parser')

                # Find all form inputs
                for form in soup.find_all('form'):
                    for input_field in form.find_all(['input', 'textarea', 'select']):
                        name = input_field.get('name', '')
                        field_type = input_field.get('type', 'text')

                        if name:
                            finding = Finding(
                                type="form_parameter",
                                target=target,
                                value=name,
                                source=self.name,
                                severity="info",
                                metadata={
                                    'parameter_name': name,
                                    'field_type': field_type,
                                    'form_action': form.get('action', '')
                                }
                            )
                            if callback:
                                callback(finding)
                            yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
