
"""
QUICK BUILD SCRIPT
==================
Run this after making any code changes to automatically:
1. Read the current version from setup.iss
2. Check if EXE already exists for this version
3. Build a new EXE with PyInstaller (if needed)
4. Name the EXE with the version number

Usage: python quick_build.py
       python quick_build.py --force   (rebuild even if exists)
"""

import subprocess
import sys
import re
import os
from pathlib import Path
from datetime import datetime

# Paths
PROJECT_DIR = Path(__file__).parent
SETUP_ISS = PROJECT_DIR / "setup.iss"
MAIN_SCRIPT = PROJECT_DIR / "encryptor_console.py"
DIST_DIR = PROJECT_DIR / "dist"
ICON_FILE = PROJECT_DIR / "icon.ico"


def get_version():
    """Read version from setup.iss"""
    try:
        content = SETUP_ISS.read_text()
        match = re.search(r'#define MyAppVersion "(\d+\.\d+\.\d+)"', content)
        return match.group(1) if match else "0.0.0"
    except:
        return "0.0.0"


def get_source_modified_time():
    """Get the last modification time of the source file"""
    return MAIN_SCRIPT.stat().st_mtime


def main():
    print()
    print("=" * 60)
    print("  QUICK BUILD - Quantum File Encryptor")
    print("=" * 60)
    print()
    print("  This script will:")
    print("    1. Read version from setup.iss")
    print("    2. Check if EXE already exists for this version")
    print("    3. Compare source modification time with EXE")
    print("    4. Build new EXE with PyInstaller (if needed)")
    print("    5. Open dist folder when complete")
    print()
    print("-" * 60)
    
    # Check for --force flag
    force_build = "--force" in sys.argv or "-f" in sys.argv
    
    # Get version
    version = get_version()
    exe_name = f"QuantumFileEncryptor_v{version}"
    exe_path = DIST_DIR / f"{exe_name}.exe"
    
    print()
    print(f"  [*] Version: {version}")
    print(f"  [*] Source:  {MAIN_SCRIPT.name}")
    print(f"  [*] Target:  {exe_name}.exe")
    print()
    
    # Check if EXE already exists
    if exe_path.exists() and not force_build:
        exe_time = datetime.fromtimestamp(exe_path.stat().st_mtime)
        src_time = datetime.fromtimestamp(get_source_modified_time())
        
        # Check if source is newer than EXE
        if src_time > exe_time:
            print("  [!] Source code has been modified since last build.")
            print(f"      Source: {src_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"      EXE:    {exe_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print()
            response = input("  Rebuild with changes? (y/n): ").strip().lower()
            if response != 'y':
                print()
                print("  [*] Build cancelled.")
                return 0
        else:
            print("  +========================================================+")
            print("  |         EXE ALREADY EXISTS FOR THIS VERSION!           |")
            print("  +========================================================+")
            print()
            print(f"  [OK] EXE:   {exe_path}")
            print(f"  [OK] Size:  {exe_path.stat().st_size / (1024*1024):.1f} MB")
            print(f"  [OK] Built: {exe_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print()
            print("  [*] No rebuild needed. Source unchanged.")
            print("  [*] Use 'python quick_build.py --force' to force rebuild.")
            print()
            
            # Ask if user wants to open dist folder
            response = input("  Open dist folder? (y/n): ").strip().lower()
            if response == 'y':
                subprocess.run(f'explorer "{DIST_DIR}"', shell=True)
            
            print()
            print("=" * 60)
            return 0
    
    # Check for icon
    icon_arg = f'--icon="{ICON_FILE}"' if ICON_FILE.exists() else ""
    
    # Build command
    cmd = f'pyinstaller --onefile --name "{exe_name}" {icon_arg} "{MAIN_SCRIPT}"'
    
    print(f"  [>] Building: {exe_name}.exe")
    print("-" * 60)
    print()
    
    # Run PyInstaller
    result = subprocess.run(cmd, shell=True, cwd=PROJECT_DIR)
    
    print()
    print("-" * 60)
    
    if result.returncode == 0:
        print()
        print("  +========================================================+")
        print("  |              BUILD SUCCESSFUL!                         |")
        print("  +========================================================+")
        print()
        print(f"  [OK] EXE:   {exe_path}")
        print(f"  [OK] Size:  {exe_path.stat().st_size / (1024*1024):.1f} MB")
        print(f"  [OK] Built: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Open dist folder
        print("  [*] Opening dist folder...")
        subprocess.run(f'explorer "{DIST_DIR}"', shell=True)
    else:
        print()
        print("  [ERROR] BUILD FAILED!")
        print("  Check the error messages above.")
    
    print()
    print("=" * 60)
    input("  Press Enter to exit...")
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
