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

# Import Shamir's Secret Sharing functions for split key feature
try:
    from encryptor_app import (
        split_secret, format_share, create_destruct_tracker, 
        combine_shares, parse_share, recover_key_from_answer, read_file_metadata
    )
    SPLIT_KEY_AVAILABLE = True
    ADVANCED_SECURITY_AVAILABLE = True
except ImportError:
    SPLIT_KEY_AVAILABLE = False
    ADVANCED_SECURITY_AVAILABLE = False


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


def validated_input(prompt, valid_options, error_msg="  ❌ Invalid option. Please try again."):
    """Get validated input from user, loops until valid option is entered.
    
    Args:
        prompt: The input prompt to display
        valid_options: List of valid options (e.g., ['1', '2'] or ['y', 'n'])
        error_msg: Message to show on invalid input
    
    Returns:
        The valid option entered by user
    """
    while True:
        choice = input(prompt).strip().lower()
        if choice in [opt.lower() for opt in valid_options]:
            return choice
        print(error_msg)
        print()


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


def select_expiration_date():
    """Open a calendar dialog to select expiration date"""
    try:
        import tkinter as tk
        from tkinter import messagebox
        from tkcalendar import Calendar
        from datetime import datetime, timedelta
        
        selected_date = [None]  # Use list to store result from callback
        
        root = tk.Tk()
        root.title("📅 Select Expiration Date")
        root.attributes('-topmost', True)
        
        # Center the window on screen
        window_width = 350
        window_height = 380
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        root.resizable(False, False)
        root.configure(bg='#2c3e50')
        
        # Valid date range (for validation, not navigation blocking)
        min_date = datetime.now() + timedelta(days=1)
        max_date = datetime.now() + timedelta(days=365)
        
        # Title label
        title_label = tk.Label(root, text="Select Expiration Date", 
                               font=('Arial', 12, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=(10, 5))
        
        # Info label
        info_label = tk.Label(root, 
                             text=f"Valid range: {min_date.strftime('%d %b %Y')} to {max_date.strftime('%d %b %Y')}", 
                             font=('Arial', 9), bg='#2c3e50', fg='#bdc3c7')
        info_label.pack(pady=(0, 10))
        
        # Create calendar widget - NO mindate/maxdate to allow free navigation
        today = datetime.now()
        cal = Calendar(root, 
                      selectmode='day',
                      year=today.year,
                      month=today.month,
                      day=today.day,
                      date_pattern='yyyy-mm-dd',
                      font=('Arial', 11),
                      background='#34495e',
                      foreground='white',
                      selectbackground='#3498db',
                      selectforeground='white',
                      headersbackground='#2c3e50',
                      headersforeground='white',
                      normalbackground='#ecf0f1',
                      normalforeground='#2c3e50',
                      weekendbackground='#d5dbdb',
                      weekendforeground='#2c3e50',
                      othermonthforeground='#95a5a6',
                      othermonthbackground='#ecf0f1',
                      othermonthweforeground='#95a5a6',
                      othermonthwebackground='#d5dbdb',
                      borderwidth=2,
                      showweeknumbers=False)
        cal.pack(padx=15, pady=5, fill='both', expand=True)
        
        # Status label for showing selected date
        status_var = tk.StringVar()
        status_var.set("Click a date to select")
        status_label = tk.Label(root, textvariable=status_var,
                               font=('Arial', 10), bg='#2c3e50', fg='#f39c12')
        status_label.pack(pady=5)
        
        def on_date_select(event):
            """Update status when date is clicked"""
            try:
                sel = datetime.strptime(cal.get_date(), '%Y-%m-%d')
                day_name = sel.strftime("%A")
                status_var.set(f"Selected: {sel.strftime('%d %b %Y')} ({day_name})")
            except:
                pass
        
        cal.bind("<<CalendarSelected>>", on_date_select)
        
        def confirm_date():
            """Validate and confirm the selected date"""
            try:
                sel_date = datetime.strptime(cal.get_date(), '%Y-%m-%d')
                
                # Validate the date is within allowed range
                if sel_date < min_date:
                    messagebox.showwarning("Invalid Date", 
                        f"Date must be at least tomorrow!\n\nEarliest allowed: {min_date.strftime('%d %b %Y')}",
                        parent=root)
                    return
                elif sel_date > max_date:
                    messagebox.showwarning("Invalid Date", 
                        f"Date cannot be more than 1 year from now!\n\nLatest allowed: {max_date.strftime('%d %b %Y')}",
                        parent=root)
                    return
                
                selected_date[0] = cal.get_date()
                root.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Invalid date selection: {e}", parent=root)
        
        def cancel_selection():
            root.destroy()
        
        # Button frame
        btn_frame = tk.Frame(root, bg='#2c3e50')
        btn_frame.pack(pady=10)
        
        confirm_btn = tk.Button(btn_frame, text="✓ Confirm", command=confirm_date, 
                  width=12, bg='#27ae60', fg='white', font=('Arial', 10, 'bold'),
                  activebackground='#2ecc71', activeforeground='white', cursor='hand2')
        confirm_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="✗ Cancel", command=cancel_selection,
                  width=12, bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                  activebackground='#ec7063', activeforeground='white', cursor='hand2')
        cancel_btn.pack(side='left', padx=5)
        
        # Handle window close button
        root.protocol("WM_DELETE_WINDOW", cancel_selection)
        
        root.mainloop()
        
        if selected_date[0]:
            return datetime.strptime(selected_date[0], '%Y-%m-%d')
        return None
        
    except ImportError:
        # tkcalendar not installed, fall back to manual input
        print("  ⚠️ Calendar widget not available (install tkcalendar for visual picker)")
        return None
    except Exception as e:
        print(f"  ⚠️ Calendar unavailable: {e}")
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
    return "2.3.6"  # Fallback version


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
    print("  ║           🔒 ENCRYPT                             ║")
    print("  ╚══════════════════════════════════════════════════╝")
    print()
    
    # Ask user what to encrypt
    print("  ┌──────────────────────────────────────────────────┐")
    print("  │  What would you like to encrypt?                 │")
    print("  ├──────────────────────────────────────────────────┤")
    print("  │  [1] 📄 Single File                              │")
    print("  │  [2] 📁 Entire Folder                            │")
    print("  └──────────────────────────────────────────────────┘")
    print()
    
    encrypt_type = validated_input("  Choose [1/2]: ", ['1', '2'])
    print()
    
    if encrypt_type == '2':
        # Folder encryption
        print("  📂 Opening folder selector...")
        print()
        
        file_path = select_folder(title="Select folder to encrypt")
        
        if not file_path:
            print("  Or enter the folder path manually:")
            file_path = input("  Folder path: ").strip().strip('"').strip("'")
    else:
        # File encryption (default)
        print("  📂 Opening file selector...")
        print()
        
        file_path = select_file(
            title="Select file to encrypt",
            filetypes=[("All files", "*.*")]
        )
    
    if not file_path:
        # Fallback to manual input (only for file selection)
        if encrypt_type != '2':
            print("  Or enter the file path manually:")
            file_path = input("  File path: ").strip().strip('"').strip("'")
    
    if not file_path:
        print("  [ERROR] No file/folder specified.")
        wait_for_enter()
        return
    
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"  [ERROR] Path not found: {file_path}")
        wait_for_enter()
        return
    
    # Handle folder encryption - zip first
    is_folder = file_path.is_dir()
    original_folder = None
    
    if is_folder:
        print(f"  📁 Folder selected: {file_path.name}")
        print("  📦 Compressing folder to ZIP...")
        print()
        
        try:
            from encryptor_app import zip_folder
            
            # Zip the folder
            zip_path = file_path.parent / f"{file_path.name}.zip"
            zip_folder(file_path, zip_path, progress_callback=print_progress_bar)
            print()  # New line after progress
            print(f"  ✅ Folder compressed: {zip_path.name}")
            
            original_folder = file_path
            file_path = zip_path
        except Exception as e:
            print(f"  [ERROR] Failed to compress folder: {e}")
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
    save_choice = validated_input("  Choose [1/2]: ", ['1', '2'])
    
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
    
    choice = validated_input("  Choose [1/2]: ", ['1', '2'])
    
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
    print("  ┌────────────────────────────────────────────────────────────────┐")
    print("  │                    🛡️ SECURITY LEVEL                           │")
    print("  └────────────────────────────────────────────────────────────────┘")
    print()
    print("  [1] 🔒 BASIC - Standard Encryption")
    print("      ┌──────────────────────────────────────────────────────────┐")
    print("      │ Uses AES-256-GCM encryption with Argon2id key derivation │")
    print("      │ This provides military-grade protection against:        │")
    print("      │  • Brute force attacks (256-bit key = virtually uncrack)│")
    print("      │  • Data tampering (authenticated encryption)            │")
    print("      │  • Password cracking (memory-hard key derivation)       │")
    print("      │                                                         │")
    print("      │ ✓ Best for: Personal files, documents, general use      │")
    print("      │ ✓ Your file is protected with your password/key only    │")
    print("      └──────────────────────────────────────────────────────────┘")
    print()
    print("  [2] 🛡️ ADVANCED - Extra Security Features")
    print("      ┌──────────────────────────────────────────────────────────┐")
    print("      │ All Basic features PLUS additional protection layers:   │")
    print("      │  • Split Key: Divide key among multiple people/locations│")
    print("      │  • Security Question: Backup recovery option            │")
    print("      │  • Self-Destruct: Auto-delete after X decryptions       │")
    print("      │  • Expiration Date: File becomes unreadable after date  │")
    print("      │                                                         │")
    print("      │ ✓ Best for: Sensitive data, shared secrets, time-bound  │")
    print("      │ ⚠ Warning: Some features are IRREVERSIBLE once set!     │")
    print("      └──────────────────────────────────────────────────────────┘")
    print()
    security_choice = validated_input("  Choose [1/2]: ", ['1', '2'])
    
    # Advanced security options
    security_options = {}
    
    if security_choice == '2':
        print()
        print("  ╔════════════════════════════════════════════════════════════════╗")
        print("  ║              ADVANCED SECURITY OPTIONS                         ║")
        print("  ║   Configure additional protection layers for your file         ║")
        print("  ╚════════════════════════════════════════════════════════════════╝")
        print()
        
        # Split Key
        print("  ┌──────────────────────────────────────────────────────────────┐")
        print("  │  🔑 SPLIT KEY (Shamir's Secret Sharing)                      │")
        print("  ├──────────────────────────────────────────────────────────────┤")
        print("  │  HOW IT WORKS:                                               │")
        print("  │  Your encryption key is mathematically split into multiple   │")
        print("  │  parts. You need a specific number of parts to reconstruct   │")
        print("  │  the original key and decrypt the file.                      │")
        print("  │                                                              │")
        print("  │  EXAMPLE: Split into 5 parts, require 3 to decrypt           │")
        print("  │  • Give parts to 5 different people or store in 5 locations  │")
        print("  │  • Any 3 parts together can decrypt the file                 │")
        print("  │  • 2 parts alone reveal NOTHING about the key                │")
        print("  │                                                              │")
        print("  │  ⚠ WARNING: If you lose too many parts, your file is GONE!  │")
        print("  │  ✓ USE CASE: Shared secrets, inheritance, group access       │")
        print("  └──────────────────────────────────────────────────────────────┘")
        split_choice = validated_input("  Enable Split Key? (y/n): ", ['y', 'n'])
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
        print("  ┌──────────────────────────────────────────────────────────────┐")
        print("  │  ❓ SECURITY QUESTION (Key Recovery Backup)                  │")
        print("  ├──────────────────────────────────────────────────────────────┤")
        print("  │  HOW IT WORKS:                                               │")
        print("  │  Set a personal question only YOU know the answer to.        │")
        print("  │  If you forget your password, answering correctly can help   │")
        print("  │  verify your identity for key recovery.                      │")
        print("  │                                                              │")
        print("  │  TIPS FOR STRONG QUESTIONS:                                  │")
        print("  │  • Choose something that won't change over time              │")
        print("  │  • Avoid questions with answers on social media              │")
        print("  │  • The answer is CASE-SENSITIVE (\"Dog\" ≠ \"dog\")              │")
        print("  │                                                              │")
        print("  │  ⚠ WARNING: Wrong answer = No recovery. No second chances!  │")
        print("  │  ✓ USE CASE: Personal backup, forgotten password recovery    │")
        print("  └──────────────────────────────────────────────────────────────┘")
        sq_choice = validated_input("  Enable Security Question? (y/n): ", ['y', 'n'])
        if sq_choice == 'y':
            question = input("  Enter your question: ").strip()
            answer = input("  Enter the answer (case-sensitive): ").strip()
            if question and answer:
                security_options['security_question'] = {'question': question, 'answer': answer}
                print(f"  ✅ Security question added")
            else:
                print("  ⚠️ Invalid input, skipping")
        
        print()
        
        # Self-Destruct
        print("  ┌──────────────────────────────────────────────────────────────┐")
        print("  │  💣 SELF-DESTRUCT (Limited Decryption Attempts)              │")
        print("  ├──────────────────────────────────────────────────────────────┤")
        print("  │  HOW IT WORKS:                                               │")
        print("  │  The file tracks how many times it has been decrypted.       │")
        print("  │  After reaching the limit, the file becomes PERMANENTLY      │")
        print("  │  UNREADABLE - the encryption key is destroyed.               │")
        print("  │                                                              │")
        print("  │  EXAMPLE: Set to 3 decryptions                               │")
        print("  │  • Decrypt once: 2 remaining                                 │")
        print("  │  • Decrypt twice: 1 remaining                                │")
        print("  │  • Decrypt third time: File works, then self-destructs       │")
        print("  │  • Fourth attempt: FILE IS GONE FOREVER                      │")
        print("  │                                                              │")
        print("  │  ⚠ WARNING: THIS IS IRREVERSIBLE! No recovery possible!     │")
        print("  │  ✓ USE CASE: One-time secrets, sensitive documents, NDAs     │")
        print("  └──────────────────────────────────────────────────────────────┘")
        sd_choice = validated_input("  Enable Self-Destruct? (y/n): ", ['y', 'n'])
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
        print("  ┌──────────────────────────────────────────────────────────────┐")
        print("  │  ⏰ EXPIRATION DATE (Time-Limited Access)                    │")
        print("  ├──────────────────────────────────────────────────────────────┤")
        print("  │  HOW IT WORKS:                                               │")
        print("  │  Set a specific date after which the file can NO LONGER      │")
        print("  │  be decrypted - even with the correct password!              │")
        print("  │                                                              │")
        print("  │  WHAT HAPPENS ON EXPIRATION:                                 │")
        print("  │  • Before date: File decrypts normally with your password    │")
        print("  │  • On/after date: Decryption is PERMANENTLY BLOCKED          │")
        print("  │  • The file becomes completely unreadable forever            │")
        print("  │                                                              │")
        print("  │  ⚠ WARNING: THIS IS IRREVERSIBLE! Cannot extend the date!   │")
        print("  │  ⚠ TIME ZONE: Uses your computer's current time zone        │")
        print("  │  ✓ USE CASE: Contracts, time-sensitive data, NDAs            │")
        print("  └──────────────────────────────────────────────────────────────┘")
        exp_choice = validated_input("  Enable Expiration Date? (y/n): ", ['y', 'n'])
        if exp_choice == 'y':
            print()
            print("  📅 Opening calendar to select expiration date...")
            expiry = select_expiration_date()
            
            if expiry:
                # Format: "30 Dec 2025 Tuesday"
                formatted_date = expiry.strftime("%d %b %Y %A")
                security_options['expiration'] = expiry.isoformat()
                print()
                print(f"  ╔══════════════════════════════════════════════════════╗")
                print(f"  ║  📅 Date of expiration: {formatted_date:27s} ║")
                print(f"  ╚══════════════════════════════════════════════════════╝")
                print("  ✅ Expiration date set successfully!")
            else:
                # Fallback to manual date entry
                print("  📅 Enter expiration date manually:")
                print("     Format: DD-MM-YYYY (e.g., 30-12-2025)")
                date_input = input("  Date: ").strip()
                try:
                    from datetime import timedelta
                    expiry = datetime.strptime(date_input, "%d-%m-%Y")
                    # Validate date is in future
                    if expiry <= datetime.now():
                        print("  ⚠️ Date must be in the future!")
                    elif expiry > datetime.now() + timedelta(days=365):
                        print("  ⚠️ Date cannot be more than 1 year in the future!")
                    else:
                        formatted_date = expiry.strftime("%d %b %Y %A")
                        security_options['expiration'] = expiry.isoformat()
                        print()
                        print(f"  ╔══════════════════════════════════════════════════════╗")
                        print(f"  ║  📅 Date of expiration: {formatted_date:27s} ║")
                        print(f"  ╚══════════════════════════════════════════════════════╝")
                        print("  ✅ Expiration date set successfully!")
                except ValueError:
                    print("  ⚠️ Invalid date format, skipping expiration")
    
    # Force streaming encryption if security question is enabled (required for recovery to work)
    if 'security_question' in security_options and not use_streaming:
        use_streaming = True
        print("  📝 Note: Using streaming format to support security question recovery.")
        print()
    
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
    
    confirm = validated_input("  Proceed with encryption? (y/n): ", ['y', 'n'])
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
            
            # Extract security question if set
            sq_question = None
            sq_answer = None
            if 'security_question' in security_options:
                sq_data = security_options['security_question']
                sq_question = sq_data.get('question')
                sq_answer = sq_data.get('answer')
            
            # Build extra metadata (for split key info)
            extra_meta = {}
            if 'split_key' in security_options:
                extra_meta['split_key'] = {
                    'total': security_options['split_key']['total'],
                    'required': security_options['split_key']['required']
                }
            
            # Encrypt with progress
            success, result = encrypt_file_with_key(
                file_path, 
                key_bytes, 
                output_path,
                progress_callback=print_progress_bar,
                security_question=sq_question,
                security_answer=sq_answer,
                extra_metadata=extra_meta if extra_meta else None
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
                
                # Check if split key was enabled
                if 'split_key' in security_options and SPLIT_KEY_AVAILABLE:
                    split_config = security_options['split_key']
                    total_shares = split_config['total']
                    required_shares = split_config['required']
                    
                    # Convert password to bytes for splitting
                    try:
                        key_bytes_for_split = base64.b64decode(password.encode('ascii'))
                    except Exception:
                        key_bytes_for_split = password.encode('utf-8')
                    
                    # Generate shares
                    shares = split_secret(key_bytes_for_split, total_shares, required_shares)
                    
                    print("  ╔════════════════════════════════════════════════════════════════╗")
                    print(f"  ║  🔑 SPLIT KEY - {total_shares} SHARES GENERATED                             ║")
                    print(f"  ║  ⚠️ You need {required_shares} of {total_shares} shares to decrypt this file!              ║")
                    print("  ╠════════════════════════════════════════════════════════════════╣")
                    print("  ║  SAVE ALL SHARES BELOW - Distribute them securely!             ║")
                    print("  ╚════════════════════════════════════════════════════════════════╝")
                    print()
                    
                    for idx, share_bytes in shares:
                        share_string = format_share(idx, share_bytes, total_shares, required_shares)
                        print(f"  🔑 SHARE {idx}: {share_string}")
                        print()
                        print()
                    
                    print("  ⚠️ WARNING: If you lose too many shares, your file is GONE FOREVER!")
                    print(f"  ⚠️ You need at least {required_shares} shares to decrypt!")
                else:
                    # Normal single key display
                    print("  ┌────────────────────────────────────────────────────────┐")
                    print("  │  ⚠️ SAVE YOUR ENCRYPTION KEY - YOU WILL NEED IT!       │")
                    print("  ├────────────────────────────────────────────────────────┤")
                    print(f"  │  KEY: {password[:46]:<50} │")
                    if len(password) > 46:
                        print(f"  │       {password[46:]:<52} │")
                    print("  └────────────────────────────────────────────────────────┘")
                    print()
                    print("  ⚠️ Without this key, your file CANNOT be recovered!")
                
                # Apply self-destruct and expiration options
                if ADVANCED_SECURITY_AVAILABLE:
                    max_uses = None
                    expire_date = None
                    
                    if 'self_destruct' in security_options:
                        max_uses = security_options['self_destruct']
                    
                    if 'expiration' in security_options:
                        expire_date = datetime.fromisoformat(security_options['expiration'])
                    
                    if max_uses or expire_date:
                        create_destruct_tracker(output_path, max_uses=max_uses, expire_date=expire_date)
                        print()
                        print("  ┌────────────────────────────────────────────────────────┐")
                        print("  │  🛡️ ADVANCED SECURITY APPLIED                          │")
                        print("  ├────────────────────────────────────────────────────────┤")
                        if max_uses:
                            print(f"  │  💣 Self-destruct: After {max_uses} decryption(s)              │")
                        if expire_date:
                            print(f"  │  ⏰ Expires: {expire_date.strftime('%d %b %Y %A'):<41} │")
                        print("  └────────────────────────────────────────────────────────┘")
                
                # Show security question reminder if set
                if 'security_question' in security_options:
                    print()
                    print("  ┌────────────────────────────────────────────────────────┐")
                    print("  │  ❓ SECURITY QUESTION SET                               │")
                    print("  ├────────────────────────────────────────────────────────┤")
                    question = security_options['security_question']['question']
                    if len(question) > 50:
                        question = question[:47] + "..."
                    print(f"  │  Q: {question:<52} │")
                    print("  │  Remember your answer - it's needed for recovery!     │")
                    print("  └────────────────────────────────────────────────────────┘")
                
                # Cleanup temporary ZIP file if folder was encrypted
                if is_folder and file_path.suffix == '.zip':
                    try:
                        file_path.unlink()
                        print()
                        print(f"  🗑️ Cleaned up temporary ZIP file")
                    except Exception:
                        pass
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
        
        # Check if split key was enabled
        if 'split_key' in security_options and SPLIT_KEY_AVAILABLE:
            split_config = security_options['split_key']
            total_shares = split_config['total']
            required_shares = split_config['required']
            
            # Convert password to bytes for splitting
            try:
                key_bytes = base64.b64decode(password.encode('ascii'))
            except Exception:
                key_bytes = password.encode('utf-8')
            
            # Generate shares
            shares = split_secret(key_bytes, total_shares, required_shares)
            
            print("  ╔════════════════════════════════════════════════════════════════╗")
            print(f"  ║  🔑 SPLIT KEY - {total_shares} SHARES GENERATED                             ║")
            print(f"  ║  ⚠️ You need {required_shares} of {total_shares} shares to decrypt this file!              ║")
            print("  ╠════════════════════════════════════════════════════════════════╣")
            print("  ║  SAVE ALL SHARES BELOW - Distribute them securely!             ║")
            print("  ╚════════════════════════════════════════════════════════════════╝")
            print()
            
            for idx, share_bytes in shares:
                share_string = format_share(idx, share_bytes, total_shares, required_shares)
                print(f"  ┌─ SHARE {idx} of {total_shares} ─────────────────────────────────────────────┐")
                # Print share in chunks to fit console width
                chunk_size = 55
                for i in range(0, len(share_string), chunk_size):
                    chunk = share_string[i:i+chunk_size]
                    print(f"  │  {chunk:<56} │")
                print(f"  └────────────────────────────────────────────────────────────┘")
                print()
            
            print("  ⚠️ WARNING: If you lose too many shares, your file is GONE FOREVER!")
            print(f"  ⚠️ You need at least {required_shares} shares to decrypt!")
        else:
            # Normal single key display
            print("  ┌────────────────────────────────────────────────────────┐")
            print("  │  ⚠️ SAVE YOUR ENCRYPTION KEY - YOU WILL NEED IT!       │")
            print("  ├────────────────────────────────────────────────────────┤")
            print(f"  │  KEY: {password[:46]:<50} │")
            if len(password) > 46:
                print(f"  │       {password[46:]:<52} │")
            print("  └────────────────────────────────────────────────────────┘")
            print()
            print("  ⚠️ Without this key, your file CANNOT be recovered!")
        
        # Apply self-destruct and expiration options
        if ADVANCED_SECURITY_AVAILABLE:
            max_uses = None
            expire_date = None
            
            if 'self_destruct' in security_options:
                max_uses = security_options['self_destruct']
            
            if 'expiration' in security_options:
                expire_date = datetime.fromisoformat(security_options['expiration'])
            
            if max_uses or expire_date:
                create_destruct_tracker(output_path, max_uses=max_uses, expire_date=expire_date)
                print()
                print("  ┌────────────────────────────────────────────────────────┐")
                print("  │  🛡️ ADVANCED SECURITY APPLIED                          │")
                print("  ├────────────────────────────────────────────────────────┤")
                if max_uses:
                    print(f"  │  💣 Self-destruct: After {max_uses} decryption(s)              │")
                if expire_date:
                    print(f"  │  ⏰ Expires: {expire_date.strftime('%d %b %Y %A'):<41} │")
                print("  └────────────────────────────────────────────────────────┘")
        
        # Show security question reminder if set
        if 'security_question' in security_options:
            print()
            print("  ┌────────────────────────────────────────────────────────┐")
            print("  │  ❓ SECURITY QUESTION SET                               │")
            print("  ├────────────────────────────────────────────────────────┤")
            question = security_options['security_question']['question']
            if len(question) > 50:
                question = question[:47] + "..."
            print(f"  │  Q: {question:<52} │")
            print("  │  Remember your answer - it's needed for recovery!     │")
            print("  └────────────────────────────────────────────────────────┘")
        
        # Cleanup temporary ZIP file if folder was encrypted
        if is_folder and file_path.suffix == '.zip':
            try:
                file_path.unlink()
                print()
                print(f"  🗑️ Cleaned up temporary ZIP file")
            except Exception:
                pass  # Ignore cleanup errors
    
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
        confirm = validated_input("  Try to decrypt anyway? (y/n): ", ['y', 'n'])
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
    
    # Check if file has security question (for recovery option)
    has_security_question = False
    if ADVANCED_SECURITY_AVAILABLE:
        try:
            metadata = read_file_metadata(file_path)
            if metadata and 'recovery' in metadata:
                has_security_question = True
        except:
            pass
    
    # Ask user what type of key they have
    print("  ┌──────────────────────────────────────────────────┐")
    print("  │  What type of key do you have?                   │")
    print("  ├──────────────────────────────────────────────────┤")
    print("  │  [1] 🔑 Single Key/Password                      │")
    print("  │  [2] 🔐 Split Key (Multiple Shares)              │")
    if has_security_question:
        print("  │  [3] ❓ Forgot Password (Security Question)      │")
    print("  └──────────────────────────────────────────────────┘")
    print()
    
    valid_options = ['1', '2', '3'] if has_security_question else ['1', '2']
    key_type = validated_input(f"  Choose [{'/'.join(valid_options)}]: ", valid_options)
    print()
    
    # Option 3: Forgot Password (Security Question Recovery)
    if key_type == '3' and has_security_question:
        print("  ┌────────────────────────────────────────────────────────┐")
        print("  │  ❓ SECURITY QUESTION RECOVERY                         │")
        print("  ├────────────────────────────────────────────────────────┤")
        print("  │  Answer your security question to recover the key.    │")
        print("  │  Note: The answer is CASE-SENSITIVE!                   │")
        print("  └────────────────────────────────────────────────────────┘")
        print()
        
        # Show the question
        question = metadata['recovery'].get('question', 'Unknown question')
        print(f"  📋 Your security question is:")
        print(f"  \"{question}\"")
        print()
        
        answer = input("  Your answer: ").strip()
        
        if not answer:
            print("  [ERROR] Answer is required!")
            wait_for_enter()
            return
        
        print()
        print("  [>] Verifying answer and recovering key...")
        
        success, result = recover_key_from_answer(file_path, answer)
        if not success:
            print(f"  ❌ Recovery failed: {result}")
            wait_for_enter()
            return
        
        password = base64.b64encode(result).decode('ascii')
        print("  ✓ Key recovered successfully!")
    
    elif key_type == '2' and SPLIT_KEY_AVAILABLE:
        # Read split key info from file metadata
        split_info = None
        try:
            metadata = read_file_metadata(file_path)
            if metadata and 'split_key' in metadata:
                split_info = metadata['split_key']
        except:
            pass
        
        # Show split key info banner
        print("  ┌────────────────────────────────────────────────────────┐")
        print("  │  🔐 SPLIT KEY DECRYPTION                               │")
        print("  ├────────────────────────────────────────────────────────┤")
        if split_info:
            total = split_info['total']
            required = split_info['required']
            print(f"  │  📋 This file has {total} shares, requires {required} to decrypt    │")
            print(f"  │  Enter any {required} of your {total} shares below.                 │")
        else:
            print("  │  Paste your shares below. Enter one per line.         │")
            required = None
            total = None
        print("  └────────────────────────────────────────────────────────┘")
        print()
        
        shares = []
        
        # Determine how many shares to collect
        if required:
            # We know exactly how many we need
            for i in range(required):
                while True:
                    print(f"  ┌─ Share {i+1} of {required} ────────────────────────────────────────┐")
                    share_input = input("  │  Paste: ").strip()
                    
                    if not share_input:
                        print("  │  ❌ Empty input, please paste a share")
                        continue
                    
                    parsed = parse_share(share_input)
                    if parsed:
                        shares.append((parsed[0], parsed[1]))
                        print(f"  │  ✓ Share {parsed[0]} accepted!")
                        print(f"  └────────────────────────────────────────────────────────┘")
                        break
                    else:
                        print("  │  ❌ Invalid share format, try again")
                print()
            
            threshold = required
            total_shares = total
        else:
            # Fallback: detect from first share
            print("  Paste your FIRST share to detect the requirement:")
            while True:
                share_input = input("  Paste: ").strip()
                
                if not share_input:
                    print("  ❌ Empty input, please paste a share")
                    continue
                
                parsed = parse_share(share_input)
                if parsed:
                    shares.append((parsed[0], parsed[1]))
                    threshold = parsed[3]
                    total_shares = parsed[2]
                    print(f"  ✓ Share {parsed[0]} accepted!")
                    print()
                    print(f"  📋 This file requires {threshold} of {total_shares} shares to decrypt")
                    break
                else:
                    print("  ❌ Invalid share format, try again")
            
            # Collect remaining shares
            remaining = threshold - 1
            if remaining > 0:
                print(f"  Enter {remaining} more share(s):")
                print()
                
                for i in range(remaining):
                    while True:
                        print(f"  ┌─ Share {i+2} of {threshold} ────────────────────────────────────────┐")
                        share_input = input("  │  Paste: ").strip()
                        
                        if not share_input:
                            print("  │  ❌ Empty input, please paste a share")
                            continue
                        
                        parsed = parse_share(share_input)
                        if parsed:
                            shares.append((parsed[0], parsed[1]))
                            print(f"  │  ✓ Share {parsed[0]} accepted!")
                            print(f"  └────────────────────────────────────────────────────────┘")
                            break
                        else:
                            print("  │  ❌ Invalid share format, try again")
                    print()
        
        if len(shares) < threshold:
            print()
            print(f"  [ERROR] You entered {len(shares)} shares but need {threshold}!")
            wait_for_enter()
            return
        
        # Reconstruct the key from shares
        print()
        print(f"  [>] Reconstructing key from {len(shares)} shares...")
        try:
            key_bytes = combine_shares(shares)
            password = base64.b64encode(key_bytes).decode('ascii')
            print("  ✓ Key reconstructed successfully!")
        except OverflowError:
            print(f"  [ERROR] Failed to reconstruct key!")
            print()
            print("  ┌────────────────────────────────────────────────────────┐")
            print("  │  ⚠️ NOT ENOUGH SHARES                                  │")
            print("  ├────────────────────────────────────────────────────────┤")
            print(f"  │  You entered {len(shares)} shares, but the file likely requires    │")
            print("  │  MORE shares to decrypt.                               │")
            print("  │                                                        │")
            print("  │  Check how many shares were required when you          │")
            print("  │  encrypted (e.g., 5 of 10 means you need 5).           │")
            print("  └────────────────────────────────────────────────────────┘")
            wait_for_enter()
            return
        except Exception as e:
            print(f"  [ERROR] Failed to reconstruct key: {e}")
            print("          Make sure you have the required number of valid shares.")
            wait_for_enter()
            return
    else:
        # Single key/password
        print("  Enter your decryption key (paste it here):")
        password = input("  Key: ").strip()
        
        if not password:
            print("  [ERROR] Password is required!")
            wait_for_enter()
            return
    
    # Ask where to save decrypted file
    print("  ┌──────────────────────────────────────────────────┐")
    print("  │  Where would you like to save the decrypted file?│")
    print("  ├──────────────────────────────────────────────────┤")
    print("  │  [1] 📁 Same location as encrypted file          │")
    print("  │  [2] 📂 Choose a different location              │")
    print("  └──────────────────────────────────────────────────┘")
    print()
    
    save_choice = validated_input("  Choose [1/2]: ", ['1', '2'])
    print()
    
    if save_choice == '2':
        print("  📂 Opening folder selector...")
        output_dir = select_folder(title="Select folder to save decrypted file")
        
        if output_dir:
            output_dir = Path(output_dir)
            print(f"  ✅ Save location: {output_dir}")
        else:
            print("  📁 Using same location as encrypted file")
            output_dir = file_path.parent
    else:
        output_dir = file_path.parent
    
    print()
    print("  ┌────────────────────────────────────────────────────────┐")
    print("  │  Press Enter to start decryption...                    │")
    print("  └────────────────────────────────────────────────────────┘")
    input("")
    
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
            
            # Read original filename from metadata to preserve extension (e.g., .zip for folders)
            original_filename = None
            try:
                meta = read_file_metadata(file_path)
                if meta and 'name' in meta:
                    original_filename = meta['name']
            except:
                pass
            
            # Create output path - use original filename if available
            if original_filename:
                decrypted_output = output_dir / f"decrypted_{original_filename}"
            else:
                decrypted_output = output_dir / f"decrypted_{file_path.stem}"
            
            success, result, original_name = decrypt_file_with_key(
                file_path,
                key_bytes,
                output_path=decrypted_output,
                progress_callback=print_progress_bar
            )
            
            print()  # New line after progress bar
            
            if success:
                print()
                print("  ╔══════════════════════════════════════════════════╗")
                print("  ║         ✅ DECRYPTION SUCCESSFUL                  ║")
                print("  ╚══════════════════════════════════════════════════╝")
                print()
                
                decrypted_path = Path(result)
                print(f"  📄 File: {decrypted_path.name}")
                print(f"  📋 Original name: {original_name}")
                print(f"  📊 Size: {format_size(decrypted_path.stat().st_size)}")
                
                # Auto-extract if it's a ZIP file (folder was encrypted)
                if decrypted_path.suffix.lower() == '.zip':
                    print()
                    print("  📦 Detected encrypted folder - extracting...")
                    try:
                        import zipfile
                        # Extract to a folder with the same name (without .zip)
                        extract_dir = decrypted_path.parent / decrypted_path.stem.replace('decrypted_', '')
                        
                        with zipfile.ZipFile(decrypted_path, 'r') as zf:
                            zf.extractall(extract_dir)
                        
                        # Remove the ZIP file after successful extraction
                        decrypted_path.unlink()
                        
                        print(f"  ✅ Folder restored: {extract_dir.name}")
                        print(f"  📁 Location: {extract_dir}")
                    except Exception as e:
                        print(f"  ⚠️ Auto-extract failed: {e}")
                        print(f"  📁 ZIP file saved at: {decrypted_path}")
            else:
                print(f"  ❌ Decryption failed: {result}")
                # Offer recovery option if security question is available
                if has_security_question:
                    print()
                    print("  ┌────────────────────────────────────────────────────────┐")
                    print("  │  💡 TIP: This file has a security question set.       │")
                    print("  │  Use option [3] Forgot Password to recover your key.  │")
                    print("  └────────────────────────────────────────────────────────┘")
        
        except ImportError as e:
            print(f"  ❌ Cannot import streaming decryption: {e}")
            print("    Large file decryption requires encryptor_app.py")
        except Exception as e:
            print(f"  ❌ Decryption failed: {e}")
            if has_security_question:
                print()
                print("  💡 TIP: Try option [3] Forgot Password to recover your key.")
        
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
        if has_security_question:
            print()
            print("  ┌────────────────────────────────────────────────────────┐")
            print("  │  💡 TIP: This file has a security question set.       │")
            print("  │  Re-run decryption and use option [3] Forgot Password │")
            print("  │  to recover your key using your security question.    │")
            print("  └────────────────────────────────────────────────────────┘")
        wait_for_enter()
        return
    except Exception as e:
        print()
        print(f"  [ERROR] Decryption failed: {e}")
        if has_security_question:
            print()
            print("  💡 TIP: Try option [3] Forgot Password to recover your key.")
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
    output_path = output_dir / f"decrypted_{original_name}"
    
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
        
        choice = validated_input("  Enter your choice [0-3]: ", ['0', '1', '2', '3'])
        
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


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print("  Goodbye!")

