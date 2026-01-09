"""
ASN (Autonomous System Number) Discovery
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import asyncio


class ASNDiscoveryModule(IIntelligenceModule):
    """Discover ASN and netblock information"""

    @property
    def name(self) -> str:
        return "asn_discovery"

    @property
    def description(self) -> str:
        return "ASN and netblock enumeration for BGP routing info"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 2)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Use Team Cymru IP to ASN mapping
            data = await self._query_cymru(client, target)

            if data:
                finding = Finding(
                    type="asn",
                    target=target,
                    value=f"AS{data.get('asn', 'unknown')}",
                    source=self.name,
                    severity="info",
                    metadata=data
                )
                if callback:
                    callback(finding)
                yield finding

        self.status = ModuleStatus.COMPLETED

    async def _query_cymru(self, client: HTTPClient, target: str) -> Dict[str, Any]:
        """Query Team Cymru for ASN information"""
        url = f"https://api.hackertarget.com/aslookup/?q={target}"

        try:
            text = await client.get_text(url)
            if text and not text.startswith('error'):
                parts = text.strip().split(',')
                if len(parts) >= 5:
                    return {
                        'asn': parts[0].strip('"'),
                        'ip': parts[1].strip('"'),
                        'prefix': parts[2].strip('"'),
                        'country': parts[3].strip('"'),
                        'registry': parts[4].strip('"'),
                        'allocated': parts[5].strip('"') if len(parts) > 5 else '',
                        'as_name': parts[6].strip('"') if len(parts) > 6 else ''
                    }
        except Exception:
            pass

        return {}

    def stop(self) -> None:
        self.stop_flag = True
