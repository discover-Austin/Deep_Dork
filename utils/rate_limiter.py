"""
Rate limiter for API calls and requests
"""
import asyncio
import time
from typing import Dict, Optional
from collections import deque


class RateLimiter:
    """Token bucket rate limiter"""

    def __init__(self, rate: float = 1.0, burst: int = 1):
        """
        Initialize rate limiter

        Args:
            rate: Requests per second
            burst: Maximum burst size
        """
        self.rate = rate
        self.burst = burst
        self.tokens = burst
        self.last_update = time.time()
        self.lock = asyncio.Lock()

    async def acquire(self):
        """Acquire permission to make a request"""
        async with self.lock:
            now = time.time()
            elapsed = now - self.last_update
            self.last_update = now

            # Add tokens based on elapsed time
            self.tokens = min(self.burst, self.tokens + elapsed * self.rate)

            # If no tokens available, wait
            if self.tokens < 1.0:
                wait_time = (1.0 - self.tokens) / self.rate
                await asyncio.sleep(wait_time)
                self.tokens = 0
            else:
                self.tokens -= 1.0


class ModuleRateLimiter:
    """Manages rate limiters for multiple modules"""

    def __init__(self):
        self.limiters: Dict[str, RateLimiter] = {}

    def register(self, module_name: str, rate: float, burst: int = 1):
        """Register a rate limiter for a module"""
        self.limiters[module_name] = RateLimiter(rate, burst)

    async def acquire(self, module_name: str):
        """Acquire rate limit for a module"""
        if module_name in self.limiters:
            await self.limiters[module_name].acquire()

    def get_limiter(self, module_name: str) -> Optional[RateLimiter]:
        """Get rate limiter for a module"""
        return self.limiters.get(module_name)


class SlidingWindowRateLimiter:
    """Sliding window rate limiter (more accurate than token bucket)"""

    def __init__(self, max_requests: int, window_seconds: float):
        """
        Initialize sliding window rate limiter

        Args:
            max_requests: Maximum requests in the time window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = deque()
        self.lock = asyncio.Lock()

    async def acquire(self):
        """Acquire permission to make a request"""
        async with self.lock:
            now = time.time()

            # Remove old requests outside the window
            while self.requests and self.requests[0] < now - self.window_seconds:
                self.requests.popleft()

            # If at limit, wait until oldest request expires
            if len(self.requests) >= self.max_requests:
                oldest = self.requests[0]
                wait_time = (oldest + self.window_seconds) - now
                if wait_time > 0:
                    await asyncio.sleep(wait_time)
                self.requests.popleft()

            # Add current request
            self.requests.append(now)
