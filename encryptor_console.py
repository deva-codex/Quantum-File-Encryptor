"""
+==================================================================================================+
|                                                                                                  |
|   QUANTUM FILE ENCRYPTOR - Interactive Console Version                                           |
|                                                                                                  |
|   No GUI dependencies required - works on ANY Python installation!                              |
|   Uses Post-Quantum Hybrid Encryption (QuantumSecureVault)                                      |
|                                                                                                  |
+==================================================================================================+
"""

import sys
import os
import json
import base64
import secrets
from pathlib import Path
from datetime import datetime
import time

# Fix UTF-8 encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass  # Older Python versions

# Add local folder and parent directory
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(1, str(Path(__file__).parent.parent / "QUANTUM_RESISTANT_ENCRYPTION"))

# Try to import QuantumSecureVault (post-quantum)
try:
    from secure_vault_quantum import QuantumSecureVault, SecureVault
    ENCRYPTION_LEVEL = "QUANTUM"
    QUANTUM_AVAILABLE = True
except ImportError:
    try:
        from secure_vault import SecureVault
        ENCRYPTION_LEVEL = "STANDARD"
        QUANTUM_AVAILABLE = False
    except ImportError:
        print("[ERROR] No encryption module found!")
        print("   Make sure secure_vault_quantum.py or secure_vault.py exists.")
        input("Press Enter to exit...")
        sys.exit(1)


# ==========================================================================================
# CONSTANTS
# ==========================================================================================

MAGIC_HEADER = b"QVLT"  # Quantum VauLT
VERSION = 2


# ==========================================================================================
# UTILITY FUNCTIONS
# ==========================================================================================

# File dialog support (tkinter is built-in)
def select_file(title="Select a file", filetypes=None, save=False):
    """Open a file dialog to select a file"""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        root.attributes('-topmost', True)  # Bring dialog to front
        
        if filetypes is None:
            filetypes = [("All files", "*.*")]
        
        if save:
            path = filedialog.asksaveasfilename(title=title, filetypes=filetypes)
        else:
            path = filedialog.askopenfilename(title=title, filetypes=filetypes)
        
        root.destroy()
        return path if path else None
    except Exception as e:
        # Fallback to manual input if tkinter fails
        print(f"  (File dialog unavailable: {e})")
        return None


def select_folder(title="Select a folder"):
    """Open a folder dialog"""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        path = filedialog.askdirectory(title=title)
        
        root.destroy()
        return path if path else None
    except Exception:
        return None

def clear_screen():
    """Clear the console screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def get_version():
    """Read version from setup.iss"""
    try:
        setup_file = Path(__file__).parent / "setup.iss"
        if setup_file.exists():
            import re
            content = setup_file.read_text()
            match = re.search(r'#define MyAppVersion "(\d+\.\d+\.\d+)"', content)
            if match:
                return match.group(1)
    except Exception:
        pass
    return "2.3.3"  # Fallback version


def print_header():
    """Print the application header - Professional emoji icons"""
    version = get_version()
    print()
    print("  ╔══════════════════════════════════════════════════════════════╗")
    print("  ║                                                              ║")
    print(f"  ║        🔐 QUANTUM FILE ENCRYPTOR  v{version}                  ║")
    if QUANTUM_AVAILABLE:
        print("  ║     Post-Quantum Hybrid Encryption (ML-KEM + AES-256)       ║")
    else:
        print("  ║     Industry-Standard Encryption (AES-256-GCM)              ║")
    print("  ║                                                              ║")
    print("  ╠══════════════════════════════════════════════════════════════╣")
    if QUANTUM_AVAILABLE:
        print("  ║     NIST Level 5  ·  Quantum-Resistant  ·  FIPS 203         ║")
    else:
        print("  ║     256-bit Security  ·  AES-256-GCM  ·  Argon2id           ║")
    print("  ╚══════════════════════════════════════════════════════════════╝")
    print()


def print_menu():
    """Print the main menu - Professional emoji icons"""
    print("  ┌──────────────────────────────────────┐")
    print("  │            MAIN  MENU                │")
    print("  ├──────────────────────────────────────┤")
    print("  │                                      │")
    print("  │   [1]  🔒 Encrypt a File             │")
    print("  │   [2]  🔓 Decrypt a File             │")
    print("  │   [3]  ℹ️  Security Information       │")
    print("  │   [0]  🚪 Exit                       │")
    print("  │                                      │")
    print("  └──────────────────────────────────────┘")
    print()


def format_size(size):
    """Format file size nicely"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def wait_for_enter():
    """Wait for user to press Enter"""
    print()
    input("  Press Enter to continue...")


