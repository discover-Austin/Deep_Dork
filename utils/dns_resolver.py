"""
Async DNS resolver with custom nameservers
"""
import aiodns
import asyncio
from typing import List, Optional, Set
import socket


class DNSResolver:
    """Async DNS resolver with caching"""

    def __init__(self, nameservers: Optional[List[str]] = None, timeout: int = 5):
        self.nameservers = nameservers or ['8.8.8.8', '1.1.1.1']
        self.timeout = timeout
        self.resolver = aiodns.DNSResolver(
            nameservers=self.nameservers,
            timeout=timeout
        )
        self.cache: Dict[str, List[str]] = {}

    async def resolve_a(self, domain: str) -> List[str]:
        """
        Resolve A records for a domain

        Args:
            domain: Domain name to resolve

        Returns:
            List of IP addresses
        """
        # Check cache
        cache_key = f"A:{domain}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        try:
            result = await self.resolver.query(domain, 'A')
            ips = [r.host for r in result]
            self.cache[cache_key] = ips
            return ips
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return []

    async def resolve_aaaa(self, domain: str) -> List[str]:
        """Resolve AAAA (IPv6) records"""
        cache_key = f"AAAA:{domain}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        try:
            result = await self.resolver.query(domain, 'AAAA')
            ips = [r.host for r in result]
            self.cache[cache_key] = ips
            return ips
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return []

    async def resolve_cname(self, domain: str) -> Optional[str]:
        """Resolve CNAME record"""
        try:
            result = await self.resolver.query(domain, 'CNAME')
            if result:
                return result[0].cname
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return None

    async def resolve_mx(self, domain: str) -> List[Dict[str, Any]]:
        """Resolve MX records"""
        try:
            result = await self.resolver.query(domain, 'MX')
            return [{'host': r.host, 'priority': r.priority} for r in result]
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return []

    async def resolve_txt(self, domain: str) -> List[str]:
        """Resolve TXT records"""
        try:
            result = await self.resolver.query(domain, 'TXT')
            return [r.text if isinstance(r.text, str) else b''.join(r.text).decode() for r in result]
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return []

    async def resolve_ns(self, domain: str) -> List[str]:
        """Resolve NS records"""
        try:
            result = await self.resolver.query(domain, 'NS')
            return [r.host for r in result]
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return []

    async def resolve_soa(self, domain: str) -> Optional[Dict[str, Any]]:
        """Resolve SOA record"""
        try:
            result = await self.resolver.query(domain, 'SOA')
            if result:
                soa = result[0]
                return {
                    'mname': soa.nsname,
                    'rname': soa.hostmaster,
                    'serial': soa.serial,
                    'refresh': soa.refresh,
                    'retry': soa.retry,
                    'expire': soa.expire,
                    'minimum': soa.minttl
                }
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return None

    async def resolve_ptr(self, ip: str) -> Optional[str]:
        """Reverse DNS lookup"""
        try:
            # Reverse the IP for PTR query
            result = await self.resolver.gethostbyaddr(ip)
            return result.name
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return None

    async def resolve_any(self, domain: str, record_type: str) -> List[Any]:
        """Resolve any record type"""
        try:
            result = await self.resolver.query(domain, record_type)
            return result
        except (aiodns.error.DNSError, asyncio.TimeoutError):
            return []

    def clear_cache(self):
        """Clear DNS cache"""
        self.cache.clear()
