"""
DNS Zone Transfer (AXFR) Attempt
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
import dns.zone
import dns.query
import dns.resolver
import asyncio


class ZoneTransferModule(IIntelligenceModule):
    """Attempt DNS zone transfer (AXFR)"""

    @property
    def name(self) -> str:
        return "dns_zone_transfer"

    @property
    def description(self) -> str:
        return "Attempt DNS zone transfer (AXFR) - tests for misconfiguration"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        loop = asyncio.get_event_loop()

        try:
            # Get nameservers for domain
            resolver = dns.resolver.Resolver()
            ns_answer = await loop.run_in_executor(None, resolver.resolve, target, 'NS')

            for ns in ns_answer:
                if self.stop_flag:
                    break

                ns_name = str(ns.target).rstrip('.')

                try:
                    # Attempt zone transfer
                    zone = await loop.run_in_executor(
                        None,
                        dns.zone.from_xfr,
                        dns.query.xfr(ns_name, target, timeout=10)
                    )

                    if zone:
                        # Zone transfer successful! This is a security issue
                        finding = Finding(
                            type="zone_transfer",
                            target=target,
                            value=f"AXFR successful from {ns_name}",
                            source=self.name,
                            severity="high",
                            metadata={
                                'nameserver': ns_name,
                                'vulnerability': 'DNS Zone Transfer allowed',
                                'records_count': len(zone.nodes)
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding

                        # Extract records
                        for name, node in zone.nodes.items():
                            record_name = str(name)
                            finding = Finding(
                                type="zone_record",
                                target=target,
                                value=record_name,
                                source=self.name,
                                severity="medium",
                                metadata={'nameserver': ns_name, 'record': record_name}
                            )
                            if callback:
                                callback(finding)
                            yield finding

                except Exception:
                    # Zone transfer failed (expected)
                    pass

        except Exception:
            pass

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
