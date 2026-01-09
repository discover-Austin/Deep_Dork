"""
Reverse DNS Lookup Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.dns_resolver import DNSResolver
import ipaddress
import asyncio


class ReverseDNSModule(IIntelligenceModule):
    """Reverse DNS (PTR) lookups"""

    @property
    def name(self) -> str:
        return "reverse_dns"

    @property
    def description(self) -> str:
        return "Reverse DNS (PTR) lookups for IP addresses"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 5)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        dns = DNSResolver()

        # If target is IP, do reverse lookup
        if self._is_ip(target):
            ptr = await dns.resolve_ptr(target)
            if ptr:
                finding = Finding(
                    type="reverse_dns",
                    target=target,
                    value=ptr,
                    source=self.name,
                    severity="info",
                    metadata={'ip': target, 'hostname': ptr}
                )
                if callback:
                    callback(finding)
                yield finding
        else:
            # Resolve domain to IPs first, then reverse lookup
            ips = await dns.resolve_a(target)
            for ip in ips:
                if self.stop_flag:
                    break

                ptr = await dns.resolve_ptr(ip)
                if ptr:
                    finding = Finding(
                        type="reverse_dns",
                        target=target,
                        value=ptr,
                        source=self.name,
                        severity="info",
                        metadata={'ip': ip, 'hostname': ptr}
                    )
                    if callback:
                        callback(finding)
                    yield finding

                await asyncio.sleep(1.0 / self.rate_limit)

        self.status = ModuleStatus.COMPLETED

    def _is_ip(self, target: str) -> bool:
        """Check if target is an IP address"""
        try:
            ipaddress.ip_address(target)
            return True
        except ValueError:
            return False

    def stop(self) -> None:
        self.stop_flag = True
