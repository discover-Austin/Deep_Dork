"""
WHOIS Deep Analysis Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
import whois
import asyncio


class WHOISModule(IIntelligenceModule):
    """WHOIS information gathering"""

    @property
    def name(self) -> str:
        return "whois_analysis"

    @property
    def description(self) -> str:
        return "WHOIS data analysis for domains and registrar information"

    @property
    def category(self) -> str:
        return "DNS & Infrastructure"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.rate_limit = config.get('rate_limit', 1)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        try:
            # Run WHOIS lookup in executor (it's blocking)
            loop = asyncio.get_event_loop()
            w = await loop.run_in_executor(None, whois.whois, target)

            if w:
                # Extract registrar
                if w.registrar:
                    finding = Finding(
                        type="whois",
                        target=target,
                        value=f"Registrar: {w.registrar}",
                        source=self.name,
                        severity="info",
                        metadata={
                            'registrar': w.registrar,
                            'creation_date': str(w.creation_date) if w.creation_date else None,
                            'expiration_date': str(w.expiration_date) if w.expiration_date else None,
                            'name_servers': w.name_servers if w.name_servers else [],
                            'emails': w.emails if w.emails else [],
                            'org': w.org if hasattr(w, 'org') else None,
                            'country': w.country if hasattr(w, 'country') else None
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        except Exception as e:
            self.progress.message = f"WHOIS error: {str(e)}"

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
