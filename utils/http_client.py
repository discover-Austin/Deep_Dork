"""
Async HTTP client with proxy support, rate limiting, and retry logic
"""
import aiohttp
import asyncio
from typing import Optional, Dict, Any
from aiohttp_socks import ProxyConnector


class HTTPClient:
    """Async HTTP client with advanced features"""

    def __init__(
        self,
        timeout: int = 30,
        retry_attempts: int = 3,
        retry_delay: int = 2,
        user_agent: Optional[str] = None,
        proxy: Optional[str] = None,
        tor: bool = False,
        tor_port: int = 9050
    ):
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.retry_attempts = retry_attempts
        self.retry_delay = retry_delay
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.proxy = proxy
        self.tor = tor
        self.tor_port = tor_port
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()

    async def initialize(self):
        """Initialize HTTP session"""
        headers = {
            'User-Agent': self.user_agent
        }

        connector = None
        if self.tor:
            # Use Tor SOCKS proxy
            connector = ProxyConnector.from_url(f'socks5://127.0.0.1:{self.tor_port}')
        elif self.proxy:
            connector = ProxyConnector.from_url(self.proxy)

        self.session = aiohttp.ClientSession(
            timeout=self.timeout,
            headers=headers,
            connector=connector,
            trust_env=True
        )

    async def close(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()

    async def get(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        allow_redirects: bool = True
    ) -> Optional[aiohttp.ClientResponse]:
        """
        Perform GET request with retry logic

        Args:
            url: Target URL
            headers: Optional additional headers
            params: Optional query parameters
            allow_redirects: Follow redirects

        Returns:
            Response object or None on failure
        """
        for attempt in range(self.retry_attempts):
            try:
                async with self.session.get(
                    url,
                    headers=headers,
                    params=params,
                    allow_redirects=allow_redirects
                ) as response:
                    # Read response to ensure complete transfer
                    await response.read()
                    return response

            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                if attempt == self.retry_attempts - 1:
                    return None
                await asyncio.sleep(self.retry_delay * (attempt + 1))

        return None

    async def post(
        self,
        url: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Optional[aiohttp.ClientResponse]:
        """
        Perform POST request with retry logic

        Args:
            url: Target URL
            data: Form data
            json: JSON data
            headers: Optional additional headers

        Returns:
            Response object or None on failure
        """
        for attempt in range(self.retry_attempts):
            try:
                async with self.session.post(
                    url,
                    data=data,
                    json=json,
                    headers=headers
                ) as response:
                    await response.read()
                    return response

            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                if attempt == self.retry_attempts - 1:
                    return None
                await asyncio.sleep(self.retry_delay * (attempt + 1))

        return None

    async def get_text(self, url: str, **kwargs) -> Optional[str]:
        """Get response as text"""
        response = await self.get(url, **kwargs)
        if response and response.status == 200:
            return await response.text()
        return None

    async def get_json(self, url: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Get response as JSON"""
        response = await self.get(url, **kwargs)
        if response and response.status == 200:
            try:
                return await response.json()
            except:
                return None
        return None

    async def get_bytes(self, url: str, **kwargs) -> Optional[bytes]:
        """Get response as bytes"""
        response = await self.get(url, **kwargs)
        if response and response.status == 200:
            return await response.read()
        return None

    async def head(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        allow_redirects: bool = True
    ) -> Optional[aiohttp.ClientResponse]:
        """Perform HEAD request"""
        try:
            async with self.session.head(
                url,
                headers=headers,
                allow_redirects=allow_redirects
            ) as response:
                return response
        except (aiohttp.ClientError, asyncio.TimeoutError):
            return None
