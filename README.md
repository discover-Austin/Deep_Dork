# Security Intelligence Platform

A comprehensive, cross-platform OSINT/reconnaissance/security testing application with a modern GUI that unifies 47 intelligence modules into one powerful system.

## Features

### 47 Intelligence Modules Across 8 Categories:

1. **Search Intelligence (6 modules)**
   - Google Dorking Engine
   - Bing Advanced Search
   - Shodan Scanner
   - Censys Search
   - ZoomEye Integration
   - Wayback Machine

2. **DNS & Infrastructure (9 modules)**
   - Subdomain Enumeration
   - DNS Record Enumeration
   - Reverse DNS
   - WHOIS Analysis
   - ASN Discovery
   - IP Geolocation
   - DNS Zone Transfer
   - Historical DNS
   - CDN Detection

3. **Code & Secrets (7 modules)**
   - GitHub Code Search
   - Secret Scanner (100+ patterns)
   - GitLab Search
   - Pastebin Monitor
   - Git History Scanner
   - Package Analysis (NPM/PyPI)
   - Container Registry Scanner

4. **Cloud Infrastructure (5 modules)**
   - S3 Bucket Hunter
   - Azure Blob Scanner
   - GCP Bucket Finder
   - Cloud Metadata Probe
   - Serverless Function Discovery

5. **Web Intelligence (8 modules)**
   - Advanced Web Crawler
   - API Endpoint Discovery
   - Directory Bruteforce
   - Technology Fingerprinting
   - SSL/TLS Analyzer
   - Parameter Discovery
   - Robots.txt Harvester
   - Screenshot Capture

6. **Network Mapping (4 modules)**
   - Port Scanner
   - Service Version Detection
   - Network Topology Mapper
   - IPv6 Enumeration

7. **People & Social (6 modules)**
   - Email Enumeration
   - Breach Correlation
   - LinkedIn OSINT
   - Username Search (300+ platforms)
   - Social Media Aggregator
   - Employee Discovery

8. **Threat Intelligence (2 modules)**
   - CVE Correlation
   - Exploit Database Search

### Core Features:

- **Modern GUI**: CustomTkinter-based interface with dark/light themes
- **Concurrent Execution**: 10-100+ simultaneous operations
- **Real-time Progress**: Live status updates for all modules
- **Correlation Engine**: Automatically cross-references findings
- **Graph Visualization**: Interactive relationship mapping
- **Project Management**: Organize scans into projects
- **Multiple Export Formats**: JSON, CSV, HTML, PDF
- **Session Persistence**: Save and resume scans
- **Configurable Modules**: Per-module API keys and rate limits
- **SQLite Database**: Embedded, zero-configuration storage

## Installation

### Requirements

- Python 3.11+
- pip

### Setup

```bash
# Clone repository
git clone <repository-url>
cd Deep_Dork

# Install dependencies
pip install -r requirements.txt

# Create required directories
mkdir -p data logs
```

### Configuration

Edit `config/default_config.yaml` to configure:
- API keys (Shodan, Censys, GitHub, etc.)
- Rate limits per module
- Network settings (proxy, Tor)
- Module enable/disable

Example:
```yaml
modules:
  shodan:
    enabled: true
    api_key: "YOUR_API_KEY"
    rate_limit: 1

  github_search:
    enabled: true
    api_key: "YOUR_GITHUB_TOKEN"
    rate_limit: 10
```

## Usage

### Running the Application

```bash
python main.py
```

### Quick Start

1. **Create a Project**: Click "New Project" in the sidebar
2. **Enter Target**: Input domain, IP, or company name
3. **Start Scan**: Choose scan type:
   - **Full Recon**: All modules
   - **DNS Only**: DNS-related modules
   - **Web Only**: Web intelligence modules
   - **Secrets**: Code and secret scanning

4. **Monitor Progress**: Watch modules run in real-time
5. **View Results**: Browse findings with severity filtering
6. **Export Reports**: Generate JSON, CSV, or HTML reports

### Keyboard Shortcuts

- `Ctrl+N`: New Project
- `Ctrl+O`: Open Project
- `Ctrl+S`: Save Session
- `Ctrl+E`: Export Results
- `Ctrl+F`: Search Findings
- `Ctrl+Q`: Quit

