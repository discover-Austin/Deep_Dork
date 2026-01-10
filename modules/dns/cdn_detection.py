"""
CDN Detection Module - Identify CDNs like Cloudflare, Akamai, Fastly
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
from utils.dns_resolver import DNSResolver
import re


class CDNDetectionModule(IIntelligenceModule):
    """Detect CDN usage and configuration"""

    @property
    def name(self) -> str:
        return "cdn_detection"

    @property
    def description(self) -> str:
        return "Identify CDN providers (Cloudflare, Akamai, Fastly, etc.)"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    CDN_PATTERNS = {
        'cloudflare': [
            r'cloudflare',
            r'\.cloudflare\.com$',
            r'\.cloudflare\.net$',
        ],
        'akamai': [
            r'akamai',
            r'\.akamai\.net$',
            r'\.akamaiedge\.net$',
        ],
        'fastly': [
            r'fastly',
            r'\.fastly\.net$',
        ],
        'cloudfront': [
            r'cloudfront',
            r'\.cloudfront\.net$',
        ],
        'maxcdn': [
            r'maxcdn',
            r'\.maxcdn\.com$',
        ],
    }

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        dns = DNSResolver()

        # Check CNAME for CDN
        cname = await dns.resolve_cname(target)
        if cname:
            for cdn_name, patterns in self.CDN_PATTERNS.items():
                for pattern in patterns:
                    if re.search(pattern, cname, re.IGNORECASE):
                        finding = Finding(
                            type="cdn",
                            target=target,
                            value=cdn_name,
                            source=self.name,
                            severity="info",
                            metadata={
                                'cdn_provider': cdn_name,
                                'cname': cname,
                                'detection_method': 'cname'
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding
                        break

        # Check HTTP headers
        async with HTTPClient(timeout=10) as client:
            try:
                response = await client.get(f"https://{target}")
                if response:
                    headers = response.headers

                    # Cloudflare detection
                    if 'cf-ray' in headers or 'cf-cache-status' in headers:
                        finding = Finding(
                            type="cdn",
                            target=target,
                            value="cloudflare",
                            source=self.name,
                            severity="info",
                            metadata={
                                'cdn_provider': 'cloudflare',
                                'detection_method': 'http_headers',
                                'headers': dict(headers)
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding

                    # Akamai detection
                    if 'akamai' in str(headers).lower():
                        finding = Finding(
                            type="cdn",
                            target=target,
                            value="akamai",
                            source=self.name,
                            severity="info",
                            metadata={
                                'cdn_provider': 'akamai',
                                'detection_method': 'http_headers'
                            }
                        )
                        if callback:
                            callback(finding)
                        yield finding

            except Exception:
                pass

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