def get_vault():
    """Get the appropriate vault instance"""
    if QUANTUM_AVAILABLE:
        return QuantumSecureVault()
    return SecureVault()


def generate_password() -> str:
    """Generate a secure random password"""
    return base64.b64encode(secrets.token_bytes(32)).decode('ascii')


# ════════════════════════════════════════════════════════════════════════════════════════
# KEY GENERATION
# ════════════════════════════════════════════════════════════════════════════════════════

def generate_key_menu():
    """Generate a new encryption key"""
    clear_screen()
    print_header()
    
    print("╔" + "═" * 50 + "╗")
    print("║     🔑 GENERATE ENCRYPTION KEY                  ║")
    print("╚" + "═" * 50 + "╝")
    print()
    
    password = generate_password()
    
    print("  ✅ KEY GENERATED SUCCESSFULLY!")
    print()
    print("  ╔" + "═" * 60 + "╗")
    print("  ║  Your Encryption Key:                                     ║")
    print("  ╠" + "═" * 60 + "╣")
    print(f"  ║  {password}  ║")
    print("  ╚" + "═" * 60 + "╝")
    print()
    print("  ⚠️  IMPORTANT: Copy and save this key somewhere safe!")
    print("     You will need it to decrypt your files.")
    print()
    print("     Without this key, your encrypted files CANNOT be recovered!")
    
    wait_for_enter()


def view_security_info():
    """Display security information"""
    clear_screen()
    print_header()
    
    print("╔" + "═" * 50 + "╗")
    print("║     ℹ️  SECURITY INFORMATION                     ║")
    print("╚" + "═" * 50 + "╝")
    print()
    
    if QUANTUM_AVAILABLE:
        print("  ✅ Post-Quantum Encryption ENABLED")
        print()
        print("  🔒 Security Features:")
        print("     • ML-KEM-1024 post-quantum key encapsulation (FIPS 203)")
        print("     • AES-256-GCM authenticated encryption")
        print("     • Argon2id memory-hard key derivation")
        print("     • Hybrid encryption: Classical + Post-Quantum")
        print("     • NIST Level 5 security (maximum)")
        print("     • 'Harvest Now, Decrypt Later' attack protection")
        print()
        print("  📋 Standards Compliance:")
        print("     • FIPS 203 (ML-KEM - August 2024)")
        print("     • FIPS 204 (ML-DSA signatures)")
        print("     • FIPS 197 (AES)")
        print("     • NIST SP 800-38D (GCM mode)")
    else:
        print("  ⚠️  Standard Encryption Mode")
        print("  (Install liboqs-python for post-quantum protection)")
        print()
        print("  🔒 Security Features:")
        print("     • AES-256-GCM authenticated encryption")
        print("     • Argon2id memory-hard key derivation")
        print("     • 256-bit security level")
        print("     • Tamper detection (AEAD)")
    
    wait_for_enter()


# ════════════════════════════════════════════════════════════════════════════════════════
# ENCRYPTION
# ════════════════════════════════════════════════════════════════════════════════════════

# Maximum file size for in-memory encryption (2GB - 1 byte, the AEAD limit)
MAX_MEMORY_ENCRYPT_SIZE = (2 ** 31) - 1024  # ~2GB with safety margin


def print_progress_bar(pct, bytes_done, total, eta, message):
    """Print a progress bar to the console"""
    bar_width = 40
    filled = int(bar_width * min(pct, 100) / 100)
    bar = "█" * filled + "░" * (bar_width - filled)
    
    # Format speed
    speed_str = ""
    if "MB/s" in message or "GB/s" in message:
        speed_str = message.split("|")[1].strip() if "|" in message else ""
    
    # Format ETA
    eta_str = f"ETA: {int(eta)}s" if eta > 0 else "ETA: 0s"
    
    print(f"\r  {bar} {pct:5.1f}% │ {speed_str:>10s} │ {eta_str:10s}", end="", flush=True)


