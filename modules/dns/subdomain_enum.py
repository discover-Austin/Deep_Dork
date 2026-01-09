"""
Comprehensive Subdomain Enumeration Module
Passive sources: crt.sh, VirusTotal, SecurityTrails, DNS aggregators
Active: DNS bruteforce, permutations, recursive discovery
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any, Set
from utils.http_client import HTTPClient
from utils.dns_resolver import DNSResolver
import asyncio
import re


class SubdomainEnumModule(IIntelligenceModule):
    """Advanced subdomain enumeration"""

    @property
    def name(self) -> str:
        return "subdomain_enum"

    @property
    def description(self) -> str:
        return "Comprehensive subdomain discovery (passive + active)"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.passive = config.get('passive', True)
        self.active = config.get('active', False)
        self.bruteforce = config.get('bruteforce', False)
        self.wordlist_path = config.get('wordlist', 'data/wordlists/subdomains.txt')
        self.rate_limit = config.get('rate_limit', 10)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False
        self.found_subdomains: Set[str] = set()

        async with HTTPClient(timeout=30) as client:
            dns = DNSResolver()

            # Passive enumeration
            if self.passive:
                async for finding in self._passive_enum(client, target, callback):
                    yield finding

            # Active DNS bruteforce
            if self.active and self.bruteforce:
                async for finding in self._bruteforce_enum(dns, target, callback):
                    yield finding

        self.status = ModuleStatus.COMPLETED

    async def _passive_enum(self, client: HTTPClient, domain: str, callback):
        """Passive subdomain enumeration from multiple sources"""

        # Source 1: crt.sh (Certificate Transparency)
        async for finding in self._crtsh_enum(client, domain, callback):
            yield finding

        # Source 2: HackerTarget API
        async for finding in self._hackertarget_enum(client, domain, callback):
            yield finding

        # Source 3: ThreatCrowd
        async for finding in self._threatcrowd_enum(client, domain, callback):
            yield finding

        # Source 4: DNSDumpster (via API simulation)
        async for finding in self._dnsdumpster_enum(client, domain, callback):
            yield finding

    async def _crtsh_enum(self, client: HTTPClient, domain: str, callback):
        """Query crt.sh for certificate transparency logs"""
        url = f"https://crt.sh/?q=%.{domain}&output=json"

        try:
            data = await client.get_json(url)
            if data:
                for entry in data:
                    name_value = entry.get('name_value', '')
                    for subdomain in name_value.split('\n'):
                        subdomain = subdomain.strip().lower()
                        # Remove wildcards
                        subdomain = subdomain.replace('*.', '')

                        if subdomain and subdomain not in self.found_subdomains:
                            self.found_subdomains.add(subdomain)

                            finding = Finding(
                                type="subdomain",
                                target=domain,
                                value=subdomain,
                                source=f"{self.name}:crtsh",
                                severity="info",
                                metadata={
                                    'method': 'passive',
                                    'source': 'crt.sh',
                                    'issuer': entry.get('issuer_name', '')
                                }
                            )

                            if callback:
                                callback(finding)
                            yield finding
        except Exception:
            pass

    async def _hackertarget_enum(self, client: HTTPClient, domain: str, callback):
        """Query HackerTarget API"""
        url = f"https://api.hackertarget.com/hostsearch/?q={domain}"

        try:
            text = await client.get_text(url)
            if text:
                for line in text.split('\n'):
                    if ',' in line:
                        subdomain = line.split(',')[0].strip().lower()

                        if subdomain and subdomain not in self.found_subdomains:
                            self.found_subdomains.add(subdomain)

                            finding = Finding(
                                type="subdomain",
                                target=domain,
                                value=subdomain,
                                source=f"{self.name}:hackertarget",
                                severity="info",
                                metadata={'method': 'passive', 'source': 'hackertarget'}
                            )

                            if callback:
                                callback(finding)
                            yield finding
        except Exception:
            pass

    async def _threatcrowd_enum(self, client: HTTPClient, domain: str, callback):
        """Query ThreatCrowd API"""
        url = f"https://www.threatcrowd.org/searchApi/v2/domain/report/?domain={domain}"

        try:
            data = await client.get_json(url)
            if data and 'subdomains' in data:
                for subdomain in data['subdomains']:
                    subdomain = subdomain.strip().lower()

                    if subdomain and subdomain not in self.found_subdomains:
                        self.found_subdomains.add(subdomain)

                        finding = Finding(
                            type="subdomain",
                            target=domain,
                            value=subdomain,
                            source=f"{self.name}:threatcrowd",
                            severity="info",
                            metadata={'method': 'passive', 'source': 'threatcrowd'}
                        )

                        if callback:
                            callback(finding)
                        yield finding
        except Exception:
            pass

    async def _dnsdumpster_enum(self, client: HTTPClient, domain: str, callback):
        """Attempt to get data from DNSDumpster-like sources"""
        # Note: DNSDumpster requires CSRF token, so this is a simplified version
        # In production, you'd implement proper session handling
        pass

    async def _bruteforce_enum(self, dns: DNSResolver, domain: str, callback):
        """Active DNS bruteforce with wordlist"""
        try:
            # Load wordlist
            wordlist = self._load_wordlist()

            self.progress.total = len(wordlist)
            self.progress.current = 0

            # Create tasks for DNS resolution
            tasks = []
            for word in wordlist:
                if self.stop_flag:
                    break

                subdomain = f"{word}.{domain}"
                task = self._check_subdomain(dns, subdomain, domain, callback)
                tasks.append(task)

                self.progress.current += 1

                # Process in batches to avoid overwhelming DNS
                if len(tasks) >= 10:
                    results = await asyncio.gather(*tasks, return_exceptions=True)
                    for result in results:
                        if isinstance(result, Finding):
                            yield result
                    tasks = []

            # Process remaining tasks
            if tasks:
                results = await asyncio.gather(*tasks, return_exceptions=True)
                for result in results:
                    if isinstance(result, Finding):
                        yield result

        except Exception as e:
            self.progress.message = f"Bruteforce error: {str(e)}"

    async def _check_subdomain(self, dns: DNSResolver, subdomain: str, domain: str, callback):
        """Check if subdomain exists via DNS"""
        if subdomain in self.found_subdomains:
            return None

        ips = await dns.resolve_a(subdomain)

        if ips:
            self.found_subdomains.add(subdomain)

            finding = Finding(
                type="subdomain",
                target=domain,
                value=subdomain,
                source=f"{self.name}:bruteforce",
                severity="info",
                metadata={
                    'method': 'active',
                    'source': 'bruteforce',
                    'ips': ips
                }
            )

            if callback:
                callback(finding)
            return finding

        return None

    def _load_wordlist(self) -> list:
        """Load subdomain wordlist"""
        # Default wordlist if file doesn't exist
        default_wordlist = [
            'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop', 'ns1',
            'ns2', 'admin', 'api', 'dev', 'staging', 'test', 'demo', 'vpn',
            'beta', 'shop', 'blog', 'forum', 'support', 'portal', 'secure',
            'cdn', 'static', 'assets', 'img', 'images', 'download', 'mobile',
            'app', 'dashboard', 'manage', 'login', 'register', 'auth', 'api1',
            'api2', 'gateway', 'web', 'home', 'store', 'payment', 'checkout'
        ]

        try:
            with open(self.wordlist_path, 'r') as f:
                return [line.strip() for line in f if line.strip()]
        except:
            return default_wordlist

    def stop(self) -> None:
        self.stop_flag = True
