# Installation Guide

## Table of Contents
- [System Requirements](#system-requirements)
- [Installation Methods](#installation-methods)
- [Configuration](#configuration)
- [First Run](#first-run)
- [Troubleshooting](#troubleshooting)

## System Requirements

### Minimum Requirements
- **OS**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 20.04+)
- **Python**: 3.11 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 500MB for application + space for database
- **Internet**: Required for most modules

### Recommended Requirements
- **RAM**: 16GB for large scans
- **CPU**: Multi-core processor for concurrent operations
- **Display**: 1920x1080 or higher resolution

## Installation Methods

### Method 1: Python Installation (Recommended for Development)

#### Step 1: Install Python

**Windows:**
1. Download Python 3.11+ from https://www.python.org/downloads/
2. Run installer
3. ✓ Check "Add Python to PATH"
4. Click "Install Now"

**macOS:**
```bash
brew install python@3.11
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.11 python3.11-pip python3.11-venv
```

#### Step 2: Clone Repository

```bash
git clone <repository-url>
cd Deep_Dork
```

#### Step 3: Create Virtual Environment

```bash
# Create venv
python3.11 -m venv venv

# Activate
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

#### Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 5: Create Required Directories

```bash
mkdir -p data/wordlists data/patterns logs
```

#### Step 6: Run Application

```bash
python main.py
```

### Method 2: Standalone Executable (Recommended for End Users)

#### Windows

1. Download `SecurityIntelPlatform.exe` from releases
2. Double-click to run
3. Windows Defender may warn - click "More info" → "Run anyway" (false positive)

#### macOS

1. Download `SecurityIntelPlatform.app` from releases
2. Move to Applications folder
3. Right-click → Open (first time only, due to Gatekeeper)

#### Linux

1. Download `SecurityIntelPlatform` binary from releases
2. Make executable:
   ```bash
   chmod +x SecurityIntelPlatform
   ```
3. Run:
   ```bash
   ./SecurityIntelPlatform
   ```

### Method 3: Build from Source

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
pyinstaller platform_intel.spec

# Find executable in dist/
# Windows: dist/SecurityIntelPlatform.exe
# macOS: dist/SecurityIntelPlatform.app
# Linux: dist/SecurityIntelPlatform
```

## Configuration

### Basic Configuration

1. Copy default config:
   ```bash
   cp config/default_config.yaml config/config.yaml
   ```

2. Edit `config/config.yaml`:

```yaml
app:
  theme: "dark"  # or "light"
  auto_save: true

network:
  max_workers: 50  # Concurrent operations
  timeout: 30
  proxy:
    enabled: false
    url: ""  # e.g., "http://proxy:8080"
```

### API Keys

Configure API keys for enhanced functionality:

```yaml
modules:
  shodan:
    enabled: true
    api_key: "YOUR_SHODAN_KEY"  # Get from https://account.shodan.io/
    rate_limit: 1

  github_search:
    enabled: true
    api_key: "YOUR_GITHUB_TOKEN"  # Get from https://github.com/settings/tokens
    rate_limit: 10

  censys:
    enabled: true
    api_id: "YOUR_API_ID"
    api_secret: "YOUR_API_SECRET"
    rate_limit: 0.5
```

### Required API Keys for Full Functionality

| Service | URL | Free Tier | Required For |
|---------|-----|-----------|--------------|
| Shodan | https://account.shodan.io/ | ✓ 100 results/month | Infrastructure intel |
| GitHub | https://github.com/settings/tokens | ✓ 5000 req/hour | Code search |
| Censys | https://censys.io/account/api | ✓ 250 queries/month | Certificate/host data |
| Hunter.io | https://hunter.io/api | ✓ 25 searches/month | Email enumeration |
| SecurityTrails | https://securitytrails.com/ | ✓ 50 queries/month | Historical DNS |
| HaveIBeenPwned | https://haveibeenpwned.com/API/Key | Paid only | Breach correlation |

### Optional: Proxy/Tor Configuration

For anonymity or bypassing rate limits:

```yaml
network:
  proxy:
    enabled: true
    url: "socks5://127.0.0.1:9050"  # Tor
    tor: true
    tor_port: 9050
```

## First Run

### 1. Launch Application

```bash
python main.py
```

### 2. Create Your First Project

1. Click **"New Project"** in left sidebar
2. Enter project name (e.g., "Test Company Recon")
3. Add description (optional)
4. Click **"Create"**

### 3. Run Your First Scan

1. Enter target in top field:
   - Domain: `example.com`
   - IP: `1.2.3.4`
   - Company: `Acme Corp`

2. Choose scan type:
   - **Full Recon**: All 47 modules (slow, comprehensive)
   - **DNS Only**: DNS/subdomain modules (fast)
   - **Web Only**: Web crawling and tech detection
   - **Secrets**: Code repositories and secret scanning

3. Watch progress in real-time:
   - Active modules show in center panel
   - Findings appear in results table
   - Statistics update on right sidebar

### 4. Review Results

1. **Filter by Severity**: Critical, High, Medium, Low, Info
2. **Search**: Use search box to find specific findings
3. **View Details**: Click any finding to see metadata
4. **Export**: Click "Export" to generate reports

## Troubleshooting

### Common Issues

#### Issue: "Module 'customtkinter' not found"

**Solution:**
```bash
pip install customtkinter
```

#### Issue: "Permission denied" on Linux/macOS

**Solution:**
```bash
sudo chown -R $USER:$USER .
chmod +x main.py
```

#### Issue: SSL/TLS errors

**Solution:**
```bash
# Update certificates
pip install --upgrade certifi
```

#### Issue: "Database is locked"

**Solution:**
1. Close all instances of the application
2. Delete `data/intelligence.db.lock` if it exists
3. Restart application

#### Issue: Modules showing "API key not configured"

**Solution:**
1. Edit `config/default_config.yaml`
2. Add API key for the module
3. Restart application or reload config

#### Issue: High CPU/Memory usage

**Solution:**
1. Reduce `max_workers` in config:
   ```yaml
   network:
     max_workers: 20  # Reduce from 50
   ```
2. Disable resource-intensive modules
3. Use targeted scans instead of "Full Recon"

### Debug Mode

Enable debug logging:

```bash
# Set log level in config
logging:
  level: "DEBUG"
  console_output: true

# Or run with debug flag
python main.py --debug
```

### Getting Help

1. **Documentation**: Check `README.md` and inline help
2. **Logs**: Review `logs/platform.log` for errors
3. **GitHub Issues**: Report bugs at [repository]/issues
4. **Community**: Join discussions on [Discord/Forum]

## Advanced Configuration

### Custom Wordlists

Replace default wordlists:

```bash
# Subdomain wordlist
cp your_subdomains.txt data/wordlists/subdomains.txt

# Directory wordlist
cp your_dirs.txt data/wordlists/directories.txt
```

### Custom Secret Patterns

Edit `data/patterns/secrets.yaml`:

```yaml
custom_api_key: 'mycompany_api_[A-Za-z0-9]{32}'
internal_token: 'INT-[0-9]{8}-[A-Z]{4}'
```

### Database Optimization

For large scans:

```yaml
database:
  path: "data/intelligence.db"
  vacuum_on_startup: true  # Optimize DB on startup
  backup_enabled: true
  backup_interval: 3600  # Hourly backups
```

### Network Tuning

Adjust for your network:

```yaml
network:
  max_workers: 50  # Concurrent tasks
  timeout: 30  # Request timeout (seconds)
  retry_attempts: 3  # Failed request retries
  retry_delay: 2  # Seconds between retries
```

## Uninstallation

### Python Installation

```bash
# Deactivate venv
deactivate

# Remove application
rm -rf Deep_Dork

# Remove data (optional)
rm -rf ~/.security_intel_platform
```

### Standalone Executable

**Windows:**
1. Delete `SecurityIntelPlatform.exe`
2. Delete `%APPDATA%\SecurityIntelPlatform` (optional)

**macOS:**
1. Move `SecurityIntelPlatform.app` to Trash
2. Delete `~/Library/Application Support/SecurityIntelPlatform` (optional)

**Linux:**
```bash
rm SecurityIntelPlatform
rm -rf ~/.config/SecurityIntelPlatform  # Optional
```

## Next Steps

- [User Guide](docs/USER_GUIDE.md)
- [Module Documentation](docs/MODULES.md)
- [API Reference](docs/API.md)
- [Contributing](CONTRIBUTING.md)

## Support

For installation issues:
- Email: support@example.com
- GitHub Issues: [repository]/issues
- Documentation: [website]/docs