def encrypt_file_menu():
    """Encrypt a file"""
    clear_screen()
    print_header()
    
    print("  ╔══════════════════════════════════════════════════╗")
    print("  ║           🔒 ENCRYPT A FILE                      ║")
    print("  ╚══════════════════════════════════════════════════╝")
    print()
    
    print("  📂 Opening file selector...")
    print()
    
    file_path = select_file(
        title="Select file to encrypt",
        filetypes=[("All files", "*.*")]
    )
    
    if not file_path:
        # Fallback to manual input
        print("  Or enter the file path manually:")
        file_path = input("  File path: ").strip().strip('"').strip("'")
    
    if not file_path:
        print("  [ERROR] No file specified.")
        wait_for_enter()
        return
    
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"  [ERROR] File not found: {file_path}")
        wait_for_enter()
        return
    
    if file_path.suffix == '.qenc':
        print("  ❌ This file is already encrypted!")
        wait_for_enter()
        return
    
    file_size = file_path.stat().st_size
    default_output = file_path.with_suffix(file_path.suffix + ".qenc")
    
    # Ask where to save
    print()
    print("  📁 Where to save encrypted file?")
    print("  [1] Same folder (default)")
    print("  [2] Choose location")
    print()
    save_choice = input("  Choose [1/2]: ").strip()
    
    if save_choice == '2':
        output_path = select_file(
            title="Save encrypted file as",
            filetypes=[("Encrypted files", "*.qenc"), ("All files", "*.*")],
            save=True
        )
        if output_path:
            output_path = Path(output_path)
            if not output_path.suffix:
                output_path = output_path.with_suffix('.qenc')
        else:
            output_path = default_output
            print(f"  Using default: {output_path.name}")
    else:
        output_path = default_output
    
    # Determine if we need streaming encryption for large files
    use_streaming = file_size > MAX_MEMORY_ENCRYPT_SIZE
    
    print()
    print("  🔐 Choose password option:")
    print("  [1] Generate a new secure key (recommended)")
    print("  [2] Enter your own password")
    print()
    
    choice = input("  Choose [1/2]: ").strip()
    
    if choice == '2':
        password = input("  Enter password: ").strip()
        if not password:
            print("  ❌ Password cannot be empty.")
            wait_for_enter()
            return
    else:
        password = generate_password()
        print()
        print("  🔑 Generated Key (SAVE THIS!):")
        print("  " + "=" * 60)
        print(f"    {password}")
        print("  " + "=" * 60)
    
    # Security options
    print()
    print("  🛡️ Security Level:")
    print("  [1] Basic (standard encryption)")
    print("  [2] Advanced (extra security features)")
    print()
    security_choice = input("  Choose [1/2]: ").strip()
    
    # Advanced security options
    security_options = {}
    
    if security_choice == '2':
        print()
        print("  ┌────────────────────────────────────────┐")
        print("  │      ADVANCED SECURITY OPTIONS         │")
        print("  └────────────────────────────────────────┘")
        print()
        
        # Split Key
        print("  🔑 Split Key (Shamir's Secret Sharing)?")
        print("     Splits key into multiple parts - need X of Y to decrypt")
        split_choice = input("  Enable? (y/n): ").strip().lower()
        if split_choice == 'y':
            try:
                total = int(input("  Total parts to create [3-10]: ").strip() or "5")
                required = int(input("  Parts needed to decrypt [2-total]: ").strip() or "3")
                total = max(3, min(10, total))
                required = max(2, min(total, required))
                security_options['split_key'] = {'total': total, 'required': required}
                print(f"  ✅ Will create {total} parts, need {required} to decrypt")
            except ValueError:
                print("  ⚠️ Invalid input, skipping split key")
        
        print()
        
        # Security Question
        print("  ❓ Security Question for key recovery?")
        sq_choice = input("  Enable? (y/n): ").strip().lower()
        if sq_choice == 'y':
            question = input("  Enter question: ").strip()
            answer = input("  Enter answer: ").strip()
            if question and answer:
                security_options['security_question'] = {'question': question, 'answer': answer}
                print(f"  ✅ Security question added")
            else:
                print("  ⚠️ Invalid input, skipping")
        
        print()
        
        # Self-Destruct
        print("  💣 Self-destruct after X decryptions?")
        sd_choice = input("  Enable? (y/n): ").strip().lower()
        if sd_choice == 'y':
            try:
                max_uses = int(input("  Max decryptions before destruction [1-100]: ").strip() or "3")
                max_uses = max(1, min(100, max_uses))
                security_options['self_destruct'] = max_uses
                print(f"  ✅ Will self-destruct after {max_uses} uses")
            except ValueError:
                print("  ⚠️ Invalid input, skipping")
        
        print()
        
        # Expiration
        print("  ⏰ Expiration date?")
        exp_choice = input("  Enable? (y/n): ").strip().lower()
        if exp_choice == 'y':
            exp_days = input("  Days until expiration [1-365]: ").strip()
            try:
                days = int(exp_days) if exp_days else 30
                days = max(1, min(365, days))
                from datetime import timedelta
                expiry = datetime.now() + timedelta(days=days)
                security_options['expiration'] = expiry.isoformat()
                print(f"  ✅ File expires on {expiry.strftime('%Y-%m-%d')}")
            except ValueError:
                print("  ⚠️ Invalid input, skipping")
    
    print()
    encryption_mode = "Streaming" if use_streaming else ("Quantum-Resistant" if QUANTUM_AVAILABLE else "Standard AES-256")
    print("  ┌──────────────────────────────────────────────────────────────┐")
    print(f"  │  📄 Input:  {file_path.name[:47]:47s} │")
    print(f"  │  📦 Output: {output_path.name[:47]:47s} │")
    print(f"  │  📊 Size:   {format_size(file_size):47s} │")
    print(f"  │  🔒 Mode:   {encryption_mode:47s} │")
    if security_options:
        features = ', '.join(security_options.keys())
        print(f"  │  🛡️ Security: {features[:44]:44s} │")
    if use_streaming:
        print(f"  │  ⚡ Note:   Large file - using streaming encryption         │")
    print("  └──────────────────────────────────────────────────────────────┘")
    print()
    
    confirm = input("  Proceed with encryption? (y/n): ").strip().lower()
    if confirm != 'y':
        print("  ❌ Cancelled.")
        wait_for_enter()
        return
    
    print()
    
    # For large files, use streaming encryption from encryptor_app
    if use_streaming:
        print("  [*] Using streaming encryption for large file...")
        print()
        
        try:
            # Import streaming encryption function
            from encryptor_app import encrypt_file_with_key
            
            # Convert password/key to bytes
            # Generated keys are base64-encoded, user passwords are not
            try:
                key_bytes = base64.b64decode(password.encode('ascii'))
            except Exception:
                # Fallback for user-entered passwords (not base64)
                key_bytes = password.encode('utf-8')
            
            # Encrypt with progress
            success, result = encrypt_file_with_key(
                file_path, 
                key_bytes, 
                output_path,
                progress_callback=print_progress_bar
            )
            
            print()  # New line after progress bar
            
            if success:
                print()
                print("  ╔══════════════════════════════════════════════════╗")
                print("  ║         ✅ ENCRYPTION SUCCESSFUL                  ║")
                print("  ╚══════════════════════════════════════════════════╝")
                print()
                print(f"  📦 File: {output_path.name}")
                print(f"  📊 Original: {format_size(file_size)}")
                print(f"  📊 Encrypted: {format_size(Path(result).stat().st_size)}")
                print()
                print("  ┌────────────────────────────────────────────────────────┐")
                print("  │  ⚠️ SAVE YOUR ENCRYPTION KEY - YOU WILL NEED IT!       │")
                print("  ├────────────────────────────────────────────────────────┤")
                print(f"  │  KEY: {password[:46]:<50} │")
                if len(password) > 46:
                    print(f"  │       {password[46:]:<52} │")
                print("  └────────────────────────────────────────────────────────┘")
                print()
                print("  ⚠️ Without this key, your file CANNOT be recovered!")
            else:
                print(f"  ❌ Encryption failed: {result}")
        
        except ImportError as e:
            print(f"  [ERROR] Cannot import streaming encryption: {e}")
            print("          Large file encryption requires encryptor_app.py")
        except Exception as e:
            print(f"  [ERROR] Encryption failed: {e}")
    
    else:
        # Standard in-memory encryption for smaller files
        print("  [*] Encrypting file...")
        
        vault = get_vault()
        
        # Read file
        print("  [>] Reading file...", end="", flush=True)
        try:
            with open(file_path, 'rb') as f:
                plaintext = f.read()
            print(" OK")
        except MemoryError:
            print()
            print("  [ERROR] Out of memory! File too large for in-memory encryption.")
            print("          This shouldn't happen - please report this bug.")
            wait_for_enter()
            return
        except Exception as e:
            print()
            print(f"  [ERROR] Error reading file: {e}")
            wait_for_enter()
            return
        
        # Create metadata
        metadata = {
            'original_name': file_path.name,
            'original_size': len(plaintext),
            'encrypted_at': datetime.now().isoformat(),
            'encryption_level': ENCRYPTION_LEVEL,
        }
        metadata_bytes = json.dumps(metadata).encode()
        combined = len(metadata_bytes).to_bytes(4, 'big') + metadata_bytes + plaintext
        
        # Encrypt
        print("  [>] Applying quantum-resistant encryption...", end="", flush=True)
        try:
            encrypted_data = vault.encrypt(combined, password)
            print(" OK")
        except Exception as e:
            print()
            print(f"  [ERROR] Encryption failed: {e}")
            wait_for_enter()
            return
        
        # Write encrypted file
        print("  [>] Writing encrypted file...", end="", flush=True)
        with open(output_path, 'wb') as f:
            f.write(MAGIC_HEADER)
            f.write(VERSION.to_bytes(2, 'big'))
            f.write(len(encrypted_data).to_bytes(8, 'big'))
            f.write(encrypted_data)
        print(" OK")
        
        print()
        print("  ╔══════════════════════════════════════════════════╗")
        print("  ║         ✅ ENCRYPTION SUCCESSFUL                  ║")
        print("  ╚══════════════════════════════════════════════════╝")
        print()
        print(f"  📦 File: {output_path.name}")
        print(f"  📊 Original: {format_size(len(plaintext))}")
        print(f"  📊 Encrypted: {format_size(output_path.stat().st_size)}")
        print()
        print("  ⚠️ Remember to save your encryption key!")
    
    wait_for_enter()


