"""
BUILD SCRIPT - Automates the entire release process
1. Runs upgrade_setup.py to bump version
2. Creates .exe with PyInstaller
3. Compiles installer with Inno Setup
4. Creates GitHub release (optional)
"""

import subprocess
import sys
import os
import re
from pathlib import Path
from datetime import datetime

# Paths
PROJECT_DIR = Path(__file__).parent
SETUP_ISS = PROJECT_DIR / "setup.iss"
MAIN_SCRIPT = PROJECT_DIR / "encryptor_console.py"
DIST_DIR = PROJECT_DIR / "dist"

# Inno Setup paths (try common locations)
INNO_PATHS = [
    r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    r"C:\Program Files\Inno Setup 6\ISCC.exe",
    r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe",
]


def get_version():
    """Read version from setup.iss"""
    content = SETUP_ISS.read_text()
    match = re.search(r'#define MyAppVersion "(\d+\.\d+\.\d+)"', content)
    return match.group(1) if match else "0.0.0"


def run_cmd(cmd, desc):
    """Run a command and show output"""
    print(f"\n{'='*60}")
    print(f"  {desc}")
    print(f"{'='*60}")
    print(f"  > {cmd}\n")
    
    result = subprocess.run(cmd, shell=True, cwd=PROJECT_DIR)
    
    if result.returncode != 0:
        print(f"\n[ERROR] {desc} failed!")
        return False
    
    print(f"\n[OK] {desc} completed!")
    return True


def step1_upgrade_version():
    """Run upgrade script to bump version"""
    print("\n" + "="*60)
    print("  STEP 1: Upgrade Version")
    print("="*60)
    
    import upgrade_setup
    upgrade_setup.main()
    
    return True


def step2_pyinstaller():
    """Build .exe with PyInstaller"""
    # Check if pyinstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    cmd = f'pyinstaller --onefile --name QuantumFileEncryptor "{MAIN_SCRIPT}"'
    return run_cmd(cmd, "STEP 2: Build EXE with PyInstaller")


def step3_inno_setup():
    """Compile installer with Inno Setup"""
    # Find Inno Setup
    iscc = None
    for path in INNO_PATHS:
        if Path(path).exists():
            iscc = path
            break
    
    if not iscc:
        print("\n[WARNING] Inno Setup not found!")
        print("Please install from: https://jrsoftware.org/isdl.php")
        print(f"Or manually compile: {SETUP_ISS}")
        return False
    
    cmd = f'"{iscc}" "{SETUP_ISS}"'
    return run_cmd(cmd, "STEP 3: Compile Installer with Inno Setup")


def step4_git_tag():
    """Create git tag for release"""
    version = get_version()
    tag = f"v{version}"
    
    print("\n" + "="*60)
    print("  STEP 4: Create Git Tag")
    print("="*60)
    
    # Check if tag exists
    result = subprocess.run(f'git tag -l "{tag}"', shell=True, capture_output=True, text=True)
    if tag in result.stdout:
        print(f"  Tag {tag} already exists, skipping...")
        return True
    
    # Create and push tag
    run_cmd(f'git tag -a {tag} -m "Release {version}"', "Creating tag")
    run_cmd(f'git push origin {tag}', "Pushing tag")
    
    print(f"\n  GitHub release URL:")
    print(f"  https://github.com/R-A-V-A-N-A/Quantum-File-Encryptor/releases/tag/{tag}")
    
    return True


def main():
    print("""
========================================================================
         QUANTUM FILE ENCRYPTOR - BUILD SCRIPT
========================================================================
    
This script will:
  1. Upgrade version (auto-bump from GitHub)
  2. Build .exe with PyInstaller
  3. Compile installer with Inno Setup
  4. Create GitHub release tag

""")
    
    input("Press Enter to start build process...")
    
    # Run steps
    step1_upgrade_version()
    
    if not step2_pyinstaller():
        print("\n[ERROR] Build failed at PyInstaller step")
        return 1
    
    step3_inno_setup()  # Don't fail if Inno not installed
    
    step4_git_tag()
    
    # Summary
    version = get_version()
    print("\n" + "="*60)
    print("  BUILD COMPLETE!")
    print("="*60)
    print(f"""
  Version:    {version}
  EXE:        {DIST_DIR / 'QuantumFileEncryptor.exe'}
  Installer:  Check OutputDir in setup.iss
  
  To publish:
    1. Go to GitHub Releases
    2. Create release from tag v{version}
    3. Upload the installer
""")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
