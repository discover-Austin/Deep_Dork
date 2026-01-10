# Windows Installation Guide

## Quick Install (Recommended)

Open PowerShell in the `Deep_Dork` directory and run:

```powershell
# Install all dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

That's it! The GUI should launch.

## Step-by-Step Installation

### 1. Check Python Version

```powershell
python --version
```

**Requirements:** Python 3.9 or higher (3.11+ recommended)

If you don't have Python 3.9+:
- Download from: https://www.python.org/downloads/
- Make sure to check "Add Python to PATH" during installation

### 2. Install Dependencies

```powershell
cd C:\Users\grand\Deep_Dork
pip install -r requirements.txt
```

This will install all required packages (~60 dependencies).

**Note:** Installation may take 2-5 minutes.

### 3. Run the Application

```powershell
python main.py
```

The GUI window should appear!

## Common Issues

### Issue: "pip not found"

**Solution:**
```powershell
python -m pip install -r requirements.txt
```

### Issue: "Permission denied"

**Solution:** Run PowerShell as Administrator, or use user installation:
```powershell
pip install --user -r requirements.txt
```

### Issue: "Module not found" errors when running

**Solution:** Make sure you're in the Deep_Dork directory:
```powershell
cd C:\Users\grand\Deep_Dork
python main.py
```

### Issue: Some packages fail to install (playwright, selenium)

**Solution:** Install minimal version without optional dependencies:
```powershell
pip install -r requirements.txt --no-deps
pip install customtkinter aiohttp dnspython aiosqlite pyyaml beautifulsoup4 requests networkx
```

Then run:
```powershell
python main.py
```

The application will work with core modules. Optional modules (screenshot, advanced crawling) will be disabled.

## Building Standalone .exe

If you want to create a standalone executable:

```powershell
# Install PyInstaller
pip install pyinstaller

# Build the executable
pyinstaller platform_intel.spec

# The .exe will be in: dist\SecurityIntelPlatform.exe
```

You can then run `dist\SecurityIntelPlatform.exe` without Python installed.

## Quick Test

To verify everything works:

```powershell
python -c "import customtkinter; import aiohttp; import yaml; print('All core dependencies installed!')"
```

If no errors, you're good to go!

## Running Without All Dependencies

If you just want to test the core functionality, create a minimal requirements file:

```powershell
# Create minimal-requirements.txt
@"
customtkinter>=5.2.0
aiohttp>=3.9.0
dnspython>=2.4.0
aiosqlite>=0.19.0
pyyaml>=6.0.0
beautifulsoup4>=4.12.0
requests>=2.31.0
networkx>=3.2.0
"@ | Out-File -Encoding utf8 minimal-requirements.txt

# Install minimal dependencies
pip install -r minimal-requirements.txt

# Run
python main.py
```

## Next Steps

Once running:
1. Click "New Project" to create your first project
2. Enter a target domain (e.g., `example.com`)
3. Click "DNS Only" for a quick test scan
4. See results appear in real-time!

## Troubleshooting

**Application won't start?**
- Check `logs/platform.log` for errors
- Ensure you're using Python 3.9+
- Try running: `python -m main` instead of `python main.py`

**No GUI appears?**
- CustomTkinter requires tkinter (comes with Python)
- On some systems, you may need to reinstall Python with tkinter support

**Need help?**
- Check README.md for full documentation
- See QUICKSTART.md for usage guide
- Check GitHub Issues for known problems