## Building Standalone Executable

### Windows

```bash
pyinstaller platform_intel.spec
# Output: dist/SecurityIntelPlatform.exe
```

### Linux

```bash
pyinstaller platform_intel.spec
# Output: dist/SecurityIntelPlatform
```

### macOS

```bash
pyinstaller platform_intel.spec
# Output: dist/SecurityIntelPlatform.app
```

## Project Structure

```
Deep_Dork/
├── main.py                     # Entry point
├── requirements.txt            # Dependencies
├── platform_intel.spec         # PyInstaller config
├── config/
│   └── default_config.yaml    # Configuration
├── modules/
│   ├── base.py                # Module interface
│   ├── search/                # Search modules
│   ├── dns/                   # DNS modules
│   ├── secrets/               # Secret scanning
│   ├── cloud/                 # Cloud modules
│   ├── web/                   # Web modules
│   ├── network/               # Network modules
│   ├── people/                # People/social modules
│   └── threat/                # Threat intelligence
├── engine/
│   ├── storage.py             # Database layer
│   ├── orchestrator.py        # Task orchestration
│   └── correlation.py         # Correlation engine
├── gui/
│   ├── main_window.py         # Main GUI
│   └── panels/                # GUI panels
├── utils/
│   ├── http_client.py         # Async HTTP
│   ├── dns_resolver.py        # DNS utilities
│   ├── rate_limiter.py        # Rate limiting
│   └── export.py              # Export system
└── data/
    ├── wordlists/             # Subdomain wordlists
    ├── patterns/              # Secret patterns
    └── intelligence.db        # SQLite database
```

## API Keys

Many modules require API keys for full functionality:

- **Shodan**: https://account.shodan.io/
- **Censys**: https://censys.io/account/api
- **GitHub**: https://github.com/settings/tokens
- **VirusTotal**: https://www.virustotal.com/gui/my-apikey
- **Hunter.io**: https://hunter.io/api
- **SecurityTrails**: https://securitytrails.com/app/account
- **HaveIBeenPwned**: https://haveibeenpwned.com/API/Key

## Architecture

### Intelligence Module Interface

All modules implement the `IIntelligenceModule` interface:

```python
class IIntelligenceModule(ABC):
    @abstractmethod
    async def run(self, target: str, callback) -> AsyncIterator[Finding]:
        """Execute module and yield findings"""
        pass

    @abstractmethod
    def configure(self, config: Dict[str, Any]) -> bool:
        """Configure module"""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop execution"""
        pass
```

### Database Schema

- **projects**: Project management
- **targets**: Scan targets
- **scans**: Scan sessions
- **findings**: Intelligence findings
- **relationships**: Finding correlations

### Correlation Rules

The correlation engine automatically detects:
- Subdomain relationships
- IP resolution mappings
- Certificate correlations
- Technology stack patterns
- Code references
- Email breach correlations
- Naming similarities

## Security Considerations

- **API Keys**: Store in configuration file, never commit
- **Rate Limiting**: Respects API limits per module
- **Proxy Support**: Configure proxy/Tor for anonymity
- **Secret Redaction**: Auto-redacts secrets in exports
- **Ethical Use**: Intended for authorized testing only

## Contributing

Contributions welcome! Areas for improvement:
- Additional intelligence modules
- Enhanced correlation algorithms
- GUI improvements
- Performance optimizations
- Documentation

## License

MIT License - See LICENSE file for details

## Disclaimer

This tool is for authorized security testing and OSINT research only. Users are responsible for complying with applicable laws and obtaining proper authorization before scanning targets.

## Support

For issues, feature requests, or questions:
- GitHub Issues: [repository-url]/issues
- Documentation: See docs/ folder

## Credits

Developed as a comprehensive OSINT/security intelligence platform combining the capabilities of:
- Maltego (relationship mapping)
- Shodan (infrastructure intelligence)
- Recon-ng (reconnaissance framework)
- theHarvester (OSINT gathering)
- And 40+ other specialized tools

Built with Python, CustomTkinter, SQLite, NetworkX, and asyncio.
