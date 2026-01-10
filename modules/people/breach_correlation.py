"""
Breach Correlation Module - HaveIBeenPwned
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class BreachCorrelationModule(IIntelligenceModule):
    """Check emails against breach databases"""

    @property
    def name(self) -> str:
        return "breach_correlation"

    @property
    def description(self) -> str:
        return "Check emails against HaveIBeenPwned and Dehashed"

    @property
    def category(self) -> str:
        return "People & Social"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_key = config.get('api_key', '')
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Note: target should be an email address
        """
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{target}"
            headers = {'hibp-api-key': self.api_key} if self.api_key else {}

            data = await client.get_json(url, headers=headers)

            if data:
                for breach in data:
                    finding = Finding(
                        type="breach",
                        target=target,
                        value=breach.get('Name', ''),
                        source=self.name,
                        severity="high",
                        metadata={
                            'breach_name': breach.get('Name'),
                            'breach_date': breach.get('BreachDate'),
                            'exposed_data': breach.get('DataClasses', []),
                            'pwn_count': breach.get('PwnCount')
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
