"""
IP Geolocation Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class IPGeolocationModule(IIntelligenceModule):
    """IP geolocation lookups"""

    @property
    def name(self) -> str:
        return "ip_geolocation"

    @property
    def description(self) -> str:
        return "IP geolocation using free APIs"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Use ip-api.com (free, no key required)
            url = f"http://ip-api.com/json/{target}"

            data = await client.get_json(url)

            if data and data.get('status') == 'success':
                finding = Finding(
                    type="geolocation",
                    target=target,
                    value=f"{data.get('city', '')}, {data.get('country', '')}",
                    source=self.name,
                    severity="info",
                    metadata={
                        'country': data.get('country'),
                        'country_code': data.get('countryCode'),
                        'region': data.get('regionName'),
                        'city': data.get('city'),
                        'zip': data.get('zip'),
                        'lat': data.get('lat'),
                        'lon': data.get('lon'),
                        'timezone': data.get('timezone'),
                        'isp': data.get('isp'),
                        'org': data.get('org'),
                        'as': data.get('as')
                    }
                )
                if callback:
                    callback(finding)
                yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
