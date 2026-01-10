"""
CVE Correlation Module
"""
from modules.base import IIntelligenceModule, Finding, ModuleStatus
from typing import AsyncIterator, Optional, Callable, Dict, Any
from utils.http_client import HTTPClient


class CVECorrelationModule(IIntelligenceModule):
    """Correlate services with known CVEs"""

    @property
    def name(self) -> str:
        return "cve_correlation"

    @property
    def description(self) -> str:
        return "Match services to known CVE vulnerabilities"

    @property
    def category(self) -> str:
        return "Threat Intelligence"

    def configure(self, config: Dict[str, Any]) -> bool:
        self.config = config
        self.cvss_threshold = config.get('cvss_threshold', 4.0)
        return True

    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Note: Would correlate with service detection results
        Target should be service/version string
        """
        self.status = ModuleStatus.RUNNING
        self.stop_flag = False

        async with HTTPClient(timeout=30) as client:
            # Query NVD API for CVEs
            url = f"https://services.nvd.nist.gov/rest/json/cves/1.0?keyword={target}"

            data = await client.get_json(url)

            if data and 'result' in data and 'CVE_Items' in data['result']:
                for item in data['result']['CVE_Items'][:10]:  # Limit to 10
                    cve_id = item.get('cve', {}).get('CVE_data_meta', {}).get('ID', '')
                    description = item.get('cve', {}).get('description', {}).get('description_data', [])
                    desc_text = description[0].get('value', '') if description else ''

                    finding = Finding(
                        type="cve",
                        target=target,
                        value=cve_id,
                        source=self.name,
                        severity="high",
                        metadata={
                            'cve_id': cve_id,
                            'description': desc_text[:500]
                        }
                    )
                    if callback:
                        callback(finding)
                    yield finding

        self.status = ModuleStatus.COMPLETED

    def stop(self) -> None:
        self.stop_flag = True
