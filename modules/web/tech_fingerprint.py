"""
Technology Fingerprinting - Identify frameworks, CMS, WAF
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient
import re


class TechFingerprintModule(IIntelligenceModule):
    """Technology stack fingerprinting"""

    @property
    def name(self) -> str:
        return "tech_fingerprint"

    @property
    def description(self) -> str:
        return "Identify web technologies (CMS, frameworks, WAF, etc.)"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    # Technology signatures
    SIGNATURES = {
        'WordPress': [
            (r'wp-content', 'body'),
            (r'wp-includes', 'body'),
        ],
        'Drupal': [
            (r'/sites/default/files', 'body'),
            (r'Drupal', 'headers'),
        ],
        'Joomla': [
            (r'/components/com_', 'body'),
            (r'Joomla', 'headers'),
        ],
        'Cloudflare': [
            (r'cf-ray', 'headers'),
            (r'cloudflare', 'headers'),
        ],
        'Apache': [
            (r'Apache', 'headers'),
        ],
        'Nginx': [
            (r'nginx', 'headers'),
        ],
        'React': [
            (r'react', 'body'),
            (r'_next', 'body'),
        ],
        'Vue': [
            (r'vue', 'body'),
        ],
    }

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            url = f"https://{target}"
            response = await client.get(url)

            if response:
                body = await response.text()
                headers = str(response.headers).lower()

                for tech, signatures in self.SIGNATURES.items():
                    for pattern, location in signatures:
                        search_text = body if location == 'body' else headers

                        if re.search(pattern, search_text, re.IGNORECASE):
                            finding = Finding(
                                type="technology",
                                target=target,
                                value=tech,
                                source=self.name,
                                severity="info",
                                metadata={
                                    'technology': tech,
                                    'detection_pattern': pattern,
                                    'detection_location': location
                                }
                            )
                            if callback:
                                callback(finding)
                            yield finding
                            break

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
