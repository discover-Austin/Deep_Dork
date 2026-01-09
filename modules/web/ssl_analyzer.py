"""
SSL/TLS Analysis Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
import ssl
import socket
import asyncio


class SSLAnalyzerModule(IIntelligenceModule):
    """SSL/TLS certificate and configuration analysis"""

    @property
    def name(self) -> str:
        return "ssl_analyzer"

    @property
    def description(self) -> str:
        return "Analyze SSL/TLS certificates and configuration"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        loop = asyncio.get_event_loop()

        try:
            # Get SSL certificate
            cert = await loop.run_in_executor(None, self._get_cert, target)

            if cert:
                finding = Finding(
                    type="ssl_certificate",
                    target=target,
                    value=cert.get('subject', ''),
                    source=self.name,
                    severity="info",
                    metadata={
                        'subject': cert.get('subject'),
                        'issuer': cert.get('issuer'),
                        'version': cert.get('version'),
                        'serialNumber': cert.get('serialNumber'),
                        'notBefore': cert.get('notBefore'),
                        'notAfter': cert.get('notAfter'),
                        'subjectAltName': cert.get('subjectAltName', [])
                    }
                )
                if callback:
                    callback(finding)
                yield finding

        except Exception:
            pass

        self.status = ModuleStatus.COMPLETED

    def _get_cert(self, hostname: str) -> dict:
        """Get SSL certificate for hostname"""
        context = ssl.create_default_context()
        with socket.create_connection((hostname, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                return ssock.getpeercert()

    def stop(self) -> None:
        self.stop_flag = True
