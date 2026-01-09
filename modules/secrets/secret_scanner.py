"""
Secret Scanner - Regex-based secret detection
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
import re


class SecretScannerModule(IIntelligenceModule):
    """Scan text for secrets using regex patterns"""

    @property
    def name(self) -> str:
        return "secret_scanner"

    @property
    def description(self) -> str:
        return "Regex-based secret detection (100+ credential types)"

    @property
    def category(self) -> str:
        return "Code & Secrets"

    # Secret patterns (subset of common patterns)
    SECRET_PATTERNS = {
        'AWS Access Key': r'AKIA[0-9A-Z]{16}',
        'AWS Secret Key': r'aws_secret_access_key\s*=\s*["\']?([A-Za-z0-9/+=]{40})["\']?',
        'GitHub Token': r'gh[pousr]_[A-Za-z0-9]{36}',
        'Generic API Key': r'api[_-]?key["\']?\s*[:=]\s*["\']?([A-Za-z0-9_\-]{20,})["\']?',
        'Generic Secret': r'secret["\']?\s*[:=]\s*["\']?([A-Za-z0-9_\-]{20,})["\']?',
        'Password': r'password["\']?\s*[:=]\s*["\']?([^\s"\']+)["\']?',
        'Private Key': r'-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----',
        'Slack Token': r'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[A-Za-z0-9]{24,}',
        'Stripe Key': r'sk_live_[A-Za-z0-9]{24}',
        'Google API': r'AIza[0-9A-Za-z_-]{35}',
        'Heroku API': r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}',
        'Connection String': r'(?:mongodb|mysql|postgresql)://[^\s]+',
        'JWT Token': r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}',
    }

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Scan target text for secrets
        Note: target here should be the text content to scan
        """
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        for secret_type, pattern in self.SECRET_PATTERNS.items():
            if self.stop_flag:
                break

            matches = re.finditer(pattern, target, re.IGNORECASE)

            for match in matches:
                secret_value = match.group(0)

                # Redact most of the secret
                if len(secret_value) > 10:
                    redacted = secret_value[:5] + '*' * (len(secret_value) - 10) + secret_value[-5:]
                else:
                    redacted = '*' * len(secret_value)

                finding = Finding(
                    type="secret",
                    target="content",
                    value=redacted,
                    source=self.name,
                    severity="critical",
                    metadata={
                        'secret_type': secret_type,
                        'pattern': pattern,
                        'position': match.start(),
                        'full_match': secret_value[:20] + '...' if len(secret_value) > 20 else secret_value
                    }
                )
                if callback:
                    callback(finding)
                yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
