"""
Screenshot Capture Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any


class ScreenshotModule(IIntelligenceModule):
    """Capture screenshots of web pages"""

    @property
    def name(self) -> str:
        return "screenshot"

    @property
    def description(self) -> str:
        return "Capture visual screenshots of web pages"

    @property
    def category(self) -> str:
        return "Web Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Note: Screenshot capture would require Selenium or Playwright
        Simplified implementation for structure
        """
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        # Would use Playwright/Selenium here
        self.progress.message = "Screenshot module requires Playwright/Selenium"

        self.status = ModuleStatus.COMPLETED
        return
        yield

    def stop(self) -> None:
        self.stop_flag = True
