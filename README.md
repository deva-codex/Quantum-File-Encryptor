<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&height=200&section=header&text=🔐%20Quantum%20File%20Encryptor&fontSize=50&animation=fadeIn&fontAlignY=35&desc=Post-Quantum%20Hybrid%20Encryption%20System&descAlignY=55&descAlign=62"/>
</p>

<p align="center">
  <a href="https://github.com/R-A-V-A-N-A/Quantum-File-Encryptor/releases">
    <img src="https://img.shields.io/badge/🚀%20Version-2.3.6-00D4FF?style=for-the-badge&logo=appveyor" alt="Version"/>
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/📄%20License-MIT-00ff88?style=for-the-badge" alt="License"/>
  </a>
  <a href="#">
    <img src="https://img.shields.io/badge/🐍%20Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  </a>
  <a href="#">
    <img src="https://img.shields.io/badge/💻%20Platform-Windows%20|%20Linux%20|%20macOS-0078D6?style=for-the-badge" alt="Platform"/>
  </a>
  <a href="#security">
    <img src="https://img.shields.io/badge/🛡️%20Security-NIST%20Level%205%20(256--bit)-gold?style=for-the-badge" alt="Security"/>
  </a>
</p>

<p align="center">
  <b>🔮 Military-Grade Quantum-Resistant File Encryption</b><br/>
  <sub>Protect your sensitive data against today's threats AND tomorrow's quantum computers</sub>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#security-deep-dive">Security</a> •
  <a href="#installation">Install</a> •
  <a href="#usage">Usage</a> •
  <a href="#known-flaws">Known Flaws</a>
</p>

---

## 📖 Table of Contents

