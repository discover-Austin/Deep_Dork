"""
Historical DNS Records
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class HistoricalDNSModule(IIntelligenceModule):
    """Query historical DNS records"""

    @property
    def name(self) -> str:
        return "historical_dns"

    @property
    def description(self) -> str:
        return "Historical DNS records via SecurityTrails/PassiveTotal"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.api_key = config.get('api_key', '')
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        # If no API key, skip
        if not self.api_key:
            self.progress.message = "No API key configured"
            self.status = ModuleStatus.COMPLETED
            return

        async with HTTPClient(timeout=30) as client:
            # Query SecurityTrails API for historical DNS
            url = f"https://api.securitytrails.com/v1/history/{target}/dns/a"
            headers = {'APIKEY': self.api_key}

            data = await client.get_json(url, headers=headers)

            if data and 'records' in data:
                for record in data['records']:
                    finding = Finding(
                        type="historical_dns",
                        target=target,
                        value=f"{record.get('type', 'A')}: {', '.join(record.get('values', []))}",
                        source=self.name,
                        severity="info",
                        metadata={
                            'type': record.get('type'),
                            'values': record.get('values', []),
                            'first_seen': record.get('first_seen'),
                            'last_seen': record.get('last_seen')
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