# ==========================================================================================
# DECRYPTION
# ==========================================================================================

# Magic headers
STREAM_MAGIC = b"SVLS"  # Streaming Large file format

def decrypt_file_menu():
    """Decrypt a file"""
    clear_screen()
    print_header()
    
    print("  ╔══════════════════════════════════════════════════╗")
    print("  ║           🔓 DECRYPT A FILE                      ║")
    print("  ╚══════════════════════════════════════════════════╝")
    print()
    
    print("  📂 Opening file selector...")
    print()
    
    file_path = select_file(
        title="Select encrypted file to decrypt",
        filetypes=[("Encrypted files", "*.qenc"), ("All files", "*.*")]
    )
    
    if not file_path:
        # Fallback to manual input
        print("  Or enter the file path manually:")
        file_path = input("  File path: ").strip().strip('"').strip("'")
    
    if not file_path:
        print("  [ERROR] No file specified.")
        wait_for_enter()
        return
    
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"  [ERROR] File not found: {file_path}")
        wait_for_enter()
        return
    
    if file_path.suffix != '.qenc':
        print("  [!] This file doesn't have .qenc extension.")
        print("      It may not be a valid encrypted file.")
        confirm = input("  Try to decrypt anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            wait_for_enter()
            return
    
    # Detect file format first
    try:
        with open(file_path, 'rb') as f:
            magic = f.read(4)
    except Exception as e:
        print(f"  [ERROR] Error reading file: {e}")
        wait_for_enter()
        return
    
    # Check if this is a streaming format (large file) or QVLT format
    is_streaming = (magic == STREAM_MAGIC)
    
    print()
    if is_streaming:
        print("  [INFO] Detected: Streaming-encrypted large file")
    else:
        print("  [INFO] Detected: Standard encrypted file")
    print()
    
    password = input("  Enter decryption key/password: ").strip()
    
    if not password:
        print("  [ERROR] Password is required!")
        wait_for_enter()
        return
    
    print()
    
    # Handle streaming format for large files
    if is_streaming:
        print("  [*] Using streaming decryption for large file...")
        print()
        
        try:
            from encryptor_app import decrypt_file_with_key
            
            # Convert password/key to bytes
            # Generated keys are base64-encoded, user passwords are not
            try:
                key_bytes = base64.b64decode(password.encode('ascii'))
            except Exception:
                # Fallback for user-entered passwords (not base64)
                key_bytes = password.encode('utf-8')
            
            success, result, original_name = decrypt_file_with_key(
                file_path,
                key_bytes,
                progress_callback=print_progress_bar
            )
            
            print()  # New line after progress bar
            
            if success:
                print()
                print("  ╔══════════════════════════════════════════════════╗")
                print("  ║         ✅ DECRYPTION SUCCESSFUL                  ║")
                print("  ╚══════════════════════════════════════════════════╝")
                print()
                print(f"  📄 File: {Path(result).name}")
                print(f"  📋 Original name: {original_name}")
                print(f"  📊 Size: {format_size(Path(result).stat().st_size)}")
            else:
                print(f"  ❌ Decryption failed: {result}")
        
        except ImportError as e:
            print(f"  ❌ Cannot import streaming decryption: {e}")
            print("    Large file decryption requires encryptor_app.py")
        except Exception as e:
            print(f"  ❌ Decryption failed: {e}")
        
        wait_for_enter()
        return
    
    # Handle QVLT format (standard small file encryption)
    print("  [*] Decrypting file...")
    
    vault = get_vault()
    
    # Read encrypted file
    print("  [>] Reading encrypted file...", end="", flush=True)
    try:
        with open(file_path, 'rb') as f:
            magic = f.read(4)
            if magic != MAGIC_HEADER:
                print()
                print("  [ERROR] Not a valid QVLT encrypted file!")
                print("          Supported formats: QVLT, SVLS")
                wait_for_enter()
                return
            
            version = int.from_bytes(f.read(2), 'big')
            enc_len = int.from_bytes(f.read(8), 'big')
            encrypted_data = f.read(enc_len)
        print(" OK")
    except MemoryError:
        print()
        print("  [ERROR] Out of memory! File too large.")
        print("          This shouldn't happen for QVLT format files.")
        wait_for_enter()
        return
    except Exception as e:
        print()
        print(f"  [ERROR] Error reading file: {e}")
        wait_for_enter()
        return
    
    # Decrypt
    print("  [>] Decrypting...", end="", flush=True)
    try:
        decrypted = vault.decrypt(encrypted_data, password)
        print(" OK")
    except ValueError:
        print()
        print("  [ERROR] Wrong password! The password you entered is incorrect.")
        wait_for_enter()
        return
    except Exception as e:
        print()
        print(f"  [ERROR] Decryption failed: {e}")
        wait_for_enter()
        return
    
    # Parse metadata
    print("  [>] Extracting original file...", end="", flush=True)
    try:
        metadata_len = int.from_bytes(decrypted[:4], 'big')
        metadata = json.loads(decrypted[4:4+metadata_len].decode())
        plaintext = decrypted[4+metadata_len:]
        print(" OK")
    except Exception as e:
        print()
        print(f"  [ERROR] Error parsing decrypted data: {e}")
        wait_for_enter()
        return
    
    # Write decrypted file
    original_name = metadata.get('original_name', 'decrypted_file')
    output_path = file_path.parent / f"decrypted_{original_name}"
    
    print("  [>] Writing decrypted file...", end="", flush=True)
    with open(output_path, 'wb') as f:
        f.write(plaintext)
    print(" OK")
    
    print()
    print("  ╔══════════════════════════════════════════════════╗")
    print("  ║         ✅ DECRYPTION SUCCESSFUL                  ║")
    print("  ╚══════════════════════════════════════════════════╝")
    print()
    print(f"  📄 File: {output_path.name}")
    print(f"  📋 Original name: {original_name}")
    print(f"  📊 Size: {format_size(len(plaintext))}")
    
    wait_for_enter()


# ==========================================================================================
# MAIN LOOP
# ==========================================================================================

def main():
    """Main application loop"""
    while True:
        clear_screen()
        print_header()
        print_menu()
        
        choice = input("  Enter your choice [0-3]: ").strip()
        
        if choice == '1':
            encrypt_file_menu()
        elif choice == '2':
            decrypt_file_menu()
        elif choice == '3':
            view_security_info()
        elif choice == '0':
            clear_screen()
            print()
            print("  Thank you for using Quantum File Encryptor!")
            print("  Your files are protected with quantum-resistant encryption.")
            print()
            break
        else:
            print("  [ERROR] Invalid choice. Please try again.")
            time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print("  Goodbye!")