1. [🎯 Overview](#-overview)
2. [✨ Features](#-features)
3. [🏗️ Architecture](#️-architecture)
4. [🔐 Security Deep Dive](#-security-deep-dive)
5. [📦 Installation](#-installation)
6. [🚀 Usage](#-usage)
7. [🧪 Testing](#-testing)
8. [🔧 Advanced Configuration](#-advanced-configuration)
9. [❌ Known Flaws & Limitations](#-known-flaws--limitations)
10. [🔮 Future Enhancements](#-future-enhancements)
11. [🤝 Contributing](#-contributing)
12. [📜 License](#-license)

---

## 🎯 Overview

**Quantum File Encryptor** is a production-grade, post-quantum cryptographic system designed to secure files against both classical and quantum computer attacks. Built with FIPS 203/204 compliant algorithms, it implements a hybrid encryption architecture that combines ML-KEM-1024 (NIST standardized post-quantum key encapsulation) with AES-256-GCM authenticated encryption.

### Why This Matters

> ⚠️ **The "Harvest Now, Decrypt Later" Threat**
> 
> Nation-state actors and cybercriminals are actively collecting encrypted data today, planning to decrypt it when quantum computers become capable of breaking current encryption standards (RSA, ECC). This tool provides **immediate protection** against this future threat.

### Core Design Principles

- **Defense in Depth**: Multiple layers of security
- **Post-Quantum Ready**: NIST FIPS 203/204 compliant
- **High Performance**: Parallel processing, GPU acceleration support
- **User Friendly**: Multiple interfaces (CLI, GUI, Drag-Drop, Web)
- **Auditable**: Full audit logging with tamper detection

---

## ✨ Features

### 🔐 Cryptographic Features

| Feature | Implementation | Standard |
|---------|---------------|----------|
| **Key Encapsulation** | ML-KEM-1024 | FIPS 203 (August 2024) |
| **Digital Signatures** | ML-DSA-87 (Dilithium5) | FIPS 204 (August 2024) |
| **Symmetric Encryption** | AES-256-GCM | NIST SP 800-38D |
| **Alternative Cipher** | ChaCha20-Poly1305 | RFC 8439 |
| **Key Derivation** | Argon2id + PBKDF2 | OWASP 2023 |
| **Security Level** | NIST Level 5 | 256-bit quantum-resistant |

### 🛡️ Security Features

- **Hybrid Encryption**: Classical + Post-Quantum combined
- **Brute-Force Protection**: Escalating lockouts (24h → 48h → 72h...)
- **Self-Destruct**: Configurable expiration dates or usage limits
- **Tamper Detection**: HMAC signatures for file integrity
- **Secure Shredding**: DoD 5220.22-M inspired multi-pass wipe
- **Emergency Wipe**: Hotkey-triggered data destruction (Ctrl+Shift+Delete)
- **Dead Man's Switch**: Auto-destroy if user doesn't check in
- **Audit Logging**: Encrypted, tamper-evident operation logs

### ⚡ Performance Features

- **Parallel Encryption**: Multi-core CPU utilization
- **GPU Acceleration**: CUDA support via CuPy
- **Memory-Mapped I/O**: Efficient large file handling
- **Streaming Compression**: ZSTD/LZ4 integration
- **Chunked Processing**: 256MB - 1.5GB adaptive chunks

### 🖥️ Interface Options

| Interface | File | Description |
|-----------|------|-------------|
| **Console Menu** | `encryptor_app.py` | Interactive CLI with colored output |
| **GUI Application** | `file_encryptor.py` | Modern dark-theme Tkinter GUI |
| **Drag & Drop** | `dragdrop_gui.py` | Easy drag-and-drop interface |
| **Web Interface** | `web_gui.py` | Browser-based encryption |
| **Command Line** | `cli.py` | Scriptable CLI tool |
| **Console Only** | `encryptor_console.py` | Advanced console features |

---

## 🏗️ Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                          │
├─────────────┬─────────────┬─────────────┬─────────────────────┤
│  Console    │    GUI      │   Web GUI   │   Drag & Drop       │
│  (cli.py)   │(file_)      │ (web_gui.py)│  (dragdrop_gui.py)  │
│             │(encryptor_) │             │                     │
└──────┬──────┴──────┬──────┴──────┬──────┴──────────┬──────────┘
       │             │             │                 │
       └─────────────┴─────────────┴─────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                     ENCRYPTION ENGINE                           │
│                   (secure_vault_quantum.py)                     │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  ML-KEM-1024 │  │  AES-256-GCM │  │  Argon2id/PBKDF2     │  │
│  │  Key Encap   │  │  Encryption  │  │  Key Derivation      │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ ML-DSA-87    │  │ ChaCha20-Poly│  │  HKDF Key Combine    │  │
│  │ Signatures   │  │  Alternative │  │                      │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                     SUPPORT LAYERS                              │
├─────────────┬─────────────┬─────────────┬─────────────────────┤
│  Parallel   │ Compression │  Security   │   Audit & Emergency │
│  Crypto     │ (ZSTD/LZ4)  │  Features   │      Features       │
│(parallel_)  │(compression)│ (brute,     │  (audit_log.py,     │
│             │             │  shred,     │   emergency_wipe)   │
│             │             │  destruct)  │                     │
└─────────────┴─────────────┴─────────────┴─────────────────────┘
```

### File Structure & Purpose

```
QUANTUM_FILE_ENCRYPTOR/
│
├── 🚀 ENTRY POINTS
│   ├── encryptor_app.py          # Main CLI menu (3037 lines) - Interactive console
│   ├── file_encryptor.py         # GUI application (628 lines) - Tkinter interface
│   ├── cli.py                    # Command-line tool (325 lines)
│   ├── encryptor_console.py      # Advanced console (86KB) - Rich features
│   ├── encryptor_gui.py          # Alternative GUI (28KB)
│   ├── web_gui.py                # Browser interface (8KB)
│   └── dragdrop_gui.py           # Drag-drop interface (549 lines)
│
├── 🔐 CORE CRYPTOGRAPHY
│   ├── secure_vault_quantum.py   # Main encryption engine (1318 lines)
│   │   ├── MLKEM1024 class      # FIPS 203 ML-KEM-1024 implementation
│   │   ├── MLDSA87 class         # FIPS 204 ML-DSA-87 signatures
│   │   ├── QuantumKeyDerivation # Argon2id + HKDF key derivation
│   │   ├── AES256GCM_Engine      # AES-256-GCM encryption
│   │   ├── ChaCha20Poly1305_Engine # Alternative cipher
│   │   └── QuantumEncryptedContainer # Binary format
│   └── file_encryptor.py         # File-level operations wrapper
│
├── ⚡ PERFORMANCE MODULES
│   ├── parallel_crypto.py        # Multi-core encryption (670 lines)
│   │   ├── ParallelEncryptor      # CPU parallel processing
│   │   ├── GPUAccelerator         # CUDA/GPU support
│   │   └── HybridEncryptor      # CPU+GPU hybrid mode
│   ├── compression.py            # High-speed compression (392 lines)
│   │   ├── Compressor            # ZSTD/LZ4 integration
│   │   └── StreamCompressor      # Memory-optimized streaming
│   └── mmap_crypto.py            # Memory-mapped I/O (11KB)
│
├── 🛡️ SECURITY FEATURES
│   ├── audit_log.py              # Encrypted audit logging (466 lines)
│   │   ├── AuditLogger           # Operation logging
│   │   └── TamperDetector        # HMAC signatures
│   └── emergency_wipe.py       # Data destruction (544 lines)
│       ├── SecureShredder         # Multi-pass file wipe
│       ├── EmergencyWipe          # Hotkey-triggered wipe
│       ├── MemoryWiper            # Secure memory clearing
│       └── DeadMansSwitch         # Auto-destruct timer
│
├── 🧪 TESTING & VERIFICATION
│   ├── test_complete.py          # Comprehensive test suite
│   ├── test_comprehensive.py     # Extended tests (21KB)
│   ├── test_security_features.py # Security feature tests (11KB)
│   ├── test_full_features.py     # Feature coverage tests
│   ├── verify_all_features.py    # Feature verification (14KB)
│   └── verify_pqc.py             # Post-quantum crypto verification
│
├── 📦 BUILD & DISTRIBUTION
│   ├── build.py                  # Build automation
│   ├── quick_build.py            # Fast build script
│   ├── QuantumFileEncryptor.spec # PyInstaller spec
│   └── setup.iss                 # Windows installer (Inno Setup)
│
├── 🛠️ UTILITY SCRIPTS
│   ├── recover_old_encryption.py # Backward compatibility
│   ├── upgrade_setup.py          # Migration tools
│   └── Launch_Encryptor.bat      # Windows launcher
│
└── 📁 EMBEDDED DEPENDENCIES
    ├── argon2/                   # Argon2 password hashing
    ├── cryptography/             # Core crypto library
    └── cffi/                     # C Foreign Function Interface
```

---

## 🔐 Security Deep Dive

### Cryptographic Algorithm Details

#### 1. ML-KEM-1024 (Module Lattice-based Key Encapsulation Mechanism)

**Standard**: NIST FIPS 203 (August 2024)

```python
# Implementation in secure_vault_quantum.py:135-266

class MLKEM1024:
    """
    NIST Level 5 Security (Maximum)
    - Public Key: 1568 bytes
    - Secret Key: 3168 bytes
    - Ciphertext: 1568 bytes
    - Shared Secret: 32 bytes (256-bit)
    
    Provider Fallback Chain:
    1. liboqs (C library) - Native FIPS 203
    2. kyber-py (pure Python) - Reference implementation
    3. kyber_py (alternative) - Python bindings
    4. Simulated (SHA3-based) - Classical only fallback
    """
```

**Security Properties**:
- Lattice-based cryptography (CRYSTALS-Kyber)
- IND-CCA2 secure (INDistinguishability under Chosen Ciphertext Attack)
- Resistant to Shor's algorithm (quantum factoring)
- 256-bit equivalent security against quantum attacks

#### 2. AES-256-GCM (Galois/Counter Mode)

**Standard**: NIST SP 800-38D

```python
# Implementation in secure_vault_quantum.py:515-544

class AES256GCM_Engine:
    """
    - Key Size: 256 bits
    - Nonce: 96 bits (12 bytes)
    - Tag: 128 bits (16 bytes) authentication
    - Hardware accelerated: AES-NI instruction set
    """
```

**Security Properties**:
- NIST approved for TOP SECRET information
- Authenticated Encryption with Associated Data (AEAD)
- Quantum resistance: Grover's algorithm reduces to 128-bit
- Tamper detection via authentication tag

#### 3. Argon2id Key Derivation

**Standard**: Winner of Password Hashing Competition (PHC)

```python
# Configuration in secure_vault_quantum.py:100-128

class QuantumVaultConfig:
    ARGON2_TIME_COST = 4        # Iterations
    ARGON2_MEMORY_COST = 32768  # 32 MB (GPU-resistant)
    ARGON2_PARALLELISM = 4      # Threads
    ARGON2_HASH_LENGTH = 32     # 256-bit output
```

**Security Properties**:
- Memory-hard (resistant to GPU/ASIC attacks)
- Side-channel resistant (Argon2i properties)
- Threading resistant (Argon2d properties)
- Winner of PHC 2015 (replaced PBKDF2, bcrypt, scrypt)

### Hybrid Encryption Process

```
PLAINTEXT FILE
      │
      ▼
┌─────────────────────────────────────────────────┐
│ 1. PASSWORD → Argon2id → 256-bit derived key    │
│    (memory-hard, 32MB, 4 iterations)           │
└─────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────┐
│ 2. ML-KEM-1024 Key Generation                   │
│    - Generate (pk, sk) keypair                  │
│    - Encapsulate: (ciphertext, shared_secret)  │
└─────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────┐
│ 3. HYBRID KEY COMBINATION                       │
│    - HKDF(derived_key || shared_secret)        │
│    - Final 256-bit encryption key               │
└─────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────┐
│ 4. AES-256-GCM ENCRYPTION                       │
│    - Random 96-bit nonce per operation          │
│    - Encrypt plaintext → (ciphertext, tag)     │
└─────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────┐
│ 5. OUTPUT FORMAT (.qenc file)                   │
│    - Magic: "QVLT" (Quantum VauLT)             │
│    - Version: 2 bytes                            │
│    - ML-KEM ciphertext: 1568 bytes              │
│    - Nonce: 12 bytes                             │
│    - Ciphertext: variable + 16 byte tag          │
└─────────────────────────────────────────────────┘
```

### Brute-Force Protection Algorithm

```python
# Implementation in encryptor_app.py:340-501

def record_failed_attempt(encrypted_file: Path):
    """
    Escalating Lockout Strategy:
    
    Failed Attempt │ Lockout Duration
    ───────────────┼─────────────────
    1-2           │ No lockout (counter only)
    3             │ 24 hours (Level 1)
    6             │ 48 hours (Level 2)
    9             │ 72 hours (Level 3)
    ...           │ N * 24 hours
    
    Lockout state stored in .qenc.lock file (hidden on Windows)
    """
```

### Secure File Shredding Algorithm

```python
# Implementation in encryptor_app.py:503-576 & emergency_wipe.py:37-151

def secure_shred_file(file_path: Path, passes: int = 3):
    """
    DoD 5220.22-M Inspired Multi-Pass Wipe:
    
    Pass 1: 0x00 (all zeros)
    Pass 2: 0xFF (all ones)
    Pass 3: 0x55 (01010101)
    Pass 4: 0xAA (10101010)
    Pass 5+: Cryptographically secure random
    
    After overwriting:
    1. Flush to disk (fsync)
    2. Rename to random 32-byte hex string
    3. Delete renamed file
    
    This prevents:
    - Magnetic remanence recovery
    - SSD wear-leveling data recovery
    - File carving forensic techniques
    """
```

---

## 📦 Installation

### Option 1: Windows Installer (Recommended)

```bash
# Download from Releases page
QuantumFileEncryptor_v2.3.6_Setup.exe

# Double-click to install
# No Python or dependencies required!
```

### Option 2: Python Package

```bash
# Clone repository
git clone https://github.com/R-A-V-A-N-A/Quantum-File-Encryptor.git
cd Quantum-File-Encryptor

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install core dependencies
pip install cryptography argon2-cffi psutil

# Optional: Post-quantum acceleration
pip install liboqs-python

# Optional: Compression support
pip install zstandard lz4

# Optional: GPU acceleration
pip install cupy-cuda11x  # Adjust for your CUDA version

# Optional: Drag-drop GUI
pip install tkinterdnd2

# Optional: Hotkey support
pip install pynput
```

### Option 3: Portable Build

```bash
# Build standalone executable
python build.py

# Output: dist/QuantumFileEncryptor.exe
```

---

## 🚀 Usage

### Interactive Console Mode

```bash
python encryptor_app.py
```

```
╔═════════════════════════════════════════════════════════════════╗
║                      QUANTUM FILE ENCRYPTOR                     ║
║━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━║
║          Post-Quantum Hybrid Encryption • FIPS 203/204          ║
╠═════════════════════════════════════════════════════════════════╣
║            🔐 ML-KEM-1024 + AES-256-GCM │ NIST Level 5           ║
╚═════════════════════════════════════════════════════════════════╝

  ┌──────────────────────────────────────────────────┐
  │                    MAIN MENU                     │
  ├──────────────────────────────────────────────────┤
  │  [1] 🔐 Encrypt a File                           │
  │  [2] 🔓 Decrypt a File                           │
  │  [3] 📁 Batch Encrypt Multiple Files             │
  │  [4] ℹ  File Info & Verify                       │
  │  [5] 🔄 Check for Updates                        │
  ├──────────────────────────────────────────────────┤
  │  [0] Exit                                        │
  └──────────────────────────────────────────────────┘
```

### Command Line Interface

```bash
# Generate a new encryption key
python cli.py genkey

# Encrypt a file (auto-generates key)
python cli.py encrypt document.pdf

# Encrypt with custom password
python cli.py encrypt document.pdf -p "my-secure-password"

# Decrypt a file
python cli.py decrypt document.pdf.qenc -p "YOUR_KEY_HERE"

# Show security information
python cli.py info
```

### GUI Mode

```bash
# Modern dark-theme GUI
python file_encryptor.py

# Drag-and-drop interface
python dragdrop_gui.py

# Web interface (opens browser)
python web_gui.py
```

### Python API

```python
from secure_vault_quantum import QuantumSecureVault

# Initialize vault
vault = QuantumSecureVault()

# Encrypt data
encrypted = vault.encrypt(
    data=b"Secret message",
    password="my-password"
)

# Decrypt data
decrypted = vault.decrypt(
    encrypted_data=encrypted,
    password="my-password"
)
```

---

## 🧪 Testing

### Run Test Suites

```bash
# Quick verification
python test_kyber.py

# Complete feature tests
python test_complete.py

# Security feature tests
python test_security_features.py

# Comprehensive test suite
python test_comprehensive.py

# Verify all features
python verify_all_features.py

# Post-quantum crypto verification
python verify_pqc.py
```

---

## 🔧 Advanced Configuration

### Environment Variables

```bash
# Use classical-only mode (no ML-KEM)
export QUANTUM_ENCRYPTION=0

# Enable debug logging
export DEBUG=1

# Set custom temp directory
export QUANTUM_TEMP_DIR=/path/to/temp
```

### Configuration File

Create `~/.quantum_encryptor/config.json`:

```json
{
  "argon2_time_cost": 4,
  "argon2_memory_cost": 32768,
  "argon2_parallelism": 4,
  "chunk_size_mb": 256,
  "max_workers": 4,
  "default_algorithm": "AES-256-GCM",
  "enable_gpu": true,
  "compression": "zstd"
}
```

---

## ❌ Known Flaws & Limitations

> ⚠️ **ATTENTION DEVELOPERS & CONTRIBUTORS**: This section details current limitations and areas needing improvement. We encourage pull requests addressing these issues!

### Critical Issues

#### 1. **ML-KEM Provider Dependency Chain**

**Issue**: The fallback chain for ML-KEM implementation is unreliable.

```python
# From secure_vault_quantum.py:66-88

# Problem: Simulated fallback is NOT quantum-resistant!
if not MLKEM_AVAILABLE:
    # This provides classical security only - VULNERABLE
    # to future quantum attacks
    self.provider = "classical_only"
```

**Impact**: If liboqs/kyber-py are not installed, encryption falls back to SHA3-based "simulation" that provides **NO quantum resistance**.

**Fix Needed**: 
- Add explicit warning when quantum resistance is unavailable
- Bundle liboqs Python wheels with the application
- Implement proper pure-Python ML-KEM reference code

#### 2. **Simulated ML-DSA Signatures**

**Issue**: ML-DSA falls back to HMAC-SHA3 when liboqs unavailable.

```python
# From secure_vault_quantum.py:347-354 (simulated signing)

# This is NOT a valid post-quantum signature!
random_bytes = secrets.token_bytes(32)
sig_data = hmac.new(self.secret_key, message + random_bytes, 
                    hashlib.sha3_512).digest()
```

**Impact**: Signatures provide authentication but **NO non-repudiation or post-quantum security**.

**Fix Needed**:
- Add proper ML-DSA implementation
- Or disable signature feature when liboqs unavailable

#### 3. **Nonce Derivation Potential Weakness**

**Issue**: Chunk nonces derived from HMAC may have collision risks.

```python
# From encryptor_app.py:290-295 & parallel_crypto.py:100-102

def get_nonce_for_chunk(salt: bytes, chunk_index: int) -> bytes:
    data = struct.pack('>Q', chunk_index)
    return hmac.new(salt, data, hashlib.sha256).digest()[:12]
```

**Risk**: Only 96 bits of nonce, truncated from 256-bit HMAC. While unlikely, birthday attacks on 2^96 space are theoretically possible with extremely large files.

**Fix Needed**:
- Use full 96-bit random nonces per chunk
- Or use 128-bit nonces (AES-GCM allows up to 2^32-1 blocks)

### Security Limitations

#### 4. **Memory-Sensitive Data Handling**

**Issue**: Python's garbage collector may leave key material in memory.

```python
# Current code doesn't use secure memory arenas
key = derived_key  # May be copied by GC, remain in memory
```

**Fix Needed**:
- Use `bytearray` with explicit zeroing
- Consider `ctypes` allocation with `mlock()` on Linux
- Add memory wiping at all exception paths

#### 5. **Lockout File Tampering**

**Issue**: Lockout state stored in plaintext JSON, not authenticated.

```python
# From encryptor_app.py:439-458

# Attacker with file access can delete/modify .qenc.lock
with open(lock_file, 'w') as f:
    json.dump(data, f)  # No HMAC, no encryption!
```

**Fix Needed**:
- HMAC the lockout file
- Or store lockout state inside encrypted file header

#### 6. **Audit Log Key Storage**

**Issue**: Audit log encryption key stored alongside logs.

```python
# From audit_log.py:107-125

self.key_file = self.log_dir / '.log_key'
if self.key_file.exists():
    with open(self.key_file, 'rb') as f:
        return f.read()  # Key in plaintext!
```

**Fix Needed**:
- Derive log key from master password
- Or use OS keyring (Windows DPAPI, macOS Keychain, Linux Secret Service)

### Performance Issues

#### 7. **Large File Memory Usage**

**Issue**: Entire file may be loaded into memory in some modes.

```python
# From file_encryptor.py:111-116

with open(input_path, 'rb') as f:
    plaintext = f.read()  # Loads ENTIRE file!
```

**Fix Needed**:
- Always use streaming/chunked processing
- Memory-map files > 100MB

#### 8. **Parallel Processing Overhead**

**Issue**: Small files use parallel processing which adds overhead.

```python
# From parallel_crypto.py:54-80

if file_size < 10 * 1024 * 1024:  # < 10MB
    workers = 1  # Not worth parallelizing
```

**Fix**: Already implemented, but threshold could be tuned.

### Code Quality Issues

#### 9. **Version Inconsistency**

**Issue**: Multiple version strings throughout codebase.

```python
# encryptor_app.py:23
APP_VERSION = "2.3.6"

# file_encryptor.py:88  
VERSION = 2  # Binary format version

# secure_vault_quantum.py:126
VERSION = "QVAULT-2.0"
```

**Fix Needed**:
- Single source of truth for version
- Semantic versioning compliance

#### 10. **Import Chain Complexity**

**Issue**: Deep fallback chains make debugging difficult.

```python
# From multiple files:
try:
    from secure_vault_quantum import ...  # 3+ fallback levels
except ImportError:
    try:
        from secure_vault import ...
    except ImportError:
        # ... multiple levels
```

**Fix Needed**:
- Consolidate imports in single compatibility module
- Add import tracing/logging

### UI/UX Issues

#### 11. **No Key Escrow/Recovery**

**Issue**: Lost keys = lost data. No recovery mechanism.

**Fix Needed** (optional feature):
- Shamir Secret Sharing implementation (partially done!)
- Optional key escrow with trusted parties
- Hardware security key integration (YubiKey)

#### 12. **Progress Bar Accuracy**

**Issue**: Progress bars can be inaccurate for very large files.

**Fix Needed**:
- Use actual bytes processed vs estimated
- Add throughput display

---

## 🔮 Future Enhancements

### Planned Features

- [ ] **Hardware Security Key Support** (YubiKey, FIDO2)
- [ ] **Key Escrow & Recovery** (Shamir Secret Sharing expansion)
- [ ] **Cloud Integration** (encrypted cloud backup)
- [ ] **Mobile App** (Android/iOS companion)
- [ ] **Browser Extension** (web form encryption)
- [ ] **Network Protocol** (secure file sharing between users)

### Cryptographic Upgrades

- [ ] **Hybrid X25519 + ML-KEM** (double ratchet for messaging)
- [ ] **Format-Preserving Encryption** (database field encryption)
- [ ] **Homomorphic Encryption** (compute on encrypted data)
- [ ] **Zero-Knowledge Proofs** (prove knowledge without revealing)

### Performance Optimizations

- [ ] **AVX-512 optimizations** (Intel CPU acceleration)
- [ ] **CUDA kernels for ChaCha20** (true GPU crypto, not just data xfer)
- [ ] **SIMD parallel encryption** (ARM NEON, x86 SSE)

---

## 🤝 Contributing

We welcome contributions! Priority areas:

1. **Post-Quantum Cryptography**: Improve ML-KEM/ML-DSA implementations
2. **Testing**: Expand test coverage, add fuzzing
3. **Documentation**: More examples, tutorials
4. **Platform Support**: macOS, Linux package installers
5. **Performance**: GPU kernels, SIMD optimizations

### Submitting Changes

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/Quantum-File-Encryptor.git

# Create feature branch
git checkout -b feature/amazing-improvement

# Make changes, commit
git commit -m "Add amazing improvement"

# Push and create PR
git push origin feature/amazing-improvement
```

---

## 📜 License

```
MIT License

Copyright (c) 2024 R-A-V-A-N-A

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## ⚠️ Important Warnings

> 🚨 **DATA LOSS WARNING**: Always keep backups of your original files before encryption. If you lose your encryption key, **NO ONE** can recover your data - not even the developers.

> 🚨 **LEGAL WARNING**: This software is for legitimate security purposes only. Compliance with local laws regarding cryptography is the user's responsibility.

> 🚨 **QUANTUM RESISTANCE NOTE**: While ML-KEM-1024 is NIST-approved, quantum computers capable of breaking RSA/ECC do not yet exist. This tool provides "future-proofing" against the "harvest now, decrypt later" threat.

---

<p align="center">
  <b>🔐 Secure Your Files Against the Quantum Future</b><br/>
  <sub>Made with ❤️ and 🔒 by <a href="https://github.com/R-A-V-A-N-A">R-A-V-A-N-A</a></sub>
</p>

<p align="center">
  <a href="https://github.com/R-A-V-A-N-A/Quantum-File-Encryptor/stargazers">
    <img src="https://img.shields.io/badge/⭐%20Star%20this%20repo%20if%20you%20find%20it%20useful!-FFD700?style=for-the-badge" alt="Star"/>
  </a>
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&height=100&section=footer"/>
</p>
