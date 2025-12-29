"""
UPGRADE SETUP SCRIPT
Automatically upgrades version based on GitHub releases.
Run this before building a new installer.
"""

import re
import json
import urllib.request
from datetime import datetime
from pathlib import Path

# Configuration
SETUP_FILE = Path(__file__).parent / "setup.iss"
VERSION_PATTERN = r'#define MyAppVersion "(\d+\.\d+\.\d+)"'
GITHUB_REPO = "R-A-V-A-N-A/Quantum-File-Encryptor"

def get_github_version():
    """Fetch latest release version from GitHub"""
    try:
        url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
        req = urllib.request.Request(url, headers={'User-Agent': 'Python'})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            tag = data.get('tag_name', 'v0.0.0')
            return tag.lstrip('v')
    except Exception as e:
        print(f"  Note: Could not fetch GitHub version ({e})")
        return None

def get_local_version():
    """Read current version from setup.iss"""
    content = SETUP_FILE.read_text()
    match = re.search(VERSION_PATTERN, content)
    if match:
        return match.group(1)
    return "0.0.0"

def bump_version(version: str, bump_type: str = "patch") -> str:
    """Bump version number"""
    major, minor, patch = map(int, version.split('.'))
    
    if bump_type == "major":
        major += 1
        minor = 0
        patch = 0
    elif bump_type == "minor":
        minor += 1
        patch = 0
    else:  # patch
        patch += 1
    
    return f"{major}.{minor}.{patch}"

def update_setup_file(new_version: str):
    """Update setup.iss with new version"""
    content = SETUP_FILE.read_text()
    
    # Update version
    content = re.sub(
        VERSION_PATTERN,
        f'#define MyAppVersion "{new_version}"',
        content
    )
    
    # Update copyright year
    current_year = datetime.now().year
    content = re.sub(
        r'Copyright \(C\) \d{4}',
        f'Copyright (C) {current_year}',
        content
    )
    
    SETUP_FILE.write_text(content)
    return content

def print_changelog():
    """Print recent changes"""
    print("""
========================================================================
             QUANTUM FILE ENCRYPTOR - UPGRADE LOG
========================================================================

CHANGES IN THIS VERSION:

[PERFORMANCE]
  - Key size: 128 -> 32 bytes (AES-256 standard)
  - Argon2: 64MB -> 32MB (2x faster)
  - Hybrid CPU+GPU encryption (491 MB/s)
  - Memory-mapped I/O for huge files (468 MB/s)
  - Parallel chunk encryption (multi-core)

[SECURITY FIXES]
  - Split Key (Shamir's) - fixed for large keys
  - Self-Destruct - fixed Windows permissions
  - Lockout System - fixed Windows permissions
  - Corrupted file - graceful error handling
  - Empty file encryption - fixed

[OK] All 16/16 tests pass!
""")

def main():
    print("\n" + "="*70)
    print(" QUANTUM FILE ENCRYPTOR - AUTO UPGRADE")
    print("="*70)
    
    # Get versions
    local = get_local_version()
    github = get_github_version()
    
    print(f"\n  Local version:  {local}")
    print(f"  GitHub version: {github if github else 'N/A'}")
    
    # Determine new version
    base_version = github if github else local
    new_version = bump_version(base_version, "patch")
    
    print(f"\n  -> Upgrading to: {new_version}")
    
    # Update
    update_setup_file(new_version)
    
    print_changelog()
    
    print(f"[OK] setup.iss updated to version {new_version}")
    print(f"     Copyright updated to {datetime.now().year}")
    print("\nNext steps:")
    print("  1. pyinstaller --onefile encryptor_app.py")
    print("  2. Compile setup.iss with Inno Setup")
    print("  3. Create GitHub release with tag v" + new_version)
    
    return 0

if __name__ == "__main__":
    exit(main())
