# Quick Start Guide

Get up and running with the Security Intelligence Platform in 5 minutes!

## Installation (2 minutes)

```bash
# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p data logs

# Run the application
python main.py
```

## Your First Scan (3 minutes)

### 1. Create a Project (30 seconds)

1. Click **"+ New Project"** in the left sidebar
2. Name it: `My First Scan`
3. Click **"Create"**

### 2. Enter a Target (10 seconds)

In the target field at the top, enter:
- A domain: `example.com`
- An IP: `8.8.8.8`
- A company: `Acme Corp`

### 3. Start Scanning (10 seconds)

Choose one of the quick action buttons:

- **DNS Only** - Fast! Discovers subdomains and DNS records (30 seconds)
- **Web Only** - Crawls website and detects technologies (1-2 minutes)
- **Secrets** - Searches GitHub for exposed secrets (2-5 minutes)
- **Full Recon** - Runs all 47 modules (10-30 minutes)

👉 **Recommended for first try**: Click **DNS Only**

### 4. Watch the Magic ✨ (30 seconds - 5 minutes)

You'll see:
- **Active Modules** panel showing running modules with progress bars
- **Results** table filling with findings in real-time
- **Statistics** panel updating with counts by severity

### 5. Explore Results (1 minute)

**Filter findings:**
- Click severity buttons: Critical, High, Medium, Low, Info

**Search:**
- Type in search box to find specific findings

**View details:**
- Click any finding to see full metadata in the details panel

**Sort:**
- Click column headers to sort (Type, Target, Value, etc.)

### 6. Export Report (30 seconds)

1. Click **"Export"** button
2. Choose format:
   - **JSON** - Machine-readable, includes all metadata
   - **CSV** - Spreadsheet-compatible
   - **HTML** - Beautiful visual report

## Example Scans

### Scan 1: Discover Subdomains

```
Target: example.com
Scan Type: DNS Only
Expected Results: 10-50 subdomains
Time: 30 seconds
```

**What you'll find:**
- Subdomains (www, mail, api, etc.)
- DNS records (A, MX, TXT, NS)
- IP addresses
- Nameservers

### Scan 2: Web Technology Stack

```
Target: example.com
Scan Type: Web Only
Expected Results: 20-100 findings
Time: 1-2 minutes
```

**What you'll find:**
- Web technologies (WordPress, React, etc.)
- Web server (Apache, Nginx)
- CDN usage (Cloudflare, Akamai)
- SSL/TLS certificate details
- Robots.txt entries
- API endpoints

### Scan 3: Search for Exposed Secrets

```
Target: your-github-org
Scan Type: Secrets
Expected Results: 0-10+ (hopefully 0!)
Time: 2-5 minutes
Requirements: GitHub API token
```

**What you'll find:**
- AWS keys
- API tokens
- Passwords in code
- Private keys
- Database credentials

### Scan 4: Full Infrastructure Recon

```
Target: example.com
Scan Type: Full Recon
Expected Results: 100-1000+ findings
Time: 10-30 minutes
```

**What you'll find:** Everything above plus:
- Cloud storage buckets (S3, Azure, GCP)
- Open ports and services
- Email addresses
- Social media profiles
- Breach correlations (if email found)
- Historical data from Wayback Machine

## Tips & Tricks

### 🎯 Better Results

1. **Add API Keys** - Edit `config/default_config.yaml`:
   ```yaml
   modules:
     shodan:
       api_key: "YOUR_KEY_HERE"
     github_search:
       api_key: "YOUR_GITHUB_TOKEN"
   ```

2. **Use Specific Scans** - Don't always use "Full Recon"
   - Start with DNS to understand attack surface
   - Then run Web to analyze applications
   - Finally run Secrets if you have API keys

3. **Filter Critical First** - Click "Critical" to see high-priority issues

### 🚀 Performance Tips

1. **Reduce Workers** if your computer is slow:
   ```yaml
   network:
     max_workers: 20  # Default is 50
   ```

2. **Disable Heavy Modules** if scanning is too slow:
   ```yaml
   modules:
     web_crawler:
       enabled: false  # Crawling can be slow
     port_scanner:
       enabled: false  # Port scanning is intensive
   ```

3. **Use Targeted Scans** instead of Full Recon

### 📊 Understanding Results

**Severity Levels:**
- 🔴 **Critical** - Exposed secrets, public buckets with data
- 🟠 **High** - Open admin panels, sensitive data exposure
- 🟡 **Medium** - Interesting findings worth investigating
- 🔵 **Low** - Minor issues
- ⚪ **Info** - Informational findings (most results)

**Common Finding Types:**
- `subdomain` - Discovered subdomain
- `dns_record` - DNS record (A, MX, TXT, etc.)
- `technology` - Detected web technology
- `secret` - Exposed credential or key
- `s3_bucket` - AWS S3 bucket found
- `open_port` - Open network port
- `email` - Email address discovered

## Common Issues

### Issue: No results found

**Solutions:**
- Target might not have much public info
- Try adding API keys for better results
- Check if target is correct (typos?)
- Some modules need time - wait a bit longer

### Issue: "API key not configured"

**Solution:**
1. Get API key from the service (see README.md)
2. Edit `config/default_config.yaml`
3. Add your key under the module section
4. Restart application

### Issue: Scan is very slow

**Solutions:**
- Reduce `max_workers` in config
- Disable slow modules (crawler, port_scanner)
- Use targeted scans (DNS Only, Web Only)
- Check your internet connection

### Issue: Application crashes

**Solutions:**
- Check `logs/platform.log` for errors
- Update all dependencies: `pip install -r requirements.txt --upgrade`
- Ensure Python 3.11+ is installed
- Report issue on GitHub with log file

## Next Steps

Now that you've done your first scan:

1. **Configure API Keys** - Get full functionality
   - [Shodan](https://account.shodan.io/) - Infrastructure intelligence
   - [GitHub](https://github.com/settings/tokens) - Code search
   - [Censys](https://censys.io/account/api) - Certificate data

2. **Learn More**
   - Read [README.md](README.md) for full feature list
   - Check [INSTALL.md](INSTALL.md) for detailed setup
   - Review module documentation

3. **Explore Advanced Features**
   - Project management
   - Correlation engine
   - Relationship graphs
   - Custom workflows
   - Report generation

4. **Build Standalone App**
   ```bash
   pyinstaller platform_intel.spec
   ```

## Getting Help

- **Documentation**: README.md, INSTALL.md
- **Logs**: Check `logs/platform.log`
- **GitHub**: Report issues
- **Community**: Join Discord/Forum

## Legal Notice

⚠️ **Important**: Only scan systems you own or have explicit permission to test. Unauthorized scanning may be illegal in your jurisdiction.

---

**Ready to become an OSINT master?** 🎓

Start with small scans, experiment with different targets, and gradually explore all 47 intelligence modules. Happy hunting! 🔍
