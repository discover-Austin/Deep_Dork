"""
Export System - Generate reports in multiple formats
"""
import json
import csv
from typing import List, Dict, Any
from datetime import datetime
from modules.base import Finding
import os


class ExportManager:
    """Manage export of findings to various formats"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.redact_secrets = config.get('redact_secrets', True)
        self.include_raw_data = config.get('include_raw_data', True)

    async def export_json(
        self,
        findings: List[Finding],
        output_path: str,
        metadata: Dict[str, Any] = None
    ):
        """Export findings to JSON"""
        data = {
            'metadata': metadata or {},
            'exported_at': datetime.now().isoformat(),
            'findings_count': len(findings),
            'findings': [self._prepare_finding(f) for f in findings]
        }

        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)

    async def export_csv(
        self,
        findings: List[Finding],
        output_path: str
    ):
        """Export findings to CSV"""
        if not findings:
            return

        with open(output_path, 'w', newline='') as f:
            fieldnames = ['type', 'target', 'value', 'source', 'severity', 'timestamp']
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()

            for finding in findings:
                writer.writerow({
                    'type': finding.type,
                    'target': finding.target,
                    'value': finding.value if not self._should_redact(finding) else '[REDACTED]',
                    'source': finding.source,
                    'severity': finding.severity,
                    'timestamp': finding.timestamp
                })

    async def export_html(
        self,
        findings: List[Finding],
        output_path: str,
        metadata: Dict[str, Any] = None
    ):
        """Export findings to HTML report"""
        # Group by severity
        by_severity = {}
        for finding in findings:
            sev = finding.severity
            if sev not in by_severity:
                by_severity[sev] = []
            by_severity[sev].append(finding)

        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Security Intelligence Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; }}
        h1 {{ color: #333; }}
        .summary {{ background: #e8f4f8; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .severity-section {{ margin: 20px 0; }}
        .critical {{ border-left: 5px solid #d32f2f; }}
        .high {{ border-left: 5px solid #f57c00; }}
        .medium {{ border-left: 5px solid #fbc02d; }}
        .low {{ border-left: 5px solid #0288d1; }}
        .info {{ border-left: 5px solid #757575; }}
        .finding {{ background: #fafafa; padding: 10px; margin: 5px 0; border-radius: 3px; }}
        .finding-header {{ font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Security Intelligence Report</h1>
        <div class="summary">
            <h2>Summary</h2>
            <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>Total Findings:</strong> {len(findings)}</p>
            <p><strong>Critical:</strong> {len(by_severity.get('critical', []))}</p>
            <p><strong>High:</strong> {len(by_severity.get('high', []))}</p>
            <p><strong>Medium:</strong> {len(by_severity.get('medium', []))}</p>
            <p><strong>Low:</strong> {len(by_severity.get('low', []))}</p>
            <p><strong>Info:</strong> {len(by_severity.get('info', []))}</p>
        </div>
"""

        for severity in ['critical', 'high', 'medium', 'low', 'info']:
            if severity in by_severity:
                html += f"""
        <div class="severity-section {severity}">
            <h2>{severity.upper()} ({len(by_severity[severity])})</h2>
"""
                for finding in by_severity[severity]:
                    value = finding.value if not self._should_redact(finding) else '[REDACTED]'
                    html += f"""
            <div class="finding">
                <div class="finding-header">{finding.type}: {value}</div>
                <div>Target: {finding.target}</div>
                <div>Source: {finding.source}</div>
                <div>Time: {finding.timestamp}</div>
            </div>
"""
                html += "        </div>\n"

        html += """
    </div>
</body>
</html>
"""

        with open(output_path, 'w') as f:
            f.write(html)

    def _prepare_finding(self, finding: Finding) -> Dict[str, Any]:
        """Prepare finding for export"""
        data = finding.to_dict()

        # Redact secrets if enabled
        if self._should_redact(finding):
            data['value'] = '[REDACTED]'

        # Remove raw data if not included
        if not self.include_raw_data:
            data['metadata'] = {}

        return data

    def _should_redact(self, finding: Finding) -> bool:
        """Check if finding should be redacted"""
        if not self.redact_secrets:
            return False

        # Redact secret findings
        if finding.type in ['secret', 'api_key', 'password', 'token']:
            return True

        if finding.severity == 'critical' and 'secret' in finding.type.lower():
            return True

        return False
