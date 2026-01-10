"""
Email Enumeration Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class EmailEnumModule(IIntelligenceModule):
    """Email address enumeration"""

    @property
    def name(self) -> str:
        return "email_enum"

    @property
    def description(self) -> str:
        return "Enumerate email addresses via Hunter.io and pattern generation"

    @property
    def category(self) -> str:
        return "People & Social"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_key = config.get('api_key', '')
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        if self.api_key:
            async with HTTPClient(timeout=30) as client:
                url = f"https://api.hunter.io/v2/domain-search?domain={target}&api_key={self.api_key}"
                data = await client.get_json(url)

                if data and 'data' in data and 'emails' in data['data']:
                    for email_data in data['data']['emails']:
                        finding = Finding(
                            type="email",
                            target=target,
                            value=email_data.get('value', ''),
                            source=self.name,
                            severity="info",
                            metadata={
                                'email': email_data.get('value'),
                                'first_name': email_data.get('first_name'),
                                'last_name': email_data.get('last_name'),
                                'position': email_data.get('position'),
                                'confidence': email_data.get('confidence')
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
