"""
DNS Record Enumeration - All record types
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.dns_resolver import DNSResolver
import asyncio


class DNSRecordsModule(IIntelligenceModule):
    """Enumerate all DNS record types"""

    @property
    def name(self) -> str:
        return "dns_records"

    @property
    def description(self) -> str:
        return "Enumerate all DNS record types (A, AAAA, MX, TXT, etc.)"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.record_types = config.get('record_types', ['A', 'AAAA', 'CNAME', 'MX', 'NS', 'TXT', 'SOA'])
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        dns = DNSResolver()

        for record_type in self.record_types:
            if self.stop_flag:
                break

            try:
                if record_type == 'A':
                    records = await dns.resolve_a(target)
                    for ip in records:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {ip}",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'value': ip}
                        )
                        if callback:
                            callback(finding)
                        yield finding

                elif record_type == 'AAAA':
                    records = await dns.resolve_aaaa(target)
                    for ip in records:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {ip}",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'value': ip}
                        )
                        if callback:
                            callback(finding)
                        yield finding

                elif record_type == 'MX':
                    records = await dns.resolve_mx(target)
                    for mx in records:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {mx['host']} (priority: {mx['priority']})",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'mx': mx}
                        )
                        if callback:
                            callback(finding)
                        yield finding

                elif record_type == 'TXT':
                    records = await dns.resolve_txt(target)
                    for txt in records:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {txt}",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'value': txt}
                        )
                        if callback:
                            callback(finding)
                        yield finding

                elif record_type == 'NS':
                    records = await dns.resolve_ns(target)
                    for ns in records:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {ns}",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'value': ns}
                        )
                        if callback:
                            callback(finding)
                        yield finding

                elif record_type == 'SOA':
                    soa = await dns.resolve_soa(target)
                    if soa:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {soa['mname']}",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'soa': soa}
                        )
                        if callback:
                            callback(finding)
                        yield finding

                elif record_type == 'CNAME':
                    cname = await dns.resolve_cname(target)
                    if cname:
                        finding = Finding(
                            type="dns_record",
                            target=target,
                            value=f"{record_type}: {cname}",
                            source=self.name,
                            severity="info",
                            metadata={'record_type': record_type, 'value': cname}
                        )
                        if callback:
                            callback(finding)
                        yield finding

            except Exception as e:
                continue

            await asyncio.sleep(0.1)

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
