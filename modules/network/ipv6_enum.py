"""
IPv6 Enumeration Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.dns_resolver import DNSResolver


class IPv6EnumModule(IIntelligenceModule):
    """IPv6 address enumeration"""

    @property
    def name(self) -> str:
        return "ipv6_enum"

    @property
    def description(self) -> str:
        return "Enumerate IPv6 addresses (AAAA records)"

    @property
    def category(self) -> str:
        return "Network Mapping"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        dns = DNSResolver()
        ipv6_addrs = await dns.resolve_aaaa(target)

        for addr in ipv6_addrs:
            finding = Finding(
                type="ipv6",
                target=target,
                value=addr,
                source=self.name,
                severity="info",
                metadata={'ipv6_address': addr}
            )
            if callback:
                callback(finding)
            yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
