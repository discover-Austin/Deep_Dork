"""
Port Scanner Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
import asyncio
import socket


class PortScannerModule(IIntelligenceModule):
    """TCP/UDP port scanning"""

    @property
    def name(self) -> str:
        return "port_scanner"

    @property
    def description(self) -> str:
        return "Network port scanning (TCP/UDP)"

    @property
    def category(self) -> str:
        return "Network Mapping"

    COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080, 8443]

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.top_ports = config.get('top_ports', 1000)
        self.rate_limit = config.get('rate_limit', 100)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        for port in self.COMMON_PORTS:
            if self.stop_flag:
                break

            if await self._is_port_open(target, port):
                finding = Finding(
                    type="open_port",
                    target=target,
                    value=f"{port}/tcp",
                    source=self.name,
                    severity="medium",
                    metadata={'port': port, 'protocol': 'tcp'}
                )
                if callback:
                    callback(finding)
                yield finding

        self.status = ModuleStatus.COMPLETED

    async def _is_port_open(self, host: str, port: int, timeout: float = 1.0) -> bool:
        """Check if port is open"""
        try:
            _, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=timeout
            )
            writer.close()
            await writer.wait_closed()
            return True
        except:
            return False

    def stop(self) -> None:
        self.stop_flag = True
