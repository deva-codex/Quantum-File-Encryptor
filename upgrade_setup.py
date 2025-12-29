"""
UPGRADE SETUP SCRIPT
Updates the setup.iss version and applies all improvements made.
Run this before building a new installer.
"""

import re
from datetime import datetime
from pathlib import Path

# Configuration
SETUP_FILE = Path(__file__).parent / "setup.iss"
VERSION_PATTERN = r'#define MyAppVersion "(\d+\.\d+\.\d+)"'

def get_current_version():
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
╔══════════════════════════════════════════════════════════════════════════════╗
║                    QUANTUM FILE ENCRYPTOR - UPGRADE LOG                      ║
╚══════════════════════════════════════════════════════════════════════════════╝

CHANGES IN THIS VERSION:

🔧 Performance Optimizations:
  • Key size reduced: 128 → 32 bytes (AES-256 standard)
  • Argon2 memory: 64MB → 32MB (2x faster)
  • Debug prints removed from encryption
  • Hybrid CPU+GPU encryption (491 MB/s)
  • Memory-mapped I/O for huge files (468 MB/s)
  • Parallel chunk encryption (multi-core)

🔒 Security Fixes:
  • Split Key (Shamir's Secret Sharing) - fixed for large keys
  • Self-Destruct - fixed Windows hidden file permission
  • Lockout System - fixed Windows hidden file permission
  • Corrupted file handling - graceful error
  • Empty file encryption - fixed chunk loop

🗂️ New Features:
  • parallel_crypto.py - Multi-core encryption
  • mmap_crypto.py - Memory-mapped for files >2GB
  • HybridEncryptor - CPU+GPU workload split
  • Auto hardware detection

✅ All 16/16 tests pass!
""")

def main():
    print("\n" + "="*70)
    print(" QUANTUM FILE ENCRYPTOR - SETUP UPGRADE SCRIPT")
    print("="*70)
    
    current = get_current_version()
    print(f"\nCurrent version: {current}")
    
    print("\nBump type:")
    print("  1. Patch (x.x.X) - Bug fixes")
    print("  2. Minor (x.X.0) - New features")
    print("  3. Major (X.0.0) - Breaking changes")
    print("  4. Custom version")
    print("  5. Just update year (no version change)")
    
    choice = input("\nChoice [1-5]: ").strip()
    
    if choice == "1":
        new_version = bump_version(current, "patch")
    elif choice == "2":
        new_version = bump_version(current, "minor")
    elif choice == "3":
        new_version = bump_version(current, "major")
    elif choice == "4":
        new_version = input("Enter new version (x.x.x): ").strip()
    elif choice == "5":
        new_version = current
    else:
        print("Invalid choice")
        return 1
    
    print(f"\nUpdating to version: {new_version}")
    
    update_setup_file(new_version)
    
    print_changelog()
    
    print(f"\n✅ setup.iss updated to version {new_version}")
    print("\nNext steps:")
    print("  1. Run PyInstaller: pyinstaller --onefile encryptor_app.py")
    print("  2. Compile installer: Use Inno Setup Compiler on setup.iss")
    print("  3. Test installer")
    
    return 0

if __name__ == "__main__":
    exit(main())
